"""Open the sunken library approach in the evaluated SEC_004_012 tile.

All existing lawn relief and the Library Garden shape-key offsets are included
before clipping. Keep the previous library and other 265 sectors intact.
"""
from pathlib import Path
import json
import bpy
import numpy as np
from Export_Central import read

SECTOR = 'SEC_004_012'


def subtract(poly, edges):
    # A vertex holds XY and barycentric weights against its source triangle.
    # Clip by successive half-planes, retaining each exterior portion once.
    kept = []
    pending = poly
    for a, normal in edges:
        distances = (pending[:, :2]-a) @ normal
        if distances.max() <= 1e-8:
            return [poly]
        if distances.min() >= -1e-8:
            continue
        inside, outside = [], []
        for i, point in enumerate(pending):
            t, u = distances[i-1], distances[i]
            if (t < -1e-8 and u > 1e-8) or (u < -1e-8 and t > 1e-8):
                hit = pending[i-1] + (point-pending[i-1])*(t/(t-u))
                inside.append(hit)
                outside.append(hit)
            if u >= -1e-8: inside.append(point)
            if u <= 1e-8: outside.append(point)
        if len(outside) >= 3: kept.append(np.asarray(outside))
        if len(inside) < 3: break
        pending = np.asarray(inside)
    return kept


def _windows(frame):
    from WestStudies_Cut import CUTS
    zones = []
    for path in CUTS:
        xy = np.asarray(path, dtype='d') @ frame[:2,:2].T + frame[:2,3]
        direction = np.roll(xy,-1,axis=0)-xy
        area = (xy[:,0]*direction[:,1]-xy[:,1]*direction[:,0]).sum()
        if abs(area)<1e-7:
            raise ValueError('Invalid approach polygon')
        edges = []
        for a,(x,y) in zip(xy, direction):
            length = np.hypot(x,y)
            if length < 1e-7: continue
            normal = np.array([-y,x])*np.sign(area)/length
            if np.min((xy-a)@normal) < -.0001:
                raise ValueError('Approach cut must be convex')
            edges.append((a,normal))
        zones.append((xy.min(axis=0),xy.max(axis=0),edges))
    return zones


def _branch(col, source):
    if source.name in col.objects:
        return []
    for child in col.children:
        result = _branch(child,source)
        if result is not None:
            return [child]+result
    return None


def _replace(scene, source, mesh, suffix="_LibraryApproach"):
    # Copy just the membership along the path to this sector. The original
    # linked row and the source file remain unchanged.
    parent = scene.collection
    for child in _branch(parent,source):
        if child.library:
            local = child.copy()
            parent.children.unlink(child)
            parent.children.link(local)
            child = local
        parent = child
    replacement = source.copy()
    replacement.modifiers.clear()
    replacement.data = mesh
    parent.objects.unlink(source)
    parent.objects.link(replacement)
    replacement['grade_source'] = 'Evaluated summer terrain + approach excavation'
    replacement.name = 'ENV_'+source['sector_id']+suffix
    return replacement


def _flat(values, dtype='f'):
    return np.ascontiguousarray(values,dtype=dtype).ravel()


def apply(scene):
    source = next(o for o in scene.objects if o.get('sector_id') == SECTOR)
    if not np.allclose(np.asarray(source.matrix_world),np.eye(4)):
        raise ValueError('Expected world-space campus sector')
    frame = np.array(scene.objects['EPSG 32610 · Garden frame'].matrix_world)
    zones = _windows(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    me = source.evaluated_get(dg).data
    xyz = read(me.vertices,'co',3)
    corners = read(me.loop_triangles,'loops',3,'i')
    ids = read(me.loops,'vertex_index',1,'i')[corners]
    mat = read(me.loop_triangles,'material_index',1,'i')
    tri = xyz[ids]
    lo,hi = tri[:,:,:2].min(axis=1),tri[:,:,:2].max(axis=1)
    select = {}
    for a,b,edges in zones:
        for k in np.flatnonzero(((lo<=b)&(hi>=a)).all(axis=1)):
            select.setdefault(k,[]).append(edges)
    keep = np.ones(len(ids),dtype=bool)
    out, weights, sources = [], [], []
    for k,cuts in select.items():
        poly = np.column_stack([tri[k,:,:2],np.eye(3)])
        pieces = [poly]
        for edges in cuts:
            pieces = [part for f in pieces for part in subtract(f,edges)]
            if not pieces: break
        if len(pieces)==1 and pieces[0] is poly: continue
        keep[k] = False
        for piece in pieces:
            for j in range(1,len(piece)-1):
                w = piece[[0,j,j+1],2:]
                p = w @ tri[k]
                if np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0])) < 1e-8:
                    continue
                weights.append(w)
                sources.append(k)
                out.append(p)
    if keep.all() or not out:
        raise RuntimeError('No intersecting approach triangles')
    return rebuild(scene,source,me,xyz,corners,ids,mat,keep,out,weights,sources)


def rebuild(scene,source,me,xyz,corners,ids,mat,keep,out,weights,sources,*,tiered=False):
    """Preserve material, UV and grass fields for each subdivided triangle."""
    sector=source['sector_id']
    weights = np.asarray(weights)
    sources = np.asarray(sources)
    vertices = np.vstack((xyz,np.asarray(out).reshape(-1,3)))
    faces = np.vstack((ids[keep],len(xyz)+np.arange(len(out)*3).reshape(-1,3)))
    materials = np.r_[mat[keep],mat[sources]]
    def field(data):
        by_face = data.reshape(len(data),-1)[corners]
        return np.concatenate([by_face[keep],weights @ by_face[sources]]).reshape(-1,by_face.shape[2])
    verge = field(read(me.attributes['Verge'].data,'value'))
    normals = field(read(me.corner_normals,'vector',3))
    normals /= np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-8)
    if tiered:
        p=np.asarray(out)
        flat=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        flat/=np.maximum(np.linalg.norm(flat,axis=1,keepdims=True),1e-8)
        normals[-len(out)*3:]=np.repeat(flat,3,axis=0)
    mesh = bpy.data.meshes.new('Surface | '+sector+(' · Kenny' if tiered else ' · library walk'))
    mesh.vertices.add(len(vertices))
    mesh.vertices.foreach_set('co',_flat(vertices))
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set('vertex_index',_flat(faces,'i'))
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype='i'))
    mesh.update(calc_edges=True)
    for m in me.materials:mesh.materials.append(m.original if m else None)
    codes = np.array([m.get('surface_index',-1) if m else -1 for m in me.materials])[materials]
    mesh.polygons.foreach_set('material_index',_flat(materials,'i'))
    mesh.polygons.foreach_set('use_smooth',_flat(codes!=20,'?'))
    for uv in me.uv_layers:
        layer = mesh.uv_layers.new(name=uv.name)
        layer.data.foreach_set('uv',_flat(field(read(uv.data,'uv',2))))
    mesh.attributes.new('Verge','FLOAT','CORNER').data.foreach_set('value',_flat(verge))
    mesh.normals_split_custom_set(normals.tolist())
    mesh.update()
    obj = _replace(scene,source,mesh,"_KennyCourt" if tiered else "_LibraryApproach")
    obj['paved_faces'] = int(np.isin(codes,[12,16,17]).sum())
    return dict(sector=sector,clipped=int((~keep).sum()),edge_triangles=len(out),
                total=len(faces),testing='pending')


def export(scene,dg,store):
    import Export_Central as central
    tile = next(o for o in scene.objects if o.get('sector_id')==SECTOR)
    previous = central.OUT
    try:
        central.OUT = Path(store)/'Approach'
        central.OUT.mkdir(exist_ok=True,parents=True)
        # Use the identical footprints to suppress old grass and verge
        # instances in the excavated area when streaming this tile in Godot.
        frame = np.array(scene.objects['EPSG 32610 · Garden frame'].matrix_world)
        rings = [[[float(point[0]),-float(point[1])] for point,normal in edges]
                 for _,_,edges in _windows(frame)]
        (central.OUT/'clearings.json').write_text(json.dumps(rings),encoding='utf8')
        data=central.Glb(SECTOR)
        print('Restoring ground finish slots',[(m.name,m.get('surface_index')) if m else None for m in tile.data.materials],flush=True)
        data.add(tile,'Terrain_'+SECTOR,'Ground')
        data.save()
    finally:
        central.OUT = previous

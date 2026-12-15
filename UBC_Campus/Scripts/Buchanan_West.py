"""Buchanan West courtyard exterior, in the existing 28 degree Garden frame.

The west basin of VWF10006 is part of the original SEC_004_013 survey.
Use a dry surface as indicated in UBC's Buchanan Courtyard West site notes.
Roof level follows the local 1 m DSM. Public Architecture gives a 50 ft span.
Folds, ramps and furniture are interpretations of Fast + Epp's photos (SP 3,
5, 6, 10, 11, 15, 16), not construction drawings. No artwork text copied.
"""
import math
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import Garden_Materials as gm
from Maquette import Form

NAME = '30 | Buchanan West · Folded pavilion'
DECK = 85.835
CAMERAS = {
    # Camera XY, height above TIN, aim in Garden XYZ, focal length.
    'BuchananWest': (7.94, 169.14, 1.57, (3.13, 186.77, 87.17), 28.5),
    'BuchananPool': (14.90, 179.65, 1.49, (6.65, 186.53, 87.22), 20.0),
}


def _finishes():
    for key in ('Cast', 'Coping', 'Cedar', 'Slate', 'Pewter'):
        m = bpy.data.materials['Garden | ' + key]
        gm.materials[key] = m
        gm.meters[key] = float(m.get('metres_per_tile', 1.))
    # Preserve all packed scan links and normals, but give the dry granite
    # a much lower albedo than the shell's light architectural concrete.
    mat = gm.materials['Coping'].copy()
    mat.name = 'Buchanan | Dry basin'
    mat.diffuse_color = (.025, .026, .032, 1.)
    tree = mat.node_tree
    bs = tree.nodes['Principled BSDF']
    factor = tree.nodes.new('ShaderNodeMixRGB')
    factor.location = (-150, 620)
    factor.blend_type = 'MULTIPLY'
    factor.inputs[0].default_value = 1.
    factor.inputs[2].default_value = (.115, .107, .093, 1.)
    tree.links.new(bs.inputs['Base Color'].links[0].from_socket, factor.inputs[1])
    tree.links.new(factor.outputs[0], bs.inputs['Base Color'])
    gm.materials['Basin'] = mat
    gm.meters['Basin'] = gm.meters['Coping']
    gm.basic('Etch', (.075, .074, .070), .84, title='Buchanan | Fine engraved stone')
    gm.basic('Plinth', (.020, .023, .023), .89, title='Buchanan | Recessed stone')


def _site(scene, frame):
    obj = scene.objects['ENV_SEC_004_013_Ground']
    me = obj.data
    def read(seq, field, n=1, dtype='i'):
        arr = np.empty(len(seq)*n, dtype)
        seq.foreach_get(field, arr)
        return arr.reshape(-1, n) if n>1 else arr
    mat = np.array([m.get('surface_index', -1) for m in me.materials])
    kind = mat[read(me.polygons, 'material_index')]
    matrix = np.array(frame.matrix_world.inverted() @ obj.matrix_world)
    xyz = read(me.vertices, 'co', 3, 'f') @ matrix[:3, :3].T + matrix[:3, 3]
    faces = read(me.loops, 'vertex_index').reshape(-1, 3)
    x, y = xyz[faces, :2].mean(1).T
    mask = (kind==18) & (x>-6.3) & (x<13.3) & (y>180.4) & (y<192.8)
    used, ix = np.unique(faces[mask], return_inverse=True)
    verts, tri = xyz[used], ix.reshape(-1, 3)
    a,b,c = verts[tri].transpose(1,0,2)
    area = float(abs(np.cross(b-a,c-a)[:,2]).sum()/2)
    assert abs(area-128.93)<.04, area
    local = (x>-17)&(x<25)&(y>160)&(y<200)
    ind, index = np.unique(faces[local], return_inverse=True)
    terrain = BVHTree.FromPolygons(xyz[ind].tolist(), index.reshape(-1,3).tolist(), all_triangles=True)

    def grade(u,v):
        hit = terrain.ray_cast((u,v,99.),(0,0,-1.),30.)[0]
        assert hit is not None, (u,v)
        return hit.z
    return verts, tri, area, grade


def _shell(asset):
    # Three transverse sections through a continuous cast ribbon. The two
    # supporting leaves are intentionally different. At the west end the foot
    # rotates inward. At the east end a diagonal fold rises out of the dry pool.
    # The clear dimension from the inner west knee to the east plane is 15.24m.
    outer = [
        [(-5.40,184.18,85.40), (-5.40,184.18,89.61), (11.69,184.18,89.65), (11.69,184.18,85.30)],
        [(-3.94,186.89,85.40), (-5.32,186.89,88.82), (10.42,186.89,88.82), (11.69,186.89,85.30)],
        [(-3.94,187.87,85.40), (-5.40,188.35,89.60), (11.69,189.60,89.66), (11.69,189.60,85.30)],
    ]
    inner = []
    for section in outer:
        inner.append([(x+(.195 if i<2 else -.195),y,z-(.197 if i in (1,2) else 0))
                      for i,(x,y,z) in enumerate(section)])
    v = [pt for group in (outer,inner) for section in group for pt in section]
    faces = []
    for row in range(2):
        for j in range(3):
            a = 4*row+j
            b,c,d = a+1, a+5, a+4
            # One diagonal per wall panel. Shared corners close the edges.
            pieces = [(a,b,d),(b,c,d)] if (row==0)==(j==0) else [(a,b,c),(a,c,d)]
            faces.extend(pieces)
            faces.extend(tuple(i+12 for i in reversed(f)) for f in pieces)
        i = 4*row
        faces.extend([(i,i+4,i+16,i+12),(i+7,i+3,i+15,i+19)])
    for j in range(3):
        faces.extend([(j+1,j,12+j,13+j), (8+j,9+j,21+j,20+j)])
    f = Form()
    f.add(v,faces,'Cast')
    o = asset('Folded concrete canopy',f,.008,True)
    o['span_m'] = 15.24
    o['source'] = 'Public Architecture · 50 ft span / Fast + Epp · pavilion study'
    o['roof_source'] = 'CanElevation 1 m DSM, crest approx. 89.6 m. Valley estimated.'


def _plate(form,x0,x1,y0,y1,a,b,depth,mat):
    """Slab sloping along x with a vertical end cut."""
    v = [(x,y,h-d) for d in (depth,0.) for x,y,h in
         ((x0,y0,a),(x1,y0,b),(x1,y1,b),(x0,y1,a))]
    form.add(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)


def _deck(asset, box):
    slab, feet, rail = Form(), Form(), Form()
    _plate(slab,-5.32,10.962,184.242,188.00,DECK,DECK,.161,'Cast')
    # Back walk returns to grade by the west end wall.
    _plate(slab,-6.12,-.64,188.016,189.482,85.59,DECK,.14,'Cast')
    _plate(slab,-.627,10.959,188.016,189.482,DECK,DECK,.14,'Cast')
    feet.box((3.12,186.80,85.52),(13.46,4.47,.412),'Plinth')
    for i in range(3):
        y = 180.51 + i*1.238
        h = 85.605+.077*i
        _plate(slab,-5.25,-1.562,y,y+1.207,h,h,.109,'Cast')
        feet.box((-3.41,y+.61,h-.213),(3.06,.82,.284),'Slate')
    asset('Floating stage and three treads',slab,.006,True)
    asset('Recessed supports',feet,.005)
    # Slender stainless wheel guard along the ramp, with short posts.
    for y,lo,hi in [(189.39,-5.99,10.87),(188.11,1.29,10.88)]:
        def height(x):
            return DECK-.245*max(0.,(-.64-x)/5.48)
        for x1,x2 in ([ (lo,-.64),(-.64,hi)] if lo<0 else [(lo,hi)]):
            rail.stem((x1,y,height(x1)+.092),(x2,y,height(x2)+.092),.016,.016,'Pewter',12)
            for x in np.linspace(x1,x2,math.ceil((x2-x1)/.91),endpoint=False):
                rail.stem((x,y,height(x)),(x,y,height(x)+.092),.010,.010,'Pewter',9)
        rail.stem((hi,y,DECK),(hi,y,DECK+.092),.010,.010,'Pewter',9)
    asset('Wheel stops',rail)
    wood = Form()
    # Twin cedar slat modules, sloping apron and concrete cheeks.
    for x0 in (-3.23,-1.605):
        x=x0+.790
        for yy in (187.46,187.89):
            wood.box((x,yy,DECK+.21),(1.52,.07,.41),'Slate')
        for i in range(7):
            wood.box((x,187.418+i*.077,DECK+.437),(1.58,.069,.042),'Cedar')
        for i in range(6):
            wood.box((x,187.18+i*.042,DECK+.039+i*.071),(1.58,.037,.074),
                     'Cedar',Matrix.Rotation(-.53,3,'X'))
        for xx in (x0+.072,x0+1.51):
            for i in (0,3,6):
                wood.stem((xx,187.418+i*.077,DECK+.456),(xx,187.418+i*.077,DECK+.46),
                          .005,.005,'Pewter',8)
    for x in (-3.278,-1.628,.043):
        wood.box((x,187.68,DECK+.217),(.04,.59,.426),'Coping')
    asset('Cedar stage bench',wood,.002)
    box('Bench',(-1.62,187.57,DECK+.22),(3.32,.78,.44))


def _basin(asset, verts, tri, area, grade):
    f = Form()
    f.add((verts+(0.,0.,.014)).tolist(),tri,'Basin')
    o = asset('Dry reflecting basin', f)
    o['source'] = 'ubcv_municipal_waterfeatures · VWF10006, western component'
    o['surface_m2'] = area
    o['note'] = 'UBC Campus + Community Planning reports empty basin'
    # Narrow coping follows grade, including the dip at the rain garden outlet.
    cope=Form()
    for x0,y0,x1,y1 in [(-6.2,192.725,13.315,192.725),(13.309,180.48,13.309,192.646),
                        (-1.521,180.443,13.23,180.443),(-6.282,189.52,-6.282,192.65)]:
        n=math.ceil(math.hypot(x1-x0,y1-y0)/1.65)
        for i in range(n):
            a=(i+.002)/n
            b=(i+.998)/n
            xa,ya=x0+(x1-x0)*a,y0+(y1-y0)*a
            xb,yb=x0+(x1-x0)*b,y0+(y1-y0)*b
            h0,h1=grade(xa,ya)+.042,grade(xb,yb)+.042
            if x1!=x0:
                _plate(cope,xa,xb,ya-.085,ya+.085,h0,h1,.113,'Coping')
            else:
                start=len(cope.v)
                _plate(cope,ya,yb,-.085,.085,h0,h1,.113,'Coping')
                cope.v[start:]=[(x0-y,x,z) for x,y,z in cope.v[start:]]
    asset('Pool stone capping',cope,.003)
    # Only the concentric rhythm of the etched text is represented at this LOD.
    # Follow the original triangular liner height rather than floating in space.
    etch = Form()
    rng=np.random.default_rng(91286)
    for radius in np.linspace(6.03,12.35,26):
        a=-1.55
        while a<1.57:
            b=a+rng.uniform(.065,.29)/radius
            u,v=2.23+radius*math.cos(a),186.87+radius*math.sin(a)
            if (-1.38<u<13.07 and 180.73<v<192.46 and (v<184.07 or v>189.68 or u>11.13)):
                for k in range(4):
                    t=a+(b-a)*k*.25
                    points=[]
                    for angle,r in [(t,radius),(t,radius+.034),
                                    (t+(b-a)*.205,radius+.034),(t+(b-a)*.205,radius)]:
                        x,y=2.23+r*math.cos(angle),186.87+r*math.sin(angle)
                        points.append((x,y,grade(x,y)+.016))
                    etch.add(points,[(0,1,2,3)],'Etch')
            a=b+rng.uniform(.04,.107)/radius
    asset('Sandblast traces',etch)


def build(scene):
    assert NAME not in bpy.data.collections and scene.unit_settings.scale_length==1.
    frame = scene.objects['EPSG 32610 · Garden frame']
    col = bpy.data.collections.new(NAME)
    col['godot_module'] = 'Buchanan'
    scene.collection.children.link(col)
    _finishes()
    v,tri,area,grade = _site(scene,frame)

    def asset(label, f, edge=0., collider=False):
        origin=tuple(np.asarray(f.v,dtype=float).mean(0))
        ob=gm.asset(col,'BUCH | '+label,f,edge,origin)
        ob.parent=frame
        if collider:
            ob['collider']='mesh'
        return ob
    def box(label,location,size):
        ob=bpy.data.objects.new('BUCH | '+label+' collision',None)
        col.objects.link(ob)
        ob.parent=frame
        ob.location=location
        ob['collider']='box'
        ob['size_m']=list(size)
        ob.empty_display_type='CUBE'
        ob.empty_display_size=.05
    _shell(asset)
    _deck(asset,box)
    _basin(asset,v,tri,area,grade)
    for name,(x,y,h,target,lens) in CAMERAS.items():
        c=bpy.data.cameras.new(name)
        c.clip_start=.05
        c.clip_end=16000.
        c.lens=lens
        ob=bpy.data.objects.new(name,c)
        col.objects.link(ob)
        ob.parent=frame
        ob.location=(x,y,grade(x,y)+h)
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    result=dict(cameras=list(CAMERAS), basin_m2=round(area,3), span_m=15.24,
                roof_m=89.65, deck_m=DECK, steps=3, meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects))
    print('Buchanan West',result,flush=True)
    return result


if __name__=='__main__':
    # In-memory QA only. The integrator owns versioned saves and previews.
    build(bpy.context.scene)
    dg=bpy.context.evaluated_depsgraph_get()
    for ob in bpy.data.collections[NAME].objects:
        if ob.type!='MESH':
            continue
        me=ob.evaluated_get(dg).data
        assert me.uv_layers.active and len(me.polygons)>0
        assert all(p.area>1.e-12 for p in me.polygons),ob.name
        print(ob.name,len(me.polygons),flush=True)

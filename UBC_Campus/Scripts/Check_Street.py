"""Read back a saved v006 scene and audit the terrain, grass contact and street study.

Run in Blender with the v006 file open. The only persistent output is the JSON
validation record. The temporary probe exists just for a single evaluation.
"""
from pathlib import Path
import json
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Scripts'))
import Street_Grass
from Street_Views import SHOTS
from Street_Planters import BEDS


def read_terrain(obj):
    mesh=obj.data
    assert len(mesh.loops)==len(mesh.polygons)*3, obj.name
    xyz=Street_Grass._read(mesh.vertices,'co',3)
    tri=Street_Grass._read(mesh.loops,'vertex_index',1,'i').reshape(-1,3)
    slot=Street_Grass._read(mesh.polygons,'material_index',1,'i')[:,0]
    labels=np.array([m.get('surface_index',-1) for m in mesh.materials],dtype='i')
    assert np.isfinite(xyz).all() and np.all(labels[slot]>=0), obj.name
    return xyz,tri,labels[slot]


def boundary(xyz,faces):
    edges=faces[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
    ids,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(count<=2), 'Non-manifold lawn edge'
    return {tuple(sorted((tuple(a),tuple(b)))) for a,b in xyz[ids[count==1]]}


def other_faces(xyz,tri,mat):
    # Match oriented faces by actual XYZ and surface class, independent of
    # the order in which Geometry Nodes returned the two joined components.
    keep=mat!=5
    values=np.column_stack([mat[keep],xyz[tri[keep]].reshape(-1,9)])
    return values[np.lexsort(values.T)]


def terrain(scene,graph,stats):
    objects=[o for o in scene.objects if 'sector_id' in o]
    sectors={o['sector_id']:o for o in objects}
    cache=ROOT/'Build'/'Campus'
    keys={p.stem for p in cache.glob('SEC_*.npz')}
    assert len(objects)==len(keys) and keys==set(sectors), 'Missing or duplicate sector'
    assert set(stats)==set(Street_Grass.SECTORS)
    total=0
    support=[]
    for key,obj in sorted(sectors.items()):
        assert not obj.hide_render and np.array_equal(np.asarray(obj.matrix_world),np.eye(4)), key
        p,q,m=read_terrain(obj)
        with np.load(cache/(key+'.npz'),allow_pickle=False) as base:
            for name,values in [('xyz',p),('tri',q),('mat',m)]:
                assert np.array_equal(base[name],values), (key,name,'Source geometry changed')
        total+=len(q)
        sec=key.removeprefix('SEC_')
        if sec not in stats:
            continue
        v,f,ids=read_terrain(obj.evaluated_get(graph))
        assert np.array_equal(other_faces(p,q,m),other_faces(v,f,ids)), (key,'Non-lawn surfaces')
        old,new=q[m==5],f[ids==5]
        edge=boundary(p,old)
        assert edge==boundary(v,new), (key,'Lawn boundary coordinates')
        surveyed={tuple(pt) for pt in p[np.unique(old)]}
        actual={tuple(pt) for pt in v[np.unique(new)]}
        assert surveyed.issubset(actual), (key,'Lost ground samples')
        a,b,c=v[new].astype('d').transpose(1,0,2)
        area=np.cross(b-a,c-a)[:,2]*.5
        assert np.all(area>0), (key,'Inverted grass faces')
        entry=stats[sec]
        assert len(new)==entry['faces'] and len(old)==entry['source_faces'], key
        assert abs(float(area.sum())-entry['area_m2'])<.001, key
        entry.update(other_faces=int((ids!=5).sum()),fixed_perimeter=len(edge),
                     retained_sample_positions=len(surveyed))
        support.append(BVHTree.FromPolygons(v.tolist(),new.tolist(),all_triangles=True))
        print('Validated lawn',key,entry,flush=True)
    return len(sectors),total,support


def world_positions(obj):
    local=Street_Grass._read(obj.data.vertices,'co',3)
    matrix=np.asarray(obj.matrix_world)
    return local@matrix[:3,:3].T+matrix[:3,3]


def roots(scene,support):
    # Evaluate just the projection used by the saved instancer. This avoids
    # expanding millions of blades and keeps the original object untouched.
    source=scene.objects['Lawn | Mown fescue']
    projection=bpy.data.node_groups['Summer | match blade roots to grade']
    assert any(n.bl_idname=='GeometryNodeGroup' and n.node_tree==projection
               for mod in source.modifiers if mod.type=='NODES' for n in mod.node_group.nodes)
    probe=source.copy()
    try:
        scene.collection.objects.link(probe)
        probe.modifiers.clear()
        probe.modifiers.new('Root contact test','NODES').node_group=projection
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        before=world_positions(probe)
        after=world_positions(probe.evaluated_get(graph))
        assert np.array_equal(before[:,:2],after[:,:2]), 'Root XY moved'
        delta=after[:,2]-before[:,2]
        errors=[]
        samples=after[::9]
        for p in samples:
            for tree in support:
                hit=tree.ray_cast(p+[0.,0.,.08],(0.,0.,-1.),.16)[0]
                if hit is not None:
                    errors.append(abs(hit.z-p[2]))
                    break
        assert len(errors)==len(samples) and errors, ('Missing lawn hits',len(errors),len(samples))
        assert max(errors)<.0001, ('Root gap exceeds 0.1 mm',max(errors))
        return dict(roots=len(after),count=len(errors),stride=9,units='m',
                    p99=float(np.percentile(errors,99)),max=float(max(errors)),
                    min_z_change=float(delta.min()),max_z_change=float(delta.max()))
    finally:
        bpy.data.objects.remove(probe,do_unlink=True)


def street(scene):
    cameras={}
    for name,(location,bearing,pitch,lens) in SHOTS.items():
        obj=scene.objects.get(name)
        assert obj and obj.type=='CAMERA' and obj.data.lens>0, name
        assert np.isfinite(np.asarray(obj.matrix_world)).all(), name
        assert np.allclose(obj.location,location,rtol=0,atol=1e-5), name
        assert abs(obj.data.lens-lens)<1e-5, name
        east,north,up= -np.asarray(obj.matrix_local.to_3x3())[:,2]
        assert abs(np.degrees(np.arctan2(east,north))%360-bearing)<.001,name
        assert abs(np.degrees(np.arcsin(up))-pitch)<.001,name
        cameras[name]=dict(eye_m=list(obj.matrix_world.translation),lens_mm=float(obj.data.lens),
                           bearing_grid_deg=round((bearing-28.)%360,4),pitch_deg=pitch)
    assert scene.camera and scene.camera.name in cameras, 'Active camera outside street views'
    wells={int(o['survey_tree_objectid']) for o in scene.objects if 'survey_tree_objectid' in o}
    assert wells=={int(b[0]) for b in BEDS}, 'Unmatched planter IDs'
    hardware=next(c for c in scene.collection.children if c.name.startswith('22 |'))
    posts=sum('bollard' in o.name.lower() for o in hardware.objects)
    lamps=sum('disc luminaire' in o.name.lower() for o in hardware.objects)
    assert posts==hardware['bollards'] and lamps==hardware['lights'], 'Hardware count mismatch'
    paving=[o for o in scene.objects if o.name.startswith('Paving | ')]
    assert len(paving)==3
    plaza=next(o for o in paving if o.name.startswith('Paving | Plaza'))
    with np.load(ROOT/'Build/StreetCourt/Plaza.npz') as court:
        assert np.array_equal(court['xyz'],Street_Grass._read(plaza.data.vertices,'co',3))
        assert np.array_equal(court['tri'],Street_Grass._read(plaza.data.loops,'vertex_index',1,'i').reshape(-1,3))
        assert abs(float(court['area'])-plaza['surface_m2'])<.001
        assert int(court['field'])==plaza['field_units'] and int(court['border'])==plaza['border_units']
    assert len([o for o in scene.objects if 'mall_growth' in o])==17
    return dict(fountain_area_m2=plaza['surface_m2'],fountain_field_units=plaza['field_units'],
                fountain_border_units=plaza['border_units'],street_cameras=cameras,well_tree_ids=sorted(wells),wells=len(wells),
                bollards=posts,lights=lamps,risers=sum(int(o.get('risers',0)) for o in hardware.objects),
                street_oaks=sum('mall_growth' in o for o in scene.objects),
                context_window_bays=sum(int(o.get('window_bays',0)) for o in scene.objects),
                street_collections={c.name:len(c.objects) for c in scene.collection.children
                                    if c.name.startswith(('20 |','21 |','22 |','23 |','24 |'))})


def main():
    scene=bpy.context.scene
    assert scene['ground_version']=='v006' and 'summer_lawn' in scene
    assert scene.unit_settings.system=='METRIC' and scene.unit_settings.scale_length==1.
    assert (scene['Easting'],scene['Northing'])==(481536,5457152)
    assert not bpy.data.libraries, 'Linked source library'
    images=[img for img in bpy.data.images if img.users]
    missing=[img.name for img in images if img.source in {'FILE','TILED','SEQUENCE','MOVIE'}
             and not img.packed_file]
    assert not missing, missing
    previous=json.loads((ROOT/'Documentation/Previews/v005/Validation.json').read_text(encoding='utf8'))
    trees=[str(o['tree_id']) for o in scene.objects if 'tree_id' in o]
    assert len(trees)==len(set(trees))==previous['registered_tree_ids']
    stats=json.loads((ROOT/'Build/Street_Lawns.json').read_text(encoding='utf8'))
    bpy.context.view_layer.update()
    count,faces,support=terrain(scene,bpy.context.evaluated_depsgraph_get(),stats)
    assert count==previous['sectors'] and faces==previous['triangles']
    contact=roots(scene,support)
    report=dict(file=Path(bpy.data.filepath).name,blender=bpy.app.version_string,
                ground_version=scene['ground_version'],metres_per_unit=scene.unit_settings.scale_length,
                grid=scene['Grid'],easting=scene['Easting'],northing=scene['Northing'],
                camera=scene.camera.name,scene_objects=len(scene.objects),
                packed_images=sum(bool(i.packed_file) for i in images),missing_images=missing,
                external_libraries=len(bpy.data.libraries),registered_tree_ids=len(trees),
                context_buildings=sum('uid' in obj for obj in scene.objects),
                sectors=count,base_triangles=faces,exact_sector_cache_matches=count,
                triangles=faces+sum(a['faces']-a['source_faces'] for a in stats.values()),
                central_lawns=stats,root_checks=contact,
                lawn_area_m2=sum(a['area_m2'] for a in stats.values()),
                non_lawn_faces_preserved=sum(a['other_faces'] for a in stats.values()),
                fixed_lawn_perimeter_edges=sum(a['fixed_perimeter'] for a in stats.values()),
                **street(scene))
    out=ROOT/'Documentation'/'Previews'/'v006'
    out.mkdir(parents=True,exist_ok=True)
    (out/'Validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('v006 validation passed',report,flush=True)


if __name__=='__main__':
    main()

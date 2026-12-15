"""Run in Blender with -b --factory-startup --python-exit-code 1 -P this_file.

Pass -- --tamarack to check 6230 Thunderbird. Reads selected objects from
the existing linked v014 survey. No scene,
export, or texture is written. Tests sightlines and open pedestrian routes
in metre space before packing. Godot controller tests are separate.
"""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ThunderbirdHomes_Blocks as homes
from Campus_Access import Grade


def test(scene, stats, module=homes.MODULE, margin=.785, stations=61):
    frame = scene.objects['EPSG 32610 · Garden frame'].matrix_world.copy()
    inv = frame.inverted()
    group, = [c for c in scene.collection.children if c.get('godot_module') == module]
    dg = bpy.context.evaluated_depsgraph_get()
    tin = Grade(scene)
    solids, triangles = [], 0
    for obj in group.objects:
        mat = inv @ obj.matrix_world
        if obj.type == 'MESH':
            mesh = obj.evaluated_get(dg).data
            mesh.calc_loop_triangles()
            triangles += len(mesh.loop_triangles)
            assert mesh.vertices and mesh.materials, obj.name
            if obj.get('collider') != 'mesh':
                continue
            assert min(f.area for f in mesh.loop_triangles) > 1e-7, obj.name
            solids.append((obj.name, BVHTree.FromPolygons(
                [mat@p.co for p in mesh.vertices], [f.vertices[:] for f in mesh.loop_triangles], all_triangles=True)))
        elif obj.get('collider') == 'box':
            x,y,z = (m*.5 for m in obj['size_m'])
            v = [mat @ Vector((u,t,h)) for h in [-z,z] for u,t in [(-x,-y),(x,-y),(x,y),(-x,y)]]
            solids.append((obj.name, BVHTree.FromPolygons(v, [(0,3,2,1),(4,5,6,7),(0,1,5,4),
                          (1,2,6,5),(2,3,7,6),(3,0,4,7)])))
    rays = 0
    for code, r in stats.items():
        a,b = Vector(r['walk'][:2]),Vector(r['walk'][2:4])
        along = (b-a).normalized()
        across = Vector((-along.y,along.x))
        row = []
        for j in range(stations):
            p = a.lerp(b,j/(stations-1))
            z = tin(*(frame@Vector((*p,0))).xy)
            row.append(z)
            for k in (-margin,0.,margin):
                start = Vector((*(p+across*k),z+.316))
                for label,solid in solids:
                    hit = solid.ray_cast(start,(0.,0.,1.),1.75)
                    assert hit[0] is None,(code,label,j,k,hit)
                rays += 1
        r['max_terrain_change_m'] = round(max(abs(t-u) for t,u in zip(row,row[1:])),4)
        pose = inv @ scene.objects[r['camera']].matrix_world
        direction = -pose.col[2].xyz
        for label,solid in solids:
            hit = solid.ray_cast(pose.translation,direction,8.)
            assert hit[0] is None, (code,label,hit)
        print(code,json.dumps(r),flush=True)
    print('PASS',rays,'vertical clearance casts against',len(solids),'mesh and box colliders;',
          triangles,'evaluated triangles',flush=True)


def main():
    assert not bpy.data.filepath
    scene = bpy.context.scene
    source = homes.ROOT/'Blender/UBC_Phase2_v014.blend'
    tamarack = '--tamarack' in sys.argv
    codes = ['TAMK'] if tamarack else homes.HOUSES
    keys = ['Campus skin | White','Barber | Opal','Street | Black gasket','IBLC | Shadow',
            'Garden | Aluminium','IBLC | Blind','Garden | Slate','Garden | Coping']
    keys.extend('Street | Reflected daylight '+str(i) for i in range(5))
    terrain = ['ENV_SEC_%03d_%03d_Ground'%(i,j) for i in (5,6,7) for j in (9,10)]
    with bpy.data.libraries.load(str(source),link=True) as (src, dst):
        dst.materials = keys
        dst.objects = terrain+['EPSG 32610 · Garden frame'] + [
            k for k in src.objects if k.startswith(tuple('BLD_'+code+'_' for code in codes))]
    for ob in dst.objects:
        scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    if tamarack:
        import ThunderbirdHomes_Tamarack as house
        stats = house.build(scene)
        print(json.dumps(stats))
        rows = {r[0]:dict(walk=r[1:],camera=house.VIEWS[i%2]) for i,r in enumerate(stats['walks'])}
        test(scene,rows,house.MODULE,.346,21)
    else:
        test(scene,homes.build(scene))


if __name__ == '__main__':
    main()

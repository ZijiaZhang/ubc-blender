"""v014 south/east sector extension. Export from the unmodified v013 base."""
from pathlib import Path
import sys, json, collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,numpy as np
import Export_Central as src
from mathutils import Vector
BASE=src.ROOT
OUT=BASE/'Exports/Central/v014/Ground'
EXTRA=[(x,y) for x in (4,5,6) for y in (10,11)]+[(6,12)]
def key(t):return 'SEC_%03d_%03d'%t
def main(thunderbird=False):
    scene=bpy.context.scene
    dest=BASE/'Exports/Central/v016/Ground' if thunderbird else OUT
    tiles=[(5,9),(6,9),(7,9),(7,10)] if thunderbird else EXTRA
    neighbours=[(5,10),(6,10)] if thunderbird else [(4,12),(5,12)]
    assert scene['ground_version'] in (('v015','v016') if thunderbird else ('v013','v014'))
    src.OUT=dest
    dest.mkdir(parents=True,exist_ok=True)
    dg=bpy.context.evaluated_depsgraph_get()
    old=json.loads((BASE/'Exports/Central/v006/Ground/index.json').read_text(encoding='utf8'))
    index=dict(version='v006',source=Path(bpy.data.filepath).name,finishes=old['finishes'],files={},seams=[])
    have={v['uid'] for v in old['files']['Context'].values()}
    if thunderbird:
        south=json.loads((BASE/'Exports/Central/v014/Ground/index.json').read_text(encoding='utf8'))
        have.update(v['uid'] for v in south['files']['Context'].values())
    mesh={}
    for t in tiles+neighbours:
        name=key(t)
        obj=scene.objects['ENV_'+name+'_Ground'].evaluated_get(dg)
        if t in tiles:
            g=src.Glb(name)
            print(name,list(obj.data.attributes.keys()),flush=True)
            mesh[t]=g.add(obj,'Terrain_'+name,'Ground')
            index['files'][name]=g.save()
        else:
            mesh[t]=src.read(obj.data.vertices,'co',3)@src.BASIS.T
    for t,c in mesh.items():
        for k,other,edge in [(0,(t[0]+1,t[1]),(t[0]-4)*256),(2,(t[0],t[1]+1),(12-t[1])*256)]:
            if other not in mesh or t not in tiles and other not in tiles:continue
            def border(pts):
                return set(map(tuple,pts[np.abs(pts[:,k]-edge)<.0001]))
            a,b=border(c),border(mesh[other])
            common=a&b
            assert common,(t,other)
            deviations=[min((abs(y-Y) for X,Y,Z in common if X==x and Z==z),default=999) for x,y,z in a^b]
            err=float(max(deviations,default=0))
            print('seam',t,other,len(common),len(deviations),err)
            index['seams'].append(dict(pair=[key(t),key(other)],matched=len(common),step_ends=len(deviations),max_step_m=err))
    context=src.Glb('Context')
    trees=collections.defaultdict(list)
    basis=np.eye(4);basis[:3,:3]=src.BASIS
    for o in scene.objects:
        if 'tree_id' in o:
            x,y,z=o.matrix_world.translation
            if (int(x//256)+5,int(y//256)+13) in tiles:
                trees[o.data.name].append((basis@np.asarray(o.matrix_world)@basis.T)[:3].reshape(-1).round(6).tolist())
        elif o.type=='MESH' and o.name.startswith('BLD_') and 'uid' in o and o['uid'] not in have:
            points=np.array([o.matrix_world@Vector(q) for q in o.bound_box])
            if any(points[:,0].min()<(i-4)*256 and points[:,0].max()>(i-5)*256 and
                   points[:,1].max()>(j-13)*256 and points[:,1].min()<(j-12)*256 for i,j in tiles):
                context.add(o,o.name,'Context')
    index['files']['Context']=context.save()
    names=[o.name.split('_')[1]+' | Campus envelope' for o in scene.objects if o.name in context.stats]
    index['facades']=[k for k in names if k in scene.objects]
    index['trees']=dict(trees)
    (dest/'index.json').write_text(json.dumps(index,separators=(',',':')),encoding='utf8')
    print('ground complete',len(context.stats),len(index['facades']),sum(map(len,trees.values())),flush=True)
if __name__=='__main__':main('--thunderbird' in sys.argv)

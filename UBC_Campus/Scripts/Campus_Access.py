"""Detail layers within the measured extents, applied to the evaluated v008 TIN."""
from pathlib import Path
from math import sin,cos,tau
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import json,bpy,random,collections
import numpy as np
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Garden_Materials as gm
from Maquette import Form

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'Build/SiteWorks'
def group(s,title,tag=None):
    if title in bpy.data.collections:raise ValueError(title)
    col=bpy.data.collections.new(title)
    s.collection.children.link(col)
    if tag:col['godot_module']=tag
    return col

def camera(col,name,eye,look,lens=29):
    cam=bpy.data.cameras.new(name)
    cam.clip_start=.06;cam.clip_end=5000;cam.lens=lens
    ob=bpy.data.objects.new(name,cam)
    col.objects.link(ob);ob.location=eye
    ob.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return ob

class Grade:
    # During a production batch all trades work from the same published
    # terrain. Discard the cache before any cut or survey replacement.
    _batch=None

    @classmethod
    def begin_batch(cls,scene):
        cls._batch=(scene,cls(scene))

    @classmethod
    def end_batch(cls):
        cls._batch=None

    def __init__(self,s):
        if self._batch and self._batch[0]==s:
            base=self._batch[1]
            self.tiles,self.dg,self.cache=base.tiles,base.dg,base.cache
            return
        self.tiles={o['sector_id']:o for o in s.objects if 'sector_id' in o}
        self.dg=bpy.context.evaluated_depsgraph_get()
        self.cache={}
    def hit(self,x,y):
        i=int(x//256)+5;j=int(y//256)+13
        for a,b in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)):
            key=f'SEC_{i+a:03}_{j+b:03}'
            if key not in self.tiles:continue
            if key not in self.cache:
                obj=self.tiles[key]
                # Snapshot only the face classes. An evaluated mesh pointer
                # can be invalidated when another trade updates the graph.
                tree=BVHTree.FromObject(obj,self.dg)
                me=obj.evaluated_get(self.dg).data
                classes=np.asarray([m.get('surface_index',-1) if m else -1 for m in me.materials],dtype='i')
                indices=np.empty(len(me.polygons),dtype='i')
                me.polygons.foreach_get('material_index',indices)
                self.cache[key]=(tree,classes[indices])
            tile,codes=self.cache[key]
            pt,n,id,_=tile.ray_cast((x,y,200),(0,0,-1))
            if pt is not None:return pt.z,int(codes[id]),n.z
        raise ValueError(('no terrain',x,y))
    def __call__(self,x,y):
        return self.hit(x,y)[0]

def post(kind,state):
    # Local example kit from the 2019 Main Mall views. All variants share its
    # finish, with an anchor sleeve, pinned foot or eyes, and service wear.
    form=Form()
    height={'Fixed':.91,'Static':.85,'Collapsible':.82,'Chain':.76}[kind]
    def tube(z1,z2,r1,r2,mat='Graphite',n=20):
        form.stem((0,0,z1),(0,0,z2),r1,r2,mat,n)
    tube(-.125,.004,.114,.117,'Soil seam')
    tube(-.04,.019,.097,.094,'Chalked paint')
    tube(.019,.024,.094,.084,'Galvanized')
    tube(.023,.047,.073,.073,'Black gasket')
    h=height
    hinged=kind=='Collapsible'
    rad=.065 if kind=='Static' else (.054 if hinged else .06)
    if hinged:
        form.box((0,0,.037),(.176,.138,.026),'Galvanized')
        for side in (-1,1):
            form.box((0,side*.061,.087),(.112,.011,.106),'Chalked paint')
            form.stem((0,side*.066,.09),(0,side*.08,.09),.019,.019,'Galvanized',6)
        form.stem((0,-.071,.09),(0,.071,.09),.012,.012,'Galvanized')
    if kind=='Fixed':
        for z1,z2,w,m in [(.018,h-.09,.101,'Graphite'),(h-.09,h-.063,.102,'Reflector'),
                           (h-.063,h-.009,.106,'Chalked paint'),(h-.009,h,.109,'Galvanized')]:
            form.box((0,0,(z1+z2)*.5),(w,w,z2-z1),m)
    else:
        tube(.049 if hinged else .029,h-.107,rad,rad)
        tube(h-.107,h-.101,rad,rad,'Black gasket')
        tube(h-.101,h-.067,rad+.0004,rad+.0004,'Reflector')
        tube(h-.067,h-.018,rad,rad,'Chalked paint')
        tube(h-.018,h-.006,rad+.001,rad,'Galvanized')
        tube(h-.006,h,rad,.047,'Chalked paint')
    if kind=='Chain':
        for side in (-1,1):
            def eye(t):return (.024*cos(t),side*.065,h-.145+.026*sin(t))
            for j in range(10):form.stem(eye(j*tau/10),eye((j+1)*tau/10),.004,.004,'Galvanized',6)
    rng=random.Random(state+kind)
    for _ in range({'Good':3,'Fair':13,'Poor':29}.get(state,6)):
        t=rng.random()*tau;z=rng.uniform(.15,h-.115)
        if kind=='Fixed':p=(rng.choice([-.0505,.0505]),rng.uniform(-.04,.04),z)
        else:p=((rad-.0005)*cos(t),(rad-.0005)*sin(t),z)
        form.stem(p,(p[0],p[1],z+rng.uniform(.002,.032)),.0028,.0012,'Flaked coating',5)
    return form,height

def build(s):
    here=group(s,'31 | Access · Campus core','Access')
    remote=group(s,'31 | Access · Outlying paths')
    grade=Grade(s)
    for short in ['Soil seam','Galvanized','Graphite','Black gasket','Reflector','Flaked coating','Chalked paint']:
        gm.materials[short]=bpy.data.materials['Street | '+short];gm.meters[short]=1.
    rows=json.loads((DATA/'Posts.json').read_text())
    old=[ob.matrix_world.translation.xy.copy() for ob in s.objects if 'north_post' in ob or 'bollard' in ob.name.lower()]
    reuse={};tally=collections.Counter()
    for r in rows:
        if r['skip']:continue
        if r['ref']==41:
            r['skip']='parkade anchor interference';continue
        x,y=r['xy']
        if any((Vector((x,y))-p).length<.55 for p in old):
            r['skip']='prior furniture';continue
        z,surface,normal=grade.hit(x,y)
        r['z_m']=round(z,5);r['surface']=surface
        if normal<.89 or surface in (18,19):
            r['skip']='unsuitable surface';continue
        col=here if max(abs(x),abs(y))<255.48 else remote
        key=r['kind'],r['condition']
        name='Access | %03d · %s'%(r['ref'],key[0])
        if key in reuse:
            mesh,h=reuse[key]
            ob=bpy.data.objects.new(name,mesh)
            col.objects.link(ob)
        else:
            f,h=post(*key)
            ob=gm.asset(col,name,f)
            assert not ob.data.validate()
            reuse[key]=(ob.data,h)
        ob.location=(x,y,z);ob.rotation_euler.z=r['angle']
        ob['reference']='UBC bollards snapshot row '+str(r['ref'])
        ob['asset_state_2020']=key[1];ob['access_ref']=r['ref']
        ob['collider']='cylinder';ob['height_m']=h;ob['radius_m']=.07
        r['godot']=col==here
        tally[key[0]]+=1
    # Across the approach to HEBB. Eye and target are in project metres.
    x,y=181.09,-47.51
    camera(here,'HebbApproach',(x,y,grade(x,y)+1.5),(184,-53,grade(184,-53)+.93),27.)
    bpy.context.view_layer.update()
    report=dict(count=sum(tally.values()),central=sum(r.get('godot',False) for r in rows),types=dict(tally),
        sectors=len({r['sector'] for r in rows if not r['skip']}),skips=dict(collections.Counter(r['skip'] for r in rows if r['skip'])),
        designs=len(reuse),cameras=['HebbApproach'])
    assert report['count']+sum(report['skips'].values())==len(rows)==223
    (DATA/'Applied.json').write_text(json.dumps(rows,indent=1))
    print('Access',report,flush=True)
    return report

def validate(s):
    grade=Grade(s)
    rows=json.loads((DATA/'Applied.json').read_text())
    obs={ob['access_ref']:ob for ob in s.objects if ob.get('access_ref')}
    errors=[]
    for r in rows:
        if r['skip']:continue
        q=obs[r['ref']].matrix_world.translation
        x,y=r['xy']
        errors.append((Vector((x,y,grade(x,y)))-q).length)
    assert len(errors)==len(obs) and max(errors)<.0003
    return dict(posts=len(obs),max_projection_error_m=max(errors))

if __name__=='__main__':
    print(build(bpy.context.scene))
    print(validate(bpy.context.scene))

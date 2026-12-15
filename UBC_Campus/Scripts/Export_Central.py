"""Run in Blender 4.5 with the saved v005 or v006 scene open. Read-only, no scene mutations."""
from pathlib import Path
import sys, json, struct
import bpy
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Campus_Surfaces import LAND

ROOT = Path(__file__).resolve().parents[1]
VERSION = bpy.context.scene.get('ground_version')
OUT = ROOT / 'Exports' / 'Central' / str(VERSION) / 'Ground'
SECTORS = ['SEC_%03d_%03d' % (x,y) for x in (4,5) for y in (12,13)]
BASIS = np.array([[1,0,0], [0,0,1], [0,-1,0]], 'f')
def read(seq, key, width=1, dtype='f'):
    a = np.empty(len(seq)*width, dtype)
    seq.foreach_get(key, a)
    return a.reshape(-1,width) if width > 1 else a

class Glb:
    """Static geometry only. glTF/godot are both Y-up. Distances in metres."""
    def __init__(self, name):
        self.name = name
        self.bin = bytearray()
        self.doc = dict(asset=dict(version='2.0',generator='UBC Blender central '+VERSION),
                        scene=0, scenes=[dict(name=name,nodes=[])],nodes=[],meshes=[],
                        materials=[],accessors=[],bufferViews=[])
        self.stats = {}

    def acc(self, a, position=False):
        a = np.ascontiguousarray(a)
        assert np.isfinite(a).all()
        idx = len(self.doc['accessors'])
        self.doc['bufferViews'].append(dict(buffer=0,byteOffset=len(self.bin),byteLength=a.nbytes))
        self.bin.extend(a.tobytes())
        d = dict(bufferView=idx, componentType=5126 if a.dtype == np.float32 else 5125,
                 count=len(a),type='SCALAR' if a.ndim==1 else 'VEC%d'%a.shape[1])
        if position:
            d.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        self.doc['accessors'].append(d)
        return idx

    def add(self, o, key, kind):
        me=o.data
        mw=np.asarray(o.matrix_world,dtype='f')
        xyz=read(me.vertices,'co',3) @ (BASIS@mw[:3,:3]).T + BASIS@mw[:3,3]
        vi = read(me.loops,'vertex_index',1,'i')
        ns=read(me.corner_normals,'vector',3) @ (BASIS @ np.linalg.inv(mw[:3,:3]).T).T
        ns /= np.maximum(np.linalg.norm(ns,axis=1,keepdims=True),.000001)
        loops=read(me.loop_triangles,'loops',3,'i')
        slots=read(me.loop_triangles,'material_index',1,'i')
        prim=[]
        if kind=='Ground':
            uv=xyz[vi][:,[0,2]]*.5
            field=read(me.attributes['Verge'].data,'value')
            meta=np.column_stack([field, np.zeros_like(field)])
        elif kind=='Paving':
            uv=read(me.uv_layers['Scanned atlas'].data,'uv',2)
            uv[:,1]=1-uv[:,1]
            tone=read(me.color_attributes['Batch tone'].data,'color',4)
            meta=np.column_stack([tone[:,1],read(me.attributes['Arris'].data,'value')])
        else:
            uv=read(me.uv_layers['Metric'].data,'uv',2)
            meta=np.zeros_like(uv)
        rows=np.ascontiguousarray(np.column_stack([xyz[vi],ns,uv,meta]),'f')
        for i in np.unique(slots):
            mat=me.materials[i]
            if kind=='Context':
                name=mat.name.replace('Context | ','')
                tint=[float(c)*.69 for c in mat.diffuse_color[:3]]
            else:
                code=int(mat['surface_index']) if kind=='Ground' else int(i)+21
                name='Surface_%02d'%code
                tint=list(mat.diffuse_color[:3])
            doc=self.doc
            ids=[m['name'] for m in doc['materials']]
            if name not in ids:
                doc['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(
                    baseColorFactor=[*np.clip(tint,0,1).tolist(),1.0],roughnessFactor=.8,metallicFactor=0)))
            a=rows[loops[slots==i].ravel()]
            _,first,inv=np.unique(a.view('V40').ravel(),return_index=True,return_inverse=True)
            aa=a[first]
            attrs=dict(POSITION=self.acc(aa[:,:3],True),NORMAL=self.acc(aa[:,3:6]),
                       TEXCOORD_0=self.acc(aa[:,6:8]),TEXCOORD_1=self.acc(aa[:,8:10]))
            # Explicit frames prevent tangent splits on the very narrow vertical returns.
            n=aa[:,3:6]
            t=np.tile(np.array([1,0,0],'f'),(len(n),1))
            t[np.abs(n[:,0])>.98]=[0,0,1]
            t-=n*np.sum(n*t,axis=1,keepdims=True)
            t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-8)
            attrs['TANGENT']=self.acc(np.column_stack([t,np.ones(len(t),'f')]))
            prim.append(dict(attributes=attrs,indices=self.acc(inv.ravel().astype('<u4')),
                             material=[m['name'] for m in doc['materials']].index(name)))
        idx=len(self.doc['nodes'])
        self.doc['nodes'].append(dict(name=key,mesh=idx))
        self.doc['meshes'].append(dict(name=key,primitives=prim))
        self.doc['scenes'][0]['nodes'].append(idx)
        self.stats[key]=dict(source=o.name, triangles=len(loops), surfaces=len(prim),
                             minimum=xyz.min(0).tolist(),maximum=xyz.max(0).tolist())
        if kind=='Context':
            self.stats[key].update(uid=o['uid'],sector=o['sector'])
        if kind=='Ground':
            self.stats[key]['paved_faces']=int(o['paved_faces'])
        return xyz

    def save(self):
        self.doc['buffers']=[dict(byteLength=len(self.bin))]
        raw=json.dumps(self.doc,separators=(',',':')).encode()
        raw+=b' '*(-len(raw)%4)
        with (OUT/(self.name+'.glb')).open('wb') as f:
            f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(self.bin)+len(raw),len(raw),b'JSON'))
            f.write(raw)
            f.write(struct.pack('<I4s',len(self.bin),b'BIN\0'))
            f.write(self.bin)
        print(self.name,len(self.stats),sum(o['triangles'] for o in self.stats.values()), flush=True)
        return self.stats

def main():
    assert VERSION in ('v005','v006')
    assert Path(bpy.data.filepath).name=='UBC_Phase2_'+VERSION+'.blend'
    graph=bpy.context.evaluated_depsgraph_get()
    OUT.mkdir(parents=True,exist_ok=True)
    obs=bpy.context.scene.objects
    index=dict(source=Path(bpy.data.filepath).name, sectors=SECTORS, bounds_m=[-256,256], files={},
               basis='X, Z, -Y', cameras={}, finishes={}, seams=[])
    for code,(label,scan,span,col,strength,_) in LAND.items():
        index['finishes'][code]=[label,scan,span,col,strength]
    for scan in ('concrete_pavement_02','gravel_concrete_02','leafy_grass','yellow_flower_mulch','sandy_gravel'):
        for suffix in ['Diffuse','nor_gl','Rough']:
            im=bpy.data.images.get(scan+' '+suffix)
            file=OUT/(scan+'_'+suffix+'.jpg')
            if im and im.packed_file:
                file.write_bytes(im.packed_file.data)
            else:
                file.write_bytes((ROOT/'Textures/Garden'/scan/(suffix+'.jpg')).read_bytes())
    sky='kloofendal_overcast_puresky' if VERSION=='v006' else 'kloofendal_48d_partly_cloudy_puresky'
    index.update(version=VERSION,sky=sky)
    (OUT/'Sky.hdr').write_bytes((ROOT/'Textures/Garden'/sky/(sky+'.hdr')).read_bytes())
    sectors={}
    for sector in SECTORS:
        g=Glb(sector)
        obj=obs['ENV_'+sector+'_Ground']
        # Only v006 evaluates the fitted lawn relief. Preserve its exact perimeter.
        if VERSION=='v006':obj=obj.evaluated_get(graph)
        sectors[sector]=g.add(obj,'Terrain_'+sector,'Ground')
        index['files'][sector]=g.save()
    for i,j,k in [(0,1,2),(2,3,2),(0,2,0),(1,3,0)]:
        def edge(idx):
            a=sectors[SECTORS[idx]]
            return set(map(tuple,a[np.abs(a[:,k])<.00001]))
        a,b=edge(i),edge(j)
        # A 15 mm raised pavement terminating at a sector line has both its
        # upper and lower corner in one sector, only the lower in the other.
        shared=a&b
        assert shared
        for x,y,z in a^b:
            assert any(X==x and Z==z and abs(y-Y-.015)<.00002 for X,Y,Z in shared)
        index['seams'].append(dict(pair=[SECTORS[i],SECTORS[j]],matched=len(shared),
                                   raised_endpoints=len(a^b)))
    p,c=Glb('Paving'),Glb('Context')
    for o in obs:
        if o.name.startswith('Paving |'):
            p.add(o,'Paving_'+o.name.split()[2],'Paving')
        elif o.type=='MESH' and o.name.startswith('BLD_') and 'uid' in o:
            bb=np.asarray(o.bound_box)@np.asarray(o.matrix_world)[:3,:3].T+np.asarray(o.matrix_world.translation)
            if np.all(bb.min(0)[:2]<256) and np.all(bb.max(0)[:2]>-256):
                c.add(o,o.name,'Context')
        elif o.type=='CAMERA' and o.data.type=='PERSP':
            w=np.array(o.matrix_world)
            if np.max(np.abs(w[:2,3]))>=255:continue
            f=-w[:3,2]+w[:3,1]*o.data.shift_y*o.data.sensor_width/o.data.lens
            index['cameras'][o.name]=[(BASIS@w[:3,3]).tolist(),(BASIS@f).tolist(),o.data.lens]
    assert len(p.stats)==3 and c.stats
    if VERSION=='v006':
        assert 'StreetNorth' in index['cameras'] and 'SouthWalk' in index['cameras']
        assert p.stats['Paving_Plaza']['triangles']>1100000
        assert sum(next(iter(index['files'][s].values()))['triangles'] for s in SECTORS)==1227733
    for g in (p,c):
        index['files'][g.name]=g.save()
    (OUT/'index.json').write_text(json.dumps(index,indent=1),encoding='utf8')
    print('Seam vertices:',index['seams'])
if __name__=='__main__':main()

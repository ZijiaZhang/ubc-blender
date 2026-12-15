"""Godot v007 north strip. Reads only north-owned details from the open Blender study."""
from pathlib import Path
import sys,json,bpy
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Export_Street_Details import Stream, xform, array
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'Exports/Central/v007/North'
DEST.mkdir(exist_ok=True,parents=True)

def paving(stream,mesh):
    # Keep the bevel and the top. The existing continuous terrain supplies the
    # subgrade in Godot. Exclude the hidden descending returns and split the
    # runs into 8 m visibility clusters so distant top surfaces can stay cheap.
    xyz=array(mesh.vertices,'co',3)
    uv=np.empty((len(xyz),2),'f')
    uv[array(mesh.loops,'vertex_index',1,'i').ravel()]=array(mesh.uv_layers.active.data,'uv',2)
    rgb=array(mesh.color_attributes['Batch tone'].data,'color',4)[:,:3]
    xyz,uv,rgb=(v.reshape(-1,12,v.shape[-1])[:,4:] for v in (xyz,uv,rgb))
    tri=np.array([[4,5,6],[4,6,7]]+[[i,(i+1)%4,(i+1)%4+4] for i in range(4)]+
                 [[i,(i+1)%4+4,i+4] for i in range(4)],'i')
    chunk=np.floor((xyz[:,0,1]-xyz[:,0,1].min())/8.).astype('i')
    for idx in np.unique(chunk):
        select=chunk==idx
        count=select.sum()
        p=xyz[select].reshape(-1,3)
        n=np.zeros_like(p);n[:,2]=1.
        # Tilt the four shoulder normals slightly to simulate a polished arris.
        n.reshape(-1,8,3)[:,:4,:2]=np.array([[-.26,-.26],[.26,-.26],[.26,.26],[-.26,.26]],'f')
        n/=np.linalg.norm(n,axis=1)[:,None]
        t=(tri[None,:,:]+8*np.arange(count,dtype='i')[:,None,None]).reshape(-1,3)
        layer=stream.surface(mesh.materials[0],p,n,t,uv[select].reshape(-1,2),rgb[select].reshape(-1,3))
        yield int(idx),layer

def run():
    scene=bpy.context.scene
    c=next(c for c in scene.collection.children if c.name.startswith('26 | Main Mall'))
    dg=bpy.context.evaluated_depsgraph_get()
    objects=[];trees=[];cameras={}
    mats={'Library Garden | Weathered plaza units':('Ground/concrete_pavement_02_Diffuse.jpg',[1.07,1.135,1.266]),
          'Garden | Cedar':('Architecture/fine_grained_wood_base.jpg',[.71,.66,.57]),
          'Garden | Coping':('Architecture/concrete_wall_007_base.jpg',[.71,.67,.65])}
    count=0
    with (DEST/'North.bin').open('wb') as f:
        stream=Stream(f)
        for ob in c.objects:
            if ob.type=='CAMERA':
                cameras[ob.name]=xform(ob)
                continue
            if ob.type!='MESH':continue
            mesh=ob.evaluated_get(dg).data
            if 'north_field_units' in ob:
                count+=int(ob['north_field_units'])+int(ob['north_border_units'])
                for i,surf in paving(stream,mesh):
                    objects.append(dict(label=ob.name+'-%02d'%i,xform=xform(ob),layers=[surf],collision=False,far=0,small=True))
            else:
                collider=any(k in ob.name for k in ('Pedestrian light','Slatted seat','Flag Pole plaza post'))
                small='Windblown' in ob.name
                objects.append(dict(label=ob.name,xform=xform(ob),layers=stream.regular(mesh),collision=collider,
                                    far=30 if small else 0,small=small))
        for k,(tex,tint) in mats.items():stream.materials[k].update(tex=tex,tint=tint)
        # The oak instances remain in their survey collection, tagged by Mall_North.
        proxy={'Mall | Oak 1':'605','Mall | Oak 2':'2026','Mall | Oak 3':'74'}
        for ob in scene.objects:
            if ob.get('north_replacement',False):
                trees.append(dict(id=str(ob['tree_id']),source=proxy[ob.data.name],xform=xform(ob)))
        assert count==35096 and len(trees)==12
        data=dict(geometry=objects,trees=trees,cameras=cameras,materials=stream.materials,
                  pavers=count,size=f.tell(),source=Path(bpy.data.filepath).name)
    (DEST/'North.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
    print('North export',len(objects),count,len(trees),data['size'],flush=True)

if __name__=='__main__':run()

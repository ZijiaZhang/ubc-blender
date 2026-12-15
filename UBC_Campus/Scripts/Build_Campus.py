"""Build a standalone full-campus v005 scene, retaining the packed Library Garden."""
import bpy,sys,math,json,re,time
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Garden_Render import BASE,setup,args,render
from Campus_Views import cameras
import Campus_Pavers,Campus_Surfaces,Campus_Edges,Campus_Planting,Real_Trees

SRC=BASE/'Build'/'Phase1'
CACHE=BASE/'Build'/'Campus'
scene=bpy.context.scene
opt=args()
assert Path(bpy.data.filepath).name=='UBC_Phase2_v004.blend'
frame=next(o for o in scene.objects if 'utm_east' in o)
start=time.time()
def say(*a):print(round(time.time()-start,2),*a,flush=True)
def read(name):return json.loads((SRC/(name+'.json')).read_text(encoding='utf8'))
def group(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent if parent is not None else scene.collection).children.link(c)
    return c
def add(c,name,mesh,loc=(0,0,0)):
    o=bpy.data.objects.new(name,mesh);c.objects.link(o);o.location=loc
    return o
def cast(p,datatype='f'):return np.ascontiguousarray(p,dtype=datatype).ravel()
def finishes():
    mats=[]
    for i in range(20):
        m=Campus_Pavers.make(i) if i in [12,16,17] else Campus_Surfaces.make(i)
        m['surface_index']=i
        # A signed proximity field is interpolated through the original faces.
        # Clamp after interpolation so even broad 8 m triangles get narrow soil marks.
        t=m.node_tree
        for n in list(t.nodes):
            if n.type=='ATTRIBUTE' and n.attribute_name=='Verge':
                output=n.outputs['Fac']
                targets=[link.to_socket for link in output.links]
                clamp=t.nodes.new('ShaderNodeClamp')
                clamp.location=(n.location.x+155,n.location.y-185)
                clamp.label='Bound the contact width'
                t.links.new(output,clamp.inputs[0])
                for target in targets:t.links.new(clamp.outputs[0],target)
        mats.append(m)
    edge=bpy.data.materials['Library Garden | Dressed vertical edges'].copy()
    edge.name='Campus | 20 · Exposed edge of walking surface';edge['surface_index']=20
    mats.append(edge)
    path=bpy.data.materials['Garden | Compacted granite']
    for n in path.node_tree.nodes:
        if n.type=='TEX_COORD':n.object=frame
    path['surface_index']=10
    mats.append(path)
    return mats
def terrain():
    c=next(c for c in scene.collection.children if c.name.startswith('01 |'))
    old=c.objects[0]
    assert old.name=='Library precinct | Garden grade v004'
    for mat in old.data.materials:mat.use_fake_user=True
    bpy.data.objects.remove(old,do_unlink=True)
    c.name='01 | Campus terrain · 266 sectors'
    containers=[group('North row %03d'%j,c) for j in range(19)]
    mats=finishes()
    rot=math.radians(28)
    R=np.array([[math.cos(rot),-math.sin(rot)],[math.sin(rot),math.cos(rot)]])
    paths=sorted(CACHE.glob('SEC_*.npz'))
    assert len(paths)==266
    for i,p in enumerate(paths):
        with np.load(p) as data:
            v,f,m=data['xyz'],data['tri'],data['mat'].astype('i')
            norm,dist=data['normal'],data['distance']
        row=int(p.stem[-3:])
        me=bpy.data.meshes.new('Surface | '+p.stem)
        me.vertices.add(len(v));me.vertices.foreach_set('co',cast(v))
        me.loops.add(f.size);me.loops.foreach_set('vertex_index',cast(f,'i'))
        me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
        me.update(calc_edges=True)
        # Retain the fitted v004 walking material on the isolated garden walk.
        # All solids elsewhere use the shared world shaders with no sector origin.
        uv=(v[:,:2]-np.array(frame.location[:2]))@R
        if np.any(m==10):
            x,y=uv[f].mean(axis=1).T
            m[(m==10)&(x>-39)&(x<-7)&(y>-22)&(y<-5)]=21
        mapids,slots=np.unique(m,return_inverse=True)
        for k in mapids:me.materials.append(mats[k])
        me.polygons.foreach_set('material_index',cast(slots,'i'))
        me.polygons.foreach_set('use_smooth',np.asarray(m!=20,dtype=bool))
        me.uv_layers.new(name='Garden metric').data.foreach_set('uv',cast(uv[f]/1.51))
        attr=me.attributes.new('Verge','FLOAT','CORNER')
        widths=np.where(m<10,.247,np.where(m==10,.184,.13))
        attr.data.foreach_set('value',cast(1.-dist[f]/widths[:,None]))
        # Store explicit world-space split normals from the joined TIN. The
        # vertical return has its own face normal and cannot bend the grass.
        n=norm[f]
        wall=np.where(m==20)[0]
        if len(wall):
            a,b,h=v[f[wall]].astype('d').transpose(1,0,2)
            face=np.cross(b-a,h-a)
            face/=np.maximum(np.linalg.norm(face,axis=1)[:,None],1.e-14)
            n[wall]=face[:,None,:]
        me.normals_split_custom_set(n.reshape(-1,3).tolist())
        me.update()
        ob=add(containers[row],'ENV_'+p.stem+'_Ground',me)
        ob['sector_id']=p.stem
        ob['source']='Campus_TIN.py and Campus_Grade.py · UBC Geographic Open Data and NRCan'
        ob['paved_faces']=int(np.isin(m,[12,16,17]).sum())
        if i%60==0:say('Ground',i,p.stem)
    say('Ground done',len(paths))
def city():
    # Build the exact same Phase 1 envelopes in the campus frame. The three
    # v004 exteriors replace their old placeholders in this assembly.
    c=group('15 | Surrounding campus · building inventory')
    colors=read('palette');mats={}
    data=read('buildings')
    def material(k):
        if k not in mats:
            raw=np.array(list(bytes.fromhex(colors[k])))/255.
            rgb=np.where(raw<=.04045,raw/12.92,((raw+.055)/1.055)**2.4)
            m=bpy.data.materials.new('Context | '+k)
            m.use_nodes=True;m.diffuse_color=(*rgb,1.)
            node=m.node_tree.nodes.get('Principled BSDF')
            node.inputs['Base Color'].default_value=(*(.69*rgb),1)
            node.inputs['Roughness'].default_value=.77
            mats[k]=m
        return mats[k]
    for obj in data:
        code=obj['code'];a=obj['attributes']
        if code in ('CLCK','IBLC','IRSC'):
            col=next(c for c in scene.collection.children if ' | '+code+' ' in c.name)
            col['uid']=a['uid'];col['code']=code
            continue
        loc=np.array([a['x_m'],a['y_m'],a['grade_m']])
        name='BLD_'+code+'_'+re.sub('[^a-zA-Z0-9]','',obj['name'])[:29]+'_Blockout'
        me=bpy.data.meshes.new(name)
        me.from_pydata((np.array(obj['vertices'])-loc).tolist(),[],obj['faces'])
        me.update()
        # Retain the Phase 1 metric planar UV convention on context masses.
        points=np.array(obj['vertices'])-loc
        ids=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ids)
        xyz=points[ids];tex=xyz[:,:2].copy()
        face_norm=np.empty((len(me.polygons),3),'f')
        me.polygons.foreach_get('normal',face_norm.ravel())
        normals=np.repeat(face_norm,[len(f) for f in obj['faces']],axis=0)
        wall=np.abs(normals[:,2])<.68
        along=normals[wall,:2][:,::-1].copy();along[:,0]*=-1
        along/=np.maximum(1e-8,np.linalg.norm(along,axis=1)[:,None])
        tex[wall,0]=(along*xyz[wall,:2]).sum(axis=1)
        tex[wall,1]=xyz[wall,2]
        me.uv_layers.new(name='Metric').data.foreach_set('uv',cast(tex))
        labels=obj['materials'];keys=list(dict.fromkeys(labels))
        for k in keys:me.materials.append(material(k))
        me.polygons.foreach_set('material_index',np.array([keys.index(k) for k in labels],'i'))
        o=add(c,name,me,loc)
        for k,value in a.items():
            if value is not None:o[k]=value
    assert len(c.objects)==446
    say('Context masses',len(c.objects))
    known={str(o['tree_id']) for o in scene.objects if 'tree_id' in o}
    assert len(known)==325
    trees=group('16 | Campus tree instances')
    for key,records in read('trees').items():
        batch=[]
        for x,y,z,h,w,yaw,kind,uid,taxa,*_ in records:
            if str(uid) in known:continue
            family='Conifer' if kind.startswith(('Conifer','Canopy')) else 'Broadleaf'
            batch.append(dict(x=x,y=y,z=z,h=h,w=w,yaw=yaw,kind=family,id=uid,taxa=taxa))
        if batch:
            Real_Trees.build(group(key+' · Trees',trees),batch)
    assert len(trees.all_objects)+len(known)==14887
    say('Trees',len(trees.all_objects))
def main():
    terrain()
    city()
    Campus_Edges.build(group('17 | Planted edges · campus'),CACHE/'Edges.npz')
    Campus_Planting.build(group('18 | Camera grass and beds'),CACHE)
    scene.name='UBC Vancouver | Campus and Library Garden'
    scene['ground_version']='v005'
    scene['Easting']=481536;scene['Northing']=5457152
    scene['Grid']='EPSG:32610 X east Y north Z CGVD2013, metres'
    scene['Attribution']='Contains information licensed under the Open Government Licence – Canada. NRCan HRDEM, UBC Geodata PDDL and Poly Haven CC0.'
    scene['Read me']='Documentation/Phase2_Campus.md · Full campus exterior ground. Outside Library Garden buildings are massing models.'
    cameras(scene);setup(scene,opt)
    scene.camera=bpy.data.objects['AxisWide']
    for cam in bpy.data.cameras:cam.clip_end=16000
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active;sp.clip_end=16000;sp.clip_start=.075
            sp.shading.color_type='MATERIAL';sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_location=(-56,77,85)
            sp.region_3d.view_distance=145
    bpy.context.view_layer.update()
    say('Assembled',len(scene.objects),'objects')
    if opt.save:
        path=BASE/'Blender'/'UBC_Phase2_v005.blend'
        if path.exists():raise FileExistsError('Preserve the versioned scene')
        bpy.ops.outliner.orphans_purge(do_recursive=True)
        bpy.ops.file.pack_all()
        scene.render.filepath='//../Documentation/Previews/v005/'
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=True)
        say('Wrote',path)
    render(scene,opt)
if __name__=='__main__':main()

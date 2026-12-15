"""Run only in a fresh background Blender process. Write immutable sector sets and a linked master."""
import sys,os,argparse,shutil,re,json,csv,math,time
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
import bpy
from mathutils import Vector,Matrix

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Scripts'))
from Maquette import trees,clock,koerner,barber
SRC=ROOT/'Build'/'Phase1'
BLEND=ROOT/'Blender'
DOC=ROOT/'Documentation'
opt=argparse.ArgumentParser()
opt.add_argument('--version',required=True)
opt.add_argument('--reuse-sectors',help='Existing sector version. Only for camera and study changes.')
opt.add_argument('--promote-from',help='Update the alias only if identical to this earlier snapshot.')
args=opt.parse_args(sys.argv[sys.argv.index('--')+1:])
V=args.version
SV=args.reuse_sectors or V
for version in [V,SV,args.promote_from or V]:assert re.fullmatch(r'v[0-9]{3,}',version)
assert bpy.app.background and not bpy.data.filepath, 'Use --background --factory-startup'
SECTORS=BLEND/'Sectors'/SV
ASSETS=BLEND/'Materials'/('UBC_Maquette_'+SV+'.blend')
DETAILS=BLEND/'Buildings'/('LibraryPlaza_'+V+'.blend')
MASTER=BLEND/('UBC_Phase1_'+V+'.blend')
def read(name):
    return json.loads((SRC/(name+'.json')).read_text(encoding='utf8'))

def collection(name,parent=None):
    c=bpy.data.collections.new(name)
    if parent: parent.children.link(c)
    return c
def put(bucket,name,data,where=(0,0,0)):
    obj=bpy.data.objects.new(name,data)
    bucket.objects.link(obj)
    obj.location=where
    return obj

def colour(code):
    v=np.array(list(bytes.fromhex(code)))/255
    return (*np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4),1.)

def mat(k,code):
    m=bpy.data.materials.new('MAT_'+k)
    m.diffuse_color=colour(code)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=.78
    if k in ('Glass','Aquaglass','Ocean','Pool','Metal','Steel','Zinc'):
        bs.inputs['Roughness'].default_value=.26 if k!='Ocean' else .42
        bs.inputs['Metallic'].default_value=.38 if k!='Ocean' else .07
    return m

def mesh(name,vertices,faces,labels,slots=None,ground=False):
    me=bpy.data.meshes.new(name)
    if slots is None:
        slots=list(dict.fromkeys(labels))
        ids=np.array([slots.index(k) for k in labels],dtype=np.int32)
    else:
        ids=np.asarray(labels,dtype=np.int32)
    for k in slots:me.materials.append(material[k])
    if ground:
        n=len(faces)
        me.vertices.add(len(vertices));me.vertices.foreach_set('co',np.ascontiguousarray(vertices,dtype='f4').ravel())
        me.loops.add(n*3);me.loops.foreach_set('vertex_index',np.ascontiguousarray(faces,dtype='i4').ravel())
        me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,3*n,3,dtype='i4'))
        me.polygons.foreach_set('use_smooth',np.ones(n,dtype=bool))
        me.update(calc_edges=True)
    else:
        me.from_pydata(vertices,[],faces)
        me.update()
    me.polygons.foreach_set('material_index',ids)
    assert not me.validate(verbose=True),name
    # Metric box mapping, including vertical walls. No stand-in bitmaps.
    uv=me.uv_layers.new(name='Metric')
    pos=np.empty(len(me.vertices)*3,'f4')
    ix=np.empty(len(me.loops),'i4')
    me.vertices.foreach_get('co',pos)
    me.loops.foreach_get('vertex_index',ix)
    xyz=pos.reshape(-1,3)[ix]
    tex=xyz[:,:2].copy()
    if not ground:
        nrm=np.array([p.normal[:] for p in me.polygons])
        normals=np.repeat(nrm,[p.loop_total for p in me.polygons],axis=0)
        wall=np.abs(normals[:,2])<.68
        along=normals[wall,:2][:,::-1].copy();along[:,0]*=-1
        along/=np.maximum(1e-8,np.linalg.norm(along,axis=1)[:,None])
        tex[wall,0]=(along*xyz[wall,:2]).sum(axis=1)
        tex[wall,1]=xyz[wall,2]
    uv.data.foreach_set('uv',tex.ravel())
    return me

def write(path,groups):
    assert not path.exists(),path
    bpy.data.libraries.write(str(path),set(groups),path_remap='RELATIVE_ALL',fake_user=True,compress=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def shared():
    global material
    reset()
    material={k:mat(k,v) for k,v in read('palette').items()}
    assets=[]
    for name,f in trees():
        assets.append(mesh(name,f.v,f.f,f.m))
    write(ASSETS,assets+list(material.values()))
    return load_shared()

def load_shared():
    global material
    reset()
    with bpy.data.libraries.load(str(ASSETS),link=True) as (fr,to):
        to.materials=fr.materials;to.meshes=fr.meshes
    material={m.name[4:]:m for m in to.materials}
    return {m.name[4:]:m for m in to.meshes}

def sectors():
    start=time.time()
    prototypes=shared()
    layers=read('surface')['materials']
    blocks=defaultdict(list)
    vegetation=read('trees')
    info={}
    for obj in read('buildings'):
        blocks[obj['sector']].append(obj)
        info[obj['code']]=obj['attributes']
    for i,path in enumerate(sorted(SRC.glob('SEC_*.npz'))):
        key=path.stem
        with np.load(path) as data:
            xyz,tri,mids=data['xyz'],data['tri'],data['mat']
        offset=(*xyz[:,:2].min(axis=0),0.)
        root=collection(key)
        land=mesh('TIN_'+key,xyz-offset,tri,mids,layers,True)
        obj=put(root,'ENV_'+key+'_Ground',land,offset)
        obj['source']='NRCan HRDEM + UBC Geographic Open Data'
        if key in blocks:
            b=collection(key+'_Buildings',root)
            for record in blocks[key]:
                a=record['attributes']
                origin=(a['x_m'],a['y_m'],a['grade_m'])
                label='BLD_'+record['code']+'_'+re.sub('[^a-zA-Z0-9]','',record['name'])[:29]+'_Blockout'
                m=mesh(label,np.array(record['vertices'])-origin,record['faces'],record['materials'])
                obj=put(b,label,m,origin)
                for prop,val in a.items():
                    if val is not None:obj[prop]=val
        if key in vegetation:
            c=collection(key+'_Canopy',root)
            for x,y,z,h,width,angle,kind,idnum,taxa,hs,ws in vegetation[key]:
                obj=put(c,'VEG_'+kind+'_'+idnum,prototypes[kind],(x,y,z))
                obj.scale=(width,width,h);obj.rotation_euler.z=angle
                obj['height_source']=hs
                if taxa:obj['taxa']=taxa
        write(SECTORS/(key+'.blend'),[root])
        if i%40==0:print('Sector',i,key,round(time.time()-start,2),flush=True)
    studies(info)
    print('Completed sector set',round(time.time()-start,2),flush=True)

def studies(info):
    detail=collection('Studies | Library Plaza')
    for code,builder in [('CLCK',clock),('IBLC',barber),('KLIB',koerner)]:
        a=info[code]
        form=builder()
        name='BLD_'+code+'_SilhouetteStudy'
        obj=put(detail,name,mesh(name,form.v,form.f,form.m),(info['CLCK']['x_m'],info['CLCK']['y_m'],a['grade_m']))
        obj.rotation_euler.z=math.radians(28)
        obj['status']='Estimated massing cues for visual comparison only'
    write(DETAILS,[detail])

def overlays(scene):
    overlay=collection('05 | GIS guides  •  toggle in Outliner',scene.collection)
    overlay.hide_render=True
    guide=defaultdict(list)
    guide['Legal boundary']=[read('boundary')]
    for kind,name,pts in read('routes'):
        guide[kind].append(pts)
    for kind,lines in guide.items():
        cv=bpy.data.curves.new('GIS_'+kind,'CURVE')
        cv.dimensions='3D'
        for pts in lines:
            spline=cv.splines.new('POLY')
            spline.points.add(len(pts)-1)
            spline.points.foreach_set('co',np.column_stack((pts,np.ones(len(pts)))).astype('f4').ravel())
        obj=put(overlay,cv.name,cv)
        obj.show_in_front=True
    bpy.context.view_layer.layer_collection.children[overlay.name].hide_viewport=True

def link(path,key,parent):
    with bpy.data.libraries.load(str(path),link=True) as (fr,to):
        assert key in fr.collections
        to.collections=[key]
    parent.children.link(to.collections[0])

def camera(parent,key,eye,target,lens=40,ortho=0):
    c=bpy.data.cameras.new('CAM_'+key)
    obj=put(parent,c.name,c,eye)
    obj.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    c.lens=lens;c.clip_start=.08;c.clip_end=15000
    if ortho:
        c.type='ORTHO';c.ortho_scale=ortho
    c.display_size=1.4
    return obj

def assemble():
    reset()
    scene=bpy.context.scene
    scene.name='UBC | Point Grey'
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    scene['Grid']='EPSG:32610  X east  Y grid north  Z CGVD2013'
    scene['Easting']=481536;scene['Northing']=5457152
    scene['Build']=V+' | Phase 1 geographic blockout'
    scene['Attribution']='Contains information licensed under the Open Government Licence – Canada. NRCan HRDEM and UBC Geodata PDDL.'
    scene['Read me']='Open Documentation/Progress.md. Keep hand-edited assets in a separate collection.'
    campus=collection('01 | Linked sectors  256 m',scene.collection)
    rows={}
    for path in sorted(SECTORS.glob('SEC_*.blend')):
        north=path.stem[-3:]
        if north not in rows:rows[north]=collection('North row '+north,campus)
        link(path,path.stem,rows[north])
    link(DETAILS,'Studies | Library Plaza',scene.collection)
    cams=collection('02 | Survey cameras',scene.collection)
    lighting=collection('03 | Daylight',scene.collection)
    collection('04 | Artist overrides',scene.collection)
    overlays(scene)
    # Grid north up. Off-axis second view faces NW along Main Mall.
    top=camera(cams,'NorthUp',(512,-896,5350),(512,-896,0),ortho=4864)
    a=camera(cams,'Aerial',(1940,-2600,2200),(395,-856,58),ortho=4330)
    a=camera(cams,'AcademicCore',(482,-920,755),(93,-208,78),ortho=1610)
    a=camera(cams,'LibraryPlaza',(-273,-218,282),(-25,32,87),ortho=357)
    for key,v in read('cameras').items():
        if key=='Koerner':v['lens']=23.5
        if key=='Clock':v['lens']=22
        obj=camera(cams,key,v['eye'],v['target'],v['lens'])
        obj['eye_height_m']=1.7;obj['surface']=v['surface']
    scene.camera=a
    world=bpy.data.worlds.new('SKY_MarineCloud')
    world.use_nodes=True
    bg=world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.72,.83,.98,1);bg.inputs[1].default_value=.78
    scene.world=world
    ld=bpy.data.lights.new('SUN_Overcast','SUN');ld.energy=2.05;ld.angle=.35;ld.color=(1,.89,.73)
    sun=put(lighting,ld.name,ld,(-500,-650,830))
    sun.rotation_euler=Vector((.72,.42,-.85)).to_track_quat('-Z','Y').to_euler()
    scene.render.engine='CYCLES'
    scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.cycles.max_bounces=3
    scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.resolution_x=1920;scene.render.resolution_y=1080
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath='//../Documentation/Previews/Blender_'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.clip_start=.1;space.clip_end=15000
                space.overlay.show_overlays=False
                space.shading.color_type='MATERIAL'
                space.shading.light='STUDIO';space.shading.show_cavity=True
                space.shading.cavity_type='WORLD'
                r=space.region_3d
                r.view_location=(-24,30,80)
                r.view_distance=408
                r.view_rotation=a.rotation_euler.to_quaternion()
                r.view_perspective='ORTHO'
    bpy.context.view_layer.update()
    assert len([o for o in scene.objects if 'uid' in o])==449
    print('Assembled',len(scene.objects),'objects',len(bpy.data.libraries),'libraries',flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),compress=True,relative_remap=True)
    alias=BLEND/'UBC_Master.blend'
    if not alias.exists() or (args.promote_from and alias.read_bytes()==(BLEND/('UBC_Phase1_'+args.promote_from+'.blend')).read_bytes()):
        shutil.copyfile(MASTER,alias)
    else:print('Existing master protected. New version saved separately.')

if __name__=='__main__':
    assert not any(p.exists() for p in [DETAILS,MASTER]),'Version already exists. Choose a new version.'
    if args.reuse_sectors:
        assert len(list(SECTORS.glob('SEC_*.blend')))==266
        load_shared()
        studies({a['code']:a['attributes'] for a in read('buildings')})
    else:
        assert not ASSETS.exists() and not any(SECTORS.glob('*')),'Choose a new sector version.'
        SECTORS.mkdir(exist_ok=True)
        sectors()
    assemble()

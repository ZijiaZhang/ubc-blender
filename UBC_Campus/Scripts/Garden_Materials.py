"""Physical finishes and metric mapping for the Phase 2 Library Garden scene."""
import bpy, numpy as np
from pathlib import Path
from mathutils import Vector
from Maquette import Form
BASE=Path(__file__).resolve().parents[1]
LIB=BASE/'Textures'/'Garden'
materials={}; meters={}
def basic(key,albedo,rough=.7,metal=0.,title=None):
    m=bpy.data.materials.new(title or 'Garden | '+key)
    m.diffuse_color=(*albedo,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    materials[key]=m;meters[key]=1.
    return m,bs
def finish(key,slug,tile,tint,normal=.55,macro=0.):
    m,bs=basic(key,tuple(.21*v for v in tint))
    meters[key]=tile
    m['texture_source']='https://polyhaven.com/a/'+slug
    m['metres_per_tile']=float(tile)
    tree=m.node_tree; link=tree.links.new
    def node(code,x,y):
        n=tree.nodes.new('ShaderNode'+code);n.location=(x,y);return n
    def tex(name,y):
        n=node('TexImage',-915,y)
        path=next((LIB/slug).glob(name+'.*'))
        n.image=bpy.data.images.load(str(path),check_existing=True)
        n.image.name=slug+' '+name
        if name!='Diffuse':n.image.colorspace_settings.name='Non-Color'
        return n.outputs[0]
    mix=node('MixRGB',-597,405);mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1
    mix.inputs[2].default_value=(*tint,1)
    link(tex('Diffuse',400),mix.inputs[1]); color=mix.outputs[0]
    if macro:
        geo=node('NewGeometry',-1610,865)
        scale=node('VectorMath',-1390,865);scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(2.9,2.9,.29) if key=='Cast' else (1.,1.,1.)
        link(geo.outputs['Position'],scale.inputs[0])
        n=node('TexNoise',-1170,865)
        n.inputs['Scale'].default_value=.43 if key=='Cast' else .256
        n.inputs['Detail'].default_value=6.
        n.inputs['Roughness'].default_value=.7
        link(scale.outputs[0],n.inputs['Vector'])
        r=node('MapRange',-922,865)
        for pin,val in zip(r.inputs[1:5],[.29,.70,1.-macro,1.+macro]):pin.default_value=val
        link(n.outputs['Fac'],r.inputs[0])
        mod=node('MixRGB',-325,450);mod.blend_type='MULTIPLY';mod.inputs[0].default_value=1.
        link(color,mod.inputs[1]);link(r.outputs[0],mod.inputs[2]);color=mod.outputs[0]
    link(color,bs.inputs['Base Color'])
    link(tex('Rough',75),bs.inputs['Roughness'])
    norm=node('NormalMap',-420,-200)
    norm.inputs['Strength'].default_value=normal
    link(tex('nor_gl',-210),norm.inputs['Color']);link(norm.outputs[0],bs.inputs['Normal'])
def finishes():
    finish('Cast','concrete_wall_008',4.08,(1.47,1.56,1.94),.54,.27)
    finish('Coping','concrete_wall_007',2.18,(1.03,1.11,1.36),.6,.22)
    finish('Walk','concrete_pavement_02',2.75,(.94,1.02,1.14),.6,.24)
    finish('Brick','concrete_pavers_02',2,(.87,.98,1.04),.57,.19)
    finish('Grit','gravel_concrete_02',2.6,(.95,1.,1.12),.72,.23)
    finish('Chip','sandy_gravel',1.22,(.89,.81,.74),.72,.28)
    finish('Turf','leafy_grass',2.28,(.22,.43,.26),.4,.38)
    finish('Earth','yellow_flower_mulch',1.9,(.49,.55,.55),.85,.45)
    basic('Joint',(.056,.051,.043),.82)
    basic('Damp',(.124,.119,.102),.81)
    basic('Carbon',(.011,.014,.016),.37,.57)
    basic('Pewter',(.125,.145,.154),.31,.77)
    basic('Aluminium',(.46,.49,.5),.26,.88)
    basic('Bronze',(.29,.14,.042),.4,.64)
    basic('Dial',(.84,.824,.742),.34)
    basic('Slate',(.032,.041,.041),.45)
    basic('Shade',(.006,.008,.008),.89)
    basic('Hardwood',(.20,.095,.043),.51)
    finish('Cedar','fine_grained_wood',1.64,(.71,.66,.57),.43,.14)
    basic('Blue',(.008,.023,.081),.26,.53)
    basic('Amber',(.17,.054,.019),.28,.44)
    basic('SteelBlue',(.018,.047,.097),.24,.51)
    basic('GreenPatina',(.115,.162,.164),.43,.39)
    m,b=basic('Water spray',(.53,.714,.722),.28)
    b.inputs['Transmission Weight'].default_value=.64
    b.inputs['IOR'].default_value=1.333
    for i,c in enumerate([(.11,.15,.024),(.16,.223,.052),(.071,.131,.021),(.21,.259,.06),(.13,.182,.036)]):
        m,bs=basic('Fescue'+str(i),c,.79)
        bs.inputs['Specular IOR Level'].default_value=.23
    for i,c in enumerate([(.38,.18,.036),(.34,.26,.044),(.15,.079,.02),(.23,.221,.052)]):basic('Fall'+str(i),c,.78)
    m,bs=basic('Pond',(.012,.047,.049),.077)
    bs.inputs['IOR'].default_value=1.333
    bs.inputs['Coat Weight'].default_value=.57
    bs.inputs['Coat Roughness'].default_value=.06
    t=m.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.location=(-600,0)
    n.inputs['Scale'].default_value=6.;n.inputs['Detail'].default_value=3.
    uv=t.nodes.new('ShaderNodeTexCoord');uv.location=(-825,0)
    t.links.new(uv.outputs['UV'],n.inputs['Vector'])
    b=t.nodes.new('ShaderNodeBump');b.location=(-310,0)
    b.inputs['Strength'].default_value=.38;b.inputs['Distance'].default_value=.016
    t.links.new(n.outputs['Fac'],b.inputs['Height']);t.links.new(b.outputs[0],bs.inputs['Normal'])
def assign(me,keys,indices):
    for k in keys:me.materials.append(materials[k])
    me.polygons.foreach_set('material_index',np.array(indices,dtype='i'))
    # Orthogonal projection in metres with vertical walls kept upright.
    norm=np.empty((len(me.polygons),3),'f');me.polygons.foreach_get('normal',norm.ravel())
    coords=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',coords.ravel())
    ids=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ids)
    count=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_total',count)
    axis=np.repeat(np.argmax(abs(norm),axis=1),count)
    denom=np.repeat(np.array([meters[k] for k in keys])[indices],count)
    x,y,z=coords[ids].T
    u=np.where(axis==0,y,x);v=np.where(axis==2,y,z)
    uv=me.uv_layers.new(name='Metric')
    uv.data.foreach_set('uv',np.column_stack([u/denom,v/denom]).astype('f').ravel())
    me.update()
def asset(collection,name,f,edge=0.,origin=(0,0,0)):
    keys=list(dict.fromkeys(f.m))
    me=bpy.data.meshes.new(name)
    pivot=Vector(origin)
    me.from_pydata([Vector(p)-pivot for p in f.v],[],f.f);me.update()
    assign(me,keys,[keys.index(k) for k in f.m])
    o=bpy.data.objects.new(name,me);collection.objects.link(o)
    o.location=pivot
    if edge:
        mod=o.modifiers.new('Rounded arrises','BEVEL');mod.width=edge
        mod.segments=3;mod.limit_method='ANGLE';mod.harden_normals=True
        mod.use_clamp_overlap=False
        mod=o.modifiers.new('Face weighted normals','WEIGHTED_NORMAL');mod.keep_sharp=True
    return o

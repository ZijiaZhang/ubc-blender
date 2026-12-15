"""Load pre-cut paving into the v003 Garden frame. All generated objects are unparented."""
import bpy
import numpy as np
from pathlib import Path
import hashlib

ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'Build'/'Paving'

def finishes():
    def base(name,color):
        m=bpy.data.materials.new('Library Garden | '+name)
        m.diffuse_color=(*color,1)
        m.use_nodes=True
        t=m.node_tree
        b=t.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value=m.diffuse_color
        b.inputs['Roughness'].default_value=.84
        b.inputs['Specular IOR Level'].default_value=.287
        return m,t,b
    sand,t,b=base('Washed joint sand',(.054,.048,.038))
    n=t.nodes.new('ShaderNodeTexImage');n.location=(-753,320)
    n.image=bpy.data.images['sandy_gravel Diffuse']
    mix=t.nodes.new('ShaderNodeMixRGB');mix.location=(-445,346)
    mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    mix.inputs[2].default_value=(.31,.29,.27,1)
    t.links.new(n.outputs[0],mix.inputs[1]);t.links.new(mix.outputs[0],b.inputs['Base Color'])
    cut,_,_=base('Dressed vertical edges',(.139,.124,.096))
    top,t,b=base('Weathered plaza units',(.255,.247,.229))
    b.location=(1240,315);t.nodes.get('Material Output').location=(1570,341)
    def node(kind,x,y,title=''):
        n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);n.label=title
        return n
    def put(sock,val):
        if isinstance(val,bpy.types.NodeSocket):t.links.new(val,sock)
        else:sock.default_value=val
    def mul(a,b,x,y,title):
        n=node('MixRGB',x,y,title)
        n.blend_type='MULTIPLY';n.inputs[0].default_value=1
        put(n.inputs[1],a);put(n.inputs[2],b)
        return n.outputs[0]
    def remap(a,p,q,v,w,x,y,title):
        n=node('MapRange',x,y,title)
        for pin,val in zip(n.inputs,[a,p,q,v,w]):put(pin,val)
        return n.outputs[0]
    def tex(img,x,y):
        n=node('TexImage',x,y)
        n.image=bpy.data.images['concrete_pavement_02 '+img]
        return n.outputs[0]
    dif=tex('Diffuse',-1700,530)
    rough=tex('Rough',-1356,-234)
    norm=tex('nor_gl',-1276,-621)
    coord=node('TexCoord',-2000,1090,'Metres in Garden frame')
    def noise(scale,x,y,title):
        n=node('TexNoise',x,y,title)
        put(n.inputs[0],coord.outputs['Object'])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=5.2
        n.inputs['Roughness'].default_value=.69
        return n.outputs['Fac']
    stain=noise(.59,-1704,1304,'Broad weather marks')
    speck=noise(54.,-1621,-1054,'Abraded sand grains')
    dry=noise(7.34,-1700,922,'Aggregate haze')
    tone=node('Attribute',-1146,709,'Tint by individual stone')
    tone.attribute_name='Batch tone'
    edge=node('Attribute',-1148,1055,'Chamfer abrasion')
    edge.attribute_name='Arris'
    dif=mul(dif,(1.07,1.135,1.266,1),-1332,519,'Limestone aggregate')
    dif=mul(dif,tone.outputs['Color'],-850,526,'Quarry variation')
    hue=remap(stain,.29,.73,.783,1.135,-1329,1304,'Uneven drying')
    dif=mul(dif,hue,-555,517,'Rain')
    fleck=remap(dry,.315,.71,.89,1.081,-814,909,'Lime bloom')
    dif=mul(dif,fleck,-284,514,'Mottled finish')
    patina=remap(edge.outputs['Fac'],.01,.85,1.,1.119,-582,1272,'Exposed arris')
    dif=mul(dif,patina,5,515,'Worn bevel')
    # The scanned slab occupies the central 92.4% of an atlas cell. Vary the
    # darkening within 2 cm of its edges rather than drawing a continuous outline.
    uv=node('UVMap',-1998,1904,'Individual unit coordinates')
    uv.uv_map='Scanned atlas'
    v=uv.outputs['UV']
    for i,(code,vec) in enumerate([('MULTIPLY',(6.,6.,1.)),('FRACTION',None),
                                   ('SUBTRACT',(.5,.5,0.)),('ABSOLUTE',None)]):
        m=node('VectorMath',-1770+210*i,1924);m.operation=code
        put(m.inputs[0],v)
        if vec is not None:put(m.inputs[1],vec)
        v=m.outputs[0]
    split=node('SeparateXYZ',-930,1914);put(split.inputs[0],v)
    md=node('Math',-735,1933,'Sand accumulation');md.operation='MAXIMUM'
    put(md.inputs[0],split.outputs[0]);put(md.inputs[1],split.outputs[1])
    mask=remap(md.outputs[0],.424,.458,0.,1.,-514,1933,'Joint moisture')
    moss=remap(dry,.251,.805,.082,.414,-323,1451,'Localized edge dirt')
    md=node('Math',-56,1692);md.operation='MULTIPLY'
    put(md.inputs[0],mask);put(md.inputs[1],moss)
    fade=node('MixRGB',283,1113,'Fine deposits in recesses');fade.blend_type='MULTIPLY'
    put(fade.inputs[0],md.outputs[0]);put(fade.inputs[1],dif)
    put(fade.inputs[2],(.357,.281,.24,1))
    color=fade.outputs[0]
    if 'Lawn | Boundary wear' in bpy.data.images:
        from Lawn import ORIGIN,RES,SIZE
        uv=node('VectorMath',-1660,2410,'Grass perimeter in garden coordinates')
        uv.operation='MULTIPLY_ADD'
        ratio=RES/np.asarray(SIZE)
        put(uv.inputs[0],coord.outputs['Object'])
        put(uv.inputs[1],(*ratio,0.))
        put(uv.inputs[2],(*(-ORIGIN*ratio),0.))
        border=node('TexImage',-1420,2420,'Turf to stone')
        border.image=bpy.data.images['Lawn | Boundary wear']
        border.extension='CLIP'
        put(border.inputs[0],uv.outputs[0])
        wash=remap(border.outputs[0],.26,.92,0.,1.,-1100,2380,'Damp verge')
        scatter=remap(dry,.31,.67,.07,.86,-868,2184,'Runoff')
        stain_mask=node('Math',-471,2335)
        stain_mask.operation='MULTIPLY'
        put(stain_mask.inputs[0],wash)
        put(stain_mask.inputs[1],scatter)
        grime=node('MixRGB',740,1023,'Soil deposited at lawn side')
        grime.blend_type='MULTIPLY'
        put(grime.inputs[0],stain_mask.outputs[0])
        put(grime.inputs[1],color)
        put(grime.inputs[2],(.48,.41,.27,1))
        color=grime.outputs[0]
    put(b.inputs['Base Color'],color)
    r=remap(rough,.14,.926,.53,.927,-782,-178,'Worn mineral surface')
    n=node('Math',-344,-143,'Variable moisture');n.operation='MULTIPLY'
    put(n.inputs[0],r);put(n.inputs[1],remap(stain,.31,.7,.84,1.028,-584,-331,'Damp roughness'))
    put(b.inputs['Roughness'],n.outputs[0])
    n=node('NormalMap',-780,-655);n.inputs['Strength'].default_value=.76
    put(n.inputs['Color'],norm)
    bump=node('Bump',-269,-672,'Fine aggregate')
    bump.inputs['Strength'].default_value=.33
    bump.inputs['Distance'].default_value=.00185
    put(bump.inputs['Normal'],n.outputs[0]);put(bump.inputs['Height'],speck)
    put(b.inputs['Normal'],bump.outputs[0])
    return [sand,top,cut]

def build(col,regions=('Mall','Plaza','Pond'),cache=CACHE,mats=None):
    sha=hashlib.sha256((ROOT/'Build'/'Garden'/'Terrain.npz').read_bytes()).hexdigest()
    if mats is None:mats=finishes()
    parts=[]
    for region in regions:
        with np.load(cache/(region+'.npz'),allow_pickle=False) as data:
            if str(data['ground_source'])!=sha:
                raise ValueError('Terrain changed. Run Plaza_Paving_GIS.py to refresh the paving cache.')
            xyz,tri=data['xyz'],data['tri']
            l=data['loop'].reshape(-1,7)
            nm='Paving | '+region+' · cut to grade'
            me=bpy.data.meshes.new(nm)
            me.vertices.add(len(xyz));me.vertices.foreach_set('co',xyz.ravel())
            me.loops.add(tri.size);me.loops.foreach_set('vertex_index',tri.ravel())
            me.polygons.add(len(tri));me.polygons.foreach_set('loop_start',np.arange(len(tri),dtype='i')*3)
            for m in mats:me.materials.append(m)
            me.polygons.foreach_set('material_index',data['mat'])
            me.update(calc_edges=True)
            uv=me.uv_layers.new(name='Scanned atlas')
            uv.data.foreach_set('uv',l[:,:2].copy().ravel())
            tone=me.color_attributes.new(name='Batch tone',type='FLOAT_COLOR',domain='CORNER')
            bright,temp=l[:,4],l[:,5]
            tone.data.foreach_set('color',np.column_stack([bright+temp,bright,
                          bright-temp,np.ones_like(bright)]).astype('f').ravel())
            edge=me.attributes.new('Arris','FLOAT','CORNER')
            edge.data.foreach_set('value',l[:,6].copy())
            me.update()
            ob=bpy.data.objects.new(nm,me)
            col.objects.link(ob)
            ob['field_units']=int(data['field']);ob['border_units']=int(data['border'])
            ob['surface_m2']=float(data['area'])
            ob['datum']='v003 Terrain.npz · surface 17'
            parts.append(ob)
    return parts

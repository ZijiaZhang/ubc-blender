"""Localized rain, weathered drip lines and splash-back. Masks are in metres."""
from Garden_Materials import materials,meters
def age(key,mode,fac):
    t=materials[key].node_tree
    link=t.links.new
    def new(name,x,y,label):
        node=t.nodes.new('ShaderNode'+name);node.location=(x,y);node.label=label;return node
    def socket(pin,value):
        if hasattr(value,'node'):link(value,pin)
        else:pin.default_value=value
    def op(kind,a,b,x,y,title=''):
        n=new('Math',x,y,title);n.operation=kind
        socket(n.inputs[0],a);socket(n.inputs[1],b)
        return n.outputs[0]
    def ramp(a,start,end,x,y,txt,low=0.,high=1.):
        n=new('MapRange',x,y,txt)
        for p,v in zip(n.inputs[:5],[a,start,end,low,high]):socket(p,v)
        return n.outputs[0]
    def noise(mult,y,title):
        m=new('VectorMath',-2670,y,title);m.operation='MULTIPLY'
        link(coord,m.inputs[0]);m.inputs[1].default_value=mult
        n=new('TexNoise',-2440,y,title)
        link(m.outputs[0],n.inputs['Vector']);n.inputs['Scale'].default_value=1.
        n.inputs['Detail'].default_value=5.;n.inputs['Roughness'].default_value=.67
        return n.outputs['Fac']
    coord=new('TexCoord',-2980,-600,'Metric position').outputs['Object']
    if mode=='tower':
        separate=new('SeparateXYZ',-2650,-980,'Height above plinth')
        link(coord,separate.inputs[0]);z=separate.outputs[2]
        streak=noise((6.9,6.9,.31),-450,'Rain streaks')
        broad=noise((1.15,1.15,.46),-100,'Water staining')
        streak=ramp(streak,.51,.69,-2120,-450,'Rivulets')
        broad=ramp(broad,.34,.66,-2120,-100,'Lichen and runoff')
        base=ramp(z,1.1,.10,-2180,-970,'Splash-back')
        eave=ramp(z,22.9,25.7,-2180,-1260,'Below bell deck')
        stop=ramp(z,26.8,25.72,-2180,-2110,'Limit bell runoff')
        eave=op('MULTIPLY',eave,stop,-1940,-1370)
        head=ramp(z,31.89,33.22,-2180,-1530,'Cap staining')
        delta=op('SUBTRACT',z,.167,-2370,-1820)
        fract=op('FLOORED_MODULO',delta,(25.722-.167)/21,-2160,-1820,'Formwork lifts')
        line=ramp(fract,.964,1.215,-1920,-1800,'Below construction joints',0.,.38)
        mask=op('MAXIMUM',op('MAXIMUM',base,eave,-1880,-1130),op('MAXIMUM',head,line,-1680,-1490),-1450,-1160)
        streak=op('MULTIPLY',streak,op('ADD',mask,.29,-1210,-1040),-1030,-750,'Streak length')
        stain=op('MULTIPLY',broad,op('ADD',mask,.14,-1230,-1370),-1020,-1150)
        dirt=op('ADD',streak,op('MULTIPLY',stain,.79,-800,-1260),-560,-860)
        mask=op('MULTIPLY',dirt,fac,-330,-810)
        hue=(.24,.219,.177,1)
    else:
        a=noise((3.9,3.9,4.45),-90,'Aggregate wear')
        b=noise((.31,.31,.5),-520,'Drying patches')
        w=op('ADD',a,b,-2020,-300)
        mask=ramp(w,.99,1.31,-1680,-370,'Surface discolouration',0.,fac)
        hue=(.37,.306,.237,1)
    bs=t.nodes.get('Principled BSDF')
    bs.location=(544,310);t.nodes.get('Material Output').location=(885,300)
    n=new('MixRGB',245,445,'Weathered finish');n.blend_type='MULTIPLY'
    link(bs.inputs['Base Color'].links[0].from_socket,n.inputs[1])
    link(mask,n.inputs[0]);n.inputs[2].default_value=hue;link(n.outputs[0],bs.inputs['Base Color'])
def apply():
    materials['Tower']=materials['Cast'].copy()
    materials['Tower'].name='CLCK | Rain-washed concrete'
    meters['Tower']=meters['Cast']
    age('Tower','tower',.72)
    rail=materials['GreenPatina']
    t=rail.node_tree
    n=t.nodes.new('ShaderNodeTexNoise');n.location=(-730,340)
    n.inputs['Scale'].default_value=47.;n.inputs['Detail'].default_value=6.
    uv=t.nodes.new('ShaderNodeTexCoord');uv.location=(-968,340)
    t.links.new(uv.outputs['Object'],n.inputs[0])
    ramp=t.nodes.new('ShaderNodeValToRGB');ramp.location=(-445,340)
    r=ramp.color_ramp
    r.elements[0].position=.304;r.elements[0].color=(.054,.029,.017,1)
    r.elements[1].position=.71;r.elements[1].color=(.157,.176,.165,1)
    r.elements.new(.392).color=(.069,.095,.086,1)
    r.elements.new(.516).color=(.093,.134,.137,1)
    t.links.new(n.outputs[0],ramp.inputs[0])
    b=t.nodes.get('Principled BSDF')
    t.links.new(ramp.outputs[0],b.inputs['Base Color'])
    bump=t.nodes.new('ShaderNodeBump');bump.location=(-302,30)
    bump.inputs['Distance'].default_value=.00065
    t.links.new(n.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],b.inputs['Normal'])
    for key,value in [('Walk',.59),('Grit',.57),('Chip',.49),('Cast',.38),('Coping',.55)]:
        age(key,'ground',value)

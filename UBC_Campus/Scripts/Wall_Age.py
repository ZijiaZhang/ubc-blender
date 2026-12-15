"""Additional mineral wash on the surveyed Barber and Ladner exterior studies.

Call build(scene) on the packed v007 study. Materials are shared across all
elevations. Keep the previous scans, patina and split normals upstream.
"""
import bpy

TOWER = 'CLCK | Rain-washed concrete'
WEIGHTS = {TOWER: .86, 'IBLC | Ashlar': 1., 'IBLC | Stone': .88,
           'IBLC | Granite': .93, 'IBLC | Porcelain': .41, 'IBLC | Cast': .69}
MARKER = 'Exterior | Rain exposure'

def group(scene, tower):
    suffix = 'Ladner' if tower else 'Barber'
    g = bpy.data.node_groups.new('Weather | ' + suffix + ' stone', 'ShaderNodeTree')
    for name, kind, way in [('Colour','Color','INPUT'),('Roughness','Float','INPUT'),
                            ('Exposure','Float','INPUT'),('Weathered','Color','OUTPUT'),
                            ('Grain','Float','OUTPUT'),('Pores','Float','OUTPUT')]:
        g.interface.new_socket(name=name, in_out=way, socket_type='NodeSocket'+kind)
    def node(kind, x, y, label=''):
        n = g.nodes.new(kind)
        n.location = (x,y)
        n.label = label
        return n
    def plug(dst, x):
        if isinstance(x,bpy.types.NodeSocket):
            g.links.new(x,dst)
        else:
            dst.default_value = x
    def math(op, a, b, x, y, label='', clamp=False):
        n = node('ShaderNodeMath',x,y,label)
        n.operation=op
        n.use_clamp=clamp
        plug(n.inputs[0],a)
        if b is not None: plug(n.inputs[1],b)
        return n.outputs[0]
    def remap(v,lo,hi,x,y,label,low=0.,high=1.):
        n=node('ShaderNodeMapRange',x,y,label)
        for p,d in zip(n.inputs,[v,lo,hi,low,high]): plug(p,d)
        n.clamp=True
        return n.outputs[0]
    def profile(v,knots,x,y,label):
        n=node('ShaderNodeValToRGB',x,y,label)
        n.color_ramp.interpolation='EASE'
        elements=n.color_ramp.elements
        for i,(p,value) in enumerate(knots):
            e=elements[i] if i<2 else elements.new(p)
            e.position=p
            e.color=(value,value,value,1.)
        plug(n.inputs[0],v)
        return n.outputs[0]
    def texture(freq,x,y,label,detail=3.):
        s=node('ShaderNodeVectorMath',x,y)
        s.operation='MULTIPLY'
        plug(s.inputs[0],coord)
        s.inputs[1].default_value=freq
        n=node('ShaderNodeTexNoise',x+210,y,label)
        plug(n.inputs['Vector'],s.outputs[0])
        n.inputs['Scale'].default_value=1.
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.65
        n.inputs['Distortion'].default_value=.08
        return n.outputs['Fac']
    def multiply(rgb, mask, tint, x, y, label):
        n=node('ShaderNodeMixRGB',x,y,label)
        n.blend_type='MULTIPLY'
        plug(n.inputs[0],mask)
        plug(n.inputs[1],rgb)
        n.inputs[2].default_value=(*tint,1.)
        return n.outputs[0]
    inputs=node('NodeGroupInput',-380,1490)
    tex=node('ShaderNodeTexCoord',-3000,630,'Metres in the Library Garden frame')
    tex.object=scene.objects['EPSG 32610 · Garden frame']
    coord=tex.outputs['Object']
    axis=node('ShaderNodeSeparateXYZ',-2790,1200)
    plug(axis.inputs[0],coord)
    h=math('SUBTRACT',axis.outputs['Z'],86.7231 if tower else 87.56,-2570,1340)
    # String courses use the final, height-constrained geometry. The front
    # landing is 1.60 m above the grade alongside the projecting bays.
    if tower:
        wet=h
        band=math('FLOORED_MODULO',math('SUBTRACT',h,.167,-2300,1480),25.555/21,-2090,1480,'Lift joint')
        joint=remap(band,.88,1.21,-1850,1480,'Seepage below lift',0.,.43)
        cap=profile(remap(h,0.,34.,-2300,1870,'Tower height'),
                    [(0.,.11),(.660,.14),(.758,1.),(.766,.18),(.820,.1),(.86,.91),(.868,.2),(.913,.22),(.978,.94),(1.,.1)],
                    -1990,1870,'Bell deck and cap')
        shelf=math('MAXIMUM',joint,cap,-1530,1580)
        edge=math('MINIMUM',math('ABSOLUTE',axis.outputs['X'],None,-2320,980),
                  math('ABSOLUTE',axis.outputs['Y'],None,-2320,780),-2090,980)
        corner=remap(edge,1.31,1.645,-1820,950,'Blade edges')
        exposure=inputs.outputs['Exposure']
    else:
        by=math('ABSOLUTE',math('ADD',axis.outputs['Y'],17.08,-2530,1080),None,-2320,1080)
        lift=remap(by,5.85,6.32,-2090,1110,'Landing and side garden',.44,-1.16)
        wet=math('SUBTRACT',h,lift,-1880,1100)
        height=remap(h,0.,25.,-2210,1590,'Stone elevation')
        scale=(85.312+26.87-87.56-4.9)/(27.553-4.9)
        points=[(0.,.12)]
        for z,span in ((1.13,.75),(5.26,1.5),(6.01,.57),(7.04,.67),(10.34,1.51),
                       (11.67,.96),(13.51,1.23),(14.54,.73),(19.07,1.95),(20.89,1.32),
                       (22.76,1.52),(24.07,.99),(26.57,1.99)):
            z=min(z,4.9)+max(0.,z-4.9)*scale
            points.extend([((z-span*scale)/25.,.1),((z-.032)/25.,.97)])
        points.append((1.,.11))
        shelf=profile(height,points,-1920,1600,'Coping, window sills and parapets')
        u=math('ABSOLUTE',math('SUBTRACT',by,10.15,-2060,790),None,-1860,790)
        corner=profile(remap(u,0.,5.6,-1640,810,'Distance from bay centre'),
                       [(0.,.03),(.34,.12),(.409,.97),(.487,.11),(.86,.09),(.92,1.),(1.,.1)],
                       -1370,780,'Bay and buttress ends')
        # Granite and ashlar also serve the fan stair. Keep this layer off it.
        wall=remap(axis.outputs['X'],35.99,36.12,-600,1930,'West elevation limit')
        exposure=math('MULTIPLY',inputs.outputs['Exposure'],wall,-172,1770)
    cloud=texture((.71,.71,.61),-2460,430,'Stone moisture',4.8)
    line=texture((8.,8.,.58),-2460,40,'Gravity wash')
    grit=texture((24.,24.,20.),-2460,-350,'Salt flecks')
    pore=texture((149.,149.,121.),-2460,-730,'Aggregate pits',2.3)
    wash=remap(line,.445,.65,-1830,40,'Rivulets')
    var=remap(cloud,.36,.645,-1830,410,'Broken tide line')
    deep=remap(wet,1.32,-.02,-980,1050,'Splash height')
    wetness=math('MULTIPLY',deep,math('ADD',var,.34,-735,810),-495,990,'Saturated base',True)
    wetness=math('MULTIPLY',wetness,exposure,120,960)
    folds=math('MULTIPLY',corner,.57,-948,1410)
    hood=math('ADD',shelf,folds,-714,1460,'Sill and corner wash',True)
    drip=math('MULTIPLY',wash,math('ADD',hood,.154,-431,1190),-184,620)
    mineral=math('MULTIPLY',var,.33,-990,380)
    wear=math('MULTIPLY',math('ADD',drip,mineral,45,581,'Surface soil',True),exposure,265,550)
    salt=remap(grit,.527,.695,-1590,-345,'Pale deposits')
    flakes=math('MULTIPLY',wear,salt,511,135)
    base=multiply(inputs.outputs['Colour'],wear,(.435,.461,.449),577,1180,'Rain darkening')
    splash=multiply(base,wetness,(.386,.468,.321),816,1180,'Damp organic film')
    result=multiply(splash,flakes,(1.73,1.67,1.53),1065,1180,'Recrystallised lime')
    change=math('SUBTRACT',math('MULTIPLY',wear,.18,551,-156),
                math('MULTIPLY',wetness,.24,551,-381),766,-169)
    rough=math('ADD',inputs.outputs['Roughness'],change,1012,-168,'Dry pits and damp pores',True)
    pores=math('MULTIPLY',pore,exposure,822,-728)
    out=node('NodeGroupOutput',1350,1115)
    for dst,src in zip(out.inputs,[result,rough,pores]): plug(dst,src)
    return g

def build(scene):
    groups={}
    applied=[]
    for name,weight in WEIGHTS.items():
        mat=bpy.data.materials[name]
        tree=mat.node_tree
        if tree.nodes.get(MARKER): continue
        bs=tree.nodes['Principled BSDF']
        tower=name==TOWER
        if tower not in groups: groups[tower]=group(scene,tower)
        layer=tree.nodes.new('ShaderNodeGroup')
        layer.node_tree=groups[tower]
        layer.name=MARKER
        layer.label='Rain, salt and splash'
        layer.width=223
        layer.inputs['Exposure'].default_value=weight
        x=605 if tower else 56
        layer.location=(x,375)
        relief=tree.nodes.new('ShaderNodeBump')
        relief.location=(x+238,-60)
        relief.label='Mineral pits'
        relief.inputs['Strength'].default_value=.31
        relief.inputs['Distance'].default_value=.00155
        for old,new in [('Base Color','Colour'),('Roughness','Roughness')]:
            tree.links.new(bs.inputs[old].links[0].from_socket,layer.inputs[new])
        tree.links.new(bs.inputs['Normal'].links[0].from_socket,relief.inputs['Normal'])
        tree.links.new(layer.outputs['Pores'],relief.inputs['Height'])
        tree.links.new(relief.outputs[0],bs.inputs['Normal'])
        tree.links.new(layer.outputs['Weathered'],bs.inputs['Base Color'])
        tree.links.new(layer.outputs['Grain'],bs.inputs['Roughness'])
        bs.location=(x+486,355)
        tree.nodes['Material Output'].location=(x+808,380)
        applied.append(name)
    return dict(materials=applied,groups=[v.name for v in groups.values()])

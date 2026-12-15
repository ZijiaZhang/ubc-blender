"""World-mapped campus ground finishes for the packed Blender v004 source.

Call make(index) for each Phase 1 face code except the dedicated paving codes
12, 16 and 17. No UV requirement. The optional Verge corner field runs from 0
on uninterrupted terrain to 1 on the actual transition between surfaces.
"""
import bpy


GRASS = 'leafy_grass'
EARTH = 'yellow_flower_mulch'
STONE = 'gravel_concrete_02'
SAND = 'sandy_gravel'

# v004 scan, repeat in metres, linear colour multiplier, relief, viewport colour.
# Ground is the unclassified land cover. Access covers provisional road-width gaps.
LAND = {
    0: ('Ground', GRASS, 2.43, (.295,.431,.245), .43, (.095,.097,.033)),
    1: ('Forest', EARTH, 2.13, (.325,.475,.421), .75, (.051,.039,.021)),
    2: ('Wild', GRASS, 2.65, (.208,.367,.225), .58, (.067,.096,.027)),
    3: ('Farm', GRASS, 2.10, (.342,.439,.258), .42, (.119,.102,.034)),
    4: ('Garden', GRASS, 2.21, (.237,.438,.228), .51, (.082,.104,.029)),
    5: ('Lawn', GRASS, 2.28, (.208,.417,.188), .41, (.085,.137,.033)),
    6: ('Planting', EARTH, 1.90, (.49,.55,.55), .81, (.078,.045,.022)),
    7: ('Field', GRASS, 1.84, (.252,.544,.31), .33, (.078,.131,.041)),
    8: ('Turf', GRASS, 1.32, (.123,.435,.498), .21, (.048,.111,.063)),
    9: ('Sand', SAND, 1.72, (.879,.87,.794), .29, (.37,.312,.232)),
    10: ('Trail', STONE, 1.51, (.659,.667,.694), .72, (.184,.153,.107)),
    11: ('Access', STONE, .88, (.289,.382,.526), .41, (.076,.074,.073)),
    13: ('Road', STONE, .79, (.224,.304,.436), .44, (.061,.059,.061)),
    14: ('Driveway', STONE, 1.01, (.348,.451,.604), .43, (.091,.089,.084)),
    15: ('Parking', STONE, .86, (.269,.36,.50), .39, (.072,.071,.069)),
}
WATER = {18: ('Pool', (.011,.047,.05)), 19: ('Ocean', (.013,.049,.061))}
ASPHALT = {11,13,14,15}


class _Graph:
    """Small node-building helpers. No changes to shared image data or v004 materials."""
    def __init__(self, code, name, rgb):
        m = self.mat = bpy.data.materials.new('Campus | %02d %s' % (code,name))
        m.use_nodes = True
        m.diffuse_color = (*rgb,1.)
        m.roughness = .74 if code in LAND else .11
        m['surface_index'] = int(code)
        m['mapping'] = 'World metres, XY'
        self.tree = m.node_tree
        self.bs = self.tree.nodes.get('Principled BSDF')
        self.bs.location = (1890,380)
        self.tree.nodes.get('Material Output').location = (2200,380)
        self.bs.inputs['Base Color'].default_value = (*rgb,1.)
        self.bs.inputs['Roughness'].default_value = m.roughness
        self.geo = self.node('NewGeometry', -2680,540,'UTM project frame')
        self.pos = self.geo.outputs['Position']

    def node(self,kind,x,y,label):
        n=self.tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        n.label=label
        return n

    def bind(self,socket,value):
        if isinstance(value,bpy.types.NodeSocket):
            self.tree.links.new(value,socket)
        elif isinstance(value,tuple) and len(value)==3 and socket.type=='RGBA':
            socket.default_value=(*value,1.)
        else:
            socket.default_value=value

    def op(self,kind,operation,x,y,label,*values):
        n=self.node(kind,x,y,label)
        n.operation=operation
        for pin,val in zip(n.inputs,values):
            self.bind(pin,val)
        return n.outputs[0]

    def mix(self,x,y,label,amount,a,b,mode='MIX'):
        n=self.node('MixRGB',x,y,label)
        n.blend_type=mode
        for pin,val in zip(n.inputs,(amount,a,b)):
            self.bind(pin,val)
        return n.outputs[0]

    def limits(self,x,y,label,source,lo,hi,start,end):
        n=self.node('MapRange',x,y,label)
        n.clamp=True
        for pin,val in zip(n.inputs,(source,lo,hi,start,end)):
            self.bind(pin,val)
        return n.outputs[0]

    def noise(self,x,y,label,scale,detail=3.,rough=.62,coord=None):
        n=self.node('TexNoise',x,y,label)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=rough
        self.bind(n.inputs['Vector'],self.pos if coord is None else coord)
        return n

    def image(self,x,y,scan,channel,coords):
        n=self.node('TexImage',x,y,scan+' / '+channel)
        n.image=bpy.data.images[scan+' '+channel]
        n.extension='REPEAT'
        self.bind(n.inputs['Vector'],coords)
        return n.outputs['Color']

    def bump(self,x,y,signal,depth,strength,normal):
        n=self.node('Bump',x,y,'Relief in metres')
        n.inputs['Distance'].default_value=depth
        n.inputs['Strength'].default_value=strength
        self.bind(n.inputs['Normal'],normal)
        self.bind(n.inputs['Height'],signal)
        return n.outputs[0]


def _scan(g,scan,repeat,normal_strength,patch):
    """Project the same map at either side of a tile or object boundary."""
    g.mat['texture_source']='https://polyhaven.com/a/'+scan
    g.mat['metres_per_tile']=repeat
    # Deflect the projection slightly to suppress regular repeats on large slopes.
    w=g.op('VectorMath','MULTIPLY_ADD',-1810,530,'Wander across repeats',
           patch.outputs['Color'],(.381,.381,0.),g.pos)
    uv=g.op('VectorMath','MULTIPLY',-1595,530,'XY metric projection',w,(1/repeat,1/repeat,0.))
    colour=g.image(-1340,520,scan,'Diffuse',uv)
    # v004 retained only the sand albedo. Reuse the gravel relief at grain scale.
    if scan==SAND:
        uv=g.op('VectorMath','MULTIPLY',-1610,-305,'Fine wet sand',w,(2.43,2.43,0.))
        scan=STONE
    rough=g.image(-1340,105,scan,'Rough',uv)
    normal=g.image(-1340,-296,scan,'nor_gl',uv)
    # OpenGL x/y slopes in the same axes as the projection. Preserve the actual
    # terrain normal and avoid all tangent seams and UV-dependent shading.
    slope=g.op('VectorMath','MULTIPLY_ADD',-998,-322,'Surface grain',normal,
               (2*normal_strength,2*normal_strength,0.),(-normal_strength,-normal_strength,0.))
    n=g.op('VectorMath','ADD',-768,-322,'Ground slope',slope,g.geo.outputs['Normal'])
    n=g.op('VectorMath','NORMALIZE',-539,-322,'World normal',n)
    return colour,rough,n


def _land(g,code):
    name,scan,tile,tint,strength,_=LAND[code]
    lawn=scan==GRASS
    road=code in ASPHALT
    trail=code==10
    g.bs.inputs['Specular IOR Level'].default_value=.34 if road else .23
    # The two largest noise frequencies match the library garden grass and earth.
    patch=g.noise(-2320,1045,'Dry patches',.256,5.,.69)
    macro=g.noise(-2320,1540,'Broad changes in drainage',.041,3.,.61)
    grain=g.noise(-2320,-168,'Crushed particles' if road or trail else 'Disturbed soil',
                  96. if road else 67. if trail else 16.,3.,.66)
    tex,rough,normal=_scan(g,scan,tile,strength,patch)
    attr=g.node('Attribute',-2320,-670,'Real surface transitions')
    attr.attribute_name='Verge'
    contact=g.op('Math','MULTIPLY',-2010,-626,'Interrupted edges',
                 attr.outputs['Fac'],grain.outputs['Fac'])
    verge=g.limits(-1790,-653,'Wear on the margin',contact,.065,.542,0.,1.)
    # Modulate colour and gloss from the same drainage field.
    wet=g.limits(-1950,1542,'Drier ridges and damp ground',macro.outputs['Fac'],.29,.718,1.,0.)
    contrast=.12 if code==8 else .24 if road or code==9 else .34
    shade=g.limits(-1927,1065,'Mottling',patch.outputs['Fac'],.29,.70,1.-contrast,1.+contrast)
    tone=g.mix(-969,521,'Material colour',1.,tex,tint,'MULTIPLY')
    tone=g.mix(-752,523,'Local contrast',1.,tone,shade,'MULTIPLY')
    if lawn or trail:
        # Sample the same earth on each side of a gravel-to-lawn contact.
        soil=g.image(-375,-207,EARTH,'Diffuse',
                     g.op('VectorMath','MULTIPLY',-598,-662,'Fine humus',g.pos,(.848,.848,0.)))
        soil=g.mix(-49,-201,'Compacted earth',1.,soil,(.747,.922,.907),'MULTIPLY')
    if lawn:
        # The v004 drying field, with restrained blue-green variation for artificial turf.
        field=g.noise(-1310,1120,'Growth and regrowth',.73,5.,.65)
        r=g.node('ValToRGB',-1045,1130,'Green through straw')
        low,high=r.color_ramp.elements
        low.position,low.color=.29,(.63,.83,.79,1.)
        high.position,high.color=.69,(1.98,1.17,1.17,1.)
        r.color_ramp.elements.new(.51).color=(.98,1.04,1.,1.)
        g.bind(r.inputs[0],field.outputs['Fac'])
        tone=g.mix(-495,552,'Grass pigment',.18 if code==8 else 1.,tone,r.outputs[0],'MULTIPLY')
        fade=g.op('Math','MULTIPLY',-76,389,'Loss of cover',verge,.20 if code==8 else .83)
        tone=g.mix(206,565,'Thin grass over soil',fade,tone,soil)
    elif road or trail:
        mineral=g.limits(-432,1090,'Angular mineral grains',grain.outputs['Fac'],.24,.731,.55,1.38)
        tone=g.mix(-429,536,'Embedded stone',1.,tone,mineral,'MULTIPLY')
        tone=g.mix(-130,544,'Loose fines',verge,tone,
                   (.58,.48,.365) if road else (.63,.553,.477),'MULTIPLY')
        if trail:
            fade=g.limits(154,166,'Soil over gravel',verge,.45,.97,0.,.72)
            tone=g.mix(432,527,'Feathered edge',fade,tone,soil)
        if road:
            # Small areas of exposed, more reflective binder within weathered chip.
            seal=g.limits(48,1160,'Sealed patches',patch.outputs['Fac'],.29,.456,.81,0.)
            tone=g.mix(258,503,'Binder',seal,tone,(.62,.642,.654),'MULTIPLY')
            wet=g.op('Math','MAXIMUM',442,1550,'Moisture and binder',seal,wet)
        normal=g.bump(569,-318,grain.outputs['Fac'],.00175 if road else .003,
                      .32 if road else .45,normal)
    elif code==9:
        height=g.node('SeparateXYZ',-1097,1108,'Orthometric height')
        g.bind(height.inputs[0],g.pos)
        shore=g.limits(-832,1108,'Damp sand by water',height.outputs['Z'],.15,2.1,1.,0.)
        wet=g.op('Math','MAXIMUM',-259,1485,'Damp shoreline',shore,wet)
        tone=g.mix(-232,464,'Tide line',shore,tone,(.548,.537,.515),'MULTIPLY')
        tone=g.mix(12,476,'Material at shore',verge,tone,(.76,.71,.65),'MULTIPLY')
    else:
        tone=g.mix(-290,502,'Compacted bed',verge,tone,(.582,.575,.538),'MULTIPLY')
    tone=g.mix(775,555,'Dampening',wet,tone,
               (.711,.752,.798) if road else (.752,.836,.87),'MULTIPLY')
    gloss=g.limits(801,994,'Damp surface response',wet,0.,1.,1.,.68 if road else .855)
    rough=g.op('Math','MULTIPLY',1093,128,'Surface roughness',rough,gloss)
    g.bind(g.bs.inputs['Base Color'],tone)
    g.bind(g.bs.inputs['Roughness'],rough)
    g.bind(g.bs.inputs['Normal'],normal)


def _water(g,code):
    ocean=code==19
    g.bs.inputs['IOR'].default_value=1.333
    g.bs.inputs['Coat Weight'].default_value=.36
    g.bs.inputs['Coat Roughness'].default_value=.077
    # A distant reflective surface only. Bathymetry and tides are unknown.
    flow=g.op('VectorMath','MULTIPLY',-1932,672,'Wind direction',g.pos,
              (.53,1.61,.1) if ocean else (.95,1.17,.1))
    large=g.noise(-1510,915,'Long ripples',.83 if ocean else 2.13,3.,.55,flow)
    small=g.noise(-1510,286,'Wind texture',4.18 if ocean else 6.32,2.,.53,flow)
    n=g.bump(-636,140,large.outputs['Fac'],.095 if ocean else .013,.61,g.geo.outputs['Normal'])
    n=g.bump(-302,135,small.outputs['Fac'],.021 if ocean else .011,.43,n)
    rough=g.limits(-714,738,'Water roughness',large.outputs['Fac'],.25,.75,.065,.15 if ocean else .105)
    g.bs.location=(151,642)
    g.tree.nodes.get('Material Output').location=(486,642)
    g.bind(g.bs.inputs['Normal'],n)
    g.bind(g.bs.inputs['Coat Normal'],n)
    g.bind(g.bs.inputs['Roughness'],rough)


def make(code):
    """Create one shared Blender material. The caller owns all geometry and slots."""
    if code in LAND:
        g=_Graph(code,LAND[code][0],LAND[code][-1])
        _land(g,code)
    elif code in WATER:
        g=_Graph(code,*WATER[code])
        _water(g,code)
    else:
        raise ValueError('Surface %s is outside Campus_Surfaces' % code)
    return g.mat

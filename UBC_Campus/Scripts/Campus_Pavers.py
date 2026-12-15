"""Campus paving for survey codes 12, 16, 17. Uses only images packed in v004.

Projection uses world metre coordinates and the Garden frame, so the pattern
continues over sector seams. The 600 mm grid shares its origin with Buck Fountain.
Leave the detailed physical v004 paving in place. These shaders supply the
corresponding optical relief elsewhere without modifying road geometry or UVs.
"""
from math import radians
import bpy

TOWER = (10.44009164,55.54872128,0.)
PLAZA = (12.25,-17.95,0.)
ANGLE = radians(28)
PITCH = {12:.60, 16:1.80, 17:.60}
LABEL = {12:'Connecting walks',16:'Cast concrete',17:'Pedestrian paving'}


def make(code):
    """Return a reusable material in the open v004-derived Blender file."""
    code=int(code)
    pitch=PITCH[code]
    name='Campus | %02d · %s'%(code,LABEL[code])
    hit=bpy.data.materials.get(name)
    if hit and hit.get('paving_code')==code:
        return hit
    panel=code==16
    scan='gravel_concrete_02' if panel else 'concrete_pavement_02'
    images={k:bpy.data.images[scan+' '+k] for k in ('Diffuse','Rough','nor_gl')}
    images['Sand']=bpy.data.images['sandy_gravel Diffuse']
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(.224,.214,.201,1) if panel else (.252,.241,.229,1)
    m['paving_code']=code
    m['grid_pitch_m']=pitch
    m['joint_width_m']=.006
    m['registered_origin']='Garden (12.25, -17.95) m'
    m['scan']='https://polyhaven.com/a/'+scan
    t=m.node_tree
    b=t.nodes.get('Principled BSDF')
    b.location=(2730,175)
    b.inputs['Specular IOR Level'].default_value=.294
    t.nodes.get('Material Output').location=(3080,175)

    def plug(socket,value):
        if isinstance(value,bpy.types.NodeSocket):
            t.links.new(value,socket)
        else:
            socket.default_value=value
    def add(kind,x,y,title=''):
        n=t.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        n.label=title
        return n
    def scalar(op,a,b,x,y,title=''):
        n=add('Math',x,y,title)
        n.operation=op
        plug(n.inputs[0],a)
        if b is not None:plug(n.inputs[1],b)
        return n.outputs[0]
    def vector(op,a,b,x,y,title='',c=None):
        n=add('VectorMath',x,y,title)
        n.operation=op
        plug(n.inputs[0],a)
        if b is not None:plug(n.inputs[3 if op=='SCALE' else 1],b)
        if c is not None:plug(n.inputs[2],c)
        return n.outputs[0]
    def rotate(a,theta,x,y,title):
        n=add('VectorRotate',x,y,title)
        n.rotation_type='Z_AXIS'
        plug(n.inputs['Vector'],a)
        plug(n.inputs['Angle'],theta)
        return n.outputs[0]
    def remap(a,p,q,v,w,x,y,title='',smooth=False):
        n=add('MapRange',x,y,title)
        n.clamp=True
        if smooth:n.interpolation_type='SMOOTHSTEP'
        for pin,val in zip(n.inputs,[a,p,q,v,w]):plug(pin,val)
        return n.outputs[0]
    def mix(factor,a,c,x,y,title,blend='MULTIPLY'):
        n=add('MixRGB',x,y,title)
        n.blend_type=blend
        plug(n.inputs[0],factor)
        plug(n.inputs[1],a)
        plug(n.inputs[2],c)
        return n.outputs[0]
    def image(key,uv,x,y,title):
        n=add('TexImage',x,y,title)
        n.image=images[key]
        n.extension='REPEAT'
        plug(n.inputs['Vector'],uv)
        return n.outputs[0]
    def noise(freq,detail,x,y,title):
        n=add('TexNoise',x,y,title)
        n.noise_dimensions='2D'
        plug(n.inputs['Vector'],xy)
        n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.666
        return n.outputs['Fac']

    # XYZ belongs to the untransformed campus, even for translated and rotated
    # sector parents. The inverse Garden rotation takes world east into grid X.
    geo=add('NewGeometry',-3760,165,'World metres')
    centred=vector('SUBTRACT',geo.outputs['Position'],TOWER,-3560,172,'Survey origin')
    local=rotate(centred,-ANGLE,-3360,178,'Garden axes')
    xy=vector('SUBTRACT',local,PLAZA,-3155,170,'Fountain centre')
    grid=vector('MULTIPLY',xy,(1/pitch,1/pitch,0),-2940,190,'Metric grid')
    cell=vector('FLOOR',grid,None,-2730,329,'Permanent unit ID')
    f=vector('FRACTION',grid,None,-2730,69,'Within unit')
    rnd=add('TexWhiteNoise',-2520,450,'Batch variation')
    rnd.noise_dimensions='2D'
    plug(rnd.inputs['Vector'],cell)
    if panel:
        # Continuous aggregate scan with no second set of joints. Sample a
        # different region for each slab, preserving the grain size in metres.
        uv=vector('MULTIPLY_ADD',f,(.812,.812,0),-1830,110,'Concrete panel',rnd.outputs['Color'])
    else:
        # Select ONE of the 36 units from the packed scan. Crop its full border,
        # including the photographed grout, before projecting the procedural joint.
        choose=vector('SCALE',rnd.outputs['Color'],5.9999,-2315,478)
        index=vector('FLOOR',choose,None,-2110,476,'One of 36 pieces')
        crop=vector('MULTIPLY_ADD',f,(.902,.902,0),-2315,55,'Clear scan seams',(.049,.049,0))
        pick=vector('ADD',crop,index,-1885,178)
        uv=vector('MULTIPLY',pick,(1/6,1/6,0),-1670,168,'Atlas UV')
    dif=image('Diffuse',uv,-1350,366,'Packed albedo')
    rough=image('Rough',uv,-1350,6,'Packed roughness')
    normal=image('nor_gl',uv,-1350,-380,'OpenGL normal in grid axes')
    sand=image('Sand',xy,976,2044,'Recessed joint sand')

    # Signed distance to the nearest joint, with sub-millimetre wear.
    centre=vector('SUBTRACT',f,(.5,.5,0),-2490,-630)
    absolute=vector('ABSOLUTE',centre,None,-2260,-630)
    split=add('SeparateXYZ',-2040,-635)
    plug(split.inputs[0],absolute)
    edge=scalar('MAXIMUM',split.outputs[0],split.outputs[1],-1820,-638)
    edge=scalar('SUBTRACT',.5,edge,-1618,-678)
    dist=scalar('MULTIPLY',edge,pitch,-1410,-718,'Distance to seam in metres')
    chip=noise(106.,2.7,-1890,-1040,'Exposed aggregate')
    erode=remap(chip,.23,.8,-.000615,.00062,-1395,-1012,'Irregular arris')
    dist=scalar('ADD',dist,erode,-1100,-748,'Joint profile')
    joint=remap(dist,.00231,.00369,1.,0.,-778,-412,'6 mm sand line',True)
    low=remap(dist,.002,.0038,0.,1.,-788,-717,'Bevel foot',True)
    high=remap(dist,.0064,.0086,1.,0.,-789,-1002,'Bevel crown',True)
    bevel=scalar('MULTIPLY',low,high,-557,-812,'4.5 mm chamfer')
    # Rotate the decoded normal into world axes directly. No UV-derived Blender
    # tangent basis is needed, including on sectors that have no UV attributes.
    dx=scalar('GREATER_THAN',split.outputs[0],split.outputs[1],-1943,-1470)
    dy=scalar('SUBTRACT',1.,dx,-1676,-1620)
    axis=add('CombineXYZ',-1424,-1481,'Nearest seam axis')
    plug(axis.inputs[0],dx)
    plug(axis.inputs[1],dy)
    sign=vector('MULTIPLY',centre,axis.outputs[0],-1170,-1494)
    slope=scalar('MULTIPLY',bevel,1.51,-298,-1198,'Bevel gradient')
    normal_edge=vector('SCALE',sign,slope,-54,-1265)
    normal_flat=vector('MULTIPLY_ADD',normal,(1.39,1.39,0),-75,-547,'Decode scan',(-.695,-.695,0))
    perturb=vector('ADD',normal_flat,normal_edge,295,-901)
    world=rotate(perturb,ANGLE,555,-928,'Grid to world')
    orientation=vector('ADD',geo.outputs['Normal'],world,756,-954)
    orientation=vector('NORMALIZE',orientation,None,949,-949)
    bump=add('Bump',1638,-924,'Fine stone grain')
    plug(bump.inputs['Normal'],orientation)
    plug(bump.inputs['Height'],chip)
    bump.inputs['Strength'].default_value=.24
    bump.inputs['Distance'].default_value=.00092
    plug(b.inputs['Normal'],bump.outputs[0])

    # Match the physical units with broad rain marks, darkened edges and
    # subtle changes of aggregate tone. Verge is supplied on corner floats.
    stain=noise(.59,5.2,-1572,1792,'Uneven drying')
    lime=noise(7.34,4.8,-1552,1310,'Mineral mottling')
    value=remap(rnd.outputs['Value'],.01,.99,.928 if panel else .891,1.081 if panel else 1.11,
                -1311,806,'Unit tint')
    rgb=(1.035,1.113,1.28,1) if panel else (1.07,1.135,1.266,1)
    color=mix(1.,dif,rgb,-934,295,'Local aggregate')
    color=mix(1.,color,value,-703,298,'Batch')
    cloud=remap(stain,.29,.73,.783,1.135,-1201,1749,'Rain exposure')
    haze=remap(lime,.315,.71,.89,1.081,-1179,1273,'Lime bloom')
    color=mix(1.,color,cloud,-485,301,'Weathering')
    color=mix(1.,color,haze,-277,306,'Mineral deposits')
    dirt=remap(dist,.005,.0255,1.,0.,-295,739,'Moisture held in joints',True)
    sediment=remap(lime,.251,.805,.082,.414,-530,1180,'Soil and sand')
    mud=scalar('MULTIPLY',dirt,sediment,-11,781)
    color=mix(mud,color,(.357,.281,.24,1),228,349,'Weathered edges')
    color=mix(bevel,color,(1.125,1.103,1.073,1),460,331,'Worn arris')
    verge=add('Attribute',65,1510,'Planted verge')
    verge.attribute_name='Verge'
    runoff=remap(lime,.31,.67,.07,.865,77,1119,'Runoff')
    mask=scalar('MULTIPLY',verge.outputs['Fac'],runoff,500,1378,'Verge staining')
    color=mix(mask,color,(.48,.41,.27,1),782,353,'Soil at verge')
    fill=mix(1.,sand,(.302,.284,.267,1),1314,1610,'Dark sand')
    color=mix(joint,color,fill,1988,428,'Joint fill','MIX')
    plug(b.inputs['Base Color'],color)
    finish=remap(rough,.14,.926,.53,.927,574,-135,'Dry concrete')
    damp=remap(stain,.31,.7,.84,1.028,805,-295,'Wet patches')
    finish=scalar('MULTIPLY',finish,damp,1167,-210,'Reflectance')
    finish=remap(finish,.31,.97,.43,.925,1433,-209,'Surface roughness')
    plug(b.inputs['Roughness'],mix(joint,finish,(.905,.905,.905,1),2015,-123,'Dry sand','MIX'))
    return m

"""Lower Mall and the shaded Ponderosa end of Agricultural Road."""
from functools import lru_cache
from math import cos, pi, sin
from random import Random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
from Maquette import Form
import Garden_Materials as gm
from StreetStudies_AgriculturalWest import SCANS as WEST

MODULE = 'LowerAgricultural'
VIEWS = ['LowerCrossing','PonderosaWalk']
PIVOT = (-341.,-101.,79.)
SCANS = dict(WEST)
SCANS['Lower | Walk asphalt'] = ('Architecture/gravel_concrete_02_base.jpg',[.499,.461,.428])
SCANS['Lower | Resurfaced'] = ('Architecture/gravel_concrete_02_base.jpg',[.226,.226,.237])


def build(scene):
    col = group(scene,'178 | Agricultural Road · Lower Mall',MODULE)
    col['reference'] = 'UBCV 146, 149, 197, 607, 649. Routes 1884, 6305, 6344–6347.'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    rng = Random(6305)
    stats = dict(cameras=VIEWS,asphalt_m2=0.,lamps=[],boulders=[],drains=0)

    @lru_cache(maxsize=18000)
    def hit(x,y):
        return tin.hit(*(world@Vector((x,y,0))).xy)

    def z(x,y):
        return hit(x,y)[0]

    def use(k,w=1.):
        gm.materials[k] = bpy.data.materials[k]
        gm.meters[k] = w
        return k

    def put(name,f,edge=0.):
        ob = gm.asset(col,'Lower | '+name,f,edge,PIVOT)
        ob.parent = frame
        if edge:
            ob.modifiers[0].segments = 1
        return ob

    def block(name,centre,size,angle=0.):
        ob = bpy.data.objects.new('Lower | '+name,None)
        col.objects.link(ob)
        ob.parent = frame
        ob.location = centre
        ob.empty_display_size = .043
        ob.rotation_euler.z = angle
        ob['collider'] = 'box'
        ob['size_m'] = size

    def aggregate(key):
        mat = bpy.data.materials['Garden | Grit'].copy()
        mat.name = key
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*SCANS[key][1],1.)
        return use(key,1.694)

    asphalt = aggregate('Lower | Walk asphalt')
    patch = aggregate('Lower | Resurfaced')
    pale = use('Science | Pale aggregate',1.787)
    zinc = use('Science | Galvanized tube')
    iron = use('Science | Iron')
    graphite = use('Street | Graphite')
    alloy = use('Garden | Aluminium')
    stone = use('Garden | Coping',1.82)
    black = use('Garden | Carbon')
    opal = use('Southern | Opal globe')
    navy = use('Southern | Porcelain blue')
    white = use('Southern | Ivory enamel')
    blue = use('Agricultural | Tower blue')
    red = use('Agricultural | Utility red')
    yellow = use('Agricultural | Ochre cap')
    amber = use('Bosque | Faded road stripe')
    bronze = use('Agricultural | Oxidised drain')
    lime = use('West crossing | Crossing sign')
    umber = use('West crossing | Lower blades')
    worn = use('West crossing | Worn lines')

    # Clip the actual hardscape triangles to the walk. The eastern landing
    # begins at x = -293.25. Avoid new faces on the grass, ramp and stairs.
    ground = Form()
    dg = bpy.context.evaluated_depsgraph_get()
    def clip(poly,axis,edge,sign):
        output = []
        for a,b in zip(poly,poly[1:]+poly[:1]):
            da,db = sign*(a[axis]-edge),sign*(b[axis]-edge)
            if da>=0:
                output.append(a)
            if da*db<0:
                output.append(a+(b-a)*(da/(da-db)))
        return output
    for sector in ('SEC_003_012','SEC_004_012'):
        ob = next(o for o in scene.objects if o.get('sector_id')==sector).evaluated_get(dg)
        me = ob.data
        xyz = np.empty((len(me.vertices),3),'f')
        me.vertices.foreach_get('co',xyz.ravel())
        T = np.asarray(world.inverted()@ob.matrix_world)
        xyz = xyz@T[:3,:3].T+T[:3,3]
        me.calc_loop_triangles()
        idx = np.empty((len(me.loop_triangles),3),'i')
        me.loop_triangles.foreach_get('vertices',idx.ravel())
        tri = xyz[idx]
        lo,hi = tri.min(1),tri.max(1)
        for i in np.nonzero((hi[:,0]>-374.967)&(lo[:,0]<-293.255)&
                            (hi[:,1]>-103.496)&(lo[:,1]<-98.117))[0]:
            face = me.loop_triangles[int(i)]
            index = me.polygons[face.polygon_index].material_index
            if me.materials[index].get('surface_index')!=17:
                continue
            polygon = list(tri[i])
            for axis,bound,side in ((0,-374.967,1),(0,-293.255,-1),(1,-103.496,1),(1,-98.117,-1)):
                polygon = clip(polygon,axis,bound,side)
            for a,b,c in zip(polygon,polygon[1:],polygon[2:]):
                area = .5*float(np.cross(b-a,c-a)[2])
                if area<.000001:
                    continue
                ground.add([(u,v,w+.0041) for u,v,w in (a,b,c)],[(0,1,2)],asphalt)
                stats['asphalt_m2'] += area
    put('Ponderosa continuous path',ground)

    # Lower Mall has two transverse bars, two teeth on each approach and
    # a yellow centre line interrupted at the pedestrian opening.
    road,concrete,drains = Form(),Form(),Form()
    def stripe(x0,x1,y0,y1,k,t):
        pts = ((x0,y0),(x1,y0),(x1,y1),(x0,y1))
        road.add([(*p,z(*p)+t) for p in pts],[(0,1,2,3)],k)
    for side in (-1,1):
        y = -101.188+1.721*side
        for j in range(72):
            x = -382.154+j*.099
            v = rng.uniform(.079,.102)
            if rng.random()<.078:
                v *= .55
            stripe(x,x+.099,y-v,y+.099,white if rng.random()<.631 else worn,.006)
        for x in ((-381.179,-379.667) if side>0 else (-377.616,-376.119)):
            start = y+.349*side
            for j in range(11):
                a,b = start+j*.151*side,start+(j+1)*.151*side
                w,W = .013+j*.033,.013+(j+1)*.033
                p = ((x-w,a),(x+w,a),(x+W,b),(x-W,b))
                if rng.random()>.074:
                    road.add([(*q,z(*q)+.006) for q in p],
                             [(0,1,2,3) if side>0 else (3,2,1,0)],worn if j%4 else white)
        for j in range(56):
            a = y+side*(.343+j*.371)
            b = a+.371*side
            x = -378.586-.0008*(a+101.)
            r = rng.uniform(.038,.049)
            stripe(x-r,x+r,min(a,b),max(a,b),amber if j%4 else yellow,.007)
    # The dark square patch sits north of the crossing. A second repair
    # follows the transverse cut on the driveway side.
    for i in range(7):
        for j in range(6):
            x,y = -377.926+i*.389,-93.431+j*.328
            stripe(x,x+.389,y,y+.328,patch,.003)
    for j in range(17):
        x = -382.114+j*.413
        stripe(x,x+.413,-117.672,-117.249,patch,.003)
    for x,y0,y1 in ((-374.931,-121.9,-103.205),(-374.931,-98.128,-80.33),
                    (-382.264,-105.74,-102.889),(-382.264,-99.413,-95.868)):
        n = round((y1-y0)/1.46)
        for j in range(n):
            y = y0+(j+.5)*(y1-y0)/n
            concrete.box((x,y,z(x,y)-.045),(.138,(y1-y0)/n-.006,.263),
                         stone if j%4 else pale)
    for j in range(7):
        y = -105.747+(j+.5)*1.407
        for i in range(4):
            x = -385.161+(i+.5)*.73
            pts = ((x-.363,y-.701),(x+.363,y-.701),(x+.363,y+.701),(x-.363,y+.701))
            concrete.add([(*p,z(*p)+.009) for p in pts],[(0,1,2,3)],pale)
    for x,y,s in ((-375.219,-104.962,1),(-381.986,-105.246,-1)):
        h = z(x,y)
        drains.box((x,y,h-.014),(.398,.544,.037),black)
        drains.box((x+s*.166,y,h+.036),(.059,.543,.09),bronze)
        for j in range(7):
            for k in range(5):
                def rib(a):
                    return (x+s*(a*.067-.189),y-.227+j*.069+.035*sin(a*.614),h+.011)
                drains.stem(rib(k),rib(k+1),.011,.011,bronze,6)
        stats['drains'] += 1
    put('Worn lines and asphalt repair',road)
    put('Curbs and west sidewalk',concrete)
    put('Fan grates',drains)

    # Rounded granite boulders protect the two grass corners. Local erosion
    # and split stone colouring break the regularity of the source locations.
    rocks,soil = Form(),Form()
    for x,y,w,d,h in ((-371.761,-97.958,.833,.449,.387),(-358.47,-98.02,.781,.48,.406),
                      (-356.682,-98.19,.626,.421,.344),(-336.29,-98.105,.692,.381,.381),
                      (-333.919,-102.294,.806,.442,.374),(-332.373,-102.38,.743,.438,.311),
                      (-330.076,-97.378,.602,.462,.344),(-327.637,-102.593,.549,.441,.306),
                      (-298.052,-99.989,.569,.346,.233),(-296.814,-100.108,.421,.336,.256),
                      (-295.167,-100.194,.594,.382,.294)):
        H = z(x,y)
        offset = len(rocks.v)
        rocks.crown((x,y,H+.046),(w,d,h),rng.choice((stone,stone,pale,asphalt)),rng,3)
        for p in rocks.v[offset:]:
            p.z = min(p.z,H+.961*h+.069*(p.x-x))
            p.x += (p.z-H)*.217
        block('Stone', (x,y,H+.144*h),(1.556*w,1.493*d,1.139*h))
        stats['boulders'].append([x,y])
    ob = put('Glacial erratics',rocks)
    for polygon in ob.data.polygons:
        polygon.use_smooth = True
    for j in range(720):
        x = rng.uniform(-372.398,-296.961)
        y = ((-98.715 if x< -334 else -100.251-(x+299.58)*.0575)
             if j%2 else (-102.325 if x< -334 else -103.156-(x+302.452)*.057))
        y += rng.uniform(-.184,.142)
        H,k,n = hit(x,y)
        if k not in (5,6,17) or n<.91:
            continue
        r = rng.uniform(.009,.039)
        soil.crown((x,y,H+.003),(r,.754*r,.263*r),rng.choice((asphalt,bronze,stone)),rng,1)
    put('Loose gravel at the edges',soil)

    poles,globes,signs,words = Form(),Form(),Form(),Form()
    for x,y in ((-374.214,-97.148),(-374.168,-105.647),(-385.327,-117.705),
                (-352.893,-97.853),(-348.488,-90.71),(-335.667,-96.218),
                (-324.11,-98.329),(-302.816,-99.436)):
        h = z(x,y)
        stats['lamps'].append([x,y])
        for a,b,r,R in ((-.087,.057,.179,.169),(.057,.113,.15,.109),(.113,.708,.112,.084),
                        (.708,.746,.104,.098),(.746,3.689,.067,.045),(3.689,3.788,.071,.119)):
            poles.stem((x,y,h+a),(x,y,h+b),r,R,graphite,17)
        for j in range(11):
            a,b = -1.441+j*.262,-1.441+(j+1)*.262
            globes.stem((x,y,h+3.934+.184*sin(a)),(x,y,h+3.934+.184*sin(b)),
                         .184*cos(a),.184*cos(b),opal,17)
        poles.stem((x,y,h+3.922),(x,y,h+3.948),.197,.197,graphite,18)
        block('Walk lamp',(x,y,h+1.963),(.182,.182,3.926))
    for x,y,side in ((-374.561,-98.407,-1),(-374.531,-103.616,1)):
        h = z(x,y)
        for a,b,r,k in ((-.044,.066,.108,iron),(.066,.636,.084,graphite),
                        (.636,.886,.085,lime),(.886,.923,.088,iron)):
            poles.stem((x,y,h+a),(x,y,h+b),r,r,k,17)
        for s in (side,-side):
            Y = y+.086*s
            for a,b,c,d in ((0.,.75,-.05,.681),(0.,.75,.042,.681),(0.,.75,.008,.816),
                            (.008,.816,-.049,.78),(.008,.816,.047,.78)):
                signs.stem((x+a,Y,h+b),(x+c,Y,h+d),.009,.009,black,6)
            signs.stem((x+.009,Y,h+.838),(x+.009,Y+.004*s,h+.838),.015,.015,black,10)
        block('Pedestrian marker',(x,y,h+.459),(.173,.173,.918))
    def letters(text,p,w,angle):
        font = bpy.data.curves.new('Lower Mall sign','FONT')
        font.body = text
        font.align_x = font.align_y = 'CENTER'
        font.extrude = .012
        font.resolution_u = 3
        ob = bpy.data.objects.new('Street type source',font)
        col.objects.link(ob)
        try:
            mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            scale = w/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
            R = Matrix.Rotation(angle,3,'Z')@Matrix.Rotation(pi*.5,3,'X')
            words.add([Vector(p)+R@(v.co*scale) for v in mesh.vertices],
                      [tuple(f.vertices) for f in mesh.loop_triangles if f.area>1.e-8],white)
            bpy.data.meshes.remove(mesh)
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(font)
    x,y = stats['lamps'][0]
    for text,w,a in (('Agricultural Rd.',1.371,0.),('Lower Mall',1.106,pi*.5)):
        R = Matrix.Rotation(a,3,'Z')
        p = Vector((x,y,z(x,y)+2.773))+R@Vector((w*.5+.072,0,0))
        signs.box(p,(w,.031,.171),navy,R)
        signs.box(p-Vector((0,0,.161)),(w,.029,.144),umber,R)
        for s in (-1,1):
            letters(text,p+R@Vector((0,s*.019,0)),w*.801,a+(pi if s>0 else 0))

    # Help tower 5 is visible at the northeast corner opposite the cut.
    tower = Form()
    x,y = -373.361,-98.041
    h = z(x,y)
    for a,b,r,R,k in ((-.063,.053,.218,.213,stone),(.053,1.927,.163,.165,blue),
                      (1.927,2.156,.166,.163,navy),(2.156,2.371,.167,.166,blue),
                      (2.371,2.478,.157,.148,opal),(2.478,2.513,.151,.136,zinc)):
        tower.stem((x,y,h+a),(x,y,h+b),r,R,k,24)
    tower.box((x-.151,y,h+.998),(.052,.209,.343),zinc)
    tower.box((x-.152,y,h+1.323),(.05,.221,.218),navy)
    letters('5',(x-.181,y,h+1.323),.109,-pi*.5)
    tower.stem((x-.179,y,h+.937),(x-.197,y,h+.937),.038,.038,red,14)
    tower.stem((x+.103,y,h+2.443),(x+.103,y,h+3.326),.017,.017,blue,9)
    for i in range(12):
        def arc(j):
            t = j*pi/12
            return x-.096+.199*cos(t),y,h+3.326+.199*sin(t)
        tower.stem(arc(i),arc(i+1),.017,.017,blue,9)
    tower.stem((x-.295,y,h+3.278),(x-.295,y,h+3.326),.132,.058,alloy,17)
    tower.stem((x-.295,y,h+3.246),(x-.295,y,h+3.278),.086,.132,iron,17)
    block('Help point',(x,y,h+1.248),(.343,.343,2.496))
    x,y = -383.176,-118.504
    h = z(x,y)
    for a,b,r,R,k in ((-.068,.215,.097,.094,iron),(.215,.719,.11,.112,red),
                      (.719,.768,.142,.141,red),(.768,.872,.135,.059,yellow),(.872,.916,.04,.04,yellow)):
        tower.stem((x,y,h+a),(x,y,h+b),r,R,k,17)
    for s in (-1,1):
        tower.stem((x+s*.077,y,h+.614),(x+s*.206,y,h+.614),.061,.067,red,12)
    block('Hydrant',(x,y,h+.459),(.414,.284,.918))
    put('Assistance and lawn hydrant',tower)
    put('Path standards and bollards',poles)
    put('Opal lanterns',globes)
    put('Direction blades and symbols',signs)
    put('Street names and tower number',words)
    for name,eye,target,off,lens in (
            ('LowerCrossing',(-383.81,-101.593),(-373.361,-98.041),1.198,22.6),
            ('PonderosaWalk',(-332.943,-101.274),(-352.893,-97.853),1.381,24.1)):
        camera(col,name,(*eye,z(*eye)+1.64),(*target,z(*target)+off),lens).parent = frame
    bpy.context.view_layer.update()
    stats['asphalt_m2'] = round(stats['asphalt_m2'],3)
    stats['meshes'] = sum(ob.type=='MESH' for ob in col.objects)
    stats['colliders'] = sum('collider' in ob for ob in col.objects)
    return stats

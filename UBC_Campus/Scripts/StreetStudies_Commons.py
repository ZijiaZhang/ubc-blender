"""South end of University Commons. Garden frame, metres.

See Documentation/Research/StreetStudies_Commons.md for camera positions,
site evidence and the interface to the University Boulevard terraces.
"""
from functools import lru_cache
from math import sin, cos, tau, pi, sqrt
from random import Random

import bpy
from mathutils import Matrix, Vector
from Campus_Access import camera, Grade, group
import Garden_Materials as gm
from Maquette import Form
from StreetStudies_Piper import SCANS as SOURCE

MODULE = 'CommonsSouth'
VIEWS = ['CommonsStage','MallCrossing']
PIVOT = (117.,-275.,86.45)
SCANS = dict(SOURCE)
SAND = ((1.238,1.172,1.117),(1.179,1.094,1.009),(1.096,1.014,.917),(.982,.889,.801))
for i,tint in enumerate(SAND):
    SCANS['Commons | Buff '+str(i)] = ('Architecture/gravel_concrete_02_base.jpg',list(tint))


def build(scene):
    col = group(scene,'126 | East Mall · South end of University Commons',MODULE)
    col['reference'] = 'UBCV 692, 2578, 2657, 6217, 6406, 6409, 6410, 6411, 6412, 6520'
    frame = scene.objects['EPSG 32610 · Garden frame']
    m = frame.matrix_world.copy()
    tin = Grade(scene)
    rng = Random(6411)
    stats = dict(cameras=VIEWS,units=0,area_m2=0.,deck_boards=0,lights=[],covers=[],
                 trench_m=46.544,stage_height_m=87.198)

    @lru_cache(maxsize=133000)
    def hit(x,y):
        return tin.hit(*(m@Vector((x,y,0))).xy)

    def z(x,y):
        return hit(x,y)[0]

    def use(k,w=1.):
        gm.materials[k] = bpy.data.materials[k]
        gm.meters[k] = w
        return k

    def finish(name,rgb,r=.64,metal=0.):
        k = 'Commons | '+name
        gm.basic(k,rgb,r,metal,k)
        return k

    def asset(name,form,edge=0.):
        ob = gm.asset(col,'Commons | '+name,form,edge,PIVOT)
        ob.parent = frame
        if edge:
            ob.modifiers[0].segments = 1
        return ob

    def block(name,centre,size,theta=0.):
        ob = bpy.data.objects.new('Commons | '+name,None)
        ob.parent = frame
        col.objects.link(ob)
        ob.location = centre
        ob.rotation_euler.z = theta
        ob.empty_display_size = .047
        ob['collider'] = 'box'
        ob['size_m'] = size

    zinc = use('Science | Galvanized tube')
    graphite = use('Street | Graphite')
    iron = use('Science | Iron')
    joint = use('Garden | Joint')
    alloy = use('Garden | Aluminium')
    slab = use('Garden | Coping',1.82)
    pale = use('Science | Pale aggregate',1.787)
    silver = use('Science | Silvered slat',2.35)
    wood = use('Science | Aged seat',1.98)
    cedar = use('Piper | Bleached cedar',2.35)
    navy = use('Southern | Porcelain blue')
    blue = use('Southern | Glacial blue')
    white = use('Southern | Ivory enamel')
    opal = use('Southern | Opal globe')
    black = use('Garden | Carbon')
    bronze = finish('Weathering steel',(.089,.058,.047),.38,.489)
    orange = finish('Direction strip',(.336,.087,.031),.47,.16)
    metal = finish('Pressed aluminium',(.331,.32,.291),.412,.76)
    base = [use('Southern | Aggregate '+str(i),1.63+.043*i) for i in range(5)]
    sand = []
    for i,tint in enumerate(SAND):
        mat = bpy.data.materials['Garden | Grit'].copy()
        mat.name = 'Commons | Buff '+str(i)
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and
                    n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*tint,1.)
        sand.append(use(mat.name,1.81+i*.082))

    # The deck is just beyond the water feature's eastern edge, above the
    # continuous support surface added by StepPool. The plaque information
    # was illegible at the available panorama resolution.
    deck,edge,plate = Form(),Form(),Form()
    x0,x1,y0,y1 = 91.909,97.054,-286.184,-274.046
    h = stats['stage_height_m']
    cx,cy = (x0+x1)*.5,(y0+y1)*.5
    w,d = x1-x0,y1-y0
    deck.box((cx,cy,h-.37),(w-.131,d-.129,.632),joint)
    deck.box((cx,cy,h-.069),(w-.017,d-.015,.073),wood)
    for i in range(47):
        x = x0+w*(i+.5)/47
        cut = cy-1.362+(i%3)*1.367
        for lo,hi in ((y0,cut),(cut,y1)):
            deck.box((x,.5*(lo+hi),h-.018),(w/47-.004,hi-lo-.005,.036),
                     rng.choice((cedar,cedar,cedar,cedar,silver)),None)
            stats['deck_boards'] += 1
        for y in (y0+.083,y1-.083,cut-.067,cut+.067):
            edge.stem((x,y,h-.004),(x,y,h+.002),.004,.004,bronze,7)
    for j in range(3):
        zz = h-.066-j*.062
        for x in (x0,x1):
            deck.box((x,cy,zz),(.031,d,.058),silver if j==1 else cedar)
        for y in (y0,y1):
            deck.box((cx,y,zz),(w-.024,.034,.058),silver if j==0 else cedar)
    for i in range(18):
        y = y0+d*(i+.5)/18
        edge.box((x1-.091,y,h+.005),(.223,.019,.011),metal)
    for i in range(8):
        x = x0+w*(i+.5)/8
        for y in (y0+.093,y1-.093):
            edge.box((x,y,h+.006),(.018,.219,.012),zinc)
    block('East timber stage',(cx,cy,h-.317),(w,d,.634))
    asset('East timber stage boards',deck,.0018)
    asset('Counterbores and edge clips',edge)

    # Folded interpretive plaque, face angled upwards to the east.
    x,y = 96.752,-281.713
    plate.box((x,y,h+.046),(.323,.824,.093),metal)
    tilt = Matrix.Rotation(.918,3,'Y')
    plate.box((x,y,h+.242),(.458,.826,.032),metal,tilt)
    for s in (-1,1):
        yy = y+s*.395
        plate.add([(x-.141,yy,h+.082),(x-.141,yy,h+.418),(x+.132,yy,h+.076)],
                  [(0,1,2)],metal)
        for u in (-.197,.197):
            p = Vector((x,y,h+.242))+tilt@Vector((u,s*.372,.014))
            plate.stem(p,p+tilt@Vector((0,0,.004)),.005,.005,iron,8)
    block('Stage plaque',(x,y,h+.202),(.312,.82,.426))
    asset('Interpretive plaque',plate)

    # The left band follows the StepPool pavers. Use longer warm-toned
    # concrete units across the open square. Preserve the access band to
    # BOOK at the south and the separate ALUM flags in the east.
    lane,plaza,drain = Form(),Form(),Form()
    south,north = -298.044,-251.5
    slot = 121.583
    def flag(f,x0,x1,y0,y1,k):
        samples = [(x0+.005,y0+.005),(x1-.005,y0+.005),
                   (x1-.005,y1-.005),(x0+.005,y1-.005)]
        levels = [hit(x,y) for x,y in samples]
        if any(i!=17 or nz<.945 for _,i,nz in levels):
            return
        if abs(sum(v[0] for v in levels)*.25-z(.5*(x0+x1),.5*(y0+y1)))>.008:
            return
        offset = rng.uniform(.011,.013)
        top = [(x,y,zz[0]+offset) for (x,y),zz in zip(samples,levels)]
        sk = [(x+.003*a,y+.003*b,H-.0048) for (x,y,H),(a,b) in
              zip(top,((-1,-1),(1,-1),(1,1),(-1,1)))]
        f.add(top+sk,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
        stats['units'] += 1
        stats['area_m2'] += (x1-x0)*(y1-y0)

    for x0,x1,light in ((101.5,105.727,False),(105.727,slot-.087,True),
                        (slot+.087,132.744,True)):
        n = round((north-south)/(.163 if light else .253))
        for i in range(n):
            y = south+(north-south)*i/n
            v = south+(north-south)*(i+1)/n
            x = x0
            while x<x1-.001:
                pitch = .493 if light else rng.choice((.335,.452,.61,.61,.77))
                if x==x0:
                    pitch *= .513 if i%2 else 1.
                b = x+pitch
                if x1-b<.159:
                    b = x1
                tone = rng.random()+.063*cos(3.22*y+.642*x)+.054*sin(1.011*x-.718*y)
                if light:
                    if 0.<abs(x-slot)<.489:
                        tone += .119
                    k = 0 if tone<.385 else 1 if tone<.869 else 2 if tone<1.006 else 3
                    flag(plaza,x,b,y,v,sand[k])
                else:
                    k = 0 if tone<.25 else 1 if tone<.687 else 2 if tone<.932 else 3 if tone<1.013 else 4
                    flag(lane,x,b,y,v,base[k])
                x = b
    asset('East Mall pedestrian band',lane)
    asset('University Commons field',plaza)
    stats['area_m2'] = round(stats['area_m2'],3)

    # The long north-south trench drain appears in the grading plan. A
    # narrow, dark metal throat is visible between pale precast returns.
    for j in range(50):
        a = south+(north-south)*j/50
        b = south+(north-south)*(j+1)/50
        for l,r,t,k in ((-.083,-.039,.015,slab),(.039,.083,.015,slab),
                        (-.039,.039,.007,black),(-.038,-.031,.016,zinc),(.031,.038,.016,zinc)):
            drain.add([(x,y,z(x,y)+t) for x,y in
                       ((slot+l,a+.002),(slot+r,a+.002),(slot+r,b-.002),(slot+l,b-.002))],
                      [(0,1,2,3)],k)
        for i in range(18):
            y = a+(i+.5)*(b-a)/18
            drain.box((slot,y,z(slot,y)+.011),(.06,.01,.006),iron)
    asset('Trench drain and shoulders',drain)

    # Recessed inspection covers. Align each face with the local gradient.
    cover = Form()
    for x,y,r in ((107.68,-276.625,.314),(113.748,-277.33,.31),(122.632,-268.301,.384),
                  (126.373,-272.328,.252),(124.619,-280.137,.342),(105.321,-266.72,.22),
                  (110.219,-265.138,.18),(126.48,-290.829,.304),(120.427,-288.241,.241)):
        p = Vector((x,y,z(x,y)))
        n = Vector(((z(x-.25,y)-z(x+.25,y))*2,(z(x,y-.25)-z(x,y+.25))*2,1.)).normalized()
        basis = n.to_track_quat('Z','Y').to_matrix()
        for h,H,w,k in ((-.026,.017,1.,iron),(.017,.019,.939,joint),
                        (.019,.021,.906,bronze),(.021,.023,.867,iron)):
            cover.stem(p+n*h,p+n*H,w*r,w*r,k,32)
        for i in range(-5,6):
            v = r*.133*i
            w = 2*sqrt((.749*r)**2-v*v)
            cover.box(p+basis@Vector((0,v,.024)),(w,.013,.004),bronze,basis)
        for s in (-1,1):
            q = p+basis@Vector((s*r*.815,0.,.022))
            cover.stem(q,q+n*.003,.017,.017,joint,9)
        stats['covers'].append([x,y,r])
    asset('Weathered inspection covers',cover)

    # The high masts form a pair east of the terrace, each with staggered
    # arms and independently aimed projector heads. A second pair of
    # shorter lights carries the street and campus direction signs.
    poles,fixtures,banners,labels = [Form() for _ in range(4)]
    for i,(x,y,height) in enumerate(((113.346,-267.229,15.61),(113.382,-292.443,15.61),
                                     (98.952,-267.31,6.47),(98.845,-292.67,6.47))):
        h = z(x,y)
        r = .197 if i<2 else .101
        s = 1 if i%2 else -1
        for a,b,u,v,k in ((-.131,.051,1.66,1.66,slab),(.051,.109,1.461,1.461,graphite),
                          (.109,.751,1.069,1.04,graphite),(.751,height,1.04,.572,graphite),
                          (height,height+.054,.61,.427,iron)):
            poles.stem((x,y,h+a),(x,y,h+b),r*u,r*v,k,18)
        for j in range(8):
            a = j*tau/8
            u,v = x+1.243*r*cos(a),y+1.243*r*sin(a)
            poles.stem((u,v,h+.108),(u,v,h+.139),.017,.017,alloy,6)
        block('Light standard',(x,y,h+.5*height),(2*r,2*r,height))
        stats['lights'].append([x,y,height])
        if i<2:
            for j in range(6):
                a = .412+2.39996*j
                u,v = cos(a),sin(a)
                Z = h+height-.467-.639*j
                fixtures.stem((x,y,Z),(x+u*.586,y+v*.586,Z+.082),.057,.047,graphite,10)
                fixtures.stem((x,y,Z-.132),(x,y,Z+.132),.145,.145,iron,14)
                rot = Matrix.Rotation(a,3,'Z')@Matrix.Rotation(-.815,3,'Y')
                p = Vector((x+u*.59,y+v*.59,Z))
                fixtures.box(p,(.57,.495,.176),zinc,rot)
                fixtures.box(p+rot@Vector((0,0,-.088)),(.528,.461,.037),iron,rot)
                fixtures.box(p+rot@Vector((0,0,-.107)),(.465,.419,.007),opal,rot)
                for k in range(5):
                    fixtures.box(p+rot@Vector((k*.091-.182,0,.099)),(.019,.448,.029),graphite,rot)
        else:
            fixtures.stem((x,y,h+5.819),(x,y+s*1.173,h+5.819),.035,.047,iron,10)
            for a,b,u,v,k in ((5.613,5.678,.11,.277,opal),(5.678,5.792,.302,.092,graphite)):
                fixtures.stem((x,y+s*1.173,h+a),(x,y+s*1.173,h+b),u,v,k,16)
            for alt in (3.217,4.778):
                fixtures.stem((x,y,h+alt),(x-.711,y,h+alt),.017,.017,graphite,8)
            for j in range(16):
                def point(a,k):
                    return x-.675+.573*k,y+.033*sin(pi*a/16)*cos(k+.27*a),h+3.241+a*.095
                banners.add([point(j,0),point(j,1),point(j+1,1),point(j+1,0)],[(0,1,2,3)],navy)
    asset('Tapered plaza lights',poles)
    asset('Projectors and housings',fixtures,.002)

    def inscription(body,c,width,angle,key):
        font = bpy.data.curves.new('Mall sign lettering','FONT')
        font.body = body
        font.align_x = font.align_y = 'CENTER'
        font.resolution_u = 3
        font.extrude = .016
        ob = bpy.data.objects.new('Temporary text',font)
        col.objects.link(ob)
        try:
            mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            scale = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
            rot = Matrix.Rotation(angle,3,'Z')@Matrix.Rotation(pi*.5,3,'X')
            labels.add([Vector(c)+rot@(v.co*scale) for v in mesh.vertices],
                       [tuple(f.vertices) for f in mesh.loop_triangles if f.area>1.e-8],key)
            bpy.data.meshes.remove(mesh)
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(font)

    x,y,_ = stats['lights'][2]
    h = z(x,y)
    for text,angle,length in (('University Blvd',0.,1.193),('East Mall',pi/2,.938)):
        rot = Matrix.Rotation(angle,3,'Z')
        def q(u,v,w):
            return Vector((x,y,h))+rot@Vector((u,v,w))
        d = -length*.5-.064 if angle==0. else length*.5+.061
        banners.box(q(d,0.,2.939),(length,.038,.174),navy,rot)
        banners.box(q(d,0.,2.797),(length,.031,.092),orange,rot)
        for side in (-1,1):
            inscription(text,q(d,side*.024,2.939),length*.843,angle+(pi if side>0 else 0),white)
    # Fixed directory by the north-west corner. Printed map and amenity
    # labels are too small to identify from the street photograph.
    x,y = 98.026,-267.251
    h = z(x,y)
    banners.box((x,y,h+1.17),(.154,.765,2.37),navy)
    banners.box((x,y,h+.116),(.18,.809,.265),zinc)
    banners.box((x,y,h+2.327),(.163,.778,.092),blue)
    for dy in (-.399,.399):
        banners.box((x,y+dy,h+1.175),(.172,.033,2.38),alloy)
    for side in (-1,1):
        banners.box((x+side*.084,y,h+1.079),(.016,.649,.823),white)
    inscription('UBC',(x+.088,y,h+2.13),.277,pi/2,white)
    block('Campus directory',(x,y,h+1.174),(.173,.822,2.386))
    asset('Banners and street blades',banners)
    asset('Street names',labels)
    for name,eye,aim,lens in (
            ('CommonsStage',(105.278,-277.769),(96.752,-281.713,87.438),22.4),
            ('MallCrossing',(109.462,-275.99),(98.952,-267.31,89.286),24.6)):
        assert name not in scene.objects
        camera(col,name,(*eye,z(*eye)+1.64),aim,lens).parent = frame
    bpy.context.view_layer.update()
    stats['meshes'] = sum(ob.type=='MESH' for ob in col.objects)
    stats['colliders'] = sum('collider' in ob for ob in col.objects)
    return stats

"""Pedestrian corridor along Agricultural Road, Main Mall to East Mall.

The Hennings crossing and southern Learners' Walk are preserved. Site
evidence is in Documentation/Research/StreetStudies_Agricultural.md.
"""
from functools import lru_cache
from math import atan2, cos, pi, sin, tau
from random import Random

import bpy
from mathutils import Matrix, Vector
from Campus_Access import camera, Grade, group
from Maquette import Form
import Garden_Materials as gm
from StreetStudies_Commons import SCANS as SOUTH

MODULE = 'AgriculturalWalk'
VIEWS = ['AgriculturalGate','GardenCrossing']
PIVOT = (11.,-98.5,88.)
SCANS = dict(SOUTH)

# Campus building footprints simplified to 4.75 m and rounded to metres
# for the direction panel. Source extent [-214, 176] x [-275, 148].
DIRECTORY = (
    ((92,-216),(15,-227),(18,-246),(58,-246),(93,-232)),
    ((-140,14),(-140,-53),(-121,-53),(-118,-12),(-124,17)),
    ((92,103),(92,126),(59,126),(55,110),(58,103)),
    ((134,135),(134,112),(176,113),(176,135)),
    ((42,-170),(42,-216),(57,-216),(61,-192),(93,-191),(96,-176),(73,-170),(55,-177),(55,-170)),
    ((-173,-159),(-214,-164),(-214,-187),(-187,-192),(-180,-211),(-172,-205),(-175,-189),(-160,-186)),
    ((-154,25),(-154,55),(-166,55),(-166,49),(-202,53),(-207,27),(-167,31),(-167,26)),
    ((-109,-259),(-109,-165),(-154,-165),(-149,-186),(-135,-193),(-156,-193),(-156,-227),(-135,-227),(-135,-233),(-167,-233),(-167,-250),(-133,-250),(-133,-259)),
    ((97,-72),(91,60),(83,60),(82,52),(80,62),(65,61),(63,52),(49,52),(48,6),(54,-1),(37,-4),(39,-33),(54,-33),(48,-39),(50,-71)),
    ((-208,-27),(-209,-10),(-214,-10),(-214,-29)),
    ((-208,-86),(-209,-66),(-214,-66),(-214,-86)),
    ((-118,24),(-113,50),(-149,55),(-149,25)),
    ((134,48),(176,51),(176,99),(134,102)),
    ((-161,114),(-161,92),(-112,92),(-112,115)),
    ((-121,-90),(-121,-70),(-163,-70),(-166,-89)),
    ((-154,-55),(-154,9),(-185,9),(-185,-8),(-169,-8),(-169,-14),(-179,-14),(-182,-31),(-169,-32),(-169,-37),(-185,-38),(-185,-55)),
    ((-10,-175),(-10,-184),(-2,-184),(-2,-173)),
    ((-52,-227),(-52,-245),(15,-245),(15,-227)),
    ((-24,-135),(-29,-120),(-5,-120),(-5,-104),(-38,-104),(-32,-126),(-41,-130),(-42,-168),(-35,-203),(-25,-209),(31,-210),(31,-191),(-24,-192),(-24,-168),(-18,-168),(-24,-151),(-9,-152),(-9,-133)),
    ((-147,-154),(-141,-165),(-106,-162),(-113,-155),(-115,-115),(-128,-104),(-147,-123)),
    ((38,101),(35,148),(23,148),(26,122),(-15,122),(-10,148),(-41,148),(-41,140),(-32,140),(-32,122),(-41,122),(-41,101)),
    ((-210,140),(-210,93),(-181,92),(-181,140)),
    ((176,-256),(140,-254),(140,-275),(176,-275)),
    ((-165,-114),(-212,-114),(-214,-158),(-193,-158),(-193,-131),(-165,-131),(-160,-124)),
    ((-209,-198),(-209,-259),(-190,-258),(-190,-198)),
    ((162,17),(165,36),(142,40),(142,17)),
    ((87,-161),(88,-116),(5,-116),(5,-161)),
)


def build(scene):
    col = group(scene,'158 | Agricultural Road · East Mall and Main Mall',MODULE)
    col['reference'] = 'UBCV 692, 977, 3792, 3794, 4044, 4066–68, 4101–05, 4206'
    frame = scene.objects['EPSG 32610 · Garden frame']
    m = frame.matrix_world.copy()
    ground = Grade(scene)
    rng = Random(40662019)
    stats = dict(cameras=VIEWS,pavers=0,area_m2=0.,lamps=[],hydrants=[],seats=[],covers=0)

    @lru_cache(maxsize=41600)
    def hit(x,y):
        return ground.hit(*(m@Vector((x,y,0))).xy)

    def z(x,y):
        return hit(x,y)[0]

    def use(k,w=1.):
        gm.materials[k] = bpy.data.materials[k]
        gm.meters[k] = w
        return k

    def finish(name,rgb,rough=.446,metal=.092):
        k = 'Agricultural | '+name
        gm.basic(k,rgb,rough,metal,k)
        return k

    def put(name,form,edge=0.):
        ob = gm.asset(col,'Agricultural | '+name,form,edge,PIVOT)
        ob.parent = frame
        if edge:
            ob.modifiers[0].segments = 1
        return ob

    def block(name,centre,size,theta=0.):
        ob = bpy.data.objects.new('Agricultural | '+name,None)
        ob.parent = frame
        col.objects.link(ob)
        ob.location = centre
        ob.rotation_euler.z = theta
        ob.empty_display_size = .04
        ob['collider'] = 'box'
        ob['size_m'] = size

    grey = [use('Southern | Aggregate '+str(i),1.63+.043*i) for i in range(5)]
    buff = [use('Commons | Buff '+str(i),1.81+.082*i) for i in range(4)]
    zinc = use('Science | Galvanized tube')
    iron = use('Science | Iron')
    alloy = use('Garden | Aluminium')
    graphite = use('Street | Graphite')
    black = use('Garden | Carbon')
    slab = use('Garden | Coping',2.18)
    pale = use('Science | Pale aggregate',1.787)
    silver = use('Science | Silvered slat',2.35)
    cedar = use('Science | Aged seat',1.98)
    navy = use('Southern | Porcelain blue')
    blue = use('Southern | Glacial blue')
    white = use('Southern | Ivory enamel')
    opal = use('Southern | Opal globe')
    red = finish('Utility red',(.547,.021,.03),.521,.202)
    yellow = finish('Ochre cap',(.817,.527,.045))
    green = finish('Bin green',(.031,.237,.085))
    bronze = finish('Oxidised drain',(.113,.061,.044),.567,.59)
    callblue = finish('Tower blue',(.027,.146,.392),.459,.143)

    # The east and west ends of Walk_Hennings.py are exact breaks in the
    # new fields. Fit every unit to UBC surface 17 and preserve the grass
    # island cutouts. The wider eastern fan joins the East Mall brickwork.
    def paver(f,a,b,c,d,key):
        x,y = .5*(a+b),.5*(c+d)
        H,kind,nz = hit(x,y)
        if kind!=17 or nz<.949:
            return
        points = ((a+.002,c+.002),(b-.002,c+.002),(b-.002,d-.002),(a+.002,d-.002))
        heights = [hit(*p) for p in points]
        if any(k!=17 or n<.949 for _,k,n in heights):
            return
        if abs(sum(q[0] for q in heights)*.25-H)>.005:
            return
        lift = rng.uniform(.0058,.0074)
        edges = [(*p,q[0]+lift-.0022) for p,q in zip(points,heights)]
        caps = [(u+.0026*i,v+.0026*j,w+.0022)
                for (u,v,w),(i,j) in zip(edges,((1,1),(-1,1),(-1,-1),(1,-1)))]
        f.add(edges+caps,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],key)
        stats['pavers'] += 1
        stats['area_m2'] += (b-a)*(d-c)

    for title,x0,x1,y0,y1 in (
            ('Main crossing',-92.016,-66.161,-106.685,-93.981),
            ('Garden walk',-66.161,26.258,-101.526,-96.427),
            ('Hennings east',58.601,70.596,-101.196,-96.182),
            ('East crossing',70.596,105.348,-105.217,-96.182)):
        f = Form()
        n = round((y1-y0)/.139)
        for j in range(n):
            c,d = y0+(y1-y0)*j/n,y0+(y1-y0)*(j+1)/n
            x = x0
            while x<x1-.001:
                w = .291 if j%2==0 or x!=x0 else .1455
                if x1-x-w<.098:
                    w = x1-x
                tone = rng.random()+.051*cos(1.26*x-.386*c)+.039*sin(.71*x+.889*c)
                if j in (0,n-1):
                    tone += .159
                if x>99.24:
                    key = buff[0 if tone<.29 else 1 if tone<.814 else 2 if tone<.919 else 3]
                elif x< -66.16:
                    key = rng.choice((buff[2],buff[2],buff[3],grey[1],grey[2]))
                else:
                    key = grey[0 if tone<.205 else 1 if tone<.559 else 2 if tone<.832 else 3 if tone<.981 else 4]
                paver(f,x,x+w,c,d,key)
                x += w
        put(title,f)

    walk = Form()
    for x0,x1,y0,y1 in ((58.601,65.668,-105.26,-101.203),(0.023,5.176,-105.66,-101.532)):
        nx,ny = round((x1-x0)/.59),round((y1-y0)/.59)
        for i in range(nx):
            for j in range(ny):
                paver(walk,x0+i*(x1-x0)/nx,x0+(i+1)*(x1-x0)/nx,
                      y0+j*(y1-y0)/ny,y0+(j+1)*(y1-y0)/ny,rng.choice((pale,pale,slab)))
    # Light concrete edge between the brown library apron and grey walk.
    for i in range(23):
        a = 87.493+i*.771
        paver(walk,a,a+.771,-96.174,-95.836,slab)
    put('Side approaches',walk)

    # Broad low benches on the Hennings extensions and the library-facing
    # return. The existing Learners' Walk hoops remain at x 53.87–57.61.
    stone,boards,pins = Form(),Form(),Form()
    for x0,x1,y,timber in ((58.933,65.491,-104.952,True),(.262,4.914,-105.346,True),
                            (20.457,25.66,-95.828,False),(49.58,55.491,-91.428,False)):
        count = round((x1-x0)/1.853)
        stats['seats'].append([x0,x1,y])
        for j in range(count):
            width = (x1-x0)/count
            x = x0+(j+.5)*width
            h = z(x,y)+.461
            bottom = h-.716
            dz = .073 if timber else 0.
            stone.box((x,y,(bottom+h-dz)*.5),(width-.006,.612,h-bottom-dz),pale)
            stone.box((x,y,h-.222-dz),(width-.001,.616,.012),grey[3])
            block('Seat wall',(x,y,h-.293),(width,.611,.586))
            if timber:
                for k in range(5):
                    v = y+.113*(k-2)
                    boards.box((x,v,h-.036),(width-.009,.106,.072),
                               rng.choice((cedar,cedar,cedar,silver)))
                    for s in (-1,1):
                        u = x+s*(width*.5-.083)
                        pins.stem((u,v,h-.004),(u,v,h+.002),.006,.006,zinc,7)
            else:
                for s in (-1,1):
                    pins.box((x+s*width*.367,y-.199,h+.004),(.016,.17,.008),zinc)
    put('Precast bench ends',stone,.002)
    put('Weathered cedar caps',boards,.0024)
    put('Pins and steel strips',pins)

    # Globe standards with cast iron flutes and paired equatorial rails.
    poles,globes = Form(),Form()
    for x,y in ((-38.662,-96.141),(-14.266,-96.104),(10.616,-96.133),
                (36.381,-96.215),(55.269,-95.63),(73.314,-96.077),
                (87.322,-95.897),(99.593,-105.882)):
        h = z(x,y)+.007
        stats['lamps'].append([x,y])
        for a,b,r,R in ((-.086,.053,.176,.172),(.053,.087,.172,.118),
                        (.087,.793,.113,.092),(.793,.846,.121,.116),(.846,.957,.097,.058),
                        (.957,3.622,.058,.045),(3.622,3.719,.072,.107)):
            poles.stem((x,y,h+a),(x,y,h+b),r,R,graphite,19)
        for j in range(12):
            t = j*tau/12
            poles.stem((x+.114*cos(t),y+.114*sin(t),h+.101),
                       (x+.091*cos(t),y+.091*sin(t),h+.781),.005,.005,iron,6)
        center = h+3.883
        points,faces = [],[]
        for j in range(13):
            a = -1.271+j*2.802/12.
            for i in range(22):
                t = i*tau/22
                points.append((x+.206*cos(a)*cos(t),y+.206*cos(a)*sin(t),center+.206*sin(a)))
                if j:
                    k,l = j*22+i,j*22+(i+1)%22
                    faces.append((k-22,l-22,l,k))
        faces.append(tuple(range(12*22,13*22)))
        globes.add(points,faces,opal)
        for j in range(3):
            t = j*tau/3.
            u,v = cos(t),sin(t)
            poles.stem((x+.093*u,y+.093*v,h+3.716),(x+.222*u,y+.222*v,center),.012,.01,graphite,8)
        for dh in (0.,.039):
            for j in range(18):
                def ring(i):
                    return x+.213*cos(i*tau/18),y+.213*sin(i*tau/18),center+dh
                poles.stem(ring(j),ring(j+1),.009,.009,graphite,7)
        block('Campus lamp',(x,y,h+1.917),(.204,.204,3.834))
    put('Globe standards',poles)
    bulbs = put('Opal lamps',globes)
    for face in bulbs.data.polygons:
        face.use_smooth = True

    fittings = Form()
    for x,y in ((-57.588,-102.637),(16.505,-94.39),(94.752,-105.416)):
        h = z(x,y)
        stats['hydrants'].append([x,y])
        for a,b,r,R,key in ((-.115,.283,.114,.101,iron),(.283,.314,.129,.129,red),
                            (.314,.773,.11,.116,red),(.773,.809,.142,.14,red),
                            (.809,.878,.136,.123,yellow),(.878,.923,.122,.05,yellow),
                            (.923,.961,.034,.034,yellow)):
            fittings.stem((x,y,h+a),(x,y,h+b),r,R,key,16)
        for t in (0,pi,pi*.5):
            u,v = cos(t),sin(t)
            for a,b,r,k in ((.073,.181,.064,red),(.181,.207,.078,red),(.207,.232,.036,iron)):
                fittings.stem((x+a*u,y+a*v,h+.63),(x+b*u,y+b*v,h+.63),r,r,k,9)
        for j in range(8):
            a = tau*j/8
            u,v = x+.126*cos(a),y+.126*sin(a)
            fittings.stem((u,v,h+.806),(u,v,h+.824),.009,.009,iron,6)
        block('Hydrant',(x,y,h+.472),(.451,.348,.944))
    # Sorting station at the chemistry lawn.
    for j,k in enumerate((green,navy,navy,graphite)):
        x,y = -45.379+j*.578,-101.962
        h = z(x,y)
        fittings.box((x,y,h+.46),(.563,.517,.962),iron)
        fittings.box((x,y,h+.938),(.572,.526,.147),k)
        fittings.box((x,y+.269,h+.926),(.316,.013,.091),black)
        fittings.box((x,y+.264,h+.677),(.188,.015,.161),k)
        fittings.box((x,y+.274,h+.733),(.134,.008,.019),white)
        block('Sorting station',(x,y,h+.498),(.563,.527,1.016))
    put('Hydrants and waste station',fittings)

    # Pole and directional blades as seen from the East Mall junction.
    signs,letters = Form(),Form()
    def legend(body,centre,width,angle,key,vertical=False):
        font = bpy.data.curves.new('Campus direction','FONT')
        font.body = body
        font.align_x = font.align_y = 'CENTER'
        font.resolution_u = 3
        font.extrude = .012
        ob = bpy.data.objects.new('Baked sign source',font)
        col.objects.link(ob)
        try:
            mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            factor = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
            rot = Matrix.Rotation(angle,3,'Z')@Matrix.Rotation(pi*.5,3,'X')
            if vertical:
                rot = rot@Matrix.Rotation(-pi*.5,3,'Z')
            letters.add([Vector(centre)+rot@(v.co*factor) for v in mesh.vertices],
                        [tuple(f.vertices) for f in mesh.loop_triangles if f.area>1.e-8],key)
            bpy.data.meshes.remove(mesh)
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(font)
    x,y = stats['lamps'][-1]
    h = z(x,y)
    for body,angle,width in (('Agricultural Rd.',0.,1.383),('East Mall',pi*.5,1.061)):
        r = Matrix.Rotation(angle,3,'Z')
        p = Vector((x,y,h+2.791))+r@Vector((-width*.5-.079,0,0))
        signs.box(p,(width,.035,.19),navy,r)
        for s in (-1,1):
            legend(body,p+r@Vector((0,.021*s,0)),width*.807,angle+(pi if s>0 else 0.),white)

    # The tower number and vertical word are legible in the 2017 view.
    x,y = 97.346,-105.607
    h = z(x,y)+.009
    casing = Form()
    casing.box((x,y,h+1.149),(.359,.345,2.306),callblue)
    casing.box((x,y,h+2.349),(.391,.376,.093),callblue)
    put('Blue help tower',casing,.018)
    signs.stem((x,y,h-.064),(x,y,h+.043),.267,.267,bronze,24)
    signs.box((x,y,h+2.413),(.337,.314,.046),black)
    signs.box((x,y,h+2.484),(.331,.297,.106),opal)
    signs.box((x,y,h+2.56),(.372,.346,.046),alloy)
    signs.box((x,y+.181,h+1.013),(.241,.023,.413),zinc)
    signs.box((x,y+.181,h+1.402),(.23,.022,.257),navy)
    legend('7',(x,y+.196,h+1.402),.109,pi,white)
    legend('Assistance',(x+.183,y,h+1.782),.716,pi*.5,white,True)
    for i in range(6):
        for j in range(4):
            u,v = x+.021*(i-2.5),h+1.098+.02*j
            signs.stem((u,y+.194,v),(u,y+.197,v),.005,.005,iron,7)
    signs.stem((x,y+.194,h+.962),(x,y+.218,h+.962),.039,.039,red,16)
    signs.stem((x+.131,y-.109,h+2.472),(x+.131,y-.109,h+3.247),.017,.017,callblue,11)
    for j in range(12):
        def arc(i):
            t = pi*i/12
            return x+.131,y+.071-.18*cos(t),h+3.247+.18*sin(t)
        signs.stem(arc(j),arc(j+1),.017,.017,callblue,10)
    signs.stem((x+.131,y+.251,h+3.176),(x+.131,y+.251,h+3.243),.079,.043,alloy,14)
    signs.stem((x+.131,y+.251,h+3.162),(x+.131,y+.251,h+3.176),.061,.069,opal,14)
    block('Help point',(x,y,h+1.279),(.368,.36,2.558))

    # A compact GIS map. Fine labels are omitted where the panorama cannot
    # resolve them. The dot sits at the actual position of this directory.
    x,y = 94.587,-100.637
    h = z(x,y)+.009
    signs.box((x,y,h+1.172),(.159,.793,2.344),navy)
    signs.box((x,y,h+.097),(.184,.814,.224),zinc)
    signs.box((x,y,h+2.301),(.179,.806,.149),blue)
    legend('CENTRAL ACADEMIC CAMPUS',(x+.084,y,h+2.121),.664,pi*.5,white)
    signs.box((x+.084,y,h+.957),(.017,.713,.822),grey[2])
    def map_pt(X,Y,depth=.098):
        return x+depth,y+.001746*(X+19.),h+.957+.001746*(Y+63.5)
    for ring in DIRECTORY:
        signs.add([map_pt(u,v) for u,v in ring],[tuple(range(len(ring)))],navy)
    for u,v,width,height in ((-79,-64,8,422),(103,-64,5,422),(-19,-99,390,5),
                             (-19,44,390,5),(28,-62,6,70)):
        signs.box(map_pt(u,v,.094 if width<height else .095),(.002,.001746*width,.001746*height),white)
    signs.stem(map_pt(x,y,.1),map_pt(x,y,.108),.017,.017,red,11)
    block('Area directory',(x,y,h+1.166),(.183,.812,2.349))
    put('Campus wayfinding',signs)
    put('Street and tower lettering',letters)

    # Four-part access hatch and flush drains. Align each casing with the
    # measured gradient, including the change from grey to buff paving.
    covers = Form()
    def basis(x,y):
        a = Vector((.62,0,z(x+.31,y)-z(x-.31,y)))
        b = Vector((0,.62,z(x,y+.31)-z(x,y-.31)))
        n = a.cross(b).normalized()
        return a.normalized(),n.cross(a.normalized()),n
    for x,y in ((99.838,-103.554),(99.838,-101.954)):
        a,b,n = basis(x,y)
        rot = Matrix((a,b,n)).transposed()
        p = Vector((x,y,z(x,y)+.016))
        covers.box(p-n*.014,(1.644,1.592,.032),zinc,rot)
        for s in (-1,1):
            centre = p+a*(s*.403)
            covers.box(centre+n*.004,(.787,1.531,.006),iron,rot)
            covers.box(centre+n*.008,(.762,1.499,.005),alloy,rot)
            for i in range(33):
                r = centre+b*((i-16)*.043)+n*.011
                covers.box(r,(.72,.004,.002),zinc,rot)
            for d in (-1,1):
                q = centre+b*(d*.687)+n*.014
                covers.box(q,(.143,.048,.006),iron,rot)
        stats['covers'] += 2
    for x,y,r in ((100.69,-106.601,.182),(100.797,-107.144,.18),(84.88,-97.05,.193),
                  (8.582,-94.576,.192),(-57.453,-102.188,.173),(-47.492,-99.462,.206)):
        a,b,n = basis(x,y)
        R = Matrix((a,b,n)).transposed()
        p = Vector((x,y,z(x,y)+.018))
        covers.stem(p-.021*n,p,r,r,bronze,23)
        covers.stem(p,p+.004*n,r*.876,r*.876,iron,23)
        for i in range(-4,5):
            dx = i*r*.171
            width = 2*((.827*r)**2-dx*dx)**.5
            covers.box(p+a*dx+n*.006,(.012,width,.006),bronze,R)
        stats['covers'] += 1
    put('Ribbed hatches and drain grilles',covers)

    for name,eye,target,offset,lens in (
            ('AgriculturalGate',(103.615,-98.912),(97.346,-105.607),1.483,22.7),
            ('GardenCrossing',(-2.137,-98.733),(10.616,-96.133),1.502,25.6)):
        camera(col,name,(*eye,z(*eye)+1.64),(*target,z(*target)+offset),lens).parent = frame
    bpy.context.view_layer.update()
    stats['area_m2'] = round(stats['area_m2'],3)
    stats['meshes'] = sum(ob.type=='MESH' for ob in col.objects)
    stats['colliders'] = sum('collider' in ob for ob in col.objects)
    return stats

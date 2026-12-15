"""Agricultural Road west of Main Mall. Garden coordinates in metres."""
from functools import lru_cache
from math import atan2, cos, hypot, pi, sin, tau
from random import Random

import bpy
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
from Maquette import Form
from Learners_Walk import hoop
import Garden_Materials as gm
from StreetStudies_Agricultural import SCANS as EAST

MODULE = 'AgriculturalWest'
VIEWS = ['AgriculturalWestGate','AgriculturalLane']
PIVOT = (-197.,-100.,85.75)
SCANS = dict(EAST)


def build(scene):
    col = group(scene,'168 | Agricultural Road · West Mall crossing',MODULE)
    col['reference'] = 'UBCV 160, 197, 628, 649, 692. Routes 402, 965, 6830, 7338, 7339.'
    frame = scene.objects['EPSG 32610 · Garden frame']
    m = frame.matrix_world.copy()
    tin = Grade(scene)
    rng = Random(7338)
    stats = dict(cameras=VIEWS,paving=0,area_m2=0.,treads=0,hoops=0,lighting=[])

    @lru_cache(maxsize=34000)
    def hit(x,y):
        return tin.hit(*(m@Vector((x,y,0))).xy)

    def z(x,y):
        return hit(x,y)[0]

    def use(k,w=1.):
        gm.materials[k] = bpy.data.materials[k]
        gm.meters[k] = w
        return k

    def put(name,form,edge=0.):
        ob = gm.asset(col,'West crossing | '+name,form,edge,PIVOT)
        ob.parent = frame
        if edge:
            ob.modifiers[0].segments = 1
        return ob

    def block(name,p,size,rot=None):
        ob = bpy.data.objects.new('West crossing | '+name,None)
        col.objects.link(ob)
        ob.parent = frame
        ob.location = p
        if rot is not None:
            ob.rotation_euler = rot.to_euler()
        ob.empty_display_size = .045
        ob['collider'] = 'box'
        ob['size_m'] = list(size)

    def paint(name,rgb,rough=.48,metal=.047):
        k = 'West crossing | '+name
        gm.basic(k,rgb,rough,metal,k)
        return k

    grey = [use('Southern | Aggregate '+str(i),1.63+.043*i) for i in range(5)]
    zinc = use('Science | Galvanized tube')
    iron = use('Science | Iron')
    graphite = use('Street | Graphite')
    black = use('Garden | Carbon')
    alloy = use('Garden | Aluminium')
    opal = use('Southern | Opal globe')
    navy = use('Southern | Porcelain blue')
    white = use('Southern | Ivory enamel')
    pale = use('Science | Pale aggregate',1.787)
    slab = use('Garden | Coping',2.18)
    silver = use('Science | Silvered slat',2.35)
    red = use('Agricultural | Utility red')
    yellow = use('Agricultural | Ochre cap')
    blue = use('Agricultural | Tower blue')
    bronze = use('Agricultural | Oxidised drain')
    lime = paint('Crossing sign',(.702,.829,.013))
    sand = paint('Worn lines',(.594,.583,.544),.801,0.)
    umber = paint('Lower blades',(.328,.091,.039))

    # The maintenance driveway follows the same pedestrian unit pattern
    # as the east run. Only the short table across West Mall uses road class.
    runs = (('Main Mall return',-149.678,-92.019,-101.333,-96.861,(17,)),
            ('Service lane',-259.642,-149.678,-101.43,-97.011,(14,17)),
            ('Raised crossing',-266.759,-259.642,-101.461,-97.041,(13,14,17)),
            ('West curb cut',-269.225,-266.759,-101.476,-97.111,(17,)))
    for name,x0,x1,y0,y1,allowed in runs:
        field = Form()
        rows = round((y1-y0)/.14)
        for j in range(rows):
            a,b = y0+(y1-y0)*j/rows,y0+(y1-y0)*(j+1)/rows
            x = x0
            while x<x1-.001:
                w = .148 if x==x0 and j%2 else rng.choice((.146,.293,.293,.293,.293,.364))
                if x1-x-w<.104:
                    w = x1-x
                centre,k,nz = hit(x+.5*w,.5*(a+b))
                if k in allowed and nz>.94:
                    coords = ((x+.002,a+.002),(x+w-.002,a+.002),(x+w-.002,b-.002),(x+.002,b-.002))
                    heights = [hit(*p) for p in coords]
                    if (all(t[1] in allowed and t[2]>.94 for t in heights) and
                            abs(sum(t[0] for t in heights)*.25-centre)<.005):
                        tone = rng.random()+.06*sin(.53*x+.83*a)+.035*cos(1.2*x-.6*a)
                        if j in (0,rows-1):
                            tone += .106
                        key = grey[0 if tone<.158 else 1 if tone<.491 else 2 if tone<.821 else 3 if tone<.964 else 4]
                        level = rng.uniform(.006,.0075)
                        points = [(*p,t[0]+level-.002) for p,t in zip(coords,heights)]
                        caps = [(u+.002*i,v+.002*k,h+.002) for (u,v,h),(i,k) in
                                zip(points,((1,1),(-1,1),(-1,-1),(1,-1)))]
                        field.add(points+caps,[(4,5,6,7),(0,1,5,4),(1,2,6,5),
                                              (2,3,7,6),(3,0,4,7)],key)
                        stats['paving'] += 1
                        stats['area_m2'] += w*(b-a)
                x += w
        put(name,field)

    # Crossing stripes, yield teeth and worn parallel boundaries visible
    # in the 2019 approach from Geography. Follow the pavement crown.
    marks,road,castings = Form(),Form(),Form()
    def stripe(x0,x1,y0,y1,k,h=.013):
        xy = ((x0,y0),(x1,y0),(x1,y1),(x0,y1))
        marks.add([(*p,z(*p)+h) for p in xy],[(0,1,2,3)],k)
    for x in (-267.13,-259.257):
        for j in range(26):
            y = -101.245+j*.151
            stripe(x-.233,x+.233,y,y+.151,white if rng.random()<.864 else sand)
    for s in (-1,1):
        y = -99.251+2.219*s
        for i in range(71):
            x = -266.747+i*.1
            if rng.random()>.166:
                stripe(x,x+.099,y-.067,y+.067,white if i%7==0 else sand)
        for x in ((-262.499,-260.713) if s<0 else (-265.72,-264.118)):
            a,b = y+s*.275,y+s*1.36
            order = (0,1,2) if s>0 else (2,1,0)
            marks.add([(u,v,z(u,v)+.007) for u,v in ((x-.461,a),(x+.461,a),(x,b))],[order],white)
    for x in (-266.821,-259.61):
        for s in (-1,1):
            for j in range(7):
                y = -99.271+s*(3.014+j*1.468)
                road.box((x,y,z(x,y)-.046),(.142,1.463,.277),slab if j%4 else pale)
    for x,y,r in ((-265.513,-100.512,.285),(-260.791,-98.62,.314),(-123.781,-98.409,.267),
                  (-96.45,-99.61,.16),(-100.212,-100.143,.268),(-185.68,-108.787,.209)):
        p = Vector((x,y,z(x,y)))
        n = Vector(((z(x-.25,y)-z(x+.25,y))*2,(z(x,y-.25)-z(x,y+.25))*2,1.)).normalized()
        R = n.to_track_quat('Z','Y').to_matrix()
        castings.stem(p-.041*n,p+.014*n,r,r,iron,32)
        castings.stem(p+.014*n,p+.019*n,r*.895,r*.895,bronze,32)
        for j in range(-5,6):
            for i in range(-5,6):
                if i*i+j*j>28:
                    continue
                q = p+R@Vector((i*.147*r,j*.147*r,.019))
                castings.box(q,(.078*r,.078*r,.005),iron,R)
    put('Faded yield markings',marks)
    put('Separated curb returns',road,.003)
    put('Inspection lids',castings)

    # The path descends west from the First Nations Longhouse. The wall
    # separates the lower walk from the upper approach to the ramp.
    stairs,rails,walls,trim = Form(),Form(),Form(),Form()
    def plane(a,b,width,key=None):
        A,B = Vector(a),Vector(b)
        v = B-A
        w = hypot(v.x,v.y)
        rot = Matrix.Rotation(atan2(v.y,v.x),3,'Z')@Matrix.Rotation(-atan2(v.z,w),3,'Y')
        p = (A+B)*.5+rot@Vector((0,0,-.114))
        size = (v.length,width,.228)
        block('Graded contact',p,size,rot)
        if key:
            walls.box(p,size,key,rot)
    def rail(a,b,key,posts,bars=0):
        A,B = Vector(a),Vector(b)
        up = Vector((0,0,.925))
        rails.stem(A+up,B+up,.024,.024,key,12)
        for i in range(posts):
            m = A.lerp(B,i/(posts-1))
            rails.stem(m-Vector((0,0,.029)),m+up,.019,.019,key,10)
            rails.stem(m-Vector((0,0,.035)),m+Vector((0,0,.019)),.042,.042,iron,9)
        for j in range(bars):
            dz = up*((j+1)/(bars+1))
            rails.stem(A+dz,B+dz,.01,.01,key,7)
    def flight(a,b,width,count,offsets,key):
        plane(a,b,width)
        A,B = Vector(a),Vector(b)
        v = B-A
        run = hypot(v.x,v.y)/count
        R = Matrix.Rotation(atan2(v.y,v.x),3,'Z')
        for i in range(count):
            p = A+v*((i+.5)/count)
            p.z += v.z/(count*2)
            stairs.box(p-Vector((0,0,.33)),(run,width,.66),pale if i%4 else slab,R)
            trim.box(p+R@Vector((-.5*run+.021,0,.002)),(.036,width-.027,.004),grey[2],R)
            for s in (-1,1):
                length = rng.uniform(.102,.374)
                trim.box(p+R@Vector((.5*run-.019,s*(width-length)*.5,.002)),(.029,length,.004),bronze,R)
            stats['treads'] += 1
        for d in offsets:
            off = R@Vector((0,d,0))
            rail(A+off,B+off,key,4 if count>6 else 2,3 if count>6 else 0)
            for p,s in ((A,-1),(B,1)):
                q = p+off+R@Vector((s*.54,0,0))
                rail(p+off,q,key,2,3 if count>6 else 0)
    # DEM samples blur the transition. Set an earlier first riser so that
    # the visible nosings rise above the interpolated slope.
    flight((-290.519,-102.231,80.937),(-285.919,-102.231,82.487),
           2.248,12,(-1.083,1.083),graphite)
    plane((-285.919,-102.231,82.487),(-282.737,-102.231,82.414),2.248,slab)
    plane((-293.25,-102.231,z(-293.25,-102.231)+.009),(-290.519,-102.231,80.937),2.248,pale)
    for j in range(7):
        x = -291.691+(j+.5)*1.349
        walls.box((x,-100.949,81.457),(1.342,.268,2.327),slab)
        for k in range(4):
            h = 82.089-k*.495
            trim.box((x,-101.087,h),(1.337,.013,.014),iron)
            for d in (-.421,.421):
                trim.stem((x+d,-101.081,h+.23),(x+d,-101.094,h+.23),.012,.012,grey[4],8)
    block('Stair cheek',(-286.969,-100.949,81.452),(9.445,.268,2.328))
    rail((-291.68,-100.949,82.602),(-282.24,-100.949,82.602),graphite,7,2)
    # Continue the guard along the adjacent hairpin. The original ramp
    # remains walkable on the terrain. Its centreline is UBC route 6469.
    hairpin = [(-291.617,-100.942),(-293.133,-99.578),(-295.053,-97.826),
               (-296.73,-95.98),(-296.68,-95.14)]
    for a,b in zip(hairpin,hairpin[1:]):
        rail((*a,z(*a)),(*b,z(*b)),graphite,2,3)

    # Four shallow treads and offset accessible approach on the LSK side.
    flight((-184.374,-105.368,86.33),(-184.374,-106.889,86.796),
           7.502,4,(0.,3.644),zinc)
    plane((-184.374,-106.889,86.796),(-184.374,-111.08,86.79),7.502,pale)
    plane((-174.023,-103.759,86.461),(-174.023,-107.184,86.836),2.851,pale)
    plane((-174.023,-107.184,86.836),(-174.023,-109.369,86.884),2.851,pale)
    plane((-175.449,-108.276,86.856),(-180.623,-108.276,86.794),2.179,pale)
    rail((-172.724,-103.807,86.461),(-172.724,-107.184,86.836),zinc,3)
    rail((-175.322,-103.807,86.461),(-175.322,-107.184,86.836),zinc,3)
    for j in range(4):
        x = -180.623+(j+.5)*1.293
        walls.box((x,-106.936,86.443),(1.289,.474,.684),pale)
        for k in range(4):
            trim.box((x,-107.084+k*.105,86.818),(1.281,.099,.061),silver)
    block('Slatted landing seat',(-178.037,-106.936,86.56),(5.172,.476,.579))
    put('West and LSK steps',stairs,.002)
    put('Handrails and infill',rails)
    put('Decks and concrete wall',walls,.002)
    put('Wall scores and stair edges',trim)

    # Bike parking outside LSK. Use the same continuous 48 mm bent tube
    # as the Learners' Walk racks, reset to grade at both feet.
    racks,site = Form(),Form()
    for j in range(10):
        x,y = -193.672,-102.044-j*.78
        left,right = z(x-.41,y)+.012,z(x+.41,y)+.012
        f = Form()
        hoop(f,0,0,0.)
        racks.add([(x+u,y+v,h+left+(u+.41)*(right-left)/.82) for u,v,h in f.v],f.f,zinc)
        for u,h in ((x-.41,left),(x+.41,right)):
            racks.stem((u,y,h-.02),(u,y,h+.015),.068,.068,iron,12)
            for k in range(3):
                a = k*tau/3
                v,w = u+.052*cos(a),y+.052*sin(a)
                racks.stem((v,w,h+.014),(v,w,h+.028),.008,.008,alloy,6)
        block('Bicycle hoop',(x,y,(left+right)*.5+.414),(.871,.058,.828))
        stats['hoops'] += 1
    x,y = -196.52,-104.386
    h = z(x,y)
    for a,b,r,R,key in ((-.073,.243,.11,.097,iron),(.243,.722,.108,.115,red),
                        (.722,.778,.141,.139,red),(.778,.885,.136,.057,yellow),
                        (.885,.917,.039,.039,yellow)):
        site.stem((x,y,h+a),(x,y,h+b),r,R,key,16)
    for s in (-1,1):
        site.stem((x+s*.077,y,h+.603),(x+s*.203,y,h+.603),.057,.066,red,12)
    block('Lawn hydrant',(x,y,h+.456),(.416,.298,.923))
    put('LSK cycle parking',racks)

    # Globe lights alternate with newer saucer standards at West Mall.
    lights,signs,words = Form(),Form(),Form()
    for x,y in ((-92.793,-101.754),(-108.983,-96.38),(-127.34,-96.406),
                (-149.61,-96.223),(-171.22,-96.527),(-190.054,-96.53),
                (-204.456,-96.493),(-225.324,-96.577),(-245.735,-96.641),
                (-258.382,-96.526),(-258.43,-102.093),(-267.919,-96.622),(-267.782,-102.337)):
        h = z(x,y)
        stats['lighting'].append([x,y])
        for a,b,r,R in ((-.129,.054,.154,.146),(.054,.139,.141,.095),
                        (.139,.746,.098,.085),(.746,.796,.112,.104),(.796,3.925,.069,.045)):
            lights.stem((x,y,h+a),(x,y,h+b),r,R,graphite,16)
        if x< -255:
            for a,b,r,R,key in ((3.909,4.073,.083,.161,opal),(4.073,4.103,.264,.268,alloy),
                                (4.103,4.157,.268,.087,graphite)):
                lights.stem((x,y,h+a),(x,y,h+b),r,R,key,20)
        else:
            for j in range(10):
                a,b = -1.43+.286*j,-1.43+.286*(j+1)
                lights.stem((x,y,h+4.063+.199*sin(a)),(x,y,h+4.063+.199*sin(b)),
                            .199*cos(a),.199*cos(b),opal,18)
            lights.stem((x,y,h+4.053),(x,y,h+4.079),.209,.209,iron,22)
        block('Walk standard',(x,y,h+1.999),(.194,.194,3.998))

    def label(body,p,width,angle):
        font = bpy.data.curves.new('Street legend','FONT')
        font.body = body
        font.align_x = font.align_y = 'CENTER'
        font.extrude = .011
        font.resolution_u = 3
        ob = bpy.data.objects.new('Temporary legend',font)
        col.objects.link(ob)
        try:
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            scale = width/(max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices))
            R = Matrix.Rotation(angle,3,'Z')@Matrix.Rotation(pi*.5,3,'X')
            words.add([Vector(p)+R@(v.co*scale) for v in me.vertices],
                      [tuple(f.vertices) for f in me.loop_triangles if f.area>1.e-8],white)
            bpy.data.meshes.remove(me)
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(font)
    for x,y,name in ((-92.793,-101.754,'Main Mall'),(-267.782,-102.337,'West Mall')):
        h = z(x,y)
        for text,angle,w in ((name,pi*.5,1.066),('Agricultural Rd.',0.,1.371)):
            R = Matrix.Rotation(angle,3,'Z')
            p = Vector((x,y,h+2.801))+R@Vector((-w*.5-.073,0,0))
            signs.box(p,(w,.031,.173),navy,R)
            signs.box(p-Vector((0,0,.161)),(w,.027,.143),umber,R)
            for s in (-1,1):
                label(text,p+R@Vector((0,s*.019,0)),w*.809,angle+(pi if s>0 else 0))
    for x,y,s in ((-267.919,-96.622,-1),(-258.43,-102.093,1)):
        h = z(x,y)+2.304
        signs.box((x,y+s*.069,h),(.646,.026,.67),lime)
        def point(a,b):
            return (x+a,y+s*.088,h+b)
        for a,b,u,v in ((-.231,-.242,-.042,.011),(-.042,.011,.167,-.228),
                        (-.042,.011,.038,.158),(.038,.158,.189,.039),
                        (.038,.158,-.147,.109),(-.147,.109,-.196,-.019)):
            signs.stem(point(a,b),point(u,v),.029,.03,black,8)
        signs.stem((x+.054,y+s*.086,h+.221),(x+.054,y+s*.099,h+.221),.048,.048,black,14)

    # Blue help point and the short campus sign stand outside the longhouse.
    x,y = -270.886,-101.925
    h = z(x,y)
    site.box((x,y,h+1.151),(.353,.348,2.314),blue)
    site.box((x,y,h+2.374),(.327,.321,.132),opal)
    site.box((x,y,h+2.461),(.376,.367,.045),alloy)
    site.box((x+.182,y,h+1.067),(.022,.231,.328),alloy)
    site.box((x+.182,y,h+1.437),(.022,.231,.263),navy)
    site.stem((x+.192,y,h+1.013),(x+.219,y,h+1.013),.039,.039,red,14)
    label('6',(x+.195,y,h+1.437),.108,pi*.5)
    site.stem((x-.121,y+.121,h+2.376),(x-.121,y+.121,h+3.286),.016,.016,blue,10)
    block('Help point',(x,y,h+1.224),(.366,.358,2.448))
    x,y = -272.535,-96.598
    h = z(x,y)
    for s in (-1,1):
        site.box((x,y+s*.751,h+.68),(.066,.067,1.483),zinc)
    site.box((x,y,h+.795),(.088,1.473,1.19),navy)
    for j in range(4):
        site.box((x+.049,y,h+.923-j*.187),(.009,1.477,.012),white)
    label('First Nations',(x+.049,y,h+1.257),.998,pi*.5)
    label('Longhouse',(x+.049,y,h+1.06),.862,pi*.5)
    block('Longhouse sign',(x,y,h+.692),(.096,1.558,1.417))
    put('Site furnishings',site,.0018)
    put('Walk lamps',lights)
    put('Signs and crossing symbols',signs)
    put('Street names',words)

    for name,eye,target,off,lens in (
            ('AgriculturalWestGate',(-252.916,-99.03),(-270.886,-101.925),1.491,25.41),
            ('AgriculturalLane',(-295.339,-102.04),(-288.141,-102.234),.089,22.98)):
        camera(col,name,(*eye,z(*eye)+1.64),(*target,z(*target)+off),lens).parent = frame
    bpy.context.view_layer.update()
    stats['area_m2'] = round(stats['area_m2'],3)
    stats['meshes'] = sum(ob.type=='MESH' for ob in col.objects)
    stats['colliders'] = sum('collider' in ob for ob in col.objects)
    return stats

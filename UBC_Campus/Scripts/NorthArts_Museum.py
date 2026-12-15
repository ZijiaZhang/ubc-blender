"""Museum of Anthropology at 6393 NW Marine Drive. Pending user testing."""
from math import atan2, hypot, pi, sin, cos, radians, tau
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np
from mathutils.geometry import tessellate_polygon

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form

MODULE, VIEW, UID = "MuseumHall", "MuseumFront", "VBL10235"
TAG = "MOA | "
CAST = "Architecture/concrete_wall_007_base.jpg"
GRIT = "Ground/gravel_concrete_02_Diffuse.jpg"
WOOD = "Architecture/fine_grained_wood_base.jpg"
SCANS = {TAG+k:(CAST,v) for k,v in {
    "Board mark":[1.191,1.167,1.103], "Limestone":[1.461,1.374,1.206],
    "Pale return":[1.613,1.574,1.441], "Exposed edge":[.815,.807,.767],
    "Plinth":[.632,.669,.655], "Roof":[.354,.391,.426]}.items()}
SCANS.update({TAG+"Deck":(GRIT,[1.025,.946,.886]), TAG+"Washed":(GRIT,[.782,.778,.739]),
              TAG+"Ash":(WOOD,[1.35,.907,.52])})


POND = (
    (77.932,95.409), (70.176,91.640), (62.754,90.385), (56.125,87.635), (49.435,86.322),
    (42.864,86.500), (31.729,88.324), (10.997,87.822), (6.655,88.555), (-0.376,90.918),
    (-3.365,92.469), (-6.057,94.491), (-9.382,98.282), (-11.672,102.772), (-12.787,107.684),
    (-11.885,110.298), (-7.930,115.832), (-8.005,116.331), (-11.524,116.577), (-13.519,115.865),
    (-15.352,114.186), (-16.806,112.277), (-18.743,108.115), (-21.934,98.830), (-22.635,92.398),
    (-21.827,89.107), (-19.788,86.057), (-16.776,83.821), (-11.841,81.794), (1.708,81.792),
    (6.469,81.071), (19.263,76.219), (21.802,75.663), (27.434,75.439), (35.789,76.626),
    (46.003,74.591), (51.488,72.944), (55.594,72.636), (59.243,72.757), (66.763,74.925),
    (74.317,79.384), (78.876,83.861), (81.869,89.968), (82.175,91.849), (81.858,93.206),
    (80.681,94.784), (79.341,95.409),
)


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,"214 | Northwest Marine · Museum of Anthropology",MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBC MOA, doors 467/219, VWF10041, 2020 Great Hall A3.1 and A5.1, HRDEM"
    col["status"] = "Pending user testing"
    rng = Random(10235)

    # Survey corner 52 is the local origin. The Irving K. Barber plaza
    # frame lies 40 degrees clockwise from the MOA architectural axes.
    turn = Matrix.Rotation(radians(40.),3,"Z")
    def garden(x,y,z):
        return Vector((-268.7804,366.1884,0))+turn @ Vector((x,y,z))
    def g(x,y):
        return tin(*(world @ garden(x,y,0)).xy)

    def use(name,tile=1.):
        key = "moa_"+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def scan(label):
        image,rgb = SCANS[label]
        original,tile = {CAST:("Coping",2.523),GRIT:("Grit",2.4),WOOD:("Cedar",1.65)}[image]
        mat = bpy.data.materials["Garden | "+original].copy()
        mat.name = label
        mat["metres_per_tile"] = tile
        node = next(n for n in mat.node_tree.nodes if n.type=="MIX_RGB" and
                    n.blend_type=="MULTIPLY" and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1.)
        return use(label,tile)


    cast,pale,light,shade,base,membrane,slab,stone,cedar = map(scan,SCANS)
    glass = [use("Street | Reflected daylight "+str(i)) for i in range(5)]
    steel,zinc,black,white,soil = map(use,("Garden | Pewter","Garden | Aluminium",
                                         "Street | Black gasket","Barber | Opal","Garden | Earth"))

    def paint(name,rgb,rough,metal):
        key = "moa_"+name
        gm.basic(key,rgb,rough,metal,TAG+name)
        return key

    pool = paint("Reflecting water",(.039,.105,.098),.086,.614)
    slate = paint("Glass channel",(.037,.052,.055),.267,.641)
    stained = paint("Aged copper",(.117,.179,.156),.386,.531)
    wood = paint("Red cedar",(.263,.104,.046),.53,.038)
    dark = paint("Faded shake",(.073,.046,.032),.734,.0)
    roof_glass = paint("Barrel",(.274,.404,.418),.22,.329)
    mass,ribs,panes,trim,arc,cap,entry,houses,roofing,pond,apron = [Form() for _ in range(11)]
    count = dict(great_hall_panes=0,rooflights=0,cedar_boards=0)

    def block(form,x0,x1,y0,y1,z0,z1,key):
        form.box(((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0),key)

    # Low gallery and service ranges are all below the main roof. Hold the
    # central axis open at the stepped edge of the Great Hall.
    for a,b,c,d,top in (
            (-34.46,-5.442,31.277,39.557,79.314),(-30.623,-5.442,25.013,31.277,78.831),
            (-26.962,-5.442,16.851,25.013,78.215),(-31.618,-15.508,10.222,16.851,78.973),
            (-15.508,-5.442,8.078,16.851,78.324),(-5.442,9.786,8.078,39.557,78.167),
            (.019,9.786,1.298,8.078,78.057),(9.786,39.204,.346,17.926,78.179),
            (9.786,39.204,17.926,39.557,75.537),(39.204,70.267,-23.041,17.926,78.708),
            (70.267,99.217,-23.041,1.816,78.815),(99.217,110.88,-23.041,-2.822,79.077),
            (70.267,99.217,1.816,16.812,75.294),(39.204,90.549,17.926,39.557,75.377),
            (70.267,90.549,16.812,17.926,75.377),(-24.692,73.421,39.557,45.873,76.041),
            (-25.467,74.405,45.873,55.236,76.987),(13.556,59.485,55.236,64.219,75.448)):
        block(mass,a,b,c,d,67.859,top,cast)
        block(cap,a-.057,b+.057,c-.057,d+.057,top,top+.128,membrane)
        for y in (c,d):
            cap.box(((a+b)*.5,y,top+.099),(b-a+.109,.131,.236),shade)
        for x in (a,b):
            cap.box((x,(c+d)*.5,top+.099),(.131,d-c,.236),shade)
        if d-c>8.:
            for x in np.arange(a+1.224,b,1.225):
                cap.box((x,(c+d)*.5,top+.137),(.025,d-c,.031),shade)

    # Glass end wall below a family of six precast channels. Successive
    # bays set back ten feet and rise by four feet six inches. The central
    # clear span is three times the side spacing, following A3.1.
    xc = .681
    step = 3.6576
    floor = 70.342
    for j in range(6):
        y = 73.63-3.048*j
        z = 85.769-1.3716*j
        w = (1.5+j)*step
        a,b=xc-w,xc+w
        block(ribs,a-1.807,b+1.807,y-1.029,y+.831,z-.307,z,pale)
        for yy in (y-1.018,y+.808):
            block(ribs,a-1.807,b+1.807,yy-.146,yy+.146,z-1.829,z-.215,cast)
            trim.box((xc,yy+.144,z-1.776),(2*w+3.622,.067,.057),shade)
        for x in (a,b):
            block(ribs,x-.208,x+.208,y-.776,y+.676,69.324,z-.271,light)
            block(trim,x-.236,x+.236,y-.799,y+.699,69.601,70.684,shade)
            for h in np.arange(71.2,z-.821,1.525):
                trim.box((x,y+.682,h),(.417,.027,.013),shade)
        # Faces and return glazing are continuous through to the next bay.
        runs = [(a+.199,b-.199)] if not j else [(a+.199,a+step-.193),(b-step+.193,b-.199)]
        for x1,x2 in runs:
            high = z-1.738
            n = 4 if not j else 2
            m = max(3,10-j)
            pitch = (x2-x1)/n
            height = (high-floor)/m
            block(mass,x1,x2,y-.432,y-.228,68.488,high,slate)
            block(ribs,x1,x2,y-.674,y+.178,69.407,floor+.073,shade)
            for l in range(n):
                x = x1+pitch*(l+.5)
                for k in range(m):
                    q = floor+(k+.5)*height
                    panes.box((x,y-.148,q),(pitch-.022,.083,height-.018),
                              glass[(j+l+int(k>m*.69))%5])
                    count["great_hall_panes"] += 1
                trim.box((x1+pitch*l,y-.076,(floor+high)*.5),(.033,.084,high-floor),slate)
            for k in range(m+1):
                trim.box(((x1+x2)*.5,y-.081,floor+k*height),(x2-x1,.083,.024),steel)
        for x in (a,b):
            block(mass,x-.096,x+.096,y-3.077,y-.21,69.043,z-1.018,glass[3])
            for q in np.arange(70.542,z-1.068,1.3716):
                trim.box((x,y-1.647,q),(.248,2.796,.024),slate)
        # Quarter-barrel skylights bridge adjacent channels.
        for k in range(12):
            def edge(t):
                return y-2.229+1.229*sin(t),z-1.3716+1.351*cos(t)
            yy,h=edge(k*pi/24)
            Y,H=edge((k+1)*pi/24)
            v=[(a,yy,h),(b,yy,h),(b,Y,H),(a,Y,H)]
            arc.add(v,[(0,1,2,3),(3,2,1,0)],roof_glass)
            for x in np.linspace(a,b,4+2*j):
                arc.stem((x,yy,h),(x,Y,H),.038,.038,steel,6)
        count["rooflights"] += 1
        block(cap,a,b,y-3.055,y-.385,z-2.337,z-1.571,shade)
    block(mass,-4.481,5.938,73.241,73.551,70.181,72.544,glass[1])
    for x in np.linspace(-4.54,5.942,7):
        trim.box((x,73.547,71.467),(.057,.144,2.208),steel)

    # The southern portico, glazed vestibule and side ranges. The outer
    # door pair is inset to pin 467. Pin 219 sits at the loading corner.
    def front(x,y,a):
        r = Matrix.Rotation(a,3,"Z")
        def box(form,u,d,z,w,t,h,key):
            form.box(Vector((x,y,z))+r @ Vector((u,-d,0)),(w,t,h),key,r)
        return box
    def screen(x,y,a,width,z,h,n):
        b = front(x,y,a)
        b(panes,0,.035,z+h*.5,width,.102,h,black)
        for i in range(n):
            b(panes,width*((i+.5)/n-.5),.113,z+h*.5,width/n-.044,.096,h-.078,rng.choice(glass))
        for i in range(n+1):
            b(trim,width*(i/n-.5),.174,z+h*.5,.067,.148,h+.072,steel)
        for v in (0.,h*.7,h):
            b(trim,0,.15,z+v,width,.097,.064,slate)

    for x,y,a,w,z,h,n in ((4.873,1.29,0,9.691,72.798,4.176,7),
                            (23.812,.32,0,27.38,74.582,2.515,15),
                            (70.267,-23.05,0,49.56,75.774,2.206,33),
                            (110.91,-12.922,pi/2,17.371,73.961,3.323,10),
                            (99.223,5.758,pi/2,16.511,71.276,3.392,12),
                            (40.63,64.234,pi,34.107,70.48,3.851,20),
                            (67.714,55.236,pi,10.996,70.91,4.257,7),
                            (-16.336,8.064,0,1.358,74.802,2.069,1),
                            (-23.62,10.193,0,15.515,74.965,2.572,9)):
        screen(x,y,a,w,z,h,n)
    for x,y,a,n in ((1.979,1.331,0,2),(99.227,-.554,pi/2,1)):
        b = front(x,y,a)
        z = g(x,y)+.013
        for k in range(n):
            u = 1.155*(k-(n-1)*.5)
            b(entry,u,.239,z+1.303,1.137,.116,2.594,black)
            b(entry,u,.315,z+1.347,1.018,.083,2.248,glass[2])
            b(entry,u,.364,z+.155,1.093,.043,.212,zinc)
            for v in (-.546,.546):b(entry,u+v,.334,z+1.321,.066,.118,2.563,steel)
            b(entry,u+(.423 if not k else -.423),.446,z+1.021,.032,.042,.496,zinc)
            b(entry,u,.444,z+2.451,.259,.039,.073,zinc)
    for j in range(5):
        y = 1.066-j*1.014
        block(entry,-1.003,6.574,y-.163,y+.161,76.783,77.388,cast)
        block(entry,-.813,6.416,y-.869,y-.127,76.912,76.971,roof_glass)
    for x in (-.608,6.013):
        block(mass,x-.181,x+.181,-2.688,1.421,76.658,77.184,cast)
        block(mass,x-.223,x+.223,-2.728,-2.17,g(x,-2.4)-.144,76.858,pale)
    for x in np.linspace(42.211,108.631,18):
        block(trim,x-.158,x+.162,-23.431,-23.012,73.079,78.641,shade)
        for j in range(7):
            trim.box((x,-23.449,74.115+j*.584),(.105,.044,.064),base)
    for i in range(7):
        block(arc,50.51+i*2.271,52.682+i*2.271,-4.938,1.146,78.846,79.462,roof_glass)
        block(trim,50.512+i*2.271,50.581+i*2.271,-5.012,1.16,78.824,79.539,zinc)

    # Draw the two outdoor architectural structures separately in the
    # measured oblique orientation. No ceremonial objects or carvings.
    for x,y,w,d,lo,top in ((-42.881,81.203,6.851,6.94,73.482,74.927),
                            (-49.948,91.327,12.381,12.547,75.118,77.177)):
        a = radians(21.82)
        r = Matrix.Rotation(a,3,"Z")
        def hp(u,v,z):return Vector((x,y,z))+r @ Vector((u,v,0))
        houses.box(hp(0,0,(69.883+lo)*.5),(w,d,lo-69.883),dark,r)
        for side in (-1,1):
            for i in range(round(w/.333)):
                u = (i+.5)*w/round(w/.333)-w*.5
                z = top-abs(u)*2*(top-lo)/w
                houses.box(hp(u,side*d*.5,(z+70.427)*.5),(w/round(w/.333)-.008,.098,z-70.427),
                           cedar if rng.random()<.68 else wood,r)
                count["cedar_boards"] += 1
            for i in range(round(d/.381)):
                v = (i+.5)*d/round(d/.381)-d*.5
                houses.box(hp(side*w*.5,v,(lo+70.33)*.5),(.103,d/round(d/.381)-.007,lo-70.33),
                           wood if rng.random()<.64 else cedar,r)
                count["cedar_boards"] += 1
            for i in range(13):
                t,u = i/13.,(i+1)/13.
                def ridge(v,j):return hp(side*(w*.5+.526)*j,v*(d*.5+.62),top-(top-lo+.146)*j)
                corners = [ridge(-1,t),ridge(-1,u),ridge(1,u),ridge(1,t)]
                roofing.add(corners,[(0,1,2,3) if side>0 else (3,2,1,0)],dark)
                roofing.stem(corners[1],corners[2],.082,.082,wood,8)
            for v in np.linspace(-d*.475,d*.475,5):
                houses.stem(hp(side*w*.5,v,70.271),hp(side*w*.5,v,lo+.027),.155,.136,dark,10)
        roofing.stem(hp(0,-d*.5-.787,top),hp(0,d*.5+.787,top),.144,.144,cedar,10)

    # The Yosef Wosk pond follows the UBC water polygon. Retain a level
    # reflective pool and let the banks of the original ground cut its rim.
    pts = [Vector((x,y,69.901)) for x,y in POND]
    faces = tessellate_polygon([pts])
    pond.add(pts,[tuple(row) for row in faces],pool)
    for j,(x,y) in enumerate(POND):
        u,v = POND[j-1]
        n = max(1,round(hypot(u-x,v-y)*2.61))
        for i in range(n):
            a,b = x+(u-x)*i/n,y+(v-y)*i/n
            a+=rng.uniform(-.312,.312)
            b+=rng.uniform(-.212,.212)
            scale = rng.uniform(.072,.275)
            pond.crown((a,b,g(a,b)-.011),(scale,scale*.857,scale*.622),
                       rng.choice((shade,stone,base)),rng,1)
    for i in range(9):
        for j in range(10):
            x,y = -1.931+i*.554,-7.079+j*.653
            pts = [(a,b,g(a,b)+.016) for a,b in ((x,y),(x+.546,y),(x+.546,y+.645),(x,y+.645))]
            apron.add(pts,[(0,1,2),(0,2,3)],slab if (i+j)%7 else stone)

    for title,form,bevel in (("Museum ranges",mass,.007),("Precast portal",ribs,.012),
            ("Corbel glazing",panes,0.),("Backsets and clips",trim,0.),
            ("Barrel skylights",arc,0.),("Roof fields",cap,0.),("Entry",entry,.003),
            ("Outdoor buildings",houses,0.),("Cedar roof",roofing,0.),
            ("Yosef Wosk pond",pond,0.),("Entry flags",apron,0.)):
        ob = gm.asset(col,TAG+title,form,bevel,np.mean(form.v,axis=0))
        ob.parent = frame
        ob.location = garden(*ob.location)
        ob.rotation_euler.z = radians(40.)
        if bevel:ob.modifiers[0].segments=2
        if form in (mass,ribs,houses):ob["collider"]="mesh"
    for key,x,y,aim,lens in ((VIEW,-3.417,-15.182,(2.493,4.448,75.877),24.75),
                              ("MuseumPond",14.061,98.017,(.633,68.617,76.213),24.06)):
        camera(col,key,garden(x,y,g(x,y)+1.645),garden(*aim),lens).parent = frame
    return dict(uid=UID,cameras=[VIEW,"MuseumPond"],meshes=sum(o.type=="MESH" for o in col.objects),
                trimeshes=3,**count)

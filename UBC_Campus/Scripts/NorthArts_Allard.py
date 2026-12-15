"""Allard Hall at 1822 East Mall. Pending user testing."""
from math import atan2, hypot, pi
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form

MODULE, VIEW, UID = "AllardHall", "AllardFront", "VBL10104"
TAG = "ALRD | "
CAST = "Architecture/concrete_wall_007_base.jpg"
GRIT = "Ground/gravel_concrete_02_Diffuse.jpg"
WOOD = "Architecture/fine_grained_wood_base.jpg"
SCANS = {TAG+k:(CAST,v) for k,v in {
    "Board mark":[1.191,1.167,1.103], "Limestone":[1.461,1.374,1.206],
    "Pale return":[1.763,1.712,1.593], "Exposed edge":[.815,.807,.767],
    "Plinth":[.632,.669,.655], "Roof":[.354,.391,.426]}.items()}
SCANS.update({TAG+"Deck":(GRIT,[1.025,.946,.886]), TAG+"Washed":(GRIT,[.782,.778,.739]),
              TAG+"Ash":(WOOD,[1.35,.907,.52])})


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,"184 | East Mall · Allard Hall",MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBC ALRD, doors 130/311/363, UBC Properties Trust, HRDEM 1m"
    col["status"] = "Pending user testing"
    rng = Random(10104)

    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = "alrd_"+name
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

    def solid(name,x,y,z,w,d,h):
        ob = bpy.data.objects.new(TAG+name,None)
        col.objects.link(ob)
        ob.location = (x,y,z)
        ob.parent = frame
        ob.empty_display_size = .03
        ob["collider"] = "box"
        ob["size_m"] = [w,d,h]

    cast,cream,pale,edge,base,membrane,deck,grit,ash = map(scan,SCANS)
    glass = [use("Street | Reflected daylight "+str(i)) for i in range(5)]
    steel,zinc,black,white,soil = map(use,("Garden | Pewter","Garden | Aluminium",
                                         "Street | Black gasket","Barber | Opal","Garden | Earth"))
    def paint(label,rgb,rough=.431,metal=.2):
        key = "alrd_"+label
        gm.basic(key,rgb,rough,metal,TAG+label)
        return key

    green = [paint("Frit "+str(i),rgb,.27,.374) for i,rgb in enumerate(
        ((.246,.339,.247),(.273,.34,.263),(.286,.379,.297),(.33,.397,.324)))]
    lime = paint("Library glass",(.152,.324,.042),.193,.372)
    bronze = paint("Aluminium",(.063,.072,.067),.327,.456)
    charcoal = paint("Screens",(.106,.123,.132),.493,.573)
    moss = [paint("Sedge "+str(i),rgb,.53,.0) for i,rgb in enumerate(
        ((.034,.064,.011),(.097,.159,.022),(.157,.192,.063)))]
    core,wall,roof,panes,bars,doors,entry,court,grasses,letter = [Form() for _ in range(10)]
    count = dict(bays=0,frontages=0,doors=0,reeds=0)

    def block(form,x0,x1,y0,y1,z0,z1,key,hit=None):
        args = ((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5), (x1-x0,y1-y0,z1-z0)
        form.box(*args,key)
        if hit:solid(hit,*args[0],*args[1])

    def face(x,y,angle):
        rot = Matrix.Rotation(angle,3,"Z")
        def box(form,u,d,z,w,t,h,key):
            p = Vector((x,y,z))+rot @ Vector((u,-d,0.))
            form.box(p,(w,t,h),key,rot)
        return box

    def portal(b,u,z,w=1.992,n=2):
        b(doors,u,.039,z+1.465,w+.148,.186,2.925,black)
        b(doors,u,.143,z+2.588,w-.045,.033,.54,rng.choice(glass))
        for i in range(n):
            v = u+w*((i+.5)/n-.5)
            b(doors,v,.145,z+1.203,w/n-.114,.047,2.014,glass[3])
            b(doors,v,.163,z+.142,w/n-.047,.098,.216,steel)
            b(doors,v,.185,z+.109,w/n-.088,.081,.112,zinc)
            a = v+(1 if i==0 else -1)*(w/n*.5-.136)
            for h in (.876,1.287):
                b(doors,a,.236,z+h,.031,.137,.031,zinc)
            b(doors,a,.291,z+1.081,.032,.04,.468,zinc)
            b(doors,v,.184,z+2.165,.265,.076,.094,zinc)
        for i in range(n+1):
            b(doors,u+w*(i/n-.5),.174,z+1.457,.085,.128,2.883,steel)
        for h in (.024,2.263,2.898):
            b(doors,u,.173,z+h,w+.091,.129,.074,steel)
        b(doors,u,.217,z+.021,w+.184,.204,.048,zinc)
        count["doors"] += 1

    # First-floor pilotis at the two north ends and the East Mall portal.
    # The bridge drops a full level beneath the two courtyard wings.
    for a,b,c,d,lo,hi in (
            (133.51,145.978,221.765,230.659,87.534,100.069),
            (131.363,145.978,230.659,245.625,87.534,100.069),
            (133.01,145.978,245.625,278.631,87.534,100.069),
            (132.95,145.162,278.631,284.65,87.534,99.992),
            (145.978,151.991,224.331,278.631,87.534,100.082),
            (146.73,152.011,278.631,280.331,87.534,100.082),
            (151.991,160.949,224.332,249.714,87.534,99.834),
            (151.991,160.949,249.714,261.632,87.534,96.033),
            (160.949,162.478,224.332,258.528,87.534,99.867),
            (162.478,168.973,224.332,279.283,87.534,99.862),
            (168.973,196.082,224.119,282.934,87.534,99.975)):
        block(core,a,b,c,d,lo,hi,pale,"Wing")
        block(roof,a,b,c,d,hi,hi+.075,membrane)
        block(wall,a-.012,b+.012,c-.012,d+.012,lo-.168,lo,ash)

    for a,b,c,d in ((134.094,146.222,223.618,282.973),
                     (132.035,134.094,230.713,245.623),
                     (146.222,152.011,224.385,278.455),
                     (152.011,160.951,224.394,261.617),
                     (160.951,162.478,224.365,258.539),
                     (162.478,195.428,224.991,278.877),
                     (169.66,195.428,278.877,281.582)):
        block(core,a,b,c,d,81.016,87.535,base,"Ground")
    block(core,151.343,169.737,222.456,224.419,87.53,90.905,pale,"South projection")
    block(roof,151.338,169.742,222.441,224.432,90.889,91.031,zinc)

    # High services return at the back of the central atrium.
    for a,b,c,d in ((139.482,146.131,234.312,249.696),(146.13,171.817,234.317,245.428),
                     (171.813,192.23,234.319,258.051)):
        block(roof,a,b,c,d,99.61,104.986,edge)
        block(roof,a-.096,b+.096,c-.067,d+.073,104.982,105.134,zinc)
        for j in range(23):
            z = 100.266+j*.195
            for x in (a,b):roof.box((x,(c+d)*.5,z),(.137,d-c,.063),zinc)
            for y in (c,d):roof.box(((a+b)*.5,y,z),(b-a,.124,.063),zinc)
        for i in range(3):
            x = a+(i+.5)*(b-a)/3
            roof.stem((x,c+1.459,105.077),(x,c+1.459,105.343),.262,.262,steel,12)
    for i in range(6):
        x=152.373+i*1.473
        block(roof,x,x+1.409,249.831,260.858,96.106,96.211,glass[2])
        block(roof,x-.041,x+.031,249.731,260.851,96.095,96.295,zinc)

    def sweep(x,y,angle,w,n,levels,frit=False,ledge=False):
        b = face(x,y,angle)
        count["frontages"] += 1
        pitch = w/n
        for k in levels:
            z = (83.438,87.532,91.676,95.814)[k]
            h = 4.083
            b(wall,0,.074,z+h*.5,w,.156,h,bronze)
            for i in range(n):
                u = (i+.5)*pitch-w/2
                panel = rng.choice(green)
                b(panes,u,.167,z+1.983,pitch-.035,.081,h-.16,rng.choice(glass))
                if frit and (i+2*k)%5==2:
                    b(panes,u-.237*pitch,.243,z+1.974,pitch*.432,.027,h-.194,lime)
                    b(bars,u-.011,.32,z+1.981,.037,.12,h-.126,steel)
                if not frit and k:
                    b(panes,u,.213,z+.656,pitch-.042,.044,1.201,panel)
                    b(panes,u,.213,z+3.708,pitch-.042,.044,.666,panel)
                    if rng.random()<.335:
                        for j in range(rng.randrange(4,17)):
                            b(bars,u,.232,z+3.323-j*.062,pitch-.058,.019,.055,edge)
                count["bays"] += 1
            for j in range(n+1):
                b(bars,j*pitch-w/2,.263,z+h*.5,.061,.163,h+.061,steel)
            for a in ((.051,1.228,3.385,4.079) if k and not frit else (.058,3.074,4.078)):
                b(bars,0,.256,z+a,w+.061,.156,.057,steel)
            if ledge:
                b(wall,0,.354,z-.059,w+.077,.879,.176,pale)
        return b

    ground = (0,)
    upper = (1,2,3)
    # Upper bay towards East Mall and recessed ground-floor screen.
    west = -pi/2
    east = pi/2
    sweep(131.355,238.028,west,14.597,10,upper)
    sweep(132.024,235.398,west,9.341,7,ground)
    sweep(132.972,262.06,west,30.146,21,(1,2))
    sweep(132.974,264.017,west,33.998,24,(3,))
    sweep(134.082,264.579,west,36.56,24,ground)
    sweep(133.486,226.21,west,7.052,5,upper)
    sweep(134.064,226.943,west,6.354,4,ground)

    # The west library block projects on the north. Oversailing soffits
    # terminate the wings at different depths either side of the garden.
    sweep(138.897,284.655,pi,11.682,8,(1,2))
    sweep(138.858,282.985,pi,9.568,6,ground)
    sweep(139.642,221.734,0,11.046,8,(1,2,3))
    sweep(190.29,282.953,pi,9.843,7,(1,2,3))
    sweep(176.538,282.942,pi,14.497,10,(1,2,3),True)
    sweep(181.452,281.598,pi,23.107,16,ground,True)
    sweep(165.72,279.302,pi,6.16,4,(0,1,2,3),True)
    for x,y,w in ((139.062,284.615,12.495),(139.69,221.757,12.665)):
        block(wall,x-w/2,x+w/2,y-2.174,y+2.174,100.106,100.327,ash)
        block(roof,x-w/2-.067,x+w/2+.067,y-2.211,y+2.216,100.313,100.479,zinc)
    sweep(196.101,253.29,east,55.39,38,(2,))
    for y,w in ((230.012,9.579),(256.377,13.371),(276.031,10.13)):
        sweep(196.11,y,east,w,round(w/1.51),(1,3))
        sweep(195.446,y,east,w,round(w/1.51),ground)
    # Central glass bridge and lime-coloured frit along the inner library.
    sweep(156.487,261.668,pi,8.712,7,(0,1,2),True)
    sweep(162.466,269.883,west,18.421,14,(0,1,2,3),True)
    sweep(152.035,270.275,east,15.244,11,(0,2,3))
    for j in range(6):
        court.box((152.095,269.912,87.634+j*.734),(.152,15.812,.016),edge)
    # Large white-brick reveal frames the high south curtain.
    sweep(175.819,224.111,0,36.93,25,(2,3))
    sweep(160.562,222.416,0,18.055,12,(1,))
    sweep(148.652,224.279,0,4.48,3,(1,2,3),True)
    sweep(172.889,224.963,0,21.259,15,ground)
    block(wall,157.053,196.101,223.755,224.22,99.187,100.085,pale)
    block(wall,157.089,158.245,223.732,224.16,91.645,100.096,pale)
    block(wall,194.558,196.113,223.738,224.171,91.599,99.208,pale)
    for j in range(10):
        wall.box((176.574,223.742,99.235+j*.081),(38.814,.034,.009),cream)
    for x in (132.96,196.103):
        for j in range(17):
            y = 250+j*1.823
            wall.box((x,y,99.518),(.049,.013,.973),edge)
    for x in (138.741,141.102,143.442):
        block(bars,x-.047,x+.047,221.678,222.174,88.75,99.902,zinc)

    # Door locations from the three UBC points.
    for x,y,a in ((131.367,243.426,west),(156.258,224.372,0),(196.257,240.293,east)):
        b = face(x,y,a)
        z = g(x,y)+.038
        b(entry,0,-.412,z+1.911,4.108,.832,3.834,black)
        portal(b,0,z,2.047,2)
        for side in (-1,1):
            b(entry,1.558*side,.127,z+1.485,.934,.102,2.961,glass[3])
            b(entry,1.992*side,.193,z+1.923,.094,.13,3.836,steel)
        b(entry,0,.154,z+3.425,3.95,.103,.731,glass[2])
        b(entry,0,.817,z+3.894,5.723,2.116,.131,ash)
        b(entry,0,.814,z+3.988,5.829,2.204,.065,zinc)
        for k in range(5):
            b(entry,(k-2)*1.121,.69,z+3.801,.204,.204,.029,white)
    _name(col,letter,black,"ALLARD HALL",130.992,243.519,87.813,.472)

    # Driveway 178. The orange wood returns behind the two service doors
    # and the lone ribbed overhead shutter. The enclosure opens to the east.
    cladding = paint("Service cedar",(.443,.156,.061),.523,.02)
    worn = paint("Cedar ends",(.274,.114,.049),.566,.02)
    dock = face(195.428,245.377,east)
    dz = g(196.334,245.377)
    dock(entry,0,.016,dz+1.91,11.414,.093,3.911,worn)
    for j in range(28):
        dock(entry,0,.081,dz+.071+j*.138,11.414,.063,.128,cladding)
    dock(entry,.65,.137,dz+1.728,4.409,.145,3.458,black)
    for j in range(32):
        dock(entry,.65,.241,dz+.057+j*.102,4.113,.102,.094,zinc)
    for side in (-1,1):
        dock(entry,.65+side*2.123,.281,dz+1.727,.097,.162,3.357,steel)
        dock(entry,.65+side*2.262,.486,dz+.454,.236,.352,.914,black)
    dock(entry,.65,.408,dz+3.482,4.466,.383,.246,steel)
    for j in range(20):
        dock(entry,-3.219,.193,dz+.357+j*.135,1.324,.171,.088,charcoal)
    for x in (196.09,198.384):
        z0 = g(x,250.18)
        block(court,x-.098,x+.098,249.244,251.18,z0-.139,z0+1.821,cast)
        solid("Utility wall",x,250.212,z0+.807,.196,1.936,1.962)
    for y in (243.493,248.509):
        z0 = g(196.677,y)
        entry.stem((196.677,y,z0-.136),(196.677,y,z0+.912),.078,.078,steel,12)
        solid("Dock post",196.677,y,z0+.413,.152,.152,.947)

    # North garden on the planted return of hardscape 700. Slip joints in
    # low granite walls and a timber rebate along the seating edge.
    for x,y,w,d in ((155.737,267.132,5.836,.334),(155.686,274.563,5.733,.391),
                    (158.707,270.932,.317,7.867),(151.298,214.893,3.67,.714),
                    (144.556,214.876,3.641,.71),(137.541,214.816,3.638,.713)):
        z = g(x,y)
        court.box((x,y,z+.172),(w,d,.448),grit)
        solid("Seating",x,y,z+.21,w,d,.42)
        for j in range(4):
            court.box((x,y+d*(j-1.5)*.239,z+.417),(w+.01,d*.217,.061),ash)
    for i in range(132):
        x,y = rng.uniform(153.128,158.169),rng.uniform(267.552,274.133)
        z = g(x,y)
        if i%9==0:court.crown((x,y,z+.036),(.274,.363,.231),base,rng,1)
        for j in range(16):
            r = Matrix.Rotation(rng.uniform(0,6.283),3,"Z")
            h = rng.uniform(.176,.624)
            pts = [Vector((x,y,z))+r @ Vector(p) for p in
                   ((0,-.012,0),(.101,-.01,h*.84),(.236,0,h),(.104,.01,h*.82),(0,.012,0))]
            grasses.add(pts,[(0,1,3,4),(1,2,3),(4,3,1,0),(3,2,1)],rng.choice(moss))
            count["reeds"] += 1
    for i in range(6):
        x,y = 129.555,231.497+i*1.31
        z = g(x,y)
        for u in (-.368,.368):
            entry.stem((x+u,y,z-.056),(x+u,y,z+.81),.028,.028,zinc,10)
        entry.stem((x-.368,y,z+.81),(x+.368,y,z+.81),.028,.028,zinc,10)

    for title,form,bevel in (("Wings",core,.009),("Masonry",wall,.004),("Services",roof,0.),
            ("Glass and frit",panes,0.),("Mullions",bars,0.),("Approach",entry,.004),
            ("Door sets",doors,.004),("Courtyard",court,0.),("Reeds",grasses,0.),
            ("Sign",letter,0.)):
        ob = gm.asset(col,TAG+title,form,bevel,np.mean(form.v,axis=0))
        ob.parent = frame
        if bevel:ob.modifiers[0].segments=2
    for name,x,y,aim,lens in ((VIEW,144.14,203.971,(155.613,225.115,90.238),19.24),
                              ("AllardCourt",157.922,283.65,(157.523,264.071,89.227),21.64)):
        camera(col,name,(x,y,g(x,y)+1.64),aim,lens).parent = frame
    return dict(uid=UID,cameras=[VIEW,"AllardCourt"],meshes=sum(o.type=="MESH" for o in col.objects),
                boxes=sum(o.get("collider")=="box" for o in col.objects),**count)


def _name(col,form,key,text,x,y,z,size):
    curve = bpy.data.curves.new("West inscription","FONT")
    curve.body = text
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    curve.resolution_u = 3
    label = bpy.data.objects.new("Letter source",curve)
    col.objects.link(label)
    drawn = label.evaluated_get(bpy.context.evaluated_depsgraph_get())
    pattern = drawn.to_mesh()
    try:
        form.add([(x,y-v.co.x,z+v.co.y) for v in pattern.vertices],
                 [f.vertices[:] for f in pattern.loop_triangles if f.area>1.e-7],key)
    finally:
        drawn.to_mesh_clear()
        bpy.data.objects.remove(label,do_unlink=True)
        bpy.data.curves.remove(curve)

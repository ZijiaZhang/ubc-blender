"""Place Vanier west edge. Pending user testing."""
from math import atan2, hypot, pi
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade
import Garden_Materials as gm
from Maquette import Form
from NorthArts_VanierNorth import brick_finishes, residences

MODULE = "VanierWest"
TITLE = "264 | Place Vanier · western residences"
PREFIX = "Vanier west | "
SCANS = brick_finishes(PREFIX)
VIEWS = (("KoreaFront",-532.836,-67.561,(-551.995,-52.834,82.484),20.018),
         ("MonterreyFront",-536.55,-101.11,(-549.723,-124.815,83.341),22.823))

HOUSES = (
    ("VNR02","VBL10360",88.427,(358,-526.0683,-187.3263,1),(
        (-529.017,-150.822), (-529.025,-148.178), (-534.995,-148.197), (-534.986,-150.843),
        (-535.502,-150.845), (-535.486,-156.347), (-536.709,-156.351), (-536.672,-168.039),
        (-535.325,-168.035), (-535.255,-190.006), (-534.531,-190.004), (-534.514,-195.354),
        (-531.290,-195.345), (-531.301,-191.804), (-529.589,-191.799), (-529.588,-192.149),
        (-527.335,-192.142), (-527.342,-189.959), (-526.068,-189.954), (-526.074,-183.651),
        (-521.835,-183.641), (-521.835,-171.334), (-525.142,-171.331), (-525.076,-150.819),
    )),
)


def build(scene):
    stats = residences(scene,TITLE,MODULE,PREFIX,SCANS,HOUSES,VIEWS)
    col = bpy.data.collections[TITLE]
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)
    def use(name):
        return MODULE+"_"+name
    def paint(label,rgb,rough=.4,metal=.28):
        key = MODULE+"_"+label
        gm.basic(key,rgb,rough,metal,PREFIX+label)
        return key

    mortar,red,tan,pale,burnt,cast,edge,cap,stone = map(use,SCANS)
    black,steel,zinc,opal = map(use,("Street | Black gasket","Garden | Pewter",
                                   "Garden | Aluminium","Barber | Opal"))
    glass = [use("Street | Reflected daylight "+str(i)) for i in range(5)]
    cream = paint("Buff",(.574,.409,.253),.697,.01)
    slate = paint("Charcoal",(.072,.08,.085),.343,.493)
    screen = paint("Satin metal",(.363,.387,.391),.494,.438)
    warm = paint("Soffit",(.29,.164,.086),.471,.062)
    stats["lights"] = 0

    # Two six-storey buildings of different hands frame the western lawn.
    # Their respective east ends and returns follow the UBC turning points.
    for code,uid,top,wings,facades,doors in (
        ("VNR06","VBL10269",92.072,
         ((-564.354,-552.329,-76.944,-44.996),(-563.395,-552.329,-81.732,-76.944),
          (-561.181,-539.581,-44.996,-42.893),(-564.015,-559.008,-42.893,-31.851),
          (-559.008,-557.815,-42.893,-35.214),(-557.815,-528.527,-42.893,-31.308),
          (-528.527,-526.244,-43.323,-32.317),(-552.329,-539.578,-50.489,-44.996)),
         ((-564.373,-60.994,-pi/2,31.753,11),(-552.306,-66.151,pi/2,30.732,10),
          (-543.017,-31.278,pi,28.625,10),(-533.983,-42.912,0,10.382,4),
          (-545.709,-50.512,0,12.194,4),(-556.103,-81.754,0,4.771,0),
          (-526.222,-36.125,pi/2,5.118,0),(-560.067,-31.829,pi,2.486,0)),
         ((-550.916,-50.489,0),(-560.956,-81.734,0))),
        ("VNR12","VBL10367",92.982,
         ((-565.634,-553.446,-131.117,-99.445),(-564.405,-553.446,-99.445,-94.512),
          (-565.349,-554.332,-137.679,-132.343),(-561.432,-553.434,-132.343,-131.117),
          (-554.332,-551.972,-134.841,-131.117),(-553.446,-539.687,-131.117,-118.931),
          (-551.972,-528.647,-137.727,-131.117),(-539.687,-528.647,-131.117,-125.196),
          (-528.647,-525.451,-136.677,-125.843)),
         ((-565.643,-115.228,-pi/2,31.401,11),(-553.418,-106.787,pi/2,23.937,8),
          (-540.339,-137.764,0,22.915,8),(-533.988,-125.18,pi,10.817,4),
          (-546.495,-118.913,pi,13.339,4),(-561.751,-94.491,pi,4.644,0),
          (-525.437,-133.742,pi/2,5.232,0),(-561.916,-137.73,0,4.84,0)),
         ((-542.439,-118.934,pi),))):
        rng=Random(int(uid[3:]))
        body,walls,windows,details,entry,roof = [Form() for _ in range(6)]
        for a,b,c,d in wings:
            x,y=(a+b)*.5,(c+d)*.5
            base=top-18.221
            body.box((x,y,(base+top)*.5),(b-a,d-c,top-base),pale)
            roof.box((x,y,top+.076),(b-a,d-c,.162),cap)
            for dx in (a,b):
                roof.box((dx,y,top+.174),(.164,d-c+.142,.438),zinc)
            for dy in (c,d):
                roof.box((x,dy,top+.174),(b-a+.142,.167,.438),zinc)
            if d-c>20 or b-a>20:
                roof.box((x,y,top+.827),(3.576,4.197,1.412),screen)
                for j in range(7):
                    roof.box((x,y-2.133,top+.671+j*.091),(2.779,.096,.054),slate)
                roof.box((x,y,top+1.553),(3.647,4.26,.109),steel)

        def front(x,y,angle):
            m = Matrix.Rotation(angle,3,"Z")
            def box(form,u,d,z,w,t,h,key):
                form.box(Vector((x,y,z))+m @ Vector((u,-d,0.)),(w,t,h),key,m)
            return box
        for x,y,a,w,n in facades:
            f = front(x,y,a)
            if not n:
                # Full-height, two-column glazed stair ends. Each return
                # is framed at the same level as the floor channels.
                f(walls,0,.081,top-8.166,w+.112,.196,16.51,slate)
                for j in range(6):
                    z = top-.332-j*2.685
                    for side in (-1,1):
                        f(windows,w*side*.25,.202,z-1.264,w*.5-.058,.132,2.594,rng.choice(glass))
                    for u in (-w*.5,0.,w*.5):
                        f(details,u,.333,z-1.267,.062,.149,2.683,zinc)
                    for q in (0.,1.084,2.648):
                        f(details,0.,.346,z-q,w+.115,.139,.073,zinc)
                    stats["lights"]+=2
                continue
            f(walls,0,.031,top-1.512,w,.101,2.868,cast)
            for j in range(166):
                z = top-.118-j*.083
                f(walls,0,.085,z,w-.036,.024,.078,
                  rng.choice((red,tan,pale)) if j>=34 else cast)
            for j in range(6):
                z = top-.225-j*2.695
                f(walls,0,.159,z,w+.168,.267,.138,zinc)
                pitch = w/n
                for i in range(n):
                    u=(i+.5)*pitch-w*.5
                    if j==5 and abs(u)<w*.31 and w<14.:continue
                    width = 1.142 if i%3!=2 else 1.622
                    f(windows,u,.153,z-1.142,width+.128,.122,1.803,black)
                    f(windows,u,.244,z-1.142,width,.077,1.694,rng.choice(glass))
                    for v in (-1,1):
                        f(details,u+v*width*.5,.282,z-1.142,.066,.118,1.824,zinc)
                    for q in (.278,.857,2.027):
                        f(details,u,.283,z-q,width+.063,.124,.064,zinc)
                    f(details,u,.341,z-2.103,width+.217,.283,.052,cast)
                    if rng.random()<.367:
                        for q in range(7):
                            f(details,u,.288,z-.354-q*.062,width-.099,.024,.029,edge)
                    stats["lights"]+=1

        for x,y,a in doors:
            f = front(x,y,a)
            z = g(x,y)
            f(entry,0,.086,z+1.351,3.617,.251,2.788,slate)
            for v in (-1.,1.):
                f(entry,v*.532,.236,z+1.264,1.021,.142,2.494,zinc)
                f(entry,v*.532,.315,z+1.279,.892,.028,2.221,glass[2])
                f(entry,v*.151,.375,z+1.104,.039,.06,.518,steel)
                f(entry,v*1.423,.227,z+1.367,.608,.041,2.481,glass[3])
                f(entry,v*1.782,.227,z+1.983,.104,.104,.231,opal)
            f(entry,0,1.141,z+2.855,6.476,2.438,.146,steel)
            f(entry,0,1.121,z+2.766,6.198,2.422,.081,warm)
            for j in range(9):
                f(entry,(j-4)*.751,1.221,z+2.704,.107,2.377,.104,zinc)
            for u in (-2.493,2.493):
                f(body,u,1.941,z+1.294,.243,.246,2.874,red)
        for label,form,bevel in (("West residence",body,.009),("Spandrels",walls,0.),
                ("Room glass",windows,0.),("Metal framing",details,0.),("Door",entry,.004),
                ("Roof plant",roof,0.)):
            obj = gm.asset(col,code+" | "+label,form,bevel,np.mean(form.v,axis=0))
            obj.parent=frame
            obj["source_uid"]=uid
            if bevel:obj.modifiers[0].segments=2
            if form is body:obj["collider"]="mesh"
        stats["uids"].append(uid)
        stats["trimeshes"]+=1

    # VNRP is the small service structure to the north. Reproduce its
    # mapped shed envelope only. No internal equipment is represented.
    x,y = -555.741,-21.194
    z = g(x,y)
    pump,detail = Form(),Form()
    pump.box((x,y,z+2.117),(4.342,3.016,4.642),cast)
    detail.box((x,y,z+4.477),(4.642,3.344,.221),edge)
    detail.box((x,y,z+4.623),(4.697,3.404,.089),zinc)
    detail.box((x+2.209,y,z+1.227),(.104,1.311,2.478),steel)
    for j in range(13):
        detail.box((x+2.266,y,z+1.167+j*.068),(.089,.945,.044),slate)
    for label,form in (("Pump enclosure",pump),("Rain cap",detail)):
        obj=gm.asset(col,"VNRP | "+label,form,.006,np.mean(form.v,axis=0))
        obj.parent=frame
        obj["source_uid"]="VBL10416"
        if form is pump:obj["collider"]="mesh"
    stats["uids"].append("VBL10416")
    col["source_uids"]=",".join(stats["uids"])
    col["sources"]="UBC footprints and entrance survey, HRDEM, UBC Properties Trust, UBC Conferences"
    stats["trimeshes"]+=1
    stats["meshes"]=sum(ob.type=="MESH" for ob in col.objects)
    return stats

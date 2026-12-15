"""Anthropology and Sociology at 6303 Northwest Marine Drive. Pending user testing."""
from math import atan2, hypot, pi
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form

MODULE, VIEW, UID = "AnthropologyHall", "AnthropologyFront", "VBL10204"
TAG = "ANSO | "
CAST = "Architecture/concrete_wall_007_base.jpg"
GRIT = "Ground/gravel_concrete_02_Diffuse.jpg"
WOOD = "Architecture/fine_grained_wood_base.jpg"
SCANS = {TAG+k:(CAST,v) for k,v in {
    "Board mark":[1.191,1.167,1.103], "Limestone":[1.461,1.374,1.206],
    "Pale return":[1.613,1.574,1.441], "Exposed edge":[.815,.807,.767],
    "Plinth":[.632,.669,.655], "Roof":[.354,.391,.426]}.items()}
SCANS.update({TAG+"Deck":(GRIT,[1.025,.946,.886]), TAG+"Washed":(GRIT,[.782,.778,.739]),
              TAG+"Ash":(WOOD,[1.35,.907,.52])})


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,"224 | Northwest Marine · Anthropology and Sociology",MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBC ANSO, doors 159/218/222/259/794, DP24027 elevations, hardscape 749, HRDEM 1m"
    col["status"] = "Pending user testing"
    rng = Random(10204)

    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = "anso_"+name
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
    def paint(label,rgb,rough,metal):
        key = "anso_"+label
        gm.basic(key,rgb,rough,metal,TAG+label)
        return key

    iron = paint("Iron",(.038,.042,.048),.337,.517)
    cap = paint("Gravel",(.205,.217,.221),.711,.0)
    warm = paint("Stained boards",(.274,.143,.063),.643,.001)
    panel = paint("Frosted",(.358,.456,.457),.296,.363)
    foliage = [paint("Plant "+str(i),color,.612,.0) for i,color in enumerate(
        ((.066,.114,.034),(.113,.151,.056),(.154,.208,.068)))]
    core,cladding,trim,panes,doors,rail,roof,terrace,plants = [Form() for _ in range(9)]
    count = dict(doors=0,lights=0,bays=0,boulders=0)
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

    # Wing datums from A20-01 in the UBC DP24027 set. Divide the rooftop
    # parapets so the east court remains open and the planted south range
    # below does not acquire the west wing's taller silhouette.
    for a,b,c,d,top,label in (
            (-160.49,-107.877,409.214,421.486,78.645,"West"),
            (-127.42,-107.877,421.486,425.663,77.388,"West junction"),
            (-118.389,-107.877,425.663,437.63,76.025,"Middle link"),
            (-107.877,-99.542,406.694,437.63,76.025,"Vestibule"),
            (-99.542,-93.068,404.515,437.63,76.025,"Centre"),
            (-93.068,-92.14,416.97,437.63,76.025,"Return"),
            (-92.14,-64.63,401.681,416.97,73.594,"South"),
            (-94.09,-87.471,400.806,401.69,73.604,"South wall"),
            (-121.268,-111.442,437.63,474.828,76.027,"North"),
            (-111.442,-92.14,437.63,449.044,76.025,"Junction"),
            (-95.945,-86.151,450.366,454.976,76.025,"Stair"),
            (-95.945,-92.14,449.044,450.366,76.025,"Stair link"),
            (-92.14,-53.235,437.87,450.366,76.025,"East")):
        block(core,a,b,c,d,65.085,top,pale,label)
        block(roof,a,b,c,d,top,top+.108,cap)
        for x in (a,b):
            roof.box((x,(c+d)*.5,top+.165),(.146,d-c,.412),cast)
            roof.box((x,(c+d)*.5,top+.384),(.201,d-c+.128,.043),steel)
        for y in (c,d):
            roof.box(((a+b)*.5,y,top+.165),(b-a,.146,.413),cast)
            roof.box(((a+b)*.5,y,top+.384),(b-a+.138,.202,.043),steel)
        if b-a>12:
            for x in np.arange(a+1.631,b,1.631):
                roof.box((x,(c+d)*.5,top+.122),(.081,d-c,.044),edge)
    block(core,-93.068,-92.14,401.681,416.97,65.089,73.594,pale,"South link")
    block(core,-107.884,-99.538,404.514,406.715,75.734,76.041,cast)
    block(cladding,-107.884,-99.538,404.514,406.715,75.638,75.737,ash)
    # The diagram gives 2.62 to 2.905 m over the upper bands. The short
    # lowest lights on the north follow the varying exposed basement.
    west_z = ((70.47,73.17),(73.17,76.025),(76.025,78.645))
    east_z = ((67.375,70.26),(70.26,73.12),(73.12,76.025))
    central_z = ((69.79,73.12),(73.12,76.025))
    def bank(x,y,a,w,n,levels,slim=False):
        f = face(x,y,a)
        pitch = w/n
        for i,(lo,hi) in enumerate(levels):
            h = hi-lo
            if i>0 or lo>=73.12:
                f(cladding,0,.041,lo+.451,w,.122,.876,cream)
                for v in np.arange(-w*.5+.28,w*.5,.293):
                    f(trim,v,.106,lo+.449,.012,.017,.831,edge)
            for j in range(n):
                u = (j+.5)*pitch-w*.5
                z = lo+(.91 if h<2.8 or i>0 else 1.051)
                l = hi-.241-z
                span = pitch-(.545 if slim else .393)
                count["bays"] += 1
                f(panes,u,.073,z+l*.5,span+.106,.138,l+.094,black)
                m = max(2,round(span/1.043))
                for k in range(m):
                    v = u+span*((k+.5)/m-.5)
                    key = panel if rng.random()<.183 else rng.choice(glass)
                    f(panes,v,.165,z+l*.5,span/m-.033,.067,l-.041,key)
                    if rng.random()<.364:
                        for t in range(rng.randrange(2,14)):
                            f(trim,v,.202,z+l-.046-t*.052,span/m-.061,.024,.031,edge)
                    count["lights"] += 1
                for k in range(m+1):
                    f(trim,u+span*(k/m-.5),.21,z+l*.5,.047,.117,l+.096,steel)
                for h0 in (z,z+l):
                    f(trim,u,.209,h0,span+.083,.121,.047,zinc)
                f(cladding,u,.204,z-.059,span+.146,.212,.074,pale)
                f(trim,u,.311,z-.094,span+.131,.025,.016,base)
                f(cladding,u-pitch*.5,.087,(lo+hi)*.5,.273,.223,h-.032,pale)
        f(trim,0,.127,levels[-1][1]-.124,w+.092,.251,.167,zinc)
        f(trim,0,.106,levels[-1][1]-.254,w,.23,.022,iron)
    bank(-134.132,409.205,0.,51.714,11,west_z[1:])
    bank(-143.899,421.488,pi,32.429,7,west_z[1:])
    bank(-122.787,425.67,pi,8.609,2,west_z)
    bank(-121.281,455.679,-pi*.5,35.518,8,east_z,True)
    bank(-111.431,462.527,pi*.5,23.593,5,east_z,True)
    bank(-74.523,437.859,0.,34.118,7,east_z[1:])
    bank(-69.565,450.385,pi,32.209,7,east_z)
    bank(-90.96,454.977,pi,9.144,2,east_z)
    bank(-103.684,449.049,pi,14.81,3,east_z)
    bank(-92.131,427.345,pi*.5,19.883,4,central_z)
    bank(-78.046,416.99,pi,25.256,5,central_z[:1])
    bank(-118.415,431.425,-pi*.5,10.594,2,central_z[1:])

    # Roof lanterns and weather screens. The low sites of the service
    # ranges follow the pre-renewal aerial view.
    for i in range(13):
        y = 410.302+i*2.099
        for x in (-108.15,-105.684):
            p = Vector((x,y,76.821))
            roof.box(p,(2.265,1.719,.102),glass[3],Matrix.Rotation(.367,3,"X"))
            roof.box(p+Vector((0,.803,-.251)),(2.254,.052,1.128),edge)
            roof.box(p+Vector((0,-.771,-.489)),(2.244,.069,.359),steel)
    for x,y,z in ((-154.4,415.204,78.758),(-142.7,416.64,78.758),(-132.084,415.02,78.758),
                  (-119.772,415.63,78.758),(-116.44,457.75,76.132),(-116.44,471.2,76.132)):
        block(roof,x-.714,x+.714,y-.66,y+.66,z,z+1.151,edge)
        roof.box((x,y,z+1.202),(1.632,1.495,.137),steel)
        for i in range(7):
            roof.box((x,y-.674,z+.488+i*.078),(1.217,.057,.041),iron)

    for x,y,angle in ((-105.227,406.767,0),(-101.079,449.138,pi),(-114.066,474.838,pi),
                       (-64.621,408.805,pi/2),(-53.223,442.988,pi/2)):
        f = face(x,y,angle)
        z = g(x,y)+.014
        f(cladding,0,.136,z+1.541,4.021,.281,3.118,warm)
        portal(face(x+.261*np.sin(angle),y-.261*np.cos(angle),angle),0,z,1.178,1)
        for side in (-1,1):
            f(panes,side*1.182,.319,z+1.522,1.012,.082,2.664,glass[2])
            f(trim,side*1.819,.401,z+1.611,.175,.207,3.243,pale)
        f(cladding,0,.867,z+3.097,4.414,2.078,.136,zinc)
        f(cladding,0,.847,z+3.006,4.317,2.042,.051,ash)
        for u in (-1.707,1.707):
            f(trim,u,1.277,z+2.948,.184,.163,.049,white)
    for x in (-50.87,-48.843):
        for j in range(4):
            y1,y2 = 436.469+j*1.867,436.469+(j+1)*1.867
            h1,h2 = g(x,y1),g(x,y2)
            for h in (.459,.945):
                rail.stem((x,y1,h1+h),(x,y2,h2+h),.023,.023,iron,8)
            for y,h in ((y1,h1),(y2,h2)):
                rail.stem((x,y,h-.089),(x,y,h+.947),.022,.022,iron,8)
    for i in range(16):
        x,y = -52.861+i*.544,436.349-.243*np.sin(i*.451)
        r = rng.uniform(.255,.428)
        terrace.crown((x,y,g(x,y)+.113),(r,r*.917,r*.781),rng.choice((base,edge,grit)),rng,2)
        count["boulders"] += 1
    for j in range(13):
        for i in range(12):
            x,y = -108.196+i*.517,397.822+j*.536
            pts = [(u,v,g(u,v)+.014) for u,v in ((x,y),(x+.508,y),(x+.508,y+.527),(x,y+.527))]
            terrace.add(pts,[(0,1,2),(0,2,3)],deck if rng.random()>.159 else grit)
    for x,y in ((-112.9,400.642),(-99.579,401.07),(-112.854,427.146),(-69.54,419.572)):
        for j in range(49):
            u,v = x+rng.uniform(-.77,.77),y+rng.uniform(-.467,.467)
            s = rng.uniform(.081,.262)
            plants.crown((u,v,g(u,v)+.082),(s,s*.891,s*.741),rng.choice(foliage),rng,1)
    for label,form,bevel in (("Wings",core,.009),("Pale panel bands",cladding,.004),
            ("Returns",trim,0.),("Glass",panes,0.),("Doors",doors,.004),("Risers",roof,0.),
            ("East rail",rail,0.),("Entry court",terrace,0.),("Edge plants",plants,0.)):
        obj = gm.asset(col,TAG+label,form,bevel,np.mean(form.v,axis=0))
        obj.parent = frame
        if bevel:obj.modifiers[0].segments=2
    x,y = -104.956,388.421
    camera(col,VIEW,(x,y,g(x,y)+1.64),(-107.249,406.738,75.32),22.314).parent=frame
    return dict(uid=UID,cameras=[VIEW],meshes=sum(o.type=="MESH" for o in col.objects),
                boxes=sum(o.get("collider")=="box" for o in col.objects),**count)

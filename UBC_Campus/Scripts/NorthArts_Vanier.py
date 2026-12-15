"""Place Vanier Commonsblock. Pending user testing."""
from math import atan2, hypot, pi
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form

MODULE, VIEW, UID = "VanierCommons", "VanierFront", "VBL10108"
TAG = "VNR03 | "
CAST = "Architecture/concrete_wall_007_base.jpg"
GRIT = "Ground/gravel_concrete_02_Diffuse.jpg"
WOOD = "Architecture/fine_grained_wood_base.jpg"
SCANS = {TAG+k:(CAST,v) for k,v in {
    "Board mark":[1.301,1.116,.907], "Limestone":[1.466,1.194,.951],
    "Pale return":[1.714,1.463,1.119], "Exposed edge":[.815,.807,.767],
    "Plinth":[.632,.669,.655], "Roof":[.354,.391,.426]}.items()}
SCANS.update({TAG+"Deck":(GRIT,[1.025,.946,.886]), TAG+"Washed":(GRIT,[.782,.778,.739]),
              TAG+"Ash":(WOOD,[1.35,.907,.52])})


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,"234 | Place Vanier · Commonsblock",MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBC VNR03, doors 411/255, UBC Public Affairs dining facade, hardscape 1281, HRDEM 1m"
    col["status"] = "Pending user testing"
    rng = Random(10108)

    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = "vnr03_"+name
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
        key = "vnr03_"+label
        gm.basic(key,rgb,rough,metal,TAG+label)
        return key

    iron = paint("Iron",(.038,.042,.048),.337,.517)
    cap = paint("Gravel",(.205,.217,.221),.711,.0)
    warm = paint("Stained boards",(.274,.143,.063),.643,.001)
    panel = paint("Frosted",(.358,.456,.457),.296,.363)
    foliage = [paint("Plant "+str(i),color,.612,.0) for i,color in enumerate(
        ((.066,.114,.034),(.113,.151,.056),(.154,.208,.068)))]
    tile_red = paint("Terracotta cap",(.354,.101,.062),.583,.114)
    paper = paint("Directory",(.59,.58,.49),.604,.116)
    brass = paint("Bronze fascia",(.094,.079,.066),.411,.563)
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

    # The footprint includes the projecting slab edges around the dining
    # wing. Recess the lower storey behind both stair flights and carve the
    # service court back to the entrance point on the parking side.
    for a,b,c,d,lo,hi,label in (
            (-475.463,-438.741,-119.418,-100.484,73.437,80.316,"South base"),
            (-475.463,-440.674,-100.484,-82.926,73.437,80.316,"Kitchen base"),
            (-475.463,-438.741,-82.926,-79.264,73.437,80.316,"North base"),
            (-476.693,-438.726,-119.472,-79.278,80.32,84.751,"Dining"),
            (-466.749,-438.692,-121.241,-119.472,73.398,84.817,"South return"),
            (-467.649,-438.705,-79.278,-77.501,73.51,84.77,"North return"),
            (-467.633,-450.054,-77.501,-72.347,73.43,85.342,"Link"),
            (-463.963,-450.054,-72.347,-71.095,73.43,85.427,"Stair"),
            (-465.153,-449.064,-71.095,-64.578,73.452,84.746,"Welcome")):
        block(core,a,b,c,d,lo,hi,cast,label)
        if hi>84:
            block(roof,a,b,c,d,hi,hi+.111,cap)
            for x in (a,b):
                roof.box((x,(c+d)*.5,hi+.067),(.143,d-c+.064,.266),cream)
                roof.box((x,(c+d)*.5,hi+.201),(.175,d-c+.133,.042),zinc)
            for y in (c,d):
                roof.box(((a+b)*.5,y,hi+.042),(b-a+.114,.163,.241),cream)
    # Kitchen penthouse and ridge vents on the eastern half.
    block(roof,-454.616,-442.757,-112.727,-84.996,84.786,87.773,edge)
    block(roof,-454.724,-442.681,-112.867,-84.927,87.751,87.895,steel)
    for y in np.arange(-111.956,-85.341,.534):
        roof.box((-442.754,y,86.35),(.056,.019,2.846),zinc)
    for y in (-87.583,-96.863,-105.961):
        for x in (-451.344,-446.142):
            roof.stem((x,y,87.859),(x,y,88.416),.524,.524,zinc,14)
            roof.stem((x,y,88.284),(x,y,88.449),.692,.672,steel,14)
    for j in range(19):
        y = -118.611+j*2.07
        roof.box((-465.791,y,84.881),(21.752,.041,.056),edge)
    # Broad red membrane edging and the pale centre of the older roof.
    block(roof,-476.675,-438.743,-119.448,-79.321,84.865,84.91,tile_red)
    block(roof,-475.185,-440.226,-118.041,-80.767,84.912,84.927,cast)
    block(roof,-465.071,-449.099,-71.07,-61.562,84.843,84.92,tile_red)
    block(roof,-464.197,-449.91,-70.344,-62.303,84.92,84.97,cast)
    for x in (-462.345,-457.662,-453.967):
        for y in (-66.637,-70.078):
            roof.box((x,y,85.289),(1.374,1.05,.694),steel)
            for h in range(5):
                roof.box((x,y+.544,85.177+h*.082),(1.178,.051,.047),iron)
        roof.box((x+.691,-68.343,85.151),(.374,4.051,.265),zinc)

    def ribbon(b,u,width,z,h,num,lights=2,pier=.242):
        pitch = width/num
        for i in range(num):
            x = u+(i+.5)*pitch-width*.5
            b(panes,x,.048,z+h*.5,pitch-.074,.124,h+.07,black)
            w = (pitch-pier)/lights
            for j in range(lights):
                p = x+(j+.5-lights*.5)*w
                b(panes,p,.147,z+h*.5,w-.033,.087,h-.089,rng.choice(glass))
                if rng.random()<.344:
                    for k in range(rng.randint(3,12)):
                        b(trim,p,.191,z+h-.059-k*.045,w-.097,.024,.029,edge)
                count["lights"] += 1
            for j in range(lights+1):
                b(trim,x+(j-lights*.5)*w,.203,z+h*.5,.043,.145,h,zinc)
            for zz in (z,z+h):
                b(trim,x,.226,zz,pitch-pier+.059,.136,.055,iron)
            count["bays"] += 1

    # UBC Public Affairs field facade. Broad ends and deep concrete bands
    # frame the paired panes. Two projecting diagonal stringers enclose the
    # flights from lawn level to the open walkway outside the dining room.
    field = face(-476.713,-99.377,-pi/2)
    ribbon(field,0.,31.861,80.758,2.962,8,2,.471)
    ribbon(face(-475.48,-99.377,-pi/2),0.,29.73,77.49,2.427,10,3,.296)
    for y in (-79.296,-119.476):
        ribbon(face(-471.412,y,pi if y>-90 else 0),0.,8.851,80.777,2.957,3)
    for i in range(9):
        u = (i-4)*31.861/8
        field(cladding,u,.266,82.222,.44,.773,3.187,pale)
        for du in (-.151,.151):
            field(trim,u+du,.653,82.25,.022,.013,3.062,edge)
    field(cladding,0.,.21,84.273,40.367,1.302,1.076,cream)
    field(trim,0.,.833,84.841,40.415,.105,.087,zinc)
    field(trim,0.,.821,83.768,40.344,.105,.058,base)
    field(cladding,0.,-.143,80.328,40.299,2.222,.449,cream)
    field(cladding,0.,.858,80.732,40.347,.194,.808,cream)
    for i in range(126):
        field(trim,(i-62.5)*.299,.568,81.176,.092,.773,.167,cast)
    for y in (-118.955,-114.741,-109.113,-103.584,-98.052,-92.519,-86.983,-81.132):
        z = g(-476.141,y)
        cladding.box((-476.141,y,(80.142+z)/2),(.375,.452,80.27-z),cream)
        solid("Walkway column",-476.141,y,(80.142+z)/2,.375,.452,80.27-z)
    for side in (-1,1):
        x = -476.587
        y0 = -99.377+side*11.163
        y1 = y0+side*5.473
        z0,z1 = g(x,y0)+.034,80.522
        for i in range(19):
            y = y0+(y1-y0)*(i+.5)/19
            z = z0+(z1-z0)*(i+1)/19
            terrace.box((x,y,z-.119),(1.693,abs(y1-y0)/19+.004,.239),cast)
            terrace.box((x,y-side*.136,z-.012),(1.689,.031,.033),edge)
        for dx in (-.811,.811):
            v = [(x+dx,y0,z0-.156),(x+dx,y1,z1-.156),
                 (x+dx,y1,z1+1.067),(x+dx,y0,z0+1.067)]
            terrace.add(v+[(a+.153,b,c) for a,b,c in v],
                        [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],cream)
            rail.stem((x+dx+.078,y0,z0+1.079),(x+dx+.078,y1,z1+1.079),.03,.03,steel,9)

    # Pin 411 lies behind a long horizontal overhang. The east driveway
    # reaches pin 255 beside the recessed service shutters.
    lobby = face(-457.07,-64.563,pi)
    ribbon(lobby,-2.812,8.527,77.321,3.133,3)
    ribbon(face(-457.052,-61.769,pi),0.,14.837,80.871,2.994,6)
    for x,angle in ((-464.612,-pi/2),(-449.533,pi/2)):
        ribbon(face(x,-63.084,angle),0,2.627,80.871,2.994,1)
    lobby(cladding,0.,1.383,84.262,16.325,3.514,.806,brass)
    lobby(trim,0.,3.131,84.689,16.376,.123,.077,zinc)
    portal(face(-460.971,-64.425,pi),0,g(-460.971,-64.402)+.032,1.987,2)
    for u in (-7.022,6.97):
        lobby(cladding,u,.954,78.696,.391,1.974,3.621,cream)
        for j in range(42):
            lobby(cladding,u,1.94,77.14+j*.079,.419,.116,.073,
                  warm if j%5 else tile_red)
    lobby(cladding,0.,1.476,80.752,15.96,3.114,.456,brass)
    lobby(cladding,0.,1.422,80.486,15.823,3.089,.094,ash)
    for u in np.arange(-7.2,7.4,.714):
        lobby(trim,u,1.081,80.399,.087,2.136,.081,zinc)
    for k in range(6):
        lobby(doors,-6.926+k*2.731,1.982,80.382,.186,.154,.032,white)
    # Directory at the side of the north plaza. Indicate the diagram
    # fields without guessing text at this resolution.
    x,y = -455.293,-59.227
    z = g(x,y)
    doors.box((x,y,z+1.16),(1.063,.137,1.766),iron)
    doors.box((x,y+.074,z+1.08),(.969,.035,1.442),paper)
    for i in range(6):
        doors.box((x-.29+i*.107,y+.099,z+1.213-i*.068),(.077,.016,.429),edge)
    for u in (-.394,.394):
        doors.box((x+u,y,z+.224),(.093,.094,.635),steel)
    solid("Directory",x,y,z+.968,1.051,.136,1.929)
    for j in range(4):
        x,y = -445.849,-58.15+j*1.311
        z = g(x,y)
        rail.stem((x,y,z-.093),(x,y,z+.693),.071,.071,iron,12)
        rail.stem((x,y,z+.591),(x,y,z+.648),.073,.073,white,12)
        solid("Bollard",x,y,z+.331,.133,.133,.682)
    east = face(-440.638,-92.255,pi/2)
    portal(east,0,g(-440.481,-92.255),1.131,1)
    for u in (-4.527,4.221):
        east(doors,u,.044,77.979,3.799,.121,3.768,iron)
        for k in range(28):
            east(doors,u,.147,76.281+k*.127,3.598,.114,.116,zinc)
        east(doors,u,.355,79.873,3.951,.648,.197,steel)
    for y in (-85.36,-89.81,-94.604,-99.533):
        z = g(-439.734,y)
        rail.stem((-439.734,y,z-.15),(-439.734,y,z+.864),.078,.078,steel,10)
        solid("Service post",-439.734,y,z+.389,.149,.149,.827)
    for a,x,y,w,z,n in ((0,-453.682,-121.259,23.984,81.112,7),
                        (pi/2,-438.684,-109.792,16.702,81.217,5),
                        (pi,-444.407,-77.492,9.811,80.996,3),
                        (pi/2,-449.047,-67.56,6.124,80.823,3)):
        ribbon(face(x,y,a),0,w,z,2.238,n,3,.417)

    # Low aggregate planter walls and narrow clipped hedges. Preserve the
    # existing landscaped trees along the west edge and all mapped paths.
    for x,y,w,d in ((-481.214,-88.991,1.181,3.693),(-481.373,-98.914,1.036,3.231),
                    (-481.634,-105.024,.998,4.318),(-451.192,-57.939,3.618,1.041)):
        z = g(x,y)
        terrace.box((x,y,z+.187),(w,d,.473),pale)
        terrace.box((x,y,z+.431),(w+.043,d+.046,.063),cast)
        terrace.box((x,y,z+.469),(w-.218,d-.231,.034),soil)
        solid("Planter",x,y,z+.238,w,d,.479)
        for i in range(168):
            u,v=x+rng.uniform(-.404,.404)*w,y+rng.uniform(-.407,.407)*d
            s=rng.uniform(.086,.233)
            plants.crown((u,v,z+rng.uniform(.52,.713)),(s,s*.921,s*1.056),rng.choice(foliage),rng,1)
    for i in range(10):
        x=-464.261+i*.587
        for j in range(9):
            y=-64.178+j*.634
            v = [(a,b,g(a,b)+.019) for a,b in
                 ((x,y),(x+.579,y),(x+.579,y+.626),(x,y+.626))]
            terrace.add(v,[(0,1,2),(0,2,3)],deck if rng.random()>.147 else grit)

    for label,form,bevel in (("Ranges",core,.007),("Beams",cladding,.007),("Frames",trim,0.),
            ("Daylight",panes,0.),("Doors",doors,.004),("Guardrails",rail,0.),
            ("Kitchen services",roof,0.),("Dining terraces",terrace,0.),("Hedges",plants,0.)):
        obj = gm.asset(col,TAG+label,form,bevel,np.mean(form.v,axis=0))
        obj.parent = frame
        if bevel:obj.modifiers[0].segments=2
    for key,x,y,aim,lens in ((VIEW,-468.606,-53.851,(-460.483,-64.451,79.713),22.614),
                              ("VanierDining",-507.619,-85.117,(-476.141,-99.624,80.369),25.321)):
        camera(col,key,(x,y,g(x,y)+1.64),aim,lens).parent=frame
    return dict(uid=UID,cameras=[VIEW,"VanierDining"],meshes=sum(o.type=="MESH" for o in col.objects),
                boxes=sum(o.get("collider")=="box" for o in col.objects),**count)

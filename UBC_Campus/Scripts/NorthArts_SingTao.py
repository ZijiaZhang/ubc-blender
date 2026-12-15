"""Sing Tao Building at 6388 Crescent Road. Pending user testing."""
from math import atan2, hypot, pi
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form

MODULE, VIEW, UID = "SingTao", "SingFront", "VBL10348"
TAG = "STAO | "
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
    col = group(scene,"154 | Crescent Road · Sing Tao",MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBC STAO, doors 164/488/1229/1261/1263, UBC hardscape 753, HRDEM 1m"
    col["status"] = "Pending user testing"
    rng = Random(10348)

    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = "stao_"+name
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
    core,trim,wall,panes,doors,metal,roofs,walk,site = [Form() for _ in range(9)]
    count = dict(lights=0,doorways=0,pavers=0)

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

    def window(b,u,z,w,h,n,light=False):
        b(panes,u,-.086,z,w+.065,.087,h+.063,black)
        pitch = w/n
        for j in range(n):
            pos = u-w*.5+pitch*(j+.5)
            b(panes,pos,-.034,z,pitch-.033,.023,h-.034,rng.choice(glass))
            if not light and rng.random()<.47:
                m = rng.randrange(3,16)
                for k in range(m):
                    b(trim,pos,-.012,z+h*.479-.044*k,pitch-.082,.018,.029,edge)
            count["lights"] += 1
        for j in range(n+1):
            b(trim,u-w*.5+pitch*j,.012,z,.047,.119,h+.074,steel)
        for v in (-h*.5,h*.5,h*.216):
            b(trim,u,.017,z+v,w+.043,.114,.056,steel)
        b(trim,u,.058,z-h*.5-.064,w+.126,.218,.067,zinc)
        b(trim,u,.087,z-h*.5-.098,w+.146,.179,.019,black)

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
        count["doorways"] += 1

    def paint(name,rgb,rough=.47,metal=.16):
        key = "stao_"+name
        gm.basic(key,rgb,rough,metal,TAG+name)
        return key

    purple = paint("Mulberry",(.083,.046,.072))
    amber = paint("Ochre",(.47,.223,.081))
    blue = paint("Campus blue",(.018,.051,.12))
    foil = paint("Folded sheet",(.424,.477,.481),.357,.637)
    fern = [paint("Leaf "+str(i),rgb,.66,.0) for i,rgb in enumerate(
            ((.035,.096,.024),(.068,.147,.034),(.129,.216,.052)))]

    # A split-level undercroft cut back to door pins 488 and 164. The
    # northeastern upper bay carries over the outside stair.
    block(core,-252.565,-245.46,178.51,201.11,79.37,84.982,pale,"West base")
    block(core,-245.46,-224.012,178.51,192.67,79.37,84.982,cast,"Lecture base")
    block(core,-224.012,-221.38,187.633,192.67,79.37,84.982,amber,"East base")
    block(wall,-245.46,-221.387,192.665,192.737,79.745,84.942,purple)
    block(wall,-224.013,-223.94,178.51,187.633,79.618,84.979,amber)
    for a,b,c,d,key in ((-252.56,-245.467,178.51,201.113,pale),
                        (-245.467,-241.33,178.51,192.99,cast),
                        (-241.33,-224.472,178.51,196.432,pale),
                        (-224.472,-224.006,178.51,196.076,amber),
                        (-224.006,-220.091,187.633,196.076,amber)):
        block(core,a,b,c,d,84.982,92.636,key,"Upper facade")
        block(roofs,a,b,c,d,92.636,92.77,membrane)
        block(trim,a-.023,b+.023,c-.042,d+.042,84.902,85.064,pale)
    # North overhang, two storeys of ribbed panels with six pairs each.
    front = face(-232.902,196.439,pi)
    for i in range(6):
        u = (i-2.5)*2.779
        for h in (86.926,90.56):
            front(wall,u,.054,h,2.775,.13,3.632,foil)
            for k in range(24):
                front(trim,u+(k-11.5)*.1154,.131,h,.025,.031,3.626,zinc)
            window(face(-232.902,196.693,pi),u,h+.012,2.331,1.479,2)
    for h in (85.19,88.812,92.502):
        front(wall,0.,.114,h,16.954,.385,.148,white)
    front(wall,0.,.356,92.568,17.325,.989,.193,pale)
    for y in (193.326,194.321,195.363,196.143):
        block(trim,-241.389,-224.426,y-.031,y+.031,84.84,84.914,edge)
    for x in (-240.011,-237.211,-234.447,-231.685,-228.927,-226.151):
        block(trim,x-.37,x+.37,194.52,194.716,84.824,84.914,zinc)
        block(trim,x-.318,x+.318,194.533,194.698,84.813,84.833,white)
    for x in (-237.775,-228.81,-222.171):
        y = 195.69
        z = g(x,y)
        wall.stem((x,y,z-.25),(x,y,84.928),.239,.239,pale,24)
        trim.stem((x,y,z-.09),(x,y,z+.105),.247,.247,edge,24)
        solid("Column",x,y,(84.928+z)/2,.437,.437,84.928-z)
    for x in (-242.889,-233.122):
        portal(face(x,192.747,pi),0,g(x,193.04)+.014)
        b = face(x,192.832,pi)
        for u in (-1.438,1.438):
            window(b,u,g(x,193.04)+1.503,.725,2.761,1,True)
    portal(face(-252.568,180.34,-pi/2),0,g(-252.77,180.34),1.124,1)
    portal(face(-222.631,187.63,0),0,g(-222.63,187.41),1.12,1)
    portal(face(-221.382,190.169,pi/2),0,g(-221.14,190.17),1.061,1)
    # Glazed western cantilever and pale brick support, visible along
    # Crescent Road. Leave the south classroom wall predominantly solid.
    for x,y,rot,length in ((-249.014,201.25,pi,6.625),(-245.312,197.176,pi/2,7.273),
                           (-252.686,197.086,-pi/2,7.423),(-243.411,193.108,pi,3.746)):
        b = face(x,y,rot)
        for z in (86.858,90.533):
            window(b,0,z,length,3.267,round(length/1.177),True)
        for z in (85.136,88.66,92.412):
            b(wall,0,.01,z,length+.201,.342,.24,foil)
    for row in range(56):
        y = 201.112
        for j in range(11):
            x = -248.26+j*.24+(row%2)*.12
            wall.box((x,y,80.456+row*.078),(.235,.077,.072),pale if rng.random()<.85 else cream)
    for x,y,rot,length,levels in ((-252.692,186.106,-pi/2,11.99,(86.935,90.552)),
                                    (-248.106,178.376,0,7.678,(82.906,86.935,90.552)),
                                    (-223.813,183.094,pi/2,5.274,(82.943,86.93,90.417)),
                                    (-219.971,191.724,pi/2,6.458,(86.933,90.545))):
        b = face(x,y,rot)
        for z in levels: window(b,0,z,length,1.32,round(length/1.456))
    for h in (81.028,84.992,88.653,92.331):
        block(trim,-252.535,-224.038,178.47,178.531,h-.019,h+.019,edge)
    for i in range(8):
        x = -242.573+i*2.352
        block(trim,x-.009,x+.009,178.469,178.534,81.1,92.575,edge)
    # Folded caps on the surveyed perimeter, excluding internal roof seams.
    outline = [(-220.09,187.625),(-220.09,196.073),(-224.472,196.075),
               (-224.473,196.427),(-241.325,196.443),(-241.329,192.983),
               (-245.461,192.987),(-245.454,201.142),(-252.563,201.084),
               (-252.575,178.514),(-224.007,178.477),(-224.001,187.62)]
    for (a,b),(c,d) in zip(outline,outline[1:]+outline[:1]):
        w = hypot(c-a,d-b)
        rot = Matrix.Rotation(atan2(d-b,c-a),3,"Z")
        for z,t,h,key in ((92.77,.183,.302,pale),(92.937,.252,.04,zinc)):
            roofs.box(((a+c)/2,(b+d)/2,z),(w+.12,t,h),key,rot)
    for i in range(7):
        x,y = (-239.89+i*1.622,188.961) if i<5 else (-249.06,184.71+(i-5)*2.321)
        r = .433 if i<5 else .228
        block(roofs,x-r,x+r,y-r,y+r,92.735,93.467,pale)
        block(roofs,x-r-.076,x+r+.076,y-r-.076,y+r+.076,93.463,93.526,zinc)
        for j in range(5):
            roofs.box((x,y+r,93.103+j*.059),(r*1.726,.075,.033),edge)

    for x0,x1,y0,y1 in ((-245.31,-241.459,193.064,207.326),(-241.459,-221.693,193.065,199.923)):
        for x in np.arange(x0,x1-.55,.601):
            for y in np.arange(y0,y1-.381,.413):
                z = g(x+.3,y+.206)
                walk.box((x+.3,y+.206,z-.003),(.595,.407,.048),deck if rng.random()>.14 else grit)
                count["pavers"] += 1

    for x in (-227.051,-225.603,-221.176,-220.19):
        y = 193.071 if x< -224 else 190.919
        span = 4.176 if x< -224 else 5.169
        for h in (.567,.987):
            metal.stem((x,y,g(x,y)+h),(x,y+span,g(x,y+span)+h),.026,.026,steel,9)
        for k in range(5):
            a = y+k*span*.25
            metal.stem((x,a,g(x,a)-.077),(x,a,g(x,a)+.99),.024,.024,steel,9)
    x,y = -241.088,200.794
    z = g(x,y)
    metal.stem((x,y,z-.18),(x,y,z+2.655),.077,.044,steel,10)
    metal.crown((x,y,z+2.789),(.208,.208,.224),white,rng,2)
    metal.box((x+.487,y,z+.761),(.646,.114,1.512),blue)
    for j in range(4):
        metal.box((x+.445,y+.064,z+1.319-j*.087),(.412-.048*j,.014,.021),white)
    for i in range(214):
        x = rng.uniform(-240.621,-222.246)
        y = rng.uniform(201.361,206.761)
        z = g(x,y)
        s = rng.uniform(.177,.453)
        site.crown((x,y,z+.082),(s,s*.869,s*.72),rng.choice(fern),rng,1)
        for j in range(6):
            v = Vector((x,y,z+.034))
            m = Matrix.Rotation(i+j*1.895,3,"Z")
            pts = [v+m @ Vector(p) for p in ((0,0,0),(s,.077,s),(1.457*s,0,s*.743),(s,-.077,s))]
            site.add(pts,[(0,3,2),(0,2,1)],rng.choice(fern))

    for label,form,edge in (("Slabs",core,.012),("Cladding",wall,.004),
            ("Window heads",trim,0.),("Reflections",panes,0.),("Thresholds",doors,.005),
            ("Rails and lighting",metal,0.),("Coping and stacks",roofs,.006),
            ("Paving",walk,.004),("Crescent ferns",site,0.)):
        ob = gm.asset(col,TAG+label,form,edge,np.mean(form.v,axis=0))
        ob.parent = frame
        if edge:ob.modifiers[0].segments=2
    x,y = -243.438,208.156
    camera(col,VIEW,(x,y,g(x,y)+1.64),(-238.775,194.941,85.434),19.5).parent = frame
    return dict(uid=UID,cameras=[VIEW],meshes=sum(o.type=='MESH' for o in col.objects),
                boxes=sum(o.get("collider")=="box" for o in col.objects),**count)

"""Place Vanier north residence houses. Pending user testing."""
from math import atan2, hypot, pi, sin, cos
from random import Random

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form

MODULE = "VanierNorth"
VIEWS = (("HamberFront",-459.854,-45.637,(-451.341,-31.688,81.632),20.7),
         ("MackenzieFront",-448.13,1.527,(-450.951,21.813,81.52),22.5))
PREFIX = "Vanier north | "
CAST = "Architecture/concrete_wall_007_base.jpg"
GRIT = "Ground/gravel_concrete_02_Diffuse.jpg"


def brick_finishes(prefix):
    scans = {prefix+k:(CAST,v) for k,v in {
        "Mortar":[1.124,1.026,.868],"Common":[1.146,.734,.501],"Flemish":[1.059,.653,.426],
        "Light":[1.192,.802,.551],"Dark":[.953,.607,.382],"Cream":[1.446,1.418,1.283],
        "Rain":[.638,.584,.509],"Cap":[.465,.471,.486]}.items()}
    scans[prefix+"Stone"]=(GRIT,[.948,.907,.848])
    return scans


SCANS = brick_finishes(PREFIX)

HOUSES = (
    ("VNR01","VBL10325",88.218,(776,-455.1695,-32.4591,1),(
        (-416.219,-28.669), (-416.174,-22.708), (-418.821,-22.689), (-418.819,-22.378),
        (-424.272,-22.338), (-424.263,-20.953), (-436.028,-20.865), (-436.040,-22.370),
        (-457.997,-22.207), (-458.003,-22.841), (-460.496,-22.823), (-460.498,-30.863),
        (-458.002,-30.861), (-458.004,-32.463), (-452.309,-32.455), (-452.303,-35.990),
        (-442.224,-36.065), (-442.196,-32.375), (-418.963,-32.547), (-418.934,-28.649),
    )),
    ("VNR07","VBL10326",87.922,(778,-454.9100,20.9562,2),(
        (-416.439,25.300), (-416.435,30.372), (-419.229,30.374), (-419.228,31.477),
        (-424.388,31.480), (-424.388,32.937), (-435.972,32.945), (-435.974,31.211),
        (-457.780,31.227), (-457.781,30.365), (-460.465,30.367), (-460.469,23.703),
        (-457.949,23.702), (-457.945,20.951), (-452.393,20.960), (-452.403,17.619),
        (-442.296,17.606), (-442.277,21.250), (-418.719,21.235), (-418.716,25.302),
    )),
    ("VNR09","VBL10368",87.914,(359,-471.8779,10.6717,2),(
        (-475.136,11.260), (-475.143,14.964), (-484.439,14.961), (-484.445,11.740),
        (-507.772,11.781), (-507.779,7.727), (-510.542,7.731), (-510.552,1.773),
        (-507.901,1.768), (-507.902,1.454), (-502.362,1.444), (-502.364,0.213),
        (-490.588,0.192), (-490.586,1.530), (-468.788,1.491), (-468.786,1.821),
        (-466.211,1.830), (-466.201,7.713), (-468.842,7.718), (-468.836,11.206),
    )),
)


def build(scene):
    return residences(scene,"244 | Place Vanier · north residences",MODULE,PREFIX,
                      SCANS,HOUSES,VIEWS)


def residences(scene,title,module,prefix,scans,rows,views):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,title,module)
    col["source_uids"] = ",".join(row[1] for row in rows)
    col["sources"] = "UBC residence footprints, entry survey, HRDEM, UBC Conferences Place Vanier"
    col["status"] = "Pending user testing"
    count = dict(brick_courses=0,portals=0,windows=0,pergola_posts=0)

    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = module+"_"+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def scan(label):
        tex,rgb = scans[label]
        tile = 2.42 if tex==CAST else 2.26
        mat = bpy.data.materials["Garden | Coping" if tex==CAST else "Garden | Grit"].copy()
        mat.name = label
        mat["metres_per_tile"] = tile
        node = next(n for n in mat.node_tree.nodes if n.type=="MIX_RGB" and
                    n.blend_type=="MULTIPLY" and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1.)
        return use(label,tile)

    mortar,red,tan,pale,burnt,cast,edge,cap,stone=map(scan,scans)
    black,steel,zinc,opal,earth = map(use,("Street | Black gasket","Garden | Pewter",
                                        "Garden | Aluminium","Barber | Opal","Garden | Earth"))
    glass = [use("Street | Reflected daylight "+str(i)) for i in range(5)]
    for code,uid,top,(door_id,x0,y0,num),ring in rows:
        rng = Random(int(uid[3:]))
        body,masonry,panes,metal,porch,details,site = [Form() for _ in range(7)]
        n = len(ring)
        def outline(form,z0,z1,key):
            lower = [Vector((x,y,z0)) for x,y in ring]
            upper = [Vector((x,y,z1)) for x,y in ring]
            triangles = tessellate_polygon([lower])
            form.add(lower+upper,[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]+
                     [(c,b,a) for a,b,c in triangles],key)
            form.add(upper,triangles,cap)
        bottom = top-13.631
        outline(body,bottom,top-.174,red)
        outline(details,top-.174,top+.031,cap)
        def nearest(ab):
            (x,y),(u,v)=ab
            d = Vector((u-x,v-y))
            s = max(0.,min(1.,Vector((x0-x,y0-y)).dot(d)/d.length_squared))
            return hypot(x0-x-s*d.x,y0-y-s*d.y)
        segments = list(zip(ring,ring[1:]+ring[:1]))
        entrance = min(segments,key=nearest)
        for ab in segments:
            (x,y),(u,v) = ab
            w = hypot(u-x,v-y)
            a = atan2(v-y,u-x)
            m = Matrix.Rotation(a,3,"Z")
            def at(t,d,z):
                return Vector(((x+u)*.5,(y+v)*.5,z))+m @ Vector((t,-d,0))
            def b(form,t,d,z,width,depth,height,key):
                form.box(at(t,d,z),(width,depth,height),key,m)

            # Narrow roof drip, a coarser weathering band at the splash
            # zone and continuous courses at 82 mm around all returns.
            b(masonry,0.,.035,top-.101,w+.075,.146,.16,cast)
            b(metal,0.,.093,top+.005,w+.144,.088,.042,zinc)
            b(masonry,0.,.016,top-10.796,w,.074,.24,edge)
            if w<.481: continue
            for j in range(132):
                z=top-.227-.082*j
                b(masonry,0.,.006,z,w-.005,.018,.075,rng.choice((red,tan,red,pale,red)))
                if w>3.:
                    for k in range(int(w/5.1)):
                        t = rng.uniform(-w*.5+.131,w*.5-.131)
                        b(masonry,t,.019,z,.231,.016,.073,rng.choice((pale,burnt,tan)))
                count["brick_courses"]+=1

            # Room bays on the broad elevations. The end returns hold a
            # narrower stair light. Upper transoms continue above the sill.
            if w>=4.832:
                bays = max(1,round(w/2.716))
                pitch = w/bays
                for i in range(bays):
                    t = pitch*(i+.5)-w*.5
                    if w>21. and i==bays//2:
                        # A solid masonry pier interrupts the long room run.
                        b(masonry,t,.034,top-5.518,pitch*.82,.056,10.515,tan)
                        for k in range(123):
                            b(masonry,t,.063,top-.457-k*.082,pitch*.829,.009,.007,mortar)
                        continue
                    p = at(t,0.,0.)
                    for offset in (-.391,-.129,.129,.391):
                        b(masonry,t+offset,.042,top-.333,.147,.04,.137,edge)
                    for j in range(3):
                        for offset in (-.32,-.242,-.161,-.081,0.,.081,.161,.242,.32):
                            b(masonry,t+offset,.043,top-2.664-j*2.719,.069,.061,.219,
                              rng.choice((tan,burnt,pale,red)))
                    for floor in range(4):
                        z = top-1.472-2.719*floor
                        if floor==3 and hypot(p.x-x0,p.y-y0)<2.227:continue
                        width = min(1.236 if w>9. else 1.047,pitch-.313)
                        h = 1.462
                        b(panes,t,.064,z,width+.129,.133,h+.124,black)
                        b(panes,t,.143,z,width,.058,h,rng.choice(glass))
                        for side in (-1,1):
                            b(metal,t+side*width*.5,.173,z,.069,.113,h+.092,zinc)
                            b(metal,t,.176,z+side*h*.5,width+.067,.113,.066,zinc)
                        b(metal,t,.19,z-.363,width+.059,.092,.046,zinc)
                        b(metal,t,.171,z-.821,width+.192,.286,.086,cast)
                        if rng.random()<.45:
                            b(panes,t,.173,z+.524,width-.055,.018,.297,edge)
                        count["windows"]+=1
            elif w>2.262:
                for floor in range(3):
                    z=top-1.82-2.719*floor
                    b(panes,0,.076,z,.566,.181,1.718,glass[2])
                    b(metal,0,.179,z-.889,.671,.171,.081,cast)

            if ab!=entrance:continue
            t=(x0-(x+u)*.5)*cos(a)+(y0-(y+v)*.5)*sin(a)
            z=g(x0,y0)+.018
            b(porch,t,.106,z+1.327,3.168,.279,2.654,black)
            width=1.018
            for i in range(num):
                tx=t+width*(i-(num-1)*.5)
                b(porch,tx,.281,z+1.169,width-.066,.16,2.33,steel)
                b(porch,tx,.373,z+1.216,width-.172,.039,1.974,glass[3])
                b(porch,tx,.393,z+.159,width-.111,.058,.203,zinc)
                b(porch,tx+width*(.344 if not i else -.344),.468,z+1.113,.043,.052,.496,zinc)
            for side in (-1,1):
                b(porch,t+side*(.803+.264*(num-1)),.255,z+1.353,.463,.027,2.424,glass[2])
                b(details,t+side*1.499,.317,z+1.865,.151,.098,.297,opal)
            b(porch,t,.271,z+2.556,2.786,.082,.213,glass[1])
            count["portals"]+=1
            # Open slatted entry shade matching the historic conference
            # photograph. Place supports off the door centreline.
            for side in (-1,1):
                for d in (.516,2.74):
                    p=at(t+side*1.846,d,z)
                    zlow=g(p.x,p.y)
                    b(body,t+side*1.846,d,(zlow+z+2.707)*.5,.257,.267,z+2.943-zlow,cast)
                    count["pergola_posts"]+=1
                b(porch,t+side*1.844,1.474,z+2.713,.257,3.011,.193,cast)
            for j in range(15):
                b(porch,t+(j-7)*.282,1.617,z+2.906,.084,3.254,.216,cast)
            for d in (.238,2.821):
                b(porch,t,d,z+2.711,4.202,.191,.213,cast)
            for i in range(6):
                for j in range(5):
                    p=at(t+(i-2.5)*.561,.706+j*.58,0.)
                    b(site,t+(i-2.5)*.561,.706+j*.58,g(p.x,p.y)-.011,.549,.569,.058,stone)
        for label,form,bevel in (("Residence",body,.008),("Brick",masonry,0.),("Glass",panes,0.),
                ("Casements",metal,0.),("Porch",porch,.006),("Coping",details,0.),("Apron",site,.003)):
            obj = gm.asset(col,code+" | "+label,form,bevel,np.mean(form.v,axis=0))
            obj.parent=frame
            obj["source_uid"]=uid
            if bevel:obj.modifiers[0].segments=2
            if form is body:obj["collider"]="mesh"
    for key,x,y,aim,lens in views:
        camera(col,key,(x,y,g(x,y)+1.64),aim,lens).parent=frame
    return dict(uids=[q[1] for q in rows],cameras=[q[0] for q in views],
                meshes=sum(o.type=="MESH" for o in col.objects),trimeshes=len(rows),**count)

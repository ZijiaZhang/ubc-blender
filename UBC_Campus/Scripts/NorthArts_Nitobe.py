"""Nitobe Memorial Garden exteriors in Garden metres. Pending user testing.

Replace the three canopy-height NITO extrusions. Retain the 2023 building
survey in the archived layer. See Documentation/Research/NorthArts_Nitobe.md.
"""
from math import sin, cos, pi, tau, atan2, hypot
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm

MODULE = "NitobeGarden"
VIEWS = ("NitobeGate", "NitobeTea")
UID = "VBL10230"
TAG = "NITO | "
WOOD = "Architecture/fine_grained_wood_base.jpg"
CAST = "Architecture/concrete_wall_007_base.jpg"
SCANS = {TAG+k:(WOOD,v) for k,v in {
    "Old cedar":[.553,.413,.315], "Cypress":[1.514,1.283,.792],
    "Fir heart":[1.327,1.014,.624], "Sugi":[.802,.574,.36],
    "Faded rails":[.857,.811,.722],"Tree bark":[.369,.334,.303]}.items()}
SCANS.update({TAG+k:(CAST,v) for k,v in {
    "Plaster":[1.594,1.466,1.221],"Mortar":[1.192,1.097,.917],
    "Basalt":[.396,.428,.455],"Rock":[.619,.664,.67],"Patina":[.442,.554,.352],
    "Ridge tile":[.226,.258,.279],"Pine ash":[.279,.313,.334]}.items()})


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,"140 | Lower Mall · Nitobe Memorial Garden",MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBC NITO, July 2023 historical buildings 279/280, VWF10003, 4161, UBC Garden 2026"
    col["status"] = "Pending user testing"
    rng = Random(10230)

    def grade(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = "nito_"+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def scan(name):
        tex,tint = SCANS[name]
        mat = bpy.data.materials["Garden | Cedar" if tex==WOOD else "Garden | Coping"].copy()
        mat.name = name
        size = 1.841 if tex==WOOD else 2.27
        mat["metres_per_tile"] = size
        adjust = next(n for n in mat.node_tree.nodes if n.type=="MIX_RGB" and
                      n.blend_type=="MULTIPLY" and not n.inputs[2].is_linked)
        adjust.inputs[2].default_value = (*tint,1.)
        return use(name,size)

    def solid(name,x,y,z,w,d,h):
        ob = bpy.data.objects.new(TAG+name,None)
        col.objects.link(ob)
        ob.location = (x,y,z)
        ob.parent = frame
        ob.empty_display_size = .03
        ob["collider"] = "box"
        ob["size_m"] = [w,d,h]

    cedar,cypress,fir,sugi,grey,bark,plaster,mortar,basalt,rock,moss,tile,ash = map(scan,SCANS)
    black,glass,soil = (use(n) for n in ("Street | Black gasket","Street | Reflected daylight 3","Garden | Earth"))
    walls,framewood,shoji,gate,roofing,grounds,span,support,woodland = [Form() for _ in range(9)]
    count = dict(shoji_panels=0, stepping_stones=0, bridge_logs=0, trees=0)

    def roof(x,y,width,length,lip,high,hip=.0,finish=tile):
        """Ridgeline oriented along Garden Y. Turn up the eave tips
        slightly. Use facets along the hip valleys and rake boards."""
        w,l = width*.5,length*.5
        def pt(direction,u,t):
            curl = .098*abs(u)**4*(1.-t)
            return Vector((x+direction*w*(1.-t), y+u*(l-t*hip),
                           lip+(high-lip)*(.86*t+.14*t*t)+curl))
        for side in (-1,1):
            for j in range(10):
                for i in range(12):
                    a,c = i/6.-1.,j/10.
                    b,d = a+1./6.,c+.1
                    corners = [pt(side,a,c),pt(side,b,c),pt(side,b,d),pt(side,a,d)]
                    roofing.add(corners,[(0,1,2,3) if side>0 else (3,2,1,0)],
                                ash if finish==tile and rng.random()<.185 else finish)
            for i in range(12):
                a,b = i/6.-1.,(i+1)/6.-1.
                p,q = pt(side,a,0.),pt(side,b,0.)
                roofing.stem(p,q,.089,.089,finish,8)
                roofing.stem(p-Vector((0,0,.132)),q-Vector((0,0,.132)),.082,.082,cedar,8)
            for i in range(round(length/.288)+1):
                u = 2*i/round(length/.288)-1
                p,q = pt(side,u,0.),pt(side,u,1.)
                framewood.stem(p-Vector((0,0,.15)),q-Vector((0,0,.15)),.047,.047,sugi,6)
            for sign in (-1,1):
                p,q = pt(side,sign,0.),pt(side,sign,1.)
                roofing.stem(p,q,.112,.105,finish,10)
                framewood.stem(p-Vector((0,0,.14)),q-Vector((0,0,.14)),.083,.081,cedar,8)
        for sign in (-1,1):
            a,b,c = pt(-1,sign,0.),pt(1,sign,0.),pt(1,sign,1.)
            inds = [(0,2,1)] if sign==1 else [(0,1,2)]
            roofing.add([a,b,c],inds,finish if hip else plaster)
            framewood.stem(a,b,.084,.084,cedar,8)
        roofing.box((x,y,high+.033),(.208,length-2*hip+.247,.144),finish)

    def screen(x,y,angle,width,base,height,n,opaque=False):
        rot = Matrix.Rotation(angle,3,"Z")
        def part(d,u,h,t,w,k,material):
            shoji.box(Vector((x,y,base+h))+rot@Vector((d,u,0.)),(t,w,k),material,rot)
        pitch = width/n
        for i in range(n):
            u = (i+.5)*pitch-width*.5
            part(.025,u,height*.5,.042,pitch-.033,height-.054,plaster if opaque else glass)
            for j in range(1,4):
                part(.061,u+pitch*(j/4-.5),height*.5,.028,.024,height-.038,grey)
            for j in range(1,8):
                part(.084,u,height*j/8,.028,pitch-.029,.021,sugi)
            count["shoji_panels"] += 1
        for i in range(n+1):
            part(.087,i*pitch-width*.5,height*.5,.13,.083,height+.132,cedar)
        for h in (0.,height):
            part(.074,0.,h,.147,width+.129,.102,cedar)

    # Ichibo-an. The old survey height belongs to tree cover. Use object
    # 280's high point 81.87 and the extents of the current stepped plan.
    def wing(x0,x1,y0,y1,top):
        x,y = (x0+x1)*.5,(y0+y1)*.5
        z = grade(x,y)-.572
        walls.box((x,y,(z+top)*.5),(x1-x0,y1-y0,top-z),plaster)
        solid("Tea house wall",x,y,(z+top)*.5,x1-x0,y1-y0,top-z)
        for a,h,mat in ((77.646,.321,basalt),(78.004,.371,sugi),(top-.107,.178,cedar)):
            walls.box((x,y,a),(x1-x0+.038,y1-y0+.038,h),mat)
    wing(-416.36,-410.156,68.07,77.643,80.034)
    wing(-417.55,-416.32,71.38,76.439,79.853)
    wing(-410.18,-408.103,69.712,75.69,79.825)
    wing(-411.913,-406.985,67.048,69.745,79.777)
    roof(-413.155,72.841,7.792,10.816,79.984,81.838,1.47)
    roof(-408.993,71.286,3.276,9.864,79.762,80.622,.718)
    roof(-417.039,73.948,2.461,6.324,79.741,80.374,.562)
    screen(-413.267,77.67,pi/2,5.701,78.099,1.641,6,True)
    screen(-409.47,67.013,-pi/2,4.13,78.082,1.436,5,True)
    screen(-408.079,72.815,0,5.35,78.099,1.577,6)
    screen(-417.582,73.866,pi,4.513,78.09,1.466,5,True)
    for x,y in ((-416.484,77.967),(-413.901,77.967),(-410.124,77.967),
                (-407.897,75.819),(-407.897,70.205),(-417.781,76.398)):
        z = grade(x,y)
        framewood.stem((x,y,z-.054),(x,y,79.971),.078,.066,cedar,10)
        grounds.crown((x,y,z+.041),(.177,.184,.147),rock,rng,1)
    for i in range(24):
        x = -416.313+i*.265
        framewood.box((x,77.948,77.722),(.256,.533,.079),grey)
    # The western 5.42 by 2.81 m outbuilding is independently surveyed.
    x,y = -453.981,60.094
    base = grade(x,y)
    walls.box((x,y,base+.717),(5.262,2.593,1.823),mortar)
    solid("Western outbuilding",x,y,base+.717,5.262,2.593,1.823)
    for i in range(37):
        framewood.box((x+(i-18)*.142,y+1.322,base+.787),(.126,.064,1.741),cedar)
    roof(x,y,5.862,3.482,base+1.85,79.767,.451,ash)

    # Visitor kiosk, open east gate, low rendered perimeter and two
    # sloped interpretive panels. The public route passes between the posts.
    x,y = -401.128,113.589
    z = grade(x,y)
    gate.box((x,y,z+1.0),(2.397,3.695,2.276),plaster)
    solid("Visitor kiosk",x,y,z+1.0,2.397,3.695,2.276)
    screen(-399.914,113.519,0.,3.161,z+.861,1.071,4)
    screen(x,111.708,-pi/2,1.714,z+.85,1.121,3)
    roof(x,y,3.467,4.786,z+2.123,z+2.941,.29)
    gx,gy = -403.2645,109.3587
    base = grade(gx,gy)
    for sign in (-1,1):
        yy = gy+sign*1.471
        gate.box((gx,yy,base+1.319),(.262,.247,2.927),cedar)
        gate.box((gx,yy,base+.083),(.389,.415,.336),basalt)
        solid("Main gate post",gx,yy,base+1.319,.281,.273,2.927)
        for i in range(6):
            gate.box((gx-.729,yy+(i-2.5)*.006,base+.254+i*.31),(1.342,.089,.281),sugi)
        for a in (.219,1.269):
            gate.box((gx-a,yy,base+1.019),(.068,.129,1.921),cedar)
        lo,hi = (gy+1.57,gy+6.763) if sign>0 else (gy-10.351,gy-1.57)
        h = grade(gx,(lo+hi)*.5)
        gate.box((gx,(lo+hi)*.5,h+.728),(.214,hi-lo,1.911),plaster)
        gate.box((gx,(lo+hi)*.5,h+.244),(.256,hi-lo,.81),rock)
        gate.box((gx,(lo+hi)*.5,h+1.723),(.484,hi-lo,.144),tile)
        solid("Garden enclosure",gx,(lo+hi)*.5,h+.728,.214,hi-lo,1.911)
    gate.box((gx,gy,base+2.475),(.28,4.018,.221),cedar)
    roof(gx,gy,2.401,4.297,base+2.642,base+3.329)
    for yy in (104.046,106.081):
        h = grade(-402.72,yy)
        gate.box((-402.75,yy,h+.749),(.509,1.462,.051),mortar,Matrix.Rotation(.454,3,"Y"))
        for d in (-.536,.536):
            gate.box((-402.75,yy+d,h+.357),(.091,.119,.799),black)
        solid("Garden panel",-402.75,yy,h+.426,.481,1.432,.865)

    # Official 2026 map no. 15, the family pavilion by the bridge.
    x,y = -443.286,90.183
    z = grade(x,y)
    roof(x,y,4.648,4.386,z+2.237,z+3.083,1.934,grey)
    for i in (-1,1):
        for j in (-1,1):
            u,v = x+1.614*i,y+1.517*j
            framewood.stem((u,v,z-.241),(u,v,z+2.344),.093,.089,fir,12)
            grounds.crown((u,v,z+.02),(.237,.234,.156),basalt,rng,1)
            solid("Pavilion column",u,v,z+1.088,.174,.174,2.524)
        gate.box((x,y+i*1.517,z+.447),(3.215,.102,1.019),mortar)
        gate.box((x,y+i*1.517,z+.99),(3.26,.161,.09),cypress)
        gate.box((x,y+i*1.276,z+.455),(3.039,.407,.081),fir)
        solid("Pavilion bench",x,y+i*1.401,z+.443,3.212,.709,1.074)
    framewood.stem((x,y,z+2.144),(x,y,z+3.1),.182,.106,cypress,10)
    for i in range(8):
        for j in range(7):
            u,v = x+(i-3.5)*.39,y+(j-3)*.416
            grounds.box((u,v,grade(u,v)-.019),(.379,.403,.082),rng.choice((basalt,rock)))
    _bridge(grade,span,support,fir,cypress,cedar,basalt,count)
    _garden(grade,grounds,woodland,solid,col,frame,rng,rock,basalt,moss,bark,count)
    for label,form,edge in (
            ("Ichibo-an and outbuilding",walls,.005),("Timber rafters",framewood,0.),
            ("Shoji frames",shoji,0.),("Ticket window and gate",gate,.004),
            ("Flared ridges",roofing,0.),("Stone and moss",grounds,0.),
            ("Seventy seven logs",span,0.),("Arched deck",support,0.),("Maple limbs",woodland,0.)):
        ob = gm.asset(col,TAG+label,form,edge,np.mean(form.v,axis=0))
        ob.parent = frame
        if edge:ob.modifiers[0].segments=2
        if form is support:ob["collider"]="mesh"
    for key,x,y,goal,lens in ((VIEWS[0],-394.274,107.359,(-403.26,109.862,79.292),22.7),
                              (VIEWS[1],-410.432,85.125,(-412.982,77.661,79.35),19.54)):
        camera(col,key,(x,y,grade(x,y)+1.64),goal,lens).parent = frame
    return dict(uid=UID,cameras=list(VIEWS),meshes=sum(o.type=='MESH' for o in col.objects),
                boxes=sum(o.get("collider")=="box" for o in col.objects),trimeshes=1,**count)


def _bridge(g,logs,deck,fir,cypress,cedar,basalt,count):
    """Lay a continuous arched deck and individual timbers across water
    VWF10003 along the centre line of UBC hardscape polygon 4161."""
    a,b = Vector((-448.749,94.165,0)),Vector((-456.812,105.576,0))
    delta = b-a
    side = Vector((-delta.y,delta.x,0.)).normalized()
    za,zb = g(a.x,a.y),g(b.x,b.y)
    def at(t,u=0.,d=0.):
        p = a+delta*t+side*u
        p.z = za+(zb-za)*t+2.18*t*(1.-t)+.021+d
        return p
    for i in range(77):
        t = (i+.5)/77
        logs.stem(at(t,-1.066,-.17),at(t,1.066,-.17),.086,.086,cypress if i%5 else fir,10)
        count["bridge_logs"] += 1
        for sign in (-1,1):
            logs.stem(at(i/77,sign*.851,-.275),at((i+1)/77,sign*.851,-.275),.078,.078,cedar,6)
        pts = [at(tt,u) for tt,u in ((i/77,-.988),((i+1)/77,-.988),((i+1)/77,.988),(i/77,.988))]
        deck.add(pts,[(0,1,2),(0,2,3)],fir if i%4 else cypress)
        for j,k in ((0,1),(2,3)):
            logs.add([pts[j],pts[k],pts[k]-Vector((0,0,.105)),pts[j]-Vector((0,0,.105))],
                     [(0,3,2,1)],fir)
    for t in (.276,.724):
        logs.stem(at(t,-1.018,-.361),at(t,1.018,-.361),.114,.114,fir,8)
        for side_sign in (-1,1):
            top = at(t,.719*side_sign,-.373)
            logs.stem((top.x,top.y,g(top.x,top.y)-.178),top,.112,.112,basalt,10)


def _garden(g,stones,trees,solid,col,frame,rng,rock,basalt,moss,bark,count):
    # Leave the existing mapped route and pond surface in place. The
    # roji stones turn from path 3713 onto a landing at the north screen.
    for i in range(12):
        x = -410.281-i*.188+(-1 if i%2 else 1)*.079
        y = 82.151-i*.35
        z = g(x,y)
        stones.stem((x,y,z-.064),(x,y,z+.039),.283,.253,rng.choice((rock,rock,basalt)),8)
        count["stepping_stones"] += 1
    verts,faces,colors = [],[],[]
    def leaf(p,a,length,w,h,color):
        v = Vector((length*cos(a),length*sin(a),h))
        cross = Vector((-w*sin(a),w*cos(a),.018))
        idx = len(verts)
        verts.extend((p,p+.39*v-cross,p+v,p+.52*v+cross))
        faces.extend(((idx,idx+1,idx+2),(idx,idx+2,idx+3)))
        colors.extend((color*.47,color,color*1.29,color*.84))
    green = np.array((.082,.153,.039))
    red = np.array((.234,.057,.029))
    for x,y,h,tone in ((-416.721,84.1,4.266,green),(-419.018,78.743,5.1,red),
                       (-406.077,80.652,4.07,green),(-414.7,65.544,4.952,green),
                       (-406.08,116.741,5.257,green),(-404.697,101.079,4.448,red),
                       (-449.671,90.23,5.822,green),(-440.597,93.318,4.381,red),
                       (-458.728,103.622,4.059,green)):
        z = g(x,y)
        p = Vector((x,y,z-.12))
        fork = p+Vector((.134,-.094,h*.323))
        trees.stem(p,fork,.147,.093,bark,9)
        solid("Maple trunk",x,y,z+h*.25,.232,.244,h*.527)
        count["trees"] += 1
        for j in range(10):
            a = j*2.4
            r = h*(.169+.031*j)
            center = fork+Vector((r*cos(a),r*sin(a),h*(.623-.035*j)))
            knee = fork.lerp(center,.53)-Vector((0,0,.214))
            trees.stem(fork,knee,.063,.034,bark,7)
            trees.stem(knee,center,.035,.018,bark,7)
            for i in range(6):
                angle = i*tau/6+.42*j
                base = center+Vector((.451*cos(angle),.451*sin(angle),rng.uniform(-.178,.176)))
                trees.stem(center,base,.018,.009,bark,5)
                for _ in range(26):
                    q = base+Vector((rng.uniform(-.333,.333),rng.uniform(-.333,.333),rng.uniform(-.125,.167)))
                    leaf(q,rng.uniform(0,tau),rng.uniform(.162,.316),.086,rng.uniform(-.136,.056),tone*rng.uniform(.71,1.28))
    # Clipped shrub groups follow the planting islands around the gate,
    # garden lane and the two bridge abutments.
    for x,y,r in ((-409.,80.87,.767),(-414.7,80.67,.781),(-416.1,81.2,.544),
                  (-417.51,85.07,.869),(-421.28,76.09,.83),(-405.31,114.34,.748),
                  (-405.49,103.09,.626),(-447.7,94.076,.732),(-449.947,93.051,.936),
                  (-458.62,105.27,.71),(-455.172,106.022,.942)):
        z = g(x,y)
        for i in range(5):
            a = i*2.48
            u,v = x+r*cos(a),y+r*sin(a)
            s = rng.uniform(.206,.447)
            stones.crown((u,v,g(u,v)+.028),(s,s*.774,s*.619),rng.choice((rock,basalt,moss)),rng,1)
        for i in range(318):
            a = rng.uniform(0,tau)
            radius = rng.random()**.5
            p = Vector((x+r*radius*cos(a),y+r*radius*sin(a),z+.027+r*.74*(1.-radius*radius)**.5))
            leaf(p,a,.18,.068,.037,green*rng.uniform(.52,1.044))
    obj = _mesh(col,frame,"Garden planting",np.asarray(verts),np.asarray(faces,"i"),
                "Wells | Summer foliage",{"Patina":np.asarray(colors)})
    obj.name = obj.data.name = TAG+"Maples and azalea leaves"

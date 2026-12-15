"""Theatre-Film Production Building and its separate south annex."""
import random
from math import sin, cos, pi

import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters, SCANS as BASE


VIEWS = ('TheatreFilmWest','TheatreFilmNorth','TheatreFilmEast')
MAIN = [(-189.482,-321.020),(-214.511,-321.008),(-214.505,-332.053),
        (-202.452,-332.053),(-202.454,-336.549),(-189.531,-336.570),
        (-189.531,-335.827),(-188.997,-335.827),(-188.999,-331.047),
        (-189.485,-331.043)]
ANNEX = [(-189.652,-345.483),(-189.644,-338.183),(-207.903,-338.164),(-207.912,-345.463)]
SCANS = dict(BASE)
SCANS['TFPB | Sage stucco'] = ('Architecture/concrete_wall_007_base.jpg',[1.211,1.532,1.327])


def build(scene):
    existing = next(o for o in scene.objects if o.name.startswith('BLD_TFPB_'))
    assert existing['uid']=='VBL10209'
    frame = scene.objects['EPSG 32610 · Garden frame']
    tin = Grade(scene)
    world = frame.matrix_world.copy()
    col = group(scene,'West | Theatre and film production','TheatreFilmMall')
    col['source'] = 'VBL10209, VBST10239 and 10240, UBC Theatre and Film B.1 and B.2, HRDEM'
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('tfpb')
    sage = 'TFPB | Sage stucco'
    m = bpy.data.materials['Garden | Coping'].copy()
    m.name = sage
    node = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
    node.inputs[2].default_value = (*SCANS[sage][1],1)
    gm.materials[sage] = m
    gm.meters[sage] = 2.736
    gm.basic('tf_dark',(.038,.089,.071),.368,.167,'TFPB | Forest enamel')
    gm.basic('tf_slate',(.069,.084,.093),.561,.113,'TFPB | Shingles')
    green,slate = 'tf_dark','tf_slate'
    hull,roof,fascia,rafters,stucco,glass,trim,doors,arch,stair,rail,sign = [Form() for _ in range(12)]
    rng = random.Random(10209)
    stats = dict(wood_lights=0,rafters=0,risers=0)
    entries = {}

    def grade(p):
        return tin(*(world@Vector((*p,0))).xy)

    def walls(points):
        return [span(a,b) for a,b in zip(points,points[1:]+points[:1])]

    def gable(w,depth,height,ridge):
        """Ridge recedes along the negative normal of the gable end."""
        c = w.span*.5
        for d in (.035,-depth-.018):
            pts = [w.p(d,u,h) for u,h in ((0,height-.055),(w.span,height-.055),(c,ridge-.041))]
            stucco.add(pts,[(0,1,2) if d>0 else (2,1,0)],sage)
        for s in (-1,1):
            v = c+(c+.643)*s
            z = height-.643*(ridge-height)/c
            pts = [w.p(d,u,h) for d,u,h in
                   ((.667,c,ridge),(.667,v,z),(-depth-.663,v,z),(-depth-.663,c,ridge))]
            roof.add(pts,[(0,1,2,3) if s>0 else (3,2,1,0)],slate)
            low = [p-Vector((0,0,.149)) for p in pts]
            roof.add(low,[(3,2,1,0) if s>0 else (0,1,2,3)],green)
            for a,b in ((0,1),(1,2),(2,3)):
                fascia.add([pts[a],low[a],low[b],pts[b]],[(0,1,2,3),(3,2,1,0)],green)
            for j in range(31):
                t = j/31
                fascia.stem(pts[0].lerp(pts[1],t),pts[3].lerp(pts[2],t),.016,.016,grey,5)
            n = round(depth/.642)
            for j in range(n+1):
                d = -depth*j/n
                A,B = w.p(d,v,z-.212),w.p(d,v-1.116*s,z-.212+1.116*(ridge-height)/c)
                rafters.box((A+B)/2,(.136,.138,(B-A).length),green,
                            (B-A).to_track_quat('Z','Y').to_matrix())
                stats['rafters'] += 1
            fascia.stem(pts[1],pts[2],.067,.067,green,8)
        fascia.stem(w.p(.696,c,ridge),w.p(-depth-.679,c,ridge),.097,.097,slate,8)

    a = walls(MAIN)
    b = walls(ANNEX)
    prism(hull,MAIN,88.915,96.039,sage)
    prism(hull,[MAIN[0],(-202.454,-321.014),*MAIN[4:]],96.018,100.782,sage)
    prism(hull,ANNEX,89.47,94.504,green)
    prism(roof,ANNEX,94.492,94.692,gravel)
    for w in b:
        w.box(fascia,.024,w.span*.5,94.614,.257,w.span,.296,pale[1])
        for j in range(round(w.span/.233)):
            w.box(trim,.042,.116+j*.233,92.769,.063,.047,3.381,mullion)
    gable(a[4],15.544,100.782,103.751)
    gable(a[1],12.056,96.039,98.328)
    for w in a:
        w.box(stucco,.021,w.span*.5,90.848,.144,w.span,1.633,cast)
        w.box(stucco,.068,w.span*.5,91.714,.217,w.span,.162,pale[1])

    def window(w,u,z,width,height,n=2,m=4,d=.139):
        w.box(stucco,d-.076,u,z+height*.5,.175,width+.192,height+.207,pale[1])
        w.box(trim,d+.034,u,z+height*.5,.097,width+.051,height+.085,green)
        for j in range(n):
            v = u+width*(j/n-.5)
            for k in range(m):
                H = z+height*k/m
                w.sheet(glass,d+.093,v,v+width/n,H,H+height/m,rng.choice((blue[5],blue[4],blue[0])))
                w.box(trim,d+.107,v+width/(2*n),H,.047,width/n,.041,letter)
                stats['wood_lights'] += 1
            w.box(trim,d+.114,v,z+height*.5,.078,.052,height,letter)
        w.box(trim,d+.112,u+width*.5,z+height*.5,.077,.058,height,letter)
        w.box(trim,d+.101,u,z+height,.084,width,.066,letter)
        w.box(trim,d+.098,u,z-.075,.297,width+.209,.149,pale[0])

    # East frontage. Three pairs of tall lights per group with shallow
    # buttresses, a central arched entry and open projecting eaves.
    for w,centres in [(a[7],(.891,2.391,3.891)),(a[9],(5.018,6.924,8.831))]:
        for u in centres:
            window(w,u,92.445,1.201,2.617,2,5)
            window(w,u,96.888,1.201,2.122,2,4)
    for w,places in [(a[7],(.119,4.637)),(a[9],(1.947,4.077,9.755))]:
        for u in places:
            w.box(stucco,.209,u,95.826,.457,.351,9.319,sage)
            w.box(trim,.223,u,100.451,.569,.428,.093,green)
    for j in range(3):
        for z,H,m in ((92.332,2.612,5),(96.781,2.183,4)):
            window(a[0],2.142+j*4.272,z,2.386,H,4,m)
    for j in range(4):
        window(a[0],14.471+j*2.793,91.997,1.884,2.448,3,4)
    for u in (1.752,4.843):
        window(a[1],u,92.021,1.866,2.536,3,4)
    for j in range(4):
        window(a[2],1.636+j*2.939,92.119,1.472,2.243)
    for j in range(3):
        window(a[4],2.293+j*4.162,96.617,1.642,2.03)
    for w in (b[1],b[3]):
        for j in range(4):
            window(w,2.263+j*4.561,92.331,2.142,1.356,3,2)
    for u in (1.086,6.141):
        window(b[0],u,92.262,1.067,1.401,2,2)

    def entry(w,u,idx,z=None,pair=False):
        if z is None:
            z = grade(w.p(.364,u,0).xy)+.04
        entries[str(idx)] = [round(v,3) for v in w.p(.256,u,z)]
        n = 2 if pair else 1
        width = .897*n
        w.box(doors,.133,u,z+1.172,.246,width+.093,2.381,green)
        for j in range(n):
            v = u+(j-(n-1)/2)*.897
            w.box(doors,.274,v,z+1.098,.106,.852,2.164,green)
            w.sheet(doors,.344,v-.338,v+.338,z+.998,z+2.032,blue[5])
            w.box(doors,.377,v+(.318 if j==0 else -.318),z+1.009,.149,.051,.344,al)
        w.box(doors,.361,u,z+.025,.604,width+.158,.058,pave)
        return z

    w = a[9]
    u = 2.462
    Z = entry(w,u,652,pair=True)
    for j in range(16):
        p = -1.+j/8
        q = p+.125
        pts = [w.p(.282,u+t,Z+2.366+.338*(1.-t*t)) for t in (p,q)]
        arch.add([w.p(.282,u+p,Z+2.214),w.p(.282,u+q,Z+2.214),pts[1],pts[0]],[(0,1,2,3)],blue[5])
        arch.stem(pts[0],pts[1],.048,.048,green,8)
        if j%4==0:
            arch.stem(pts[0],w.p(.282,u+p,Z+2.214),.029,.029,letter,8)
    w.box(sign,.192,1.044,Z+1.884,.128,1.451,.592,navy)
    letters(sign,col,w,'Theatre-Film',.268,1.044,Z+2.014,1.204,letter)
    letters(sign,col,w,'6358 University Blvd',.268,1.044,Z+1.794,1.219,letter)
    entry(a[1],8.174,731)
    entry(b[0],3.927,631)
    # Narrow exterior stair alongside the gap between studio and annex.
    w = a[3]
    ground = grade(w.p(4.893,1.249,0).xy)
    floor = 95.799
    entry(w,2.836,182,floor)
    w.box(stair,.711,2.887,floor-.104,1.439,1.486,.194,grey)
    n = 28
    for j in range(n):
        s = -1 if j<14 else 1
        k = j if j<14 else 27-j
        h = ground+(floor-ground)*(j+1)/n
        d = 1.437+(k+.5)*.276
        w.box(stair,d,2.888+s*.527,h-.037,.269,1.019,.073,al)
        w.box(rail,d,2.888+s*1.024,h+.441,.028,.028,1.113,al)
        stats['risers'] += 1
    w.box(stair,5.861,2.884,(floor+ground)/2-.076,1.163,2.203,.151,grey)
    for s in (-1,1):
        h = ground if s<0 else floor
        for off in (-.154,.968):
            rail.stem(w.p(1.442,2.888+s*1.026,h+off),
                      w.p(5.295,2.888+s*1.026,(floor+ground)/2+off),.037,.037,al,7)
    for f,title in [(hull,'Studio and annex'),(roof,'Two gables'),(fascia,'Shingle laps'),
                    (rafters,'Rafter ends'),(stucco,'Buttresses'),(glass,'Sashes'),
                    (trim,'Painted wood'),(doors,'Door leaves'),(arch,'Fanlight'),
                    (stair,'Steel steps'),(rail,'Handrails'),(sign,'Campus plaque')]:
        o = gm.asset(col,'Theatre Film | '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f in (hull,stair):
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-217.306,-338.131,(-207.686,-332.983,94.912),23.427),
        (VIEWS[1],-204.835,-309.218,(-201.206,-321.731,96.625),22.217),
        (VIEWS[2],-179.147,-325.973,(-189.488,-329.957,95.668),19.638)]:
        camera(col,name,(x,y,grade((x,y))+1.642),aim,lens).parent = frame
    return dict(uid='VBL10209',testing='pending',doors=entries,cameras=list(VIEWS),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**stats)

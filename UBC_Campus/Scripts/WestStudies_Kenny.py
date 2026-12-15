"""Douglas T. Kenny. Existing envelope and survey before DP25042 work."""
from math import pi, sin, cos
import random

import numpy as np
from mathutils import Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_Audain import palette, letters, SCANS
from WestStudies_CIRS import span, prism


VIEWS = ('KennyWest','KennyNorth','KennyEast')
PLAN = [(-202.769,-358.474),(-202.771,-352.189),(-208.631,-352.191),
        (-208.631,-353.809),(-225.822,-353.816),(-225.810,-346.823),
        (-235.428,-346.814),(-235.454,-363.707),(-240.777,-363.708),
        (-240.778,-362.334),(-245.646,-362.336),(-245.625,-424.769),
        (-225.387,-424.763),(-225.390,-414.879),(-208.931,-414.873),
        (-208.931,-416.032),(-202.979,-416.030),(-202.981,-410.568),
        (-201.724,-410.567),(-201.726,-404.304),(-203.023,-404.305),
        (-203.024,-400.613),(-201.317,-400.613),(-201.327,-368.356),
        (-202.908,-368.357),(-202.910,-364.322),(-201.635,-364.321),
        (-201.637,-358.474)]
DATUM = (86.5,90.8,95.1,99.4,103.7,107.3,109.5)


def build(scene):
    shell = next(o for o in scene.objects if o.name.startswith('BLD_KENN_'))
    assert shell['uid']=='VBL10131'
    col = group(scene,'West | Douglas T. Kenny','KennyMall')
    col['source'] = 'VBL10131, VBST10151, DP25042 A100 A200 A204 A300 A301 existing conditions'
    col['phase'] = 'Existing exterior. No proposed seismic work modelled.'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('kenny')
    gm.basic('ken_red',(.269,.059,.059),.352,.107,'Kenny | Red enamel')
    gm.basic('ken_pink',(.353,.211,.157),.603,.083,'Kenny | Brick strip')
    red = 'ken_red'
    rng = random.Random(10131)
    body,roof,panel,joint,windows,frames,atrium,bars,door,walk,rail,plant,sign = [
        Form() for _ in range(13)]
    stats = dict(panes=0,ties=0,lights=0,ribbon_windows=0)
    entries = {}

    def grade(p):
        return tin(*(world@Vector((*p,0))).xy)

    def edge(i):
        return span(PLAN[i],PLAN[(i+1)%len(PLAN)])

    def cap(poly,h,finish=gravel):
        prism(roof,poly,h-.199,h-.143,finish)
        for a,b in zip(poly,poly[1:]+poly[:1]):
            w = span(a,b)
            w.box(roof,-.063,w.span*.5,h-.191,.269,w.span,.339,cast)
            w.box(roof,-.052,w.span*.5,h-.023,.317,w.span,.057,al)

    # North approach is a sheltered recess. Its roof line extends to the
    # Spruce House edge while the primary doors are nineteen metres back.
    core = PLAN[:5]+[(-225.827,-365.782),(-235.459,-365.774),*PLAN[7:]]
    prism(body,core,84.561,95.624,cast)
    south = [(-245.629,-414.876),PLAN[11],PLAN[12],PLAN[13]]
    cap(south,95.782)
    high = core[:11]+[(-245.628,-414.876),*PLAN[13:]]
    prism(body,high,95.606,99.844,cast)
    cap(high,100.027)
    east = [*PLAN[:5],(-225.391,-414.878),*PLAN[14:]]
    prism(body,east,99.804,104.218,cast)
    cap(east,104.399)
    # Upper air intake courts and mechanical rooms follow A204.
    for x,y,dx,dy,h in [(-208.269,-384.503,12.763,40.329,109.5),
                        (-206.508,-358.314,6.232,10.573,107.3),
                        (-206.658,-410.396,6.114,10.934,107.3),
                        (-237.979,-411.721,10.631,5.788,104.399),
                        (-238.336,-366.514,12.803,5.841,104.399)]:
        z = 103.851 if x>-220 else 99.724
        body.box((x,y,(z+h-.152)*.5),(dx,dy,h-z-.152),cast)
        loop = [(x+u*dx*.5,y+v*dy*.5) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
        cap(loop,h,grey)
        for u in (-1,1):
            for j in range(int(dy/.535)):
                t = y-dy*.5+.267+j*.535
                joint.box((x+u*(dx/2+.026),t,(h+z)/2),(.071,.043,h-z-.244),grey)
    for y in (-374.299,-394.427):
        roof.box((-208.137,y,109.452),(5.277,15.928,.074),black)
        for k in range(7):
            roof.box((-208.141,y+(k-3)*2.187,109.518),(5.217,.066,.194),al)
    # Horizontal ribbon glazing on west and the elevated east service face.
    def ribbon(w,a,b,z,n,H=1.529,d=.092,bright=False):
        w.box(panel,d-.039,.5*(a+b),z+H*.5,.137,b-a+.163,H+.149,grey)
        for i in range(n):
            u,v = a+(b-a)*i/n,a+(b-a)*(i+1)/n
            w.sheet(windows,d+.056,u,v,z,z+H,rng.choice((blue[0],blue[5],blue[4])))
            w.box(frames,d+.071,u,z+H*.5,.077,.045,H,letter if bright else red)
            stats['panes'] += 1
        for h in (z,z+H):
            w.box(frames,d+.047,.5*(a+b),h,.192,b-a+.136,.091,al)
        w.box(panel,d+.035,(a+b)*.5,z-.132,.383,b-a+.231,.173,pave)
        stats['ribbon_windows'] += 1

    def formwork(w,a,b,z,H):
        n = max(1,round((b-a)/2.483))
        for j in range(n):
            u = a+j*(b-a)/n
            v = a+(j+1)*(b-a)/n
            w.box(joint,.008,u,(H+z)*.5,.028,.018,H-z,grey)
            for t in (z+.353,H-.353):
                for p in (u+.203,v-.203):
                    w.box(joint,.024,p,t,.016,.037,.037,grey)
                    stats['ties'] += 1
        w.box(joint,.023,(a+b)*.5,H,.038,b-a,.022,grey)

    for j,z in enumerate(DATUM[:3]):
        w = edge(10)
        a = 6.741 if j==0 else 1.098
        b = w.span-.475 if j<2 else 52.198
        ribbon(w,a,b,z+.946,round((b-a)/.825))
        formwork(w,.143,b,z+2.686,z+4.278)
    w = span((-232.624,-366.717),(-232.624,-409.344))
    for j,z in enumerate((100.007,103.068)):
        ribbon(w,.291,w.span-.303,z,38,2.883,.114,True)
    for j,z in enumerate(DATUM[:4]):
        if j<2:
            ribbon(edge(11),.597,19.578,z+.862,21)
        if j<3:
            ribbon(edge(3),.198,16.725,z+.856,19)
            ribbon(edge(13),1.622,16.294,z+.872,16)
        for i in (0,1,15,16,18,26):
            formwork(edge(i),.052,edge(i).span-.047,z+.093,z+4.262)
        if j==2:
            ribbon(edge(22),.264,31.971,z+.862,38)
        else:
            for k in range(7):
                a = 1.811+k*4.592
                if j==1:
                    ribbon(edge(22),a,a+1.368,z+.284,1,2.298)
                elif j==3:
                    formwork(edge(22),a,a+2.371,z+.054,z+4.169)
    for i in (3,13):
        for v in (2.013,6.328,10.746,14.417):
            ribbon(edge(i),v-.589,v+.589,99.524,1,2.173)
    for i in (11,12,22,3,13):
        w = edge(i)
        for z in ([90.808,95.132] if i in (11,12) else [95.143,99.423]):
            w.box(panel,.021,w.span*.5,z,.123,w.span,.197,pave)
    # Atrium glazing. Raised west clerestory to concrete office wing.
    x,X = -232.625,-225.804
    y,Y = -414.761,-353.815
    for j in range(48):
        a,b = y+(Y-y)*j/48,y+(Y-y)*(j+1)/48
        for k in range(4):
            u,v = k/4,(k+1)/4
            pts = [(x+(X-x)*t,s,102.268+t*4.392)
                   for t,s in ((u,a),(v,a),(v,b),(u,b))]
            atrium.add(pts,[(0,1,2,3)],rng.choice((blue[1],blue[2],blue[4])))
            bars.stem(pts[0],pts[1],.044,.044,letter,6)
            bars.stem(pts[1],pts[2],.038,.038,letter,6)
            stats['lights'] += 1
    for s,low in ((y,95.719),(Y,90.722)):
        for j in range(5):
            p,q = j/5,(j+1)/5
            pts = [(x+(X-x)*t,s,h) for t,h in
                   ((p,low),(q,low),(q,102.268+q*4.392),(p,102.268+p*4.392))]
            atrium.add(pts,[(0,1,2,3) if s==y else (3,2,1,0)],blue[4])
            bars.stem(pts[0],pts[-1],.082,.082,letter,7)
            bars.stem(pts[-1],pts[2],.098,.098,al,8)
        for z in (95.31,99.581):
            if z>low:
                bars.box(((x+X)*.5,s,z),(X-x,.147,.102),al)
    n = span((-225.827,-365.782),(-235.459,-365.774))
    m = span((-235.428,-346.814),(-235.454,-363.707))
    for j in range(7):
        t = -364.343+j*2.63
        walk.box((-230.641,t,90.689),(9.597,2.642,.327),pave)
        walk.box((-230.641,t+1.265,90.493),(9.569,.064,.092),grey)
    for d in (-235.219,-226.064):
        for h in (91.014,91.674):
            rail.box((d,-356.288,h),(.048,18.717,.06),red)
        for j in range(44):
            rail.box((d,-365.405+j*.424,91.228),(.052,.051,.927),red)
    # West end of route 6730 terminates in a small concrete return.
    body.box((-234.875,-357.081,88.168),(1.157,3.074,4.718),pale[1])
    n.box(walk,.441,4.931,90.193,1.276,8.448,.371,pale[1])
    def entrance(w,u,idx,pair=False):
        z = grade(w.p(.537,u,0).xy)+.038
        entries[str(idx)] = [round(v,3) for v in w.p(.136,u,z)]
        count = 2 if pair else 1
        W = count*.987
        w.box(door,.092,u,z+1.258,.167,W+.105,2.521,grey)
        for j in range(count):
            v = u+(j-(count-1)/2)*.987
            w.box(door,.189,v,z+1.151,.112,.954,2.289,red)
            if pair:
                w.sheet(door,.251,v-.392,v+.392,z+.425,z+2.077,blue[5])
            w.box(door,.302,v+(.377 if j==0 else -.377),z+1.058,.108,.146,.052,al)
        w.box(door,.273,u,z+.016,.514,W+.114,.064,pave)
        w.box(door,.184,u,z+2.691,.176,.438,.084,letter)
    entrance(n,4.933,1278,True)
    entrance(m,10.139,1271)
    entrance(edge(9),2.503,110,True)
    entrance(edge(13),.904,157)
    for u in (1.814,7.812):
        ribbon(n,u-1.182,u+1.182,87.247,2,2.368)
    w = edge(10)
    w.box(sign,.276,3.869,88.71,.134,3.083,.976,navy)
    letters(sign,col,w,'Douglas T. Kenny',.359,3.869,88.859,2.472,letter)
    letters(sign,col,w,'2136 West Mall',.359,3.869,88.547,1.982,letter)
    n.box(sign,.194,4.935,89.854,.136,3.069,.369,navy)
    letters(sign,col,n,'Psychology',.281,4.935,89.85,2.346,letter)
    # Service doors and low red guards along Education Road.
    for w in (edge(18),edge(26)):
        for u,width in ((1.224,1.181),(4.103,2.064)):
            z = grade(w.p(.199,u,0).xy)
            w.box(plant,.136,u,z+1.381,.147,width,2.777,red)
            w.box(plant,.221,u,z+1.173,.117,.161,.153,al)
    for y in (-376.75,-380.11,-383.47):
        for h in (90.366,91.069):
            rail.box((-200.714,y,h),(.056,3.365,.057),red)
        for j in range(9):
            rail.box((-200.713,y-1.681+j*.412,90.611),(.052,.071,.995),red)
    for f,title in [(body,'Concrete wings'),(roof,'Parapets and intake courts'),
                    (panel,'Continuous spandrel'),(joint,'Form ties'),(windows,'Ribbon glass'),
                    (frames,'Mullions'),(atrium,'Atrium'),(bars,'Roof grid'),(door,'Thresholds'),
                    (walk,'North link'),(rail,'Red railings'),(plant,'Service entries'),
                    (sign,'Psychology lettering')]:
        o = gm.asset(col,'Kenny | '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f in (body,walk):
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-261.478,-383.712,(-245.636,-392.163,93.379),21.439),
        (VIEWS[1],-242.513,-353.214,(-230.571,-365.089,91.147),21.746),
        (VIEWS[2],-189.147,-379.349,(-202.19,-388.273,98.842),19.198)]:
        camera(col,name,(x,y,grade((x,y))+1.642),aim,lens).parent = frame
    return dict(uid='VBL10131',testing='pending',doors=entries,cameras=list(VIEWS),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**stats)

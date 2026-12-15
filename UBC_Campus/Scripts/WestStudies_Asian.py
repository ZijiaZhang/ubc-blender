"""Asian Centre. The survey square describes the eaves of the Sanyo roof."""
from math import pi, cos, sin
import random

import numpy as np
from mathutils import Vector

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters, SCANS


VIEWS = ('AsianCentreEast','AsianCentreBridge','AsianCentrePond')
EAVE = [(-332.660,92.258),(-332.651,137.706),(-378.309,137.687),(-378.287,92.262)]
CORE = [(-335.252,95.361),(-335.242,134.527),(-374.672,134.511),
        (-374.686,110.114),(-375.868,110.089),(-375.871,95.402)]


def build(scene):
    shell = next(o for o in scene.objects if o.name.startswith('BLD_ACEN_'))
    assert shell['uid']=='VBL10227'
    col = group(scene,'West | Asian Centre and entry bridge','AsianCentreMall')
    col['source'] = 'VBL10227, VBST10274, route 2545, RJC roof replacement and UBC archives'
    frame = scene.objects['EPSG 32610 · Garden frame']
    tin = Grade(scene)
    world = frame.matrix_world.copy()
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('acen')
    gm.basic('ac_zinc',(.063,.071,.087),.341,.489,'Asian Centre | Roof zinc')
    gm.basic('ac_cap',(.116,.127,.152),.387,.461,'Asian Centre | Ridge')
    gm.basic('ac_gold',(.499,.287,.114),.347,.446,'Asian Centre | Bronze')
    gm.basic('ac_glass',(.236,.327,.41),.162,.541,'Asian Centre | Rooflight')
    gm.basic('ac_pool',(.019,.055,.091),.134,.32,'Asian Centre | Blue liner')
    gm.basic('ac_shrub',(.132,.184,.061),.783,.0,'Asian Centre | Clipped azalea')
    zinc,cap,bronze = 'ac_zinc','ac_cap','ac_gold'
    r = random.Random(10227)
    block,roof,eaves,clips,light,crest,walls,windows,bars,doors,bridge,water,rocks,plants = [
        Form() for _ in range(14)]
    stats = dict(roof_courses=0,snow_guards=0,panes=0)
    entries = {}

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def wall(i):
        return span(CORE[i],CORE[(i+1)%len(CORE)])

    prism(block,CORE,71.796,82.073,cast)
    prism(eaves,EAVE,81.985,82.326,zinc)
    hip = [(-353.378,112.936),(-353.378,117.036),(-357.582,117.036),(-357.582,112.936)]
    # Four planes, horizontal laps, diagonal ridges and the regular array
    # of metal snow stops. RJC photographs show a separate deep fascia.
    for i in range(4):
        a,b = EAVE[i],EAVE[(i+1)%4]
        A,B = hip[i],hip[(i+1)%4]
        w = span(a,b)
        def strip(t,u):
            x = (a[0]*(1-u)+b[0]*u)*(1-t)+(A[0]*(1-u)+B[0]*u)*t
            y = (a[1]*(1-u)+b[1]*u)*(1-t)+(A[1]*(1-u)+B[1]*u)*t
            return Vector((x,y,82.421+t*13.254))
        for j in range(156):
            t,T = j/156,(j+1)/156
            points = [strip(s,u) for s,u in ((t,0),(t,1),(T,1),(T,0))]
            roof.add(points,[(0,1,2,3)],zinc)
            if j%2==0:
                eaves.stem(points[0],points[1],.021,.021,cap,5)
            if j%6==0 and j>8:
                n = max(2,round((points[0]-points[1]).length/1.571))
                for k in range(n):
                    q = strip(t,(k+.5)/n)
                    clips.box(q+Vector((0,0,.056)),(.153,.064,.126),cap,w.rot)
                    stats['snow_guards'] += 1
            stats['roof_courses'] += 1
        eaves.stem(strip(0,0),strip(1,0),.084,.084,cap,8)
        for j in range(6):
            w.box(eaves,.047,w.span/2,81.874+.103*j,.167,w.span,.096,zinc)
        for j in range(7):
            u = (j+.5)*w.span/7
            clips.stem(w.p(.046,u,82.144),w.p(.471,u,82.113),.046,.046,bronze,8)
    # The rooflight slopes away from a raised central ridge. In section
    # both long lower faces lean out from the four-metre square opening.
    X,Y = -355.475,114.984
    def p(x,y,z):
        return Vector((X+x,Y+y,z))
    prism(light,hip,95.596,95.771,cap)
    for side in (-1,1):
        for j in range(5):
            a,b = -3.378+j*1.3512,-3.378+(j+1)*1.3512
            for k in range(3):
                u,v = k/3,(k+1)/3
                vs = [p(side*t*2.836,y,97.944-.864*t) for t,y in ((u,a),(v,a),(v,b),(u,b))]
                light.add(vs,[(0,1,2,3) if side>0 else (3,2,1,0)],'ac_glass')
                crest.stem(vs[0],vs[1],.067,.067,bronze,6)
                crest.stem(vs[1],vs[2],.054,.054,bronze,6)
            pts = [p(side*2.053,y*.612,95.72) for y in (a,b)]
            pts += [p(side*2.835,y,97.074) for y in (b,a)]
            light.add(pts,[(0,1,2,3) if side>0 else (3,2,1,0)],blue[2])
            crest.stem(pts[0],pts[3],.088,.088,bronze,8)
        crest.stem(p(side*2.836,-3.466,97.071),p(side*2.836,3.466,97.071),.098,.098,bronze,8)
        for k in range(3):
            v = 2.817-k*.275
            a,b = p(-v,side*3.379,97.088+.083*k),p(v,side*3.379,97.088+.083*k)
            crest.stem(a,b,.048,.048,bronze,7)
        for s in (-1,1):
            pts = [p(0.,side*2.051,95.718),p(s*2.053,side*2.051,95.718),
                   p(s*2.837,side*3.378,97.076),p(0.,side*3.378,97.939)]
            light.add(pts,[(0,1,2,3) if s*side<0 else (3,2,1,0)],blue[2])
            crest.stem(pts[2],pts[3],.085,.085,bronze,8)
    crest.box(p(0.,0.,97.972),(.158,7.647,.317),bronze)

    def glazing(w,a,b,z,H,n,m=4,tilt=False):
        for j in range(n):
            u,v = a+(b-a)*j/n,a+(b-a)*(j+1)/n
            for k in range(m):
                h,t = z+(H-z)*k/m,z+(H-z)*(k+1)/m
                d = .412 if tilt and k==m-1 else .078
                tint = r.choice((blue[0],blue[1],blue[5],blue[5]))
                windows.add([w.p(.078,u,h),w.p(.078,v,h),w.p(d,v,t),w.p(d,u,t)],
                            [(0,1,2,3)],tint)
                w.box(bars,d+.016,(u+v)/2,t,.081,v-u,.048,mullion)
                bars.stem(w.p(.104,u,h),w.p(d+.019,u,t),.041,.041,mullion,4)
                stats['panes'] += 1
            w.box(bars,.094,u,(z+H)/2,.129,.068,H-z,mullion)
        w.box(bars,.105,b,(z+H)/2,.126,.076,H-z,mullion)
        w.box(walls,.067,(a+b)/2,z-.127,.256,b-a+.212,.241,pale[1])

    w = wall(0)
    glazing(w,.761,9.764,78.417,81.841,5)
    glazing(w,20.767,38.736,78.417,81.834,10,5,True)
    w.box(walls,.327,14.043,80.067,.692,6.674,3.917,pale[1])
    for i,a,b,n in [(1,1.744,36.952,19),(2,1.817,9.557,4),
                    (2,12.511,23.37,6),(4,.718,6.927,4),(4,9.191,14.341,3)]:
        glazing(wall(i),a,b,78.377,81.842,n)
    for a,b in ((2.714,14.214),(18.713,33.879)):
        glazing(wall(5),a,b,73.463,76.689,round((b-a)/1.621))
        glazing(wall(5),a,b,78.068,81.801,round((b-a)/1.621))
    for i in (0,1,2,4,5):
        w = wall(i)
        for j in range(1,round(w.span/3.211)):
            v = j*3.211
            w.box(walls,.021,v,76.982,.061,.028,9.869,gravel)
        if i==5:
            for v in (1.251,14.774,18.228,34.622,38.971):
                w.box(walls,.513,v,77.322,1.051,.831,9.242,cast)

    def door(w,u,idx,n=1,z=None):
        if z is None:
            z = grade(*w.p(.658,u,0).xy)+.054
        entries[str(idx)] = [round(v,3) for v in w.p(.183,u,z)]
        width = n*.976
        w.box(doors,.114,u,z+1.244,.185,width+.126,2.523,mullion)
        for j in range(n):
            v = u+(j-(n-1)/2)*.976
            for a,b in ((.131,.927),(1.038,2.178),(2.254,2.448)):
                w.sheet(doors,.217,v-.434,v+.434,z+a,z+b,blue[5])
            w.box(doors,.259,v+(.393 if j==0 else -.393),z+1.083,.144,.052,.374,al)
        w.box(doors,.227,u,z+.035,.472,width+.113,.067,al)
    w = wall(0)
    floor = 78.393
    glazing(w,16.767,20.689,floor,81.816,4,3)
    door(w,18.796,773,2,floor)
    door(wall(2),10.599,156)
    door(wall(4),8.185,251)
    door(wall(5),37.079,1128)
    door(wall(5),39.723,1129)
    door(w,1.032,1130)
    w.box(doors,.241,18.796,81.161,.184,3.924,.252,wood)
    letters(doors,col,w,'Asian Centre',.342,18.796,81.165,1.315,letter)
    letters(doors,col,w,'Asian Centre',.693,14.798,80.222,1.674,letter)
    # Bridge to route 2545 across the shallow recessed basin. Retain the
    # grade on the approach. The water surface sits above the existing TIN.
    u = 18.796
    w.box(bridge,3.877,u,floor-.214,7.955,3.689,.416,pave)
    for side in (-1,1):
        v = u+side*1.784
        w.box(bridge,3.911,v,floor+.142,7.779,.272,.652,cast)
        w.box(bridge,3.912,v,floor+.483,7.892,.348,.081,pale[1])
        for j in range(5):
            w.box(bridge,1.541+j*1.471,v,floor+.524,.017,.357,.012,grey)
    for a,b in ((10.076,16.99),(20.681,26.506)):
        w.box(water,4.796,(a+b)/2,78.229,5.729,b-a,.112,'ac_pool')
        w.box(water,7.612,(a+b)/2,78.292,.306,b-a,.234,cast)
        for j in range(3):
            t = a+(b-a)*(j+.5)/3
            rocks.crown(w.p(6.119,t,78.294),(.42,.69,.358),grey,r,2)
    for a,b in ((2.328,9.796),(26.916,38.383)):
        for j in range(14):
            d,v = r.uniform(4.143,7.749),r.uniform(a,b)
            h = grade(*w.p(d,v,0).xy)
            size = r.uniform(.317,.804)
            plants.crown(w.p(d,v,h+size*.571),(size,.86*size,.77*size),'ac_shrub',r,2)
            if j%4==1:
                rocks.crown(w.p(d-.933,v,h),(.693,.517,.816),grey,r,2)
    # Retaining wall across the south excavation with the central divider.
    for x in (-365.592,-347.212):
        bridge.box((x,88.225,75.263),(18.389,.318,5.172),cast)
        bridge.box((x,88.225,77.881),(18.408,.409,.103),pale[2])
    bridge.box((-356.414,91.712,75.345),(.412,6.826,5.209),pave)
    for f,label in [(block,'Recessed core'),(roof,'Sanyo roof'),(eaves,'Shadow fascia'),
                    (clips,'Snow stops'),(light,'Raised skylight'),(crest,'Bronze ridges'),
                    (walls,'Concrete returns'),(windows,'Reflective ribbon'),(bars,'Bronze grid'),
                    (doors,'Entrance lettering'),(bridge,'Bridge and court'),
                    (water,'Pool'),(rocks,'Garden stones'),(plants,'Planting')]:
        o = gm.asset(col,'Asian Centre | '+label,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f in (block,bridge,rocks):
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-306.137,112.884,(-355.464,115.114,86.882),25.181),
        (VIEWS[1],-322.518,114.231,(-335.255,114.179,80.084),23.147),
        (VIEWS[2],-324.886,107.883,(-334.013,115.301,80.344),20.267)]:
        camera(col,name,(x,y,grade(x,y)+1.642),aim,lens).parent = frame
    return dict(uid='VBL10227',testing='pending',doors=entries,cameras=list(VIEWS),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**stats)

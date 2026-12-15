"""Geography, 1984 West Mall. Rehabilitated 1925 Applied Science building.

The 2017 Statement of Significance shows the original elevation and the
post-rehabilitation entrances. Preserve both projecting end wings and the
low terraced east auditorium bay. Exterior only.
"""
import random

import bpy
from mathutils import Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters, SCANS as BASE


VIEWS = ('GeographyRoad','GeographyWest','GeographyCourt')
RING = [
    (-208.707,-11.822),(-208.705,-10.117),(-249.899,-10.056),(-249.961,-10.035),
    (-249.962,-11.873),(-251.900,-11.872),(-251.910,-22.160),(-248.200,-22.163),
    (-248.202,-24.183),(-246.276,-24.185),(-246.322,-71.230),(-247.969,-71.229),
    (-247.971,-73.027),(-251.834,-73.023),(-251.845,-83.795),(-250.126,-83.796),
    (-250.127,-85.712),(-233.472,-85.728),(-233.476,-89.836),(-218.132,-89.851),
    (-218.129,-85.927),(-207.900,-85.938),(-207.897,-83.023),(-207.564,-83.023),
    (-207.551,-69.097),(-207.562,-69.096),(-208.638,-69.164),(-208.682,-66.373),
    (-225.950,-66.372),(-225.939,-61.189),(-219.296,-61.162),(-219.294,-58.052),
    (-218.533,-58.030),(-217.107,-58.054),(-217.087,-37.775),(-219.472,-37.772),
    (-219.469,-34.518),(-225.854,-34.511),(-225.852,-32.704),(-226.573,-32.703),
    (-226.570,-29.078),(-210.427,-29.094),(-210.426,-29.071),(-208.738,-29.073),
    (-208.737,-27.217),(-207.659,-27.218),(-207.644,-11.823)]
SCANS = dict(BASE)
for label,rgb in [('Parchment',(1.544,1.431,1.284)),('Pebble',(1.372,1.334,1.286)),
                  ('Weather',(1.193,1.17,1.13)),('Foundation',(.789,.791,.808))]:
    SCANS['Geography | '+label] = ('Architecture/concrete_wall_007_base.jpg',list(rgb))


def build(scene):
    shell, = [o for o in scene.objects if o.name.startswith('BLD_GEOG_')]
    assert shell['uid']=='VBL10411'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Geography and the lecture court','GeographyMall')
    col['source'] = 'VBL10411, VBST10513, UBC Statement of Significance, B21, RJC and HRDEM'
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('geo')
    gm.basic('geo_red',(.252,.023,.019),.32,.062,'Geography | Burgundy')
    gm.basic('geo_brown',(.089,.063,.049),.412,.17,'Geography | Painted wood')
    rng = random.Random(10411)
    hull,base,roof,flash,glass,woodwork,casing,doors,steps,rails,water,site = [
        Form() for _ in range(12)]
    red,brown = 'geo_red','geo_brown'
    entries = {}
    counts = dict(window_groups=0,sashes=0,scuppers=0,entry_steps=0,fire_flights=0)

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def wall(i):
        return span(RING[i],RING[(i+1)%len(RING)])

    def material(name):
        label = 'Geography | '+name
        m = bpy.data.materials['Garden | Coping'].copy()
        m.name = label
        node = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*SCANS[label][1],1)
        gm.materials[label] = m
        gm.meters[label] = 2.744
        return label

    cream,pebble,weather,basecoat = [material(s) for s in
                                    ('Parchment','Pebble','Weather','Foundation')]
    upper = RING[:18]+RING[20:31]+RING[36:]
    prism(hull,RING,81.268,88.006,pebble)
    prism(hull,upper,88.006,92.381,pebble)
    prism(roof,upper,92.36,92.456,gravel)
    prism(roof,RING[17:21],88.005,88.098,gravel)
    prism(roof,RING[30:37],88.006,88.113,gravel)
    east = span(RING[30],RING[36])
    south = span(RING[17],RING[20])
    for i in range(len(RING)):
        w = wall(i)
        w.box(base,.024,w.span/2,82.717,.098,w.span,2.331,basecoat)
        w.box(flash,.057,w.span/2,83.937,.176,w.span,.108,grey)
        if i in (17,18,19,30,31,32,33,34,35):
            w.box(flash,.093,w.span/2,88.114,.219,w.span,.169,grey)
        elif w.span>.22:
            w.box(base,.029,w.span/2,88.238,.132,w.span,.035,weather)

    def cap(w,points):
        for (a,z),(b,h) in zip(points,points[1:]):
            if b-a<.008:
                continue
            vs = [w.p(d,u,H) for d in (-.164,.082) for u,H in
                  ((a,92.354),(b,92.354),(b,h),(a,z))]
            roof.add(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                         (2,3,7,6),(3,0,4,7)],pebble)
            A,B = w.p(-.025,a,z+.025),w.p(-.025,b,h+.025)
            flash.box((A+B)/2,(.348,.076,(B-A).length+.048),grey,
                      (B-A).to_track_quat('Z','Y').to_matrix())
            flash.stem(w.p(.122,a,z+.01),w.p(.122,b,h+.01),.042,.042,al,6)

    for i in range(len(RING)):
        if i in (17,18,19,30,31,32,33,34,35):
            continue
        w = wall(i)
        L = w.span
        if i in (5,13,23,45):
            cap(w,[(0,92.764),(.149*L,92.764),(.5*L,93.118),(.851*L,92.764),(L,92.764)])
        elif i in (1,9):
            profile = []
            for a,b,h in [(0,.1,92.774),(.1,.186,92.53),(.186,.29,92.702),
                          (.29,.417,92.831),(.417,.583,93.094),(.583,.71,92.831),
                          (.71,.814,92.702),(.814,.90,92.53),(.9,1,92.774)]:
                profile.extend([(a*L,h),(b*L,h)])
            cap(w,profile)
        else:
            cap(w,[(0,92.768),(L,92.768)])
    cap(east,[(0,92.73),(6.22,92.73),(13.287,93.125),(20.38,92.73),(east.span,92.73)])
    cap(south,[(0,92.767),(south.span,92.767)])

    def windows(w,c,n,level,pitch=1.119):
        # Each opening combines an undivided lower light with a nine-pane
        # upper sash, deep ivory reveal and a projecting sill.
        z = (84.787,88.756)[level]
        h = z+(2.356 if level==0 else 2.193)
        W = pitch*n
        w.box(casing,.062,c,(z+h)/2,.143,W+.148,h-z+.124,cream)
        w.box(casing,.102,c,z-.034,.257,W+.198,.108,pale[1])
        w.box(flash,.128,c,h+.016,.118,W+.127,.049,brown)
        for j in range(n):
            u = c+(j-(n-1)/2)*pitch
            d = pitch-.13
            mid = (z+h)*.5
            w.box(woodwork,.132,u,mid,.089,d+.055,h-z,brown)
            w.sheet(glass,.181,u-d/2,u+d/2,z+.044,h-.038,rng.choice((blue[0],blue[1],blue[5])))
            w.box(woodwork,.191,u,mid,.047,d+.028,.083,mullion)
            for pos in (-1,1):
                w.box(woodwork,.191,u,.5*(mid+h)+pos*(h-mid)/6,.04,d,.031,brown)
                w.box(woodwork,.194,u+pos*d/6,.5*(mid+h),.036,.029,h-mid,brown)
            counts['sashes'] += 1
        counts['window_groups'] += 1

    for i in (5,13):
        w = wall(i)
        for j in (0,1):
            for k in (.307,.693):
                windows(w,w.span*k,3,j,1.163)
    for i in (3,15,21,26):
        for j in (0,1):
            windows(wall(i),wall(i).span*.5,1,j,.941)
    # B21 shows twelve upper pairs and ten lower pairs on the main facade.
    w = wall(9)
    for j in range(12):
        u = 3.406+j*3.723
        windows(w,u,2,1)
        if j not in (1,6,10):
            windows(w,u,2,0)
    for i,n in ((1,8),(16,3),(20,2),(27,3),(40,3)):
        w = wall(i)
        for j in range(n):
            for k in range(2):
                windows(w,w.span*(j+.5)/n,3 if j%3==1 else 2,k,1.127)
    for i in (23,45):
        w = wall(i)
        for k in range(2):
            for y,n in ([(.129,1),(.378,2),(.881,1)] if i==23 else
                        [(.129,1),(.624,2),(.764,1),(.897,2)]):
                windows(w,y*w.span,n,k,1.025)
    for j in range(3):
        windows(wall(18),2.58+5.03*j,3,0)
        windows(south,2.58+5.03*j,3,1)
    for j in range(2):
        windows(east,10.44+j*5.89,5,1,1.037)
        windows(wall(33),7.274+j*5.707,4,0,1.198)
        w = wall(33)
        for delta in (-1.78,-.596,.596,1.78):
            u = 7.274+j*5.707+delta
            w.box(casing,.096,u,83.694,.17,1.154,.873,cream)
            w.sheet(glass,.189,u-.484,u+.484,83.336,84.049,blue[5])
            w.box(woodwork,.203,u,83.699,.046,.03,.727,brown)
    for u in (1.396,4.427,22.447,25.387):
        windows(east,u,1,1)

    def drain(w,u,H=92.535):
        z = grade(*w.p(.318,u,0).xy)
        water.stem(w.p(.217,u,z+.074),w.p(.217,u,H-.309),.069,.068,brown,8)
        water.stem(w.p(.217,u,H-.409),w.p(.217,u,H-.094),.082,.209,grey,4)
        w.box(water,.18,u,H-.034,.316,.446,.149,grey)
        for k in range(4):
            w.box(water,.174,u,z+.847+2.183*k,.186,.174,.048,brown)
        water.stem(w.p(.217,u,z+.268),w.p(.466,u,z+.064),.069,.072,brown,8)
        counts['scuppers'] += 1

    for u in (1.452,16.542,30.988,45.612):
        drain(wall(9),u)
    for i,n in ((1,8),(16,3),(20,2),(27,3),(40,3)):
        w = wall(i)
        for j in range(1,n,2):
            drain(w,j*w.span/n)
    drain(wall(33),10.042,87.987)

    def door(w,u,idx,N,z,upper_door=False):
        pos = w.p(.119,u,z)
        entries[str(idx)] = [round(v,3) for v in pos]
        W = N*.921
        w.box(doors,.081,u,z+1.238,.152,W+.146,2.495,brown)
        for i in range(N):
            v = u+(i-(N-1)/2)*.921
            w.box(doors,.171,v,z+1.106,.064,.884,2.212,red)
            if not upper_door:
                w.sheet(doors,.216,v-.257,v+.257,z+1.149,z+1.999,blue[5])
                for H in (.454,.892):
                    w.box(doors,.219,v,z+H,.047,.739,.048,brown)
            w.box(doors,.249,v+.332*(1 if i==0 else -1),z+1.031,.111,.121,.055,al)
        if not upper_door:
            w.sheet(doors,.172,u-W/2,u+W/2,z+2.245,z+2.455,blue[4])
        w.box(doors,.252,u,z+.019,.428,W+.106,.05,weather)
        w.box(doors,.187,u,z+2.649,.208,.261,.135,grey)
        w.box(doors,.263,u,z+2.593,.121,.211,.085,letter)
        return W

    def landing(w,u,idx,N,deep=False,flush=False):
        wide = 3.153 if N==2 else 1.974
        end = 2.816 if not flush else 1.57
        ground = grade(*w.p(end,u,0).xy)
        n = 0 if flush else max(3,min(7,round((84.436-ground)/.148)))
        z = ground+.036+.151*n
        W = door(w,u,idx,N,z)
        length = end-.301*n
        w.box(steps,length/2,u,z-.676,length,wide,1.341,weather)
        for k in range(n):
            d = length+(k+.5)*.301
            h = z-k*.151
            w.box(steps,d,u,h-.616,.303,wide,1.234,cast)
            w.box(casing,d+.127,u,h+.004,.047,wide-.064,.017,cream)
            counts['entry_steps'] += 1
        if not n:
            return
        for side in (-1,1):
            v = u+side*(wide/2-.084)
            for d,h in ((.317,z), (length,z), (end,ground+.046)):
                rails.stem(w.p(d,v,h-.081),w.p(d,v,h+.941),.026,.026,brown,8)
            rails.stem(w.p(.317,v,z+.938),w.p(length,v,z+.938),.032,.032,brown,8)
            rails.stem(w.p(length,v,z+.938),w.p(end,v,ground+.984),.032,.032,brown,8)
        if deep:
            for s in (-1,1):
                v = u+s*(W*.5+.379)
                w.box(casing,.234,v,z+1.774,.414,.313,3.55,cream)
                w.box(casing,.263,v,z+3.548,.514,.453,.153,weather)
                w.box(casing,.285,v,z+.744,.526,.407,1.489,weather)
                w.box(doors,.503,v,z+2.244,.174,.212,.227,brown)
                w.box(doors,.597,v,z+2.244,.046,.162,.181,letter)
            w.box(casing,.191,u,z+3.062,.384,W+1.083,.357,cream)
            letters(casing,col,w,'GEOGRAPHY',.391,u,z+3.062,1.475,weather)
            for k in range(17):
                a,b = (2*k/17-1),(2*(k+1)/17-1)
                casing.add([w.p(.384,t*(W/2+.282)+u,z+h) for t,h in
                            ((a,2.739-.191*a*a),(b,2.739-.191*b*b),(b,2.891),(a,2.891))],
                           [(0,1,2,3)],cream)
        elif N==2:
            w.box(casing,.795,u,z+2.786,1.728,wide+.231,.172,grey)
            for s in (-1,1):
                w.box(casing,1.496,u+s*(wide/2-.121),z+1.362,.137,.131,2.737,weather)

    landing(wall(9),7.138,590,2,True)
    landing(wall(9),40.712,748,2,True)
    door(wall(9),24.932,1117,1,84.245)
    landing(wall(28),1.715,382,2)
    landing(wall(39),1.539,381,2)
    landing(wall(23),9.902,531,1,flush=True)
    landing(wall(33),2.416,1373,2)
    landing(wall(33),17.763,1374,2)
    door(wall(33),15.173,1375,1,83.742)
    # Paired flights in stucco cheek walls flank the central west
    # rectangle. Upper exit points on the east wing share the same plan axis.
    def firestairs(w,u,ids):
        z = 84.239
        door(w,u,ids[0],1,z)
        door(w,u,ids[1],1,z+3.907,True)
        w.box(steps,.936,u,z+3.773,1.896,1.794,.286,weather)
        for k in range(24):
            s = -1 if k<12 else 1
            j = k%12
            d = 1.391+.253*(j if s<0 else 11-j)
            H = z+3.907-(k+1)*.1628
            w.box(steps,d,u+s*.451,H-.082,.258,.878,.165,brown)
        w.box(steps,4.947,u,z+1.868,1.198,1.839,.18,weather)
        for s in (-1,1):
            v = u+s*.895
            low,high = (z+3.907,z+1.955) if s<0 else (z,z+1.955)
            pts = [w.p(d,v+offset,H) for offset in (-.073,.073) for d,H in
                   ((1.347,low-.256),(4.438,high-.256),(4.438,high+.932),(1.347,low+.932))]
            steps.add(pts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],pebble)
            rails.stem(w.p(1.347,v,low+.967),w.p(4.438,v,high+.967),.063,.063,grey,6)
        w.box(steps,5.49,u,z+2.301,.151,1.889,1.136,pebble)
        counts['fire_flights'] += 2

    firestairs(wall(6),2.929,(1118,1119))
    firestairs(wall(12),1.099,(1115,1116))
    firestairs(wall(45),6.119,(1120,1121))
    # Overhead reference, a long weathered trunk across the northern roof.
    roof.box((-229.8,-18.264,92.496),(39.48,15.354,.083),gravel)
    for x in (-236.2,-231.9):
        roof.box((x,-47.183,92.666),(2.047,3.146,.482),grey)
        for s in (-1,1):
            roof.box((x+s*.449,-47.183,92.917),(.865,3.009,.021),blue[4])
    water.box((-230.601,-18.936,92.97),(26.526,1.093,.749),brown)
    for j in range(19):
        water.box((-243.442+1.427*j,-18.936,92.972),(.054,1.115,.813),grey)
    for x in (-243.423,-217.801):
        water.box((x,-20.719,92.97),(.847,2.496,.749),brown)
        water.box((x,-22.319,92.887),(1.725,1.204,.879),grey)
    # Desk-height campus sign and picnic table in the central court.
    w = wall(9)
    z = grade(*w.p(1.473,37.151,0).xy)
    for y in (36.448,37.854):
        w.box(site,1.481,y,z+.654,.088,.083,1.321,al)
    w.box(site,1.481,37.15,z+.947,.083,1.341,.632,navy)
    letters(site,col,w,'Geography',1.533,37.15,z+1.045,1.083,letter)
    letters(site,col,w,'1984 West Mall',1.533,37.15,z+.821,1.03,letter)
    w = wall(33)
    z = grade(*w.p(1.742,9.164,0).xy)
    for u in (8.357,9.984):
        w.box(site,1.736,u,z+.341,1.358,.091,.718,brown)
    for j in range(6):
        w.box(site,1.419+j*.127,9.161,z+.777,.119,2.526,.076,wood)
    for d in (1.081,2.378):
        w.box(site,d,9.161,z+.448,.311,2.526,.086,fir)
    for f,title in [(hull,'Stucco wings'),(base,'Foundation'),(roof,'Parapets'),
                    (flash,'Coping'),(glass,'Wood sash glazing'),(woodwork,'Muntins'),
                    (casing,'Reveals and entrance surrounds'),(doors,'Door leaves'),
                    (steps,'Landings and stairs'),(rails,'Handrails'),
                    (water,'Rainwater heads'),(site,'Court and nameplate')]:
        obj = gm.asset(col,'Geography | '+title,f,origin=np.mean(f.v,axis=0))
        obj.parent = frame
        if f in (hull,steps):
            obj['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-264.35,-96.387,(-245.856,-79.982,88.731),25.819),
        (VIEWS[1],-259.069,-53.667,(-246.561,-61.209,87.765),21.269),
        (VIEWS[2],-205.045,-49.264,(-217.567,-47.309,87.601),18.287)]:
        camera(col,name,(x,y,grade(x,y)+1.642),aim,lens).parent = frame
    return dict(uid='VBL10411',testing='pending',cameras=list(VIEWS),doors=entries,
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**counts)

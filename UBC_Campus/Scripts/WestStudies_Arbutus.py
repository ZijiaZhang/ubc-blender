"""Ponderosa Commons West, University Boulevard and Lower Mall.

The GIS subbuilding names divide use of the low lobby, not the upper roofs.
Split on the historic structure polygons so Maple House remains low between
the small West Mall shop and the Arbutus House tower. Keep 1957, 2755 and
3280 open below the upper structure.
"""
from math import pi, sin, cos, tau
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters, SCANS as ART


VIEWS = ('ArbutusWestMall','ArbutusCourt','ArbutusLower')
RING = [(-273.930,-317.851),(-273.947,-303.332),(-307.938,-303.373),
        (-307.936,-304.908),(-312.593,-304.914),(-312.595,-303.380),
        (-352.556,-303.428),(-352.554,-305.086),(-354.912,-305.089),
        (-354.914,-303.231),(-369.817,-303.249),(-369.765,-346.416),
        (-355.172,-346.399),(-355.207,-317.950)]
SCANS = dict(ART)
for name,rgb in [('Weathered',(.817,.794,.754)),('Ash',(.659,.648,.651)),
                 ('Light ash',(1.314,1.262,1.176)),('Mid grey',(.972,.986,1.037)),
                 ('Putty',(1.409,1.378,1.326)),('Lead',(.484,.486,.511))]:
    SCANS['Ponderosa | '+name] = ('Architecture/concrete_wall_007_base.jpg',list(rgb))


def concrete(prefix):
    keys = []
    for label,(file,rgb) in SCANS.items():
        if not label.startswith('Ponderosa | '):
            continue
        key = prefix+'_'+label
        if not bpy.data.materials.get(label):
            m = bpy.data.materials['Garden | Coping'].copy()
            m.name = label
            node = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                        and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
            node.inputs[2].default_value = (*rgb,1)
        gm.materials[key] = bpy.data.materials[label]
        gm.meters[key] = 3.466
        keys.append(key)
    return keys


def build(scene):
    shell, = [o for o in scene.objects if o.name.startswith('BLD_PCW_')]
    assert shell['uid']=='VBL10310'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Ponderosa Arbutus and Maple houses','ArbutusMall')
    col['source'] = 'VBL10310, VSBL10073, VSBL10095, UBC DP11020, KPMB, CSLA, UBC Grad'
    hues,blue,frit,grey,cast,pave,gravel,cedar,fir,al,black,mullion,letter,navy = palette('pcw')
    old,ash,light,mid,putty,lead = concrete('pcw')
    gm.basic('pcw_ochre',(.64,.244,.023),.341,.219,'Arbutus | Ochre stair')
    rng = random.Random(10310)
    hull,panel,glass,sash,roof,screen,base,trim,doors,porch,columns,stair,walk,sign = [
        Form() for _ in range(14)]
    entrances = {}
    counts = dict(precast=0,residential_windows=0,openers=0,piers=0,treads=0)
    bronze = 'pcw_ochre'

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def wall(j):
        return span(RING[j],RING[(j+1)%14])

    def line(x,y,X,Y):
        return span((x,y),(X,Y))

    # Separate overhead volumes. The central bridge begins above a clear
    # 4.65 m passage. The slope changes more than 5 m between West and Lower.
    split = (-307.927,-317.892)
    arbutus = RING[9:14]+[RING[8]]
    maple = [split]+RING[:4]
    lower = [RING[13],split]+RING[3:9]
    prism(hull,arbutus,87.437,127.816,grey)
    prism(hull,lower,87.447,106.999,grey)
    prism(hull,maple,90.319,106.999,grey)
    for ring,H in ((arbutus,128.15),(lower,107.32),(maple,107.32)):
        prism(roof,ring,H-.352,H-.296,gravel)
        for a,b in zip(ring,ring[1:]+ring[:1]):
            w = span(a,b)
            w.box(roof,.04,w.span/2,H-.165,.241,w.span,.281,light)
            w.box(roof,.039,w.span/2,H-.035,.287,w.span,.069,al)

    def residential(w,N,levels,z,h,offset=0):
        # A3.11 to A3.14. Tall alternating precast strips, projecting openers
        # and grey insulated aprons. The concrete texture is subtly fluted.
        dy = w.span/N
        floor = (h-z)/levels
        for i in range(N):
            x,y = i*dy,(i+1)*dy
            width = dy*(.346 if (i+offset)%3==1 else .467)
            start = x+(dy-width)*(.34 if i%2 else .632)
            end = start+width
            for u,v in ((x,start),(end,y)):
                for j in range(0,levels,2):
                    lo,hi = z+floor*j,z+floor*min(j+2,levels)
                    tint = rng.choice((ash,old,lead,mid,old,putty) if j<levels*.42
                                      else (putty,light,hues[1],mid,hues[0]))
                    w.box(panel,.094,(u+v)/2,(lo+hi)/2,.214,v-u-.019,hi-lo-.018,tint)
                    counts['precast'] += 1
                    if j<6:
                        for r in range(max(1,round((v-u)/.114))):
                            at = u+.035+r*.114
                            w.sheet(panel,.203,at,at+.008,lo+.022,hi-.028,ash)
            for j in range(levels):
                lo,hi = z+j*floor,z+(j+1)*floor
                opening = lo+(.672 if not j else .365)
                centre = (start+end)/2
                split_u = start+min(width*.447,.451)
                w.box(sash,.071,centre,(lo+opening)/2,.149,width,opening-lo,grey)
                w.sheet(glass,.062,start,end,opening,hi,rng.choice(blue))
                for u in (start+.025,split_u,end-.024):
                    w.box(sash,.107,u,(hi+opening)/2,.111,.055,hi-opening,mullion)
                for H in (opening,hi-.034):
                    w.box(sash,.094,centre,H,.138,width,.072,mullion)
                w.box(sash,.113,(start+split_u)/2,opening+.422,.123,split_u-start,.058,mullion)
                if rng.random()<.189:
                    lo2 = opening+.451
                    A,B = start+.034,split_u-.023
                    glass.add([w.p(d,u,H) for d,u,H in ((.334,A,lo2),(.334,B,lo2),
                               (.132,B,hi-.053),(.132,A,hi-.053))],[(0,1,2,3)],blue[5])
                    w.box(sash,.336,(A+B)/2,lo2,.043,B-A,.044,mullion)
                    for u in (A,B):
                        sash.stem(w.p(.335,u,lo2),w.p(.13,u,hi-.044),.023,.023,mullion,5)
                    counts['openers'] += 1
                counts['residential_windows'] += 1

    for w,n in ((wall(9),5),(wall(10),13),(wall(11),5),
                (line(*RING[12],RING[13][0],RING[13][1]),9)):
        residential(w,n,15,87.494,127.852)
    upper_return = span(RING[13],RING[8])
    residential(upper_return,5,8,107.325,127.861)
    residential(wall(1),11,6,90.365,107.011,1)
    residential(wall(5),13,7,87.451,107.011)
    residential(span(RING[13],split),15,7,87.455,107.011)
    residential(span(split,RING[0]),11,6,90.363,107.011)
    residential(wall(0),5,6,90.365,107.011)
    for j in (2,4,6,7):
        w = wall(j)
        for k in range(7):
            w.box(panel,.066,w.span/2,88.835+k*2.788,.163,w.span,2.765,mid)
    for j in range(7):
        w = wall(3)
        h = 87.468+2.79*j
        for k in range(3):
            w.sheet(glass,.048,k*w.span/3,(k+1)*w.span/3,h,h+2.789,rng.choice(blue))
            w.box(sash,.098,k*w.span/3,h+1.391,.116,.067,2.785,mullion)
        w.box(sash,.086,w.span/2,h,.121,w.span,.091,mullion)
    # Sheltered gallery along University Boulevard and two glazed faces on
    # either side of the passage, including the door on its western reveal.
    def shop(w,n,top,accent=False,opaque=False):
        for j in range(n):
            a,b = j*w.span/n,(j+1)*w.span/n
            c = (a+b)/2
            x,y = w.p(.131,c,0).xy
            z = grade(x,y)
            w.box(base,.04,c,z-.293,.142,b-a,.867,cast)
            if opaque:
                w.box(base,.082,c,(z+top)/2,.199,b-a-.016,top-z,old if j%4 else mid)
                for k in range(9):
                    w.box(trim,.194,c,z+(top-z)*(k+.5)/9,.041,b-a-.019,.026,ash)
                continue
            if z<82.86 and top<88:
                rows = [z+.087,83.54,top]
            else:
                rows = [z+.084,top-.818,top]
            for lo,hi in zip(rows,rows[1:]):
                w.sheet(glass,.065,a,b,lo,hi,rng.choice(blue[1:5]))
                w.box(trim,.093,c,lo,.119,b-a,.077,mullion)
                if accent and j%4==1:
                    w.box(trim,.109,a+.234,(lo+hi)/2,.073,.392,hi-lo-.071,
                          frit[(j//4+1)%len(frit)])
            w.box(trim,.123,a,(z+top)/2,.156,.064,top-z,mullion)
        w.box(trim,.098,w.span/2,top-.075,.228,w.span,.156,mullion)

    lobby = [(-369.145,-317.821),(-312.593,-317.896),(-312.595,-303.38),
             (-352.556,-303.428),(-352.554,-305.086),(-354.912,-305.089),
             (-354.914,-303.742),(-369.158,-303.743)]
    shopfront = [(-307.938,-317.804),(-274.517,-317.759),(-274.527,-304.956),
                 (-307.936,-304.908)]
    for ring,H in ((lobby,87.466),(shopfront,90.341)):
        prism(hull,ring,77.077,H,black)
    shop(span(lobby[0],lobby[1]),31,87.389,opaque=True)
    shop(span(lobby[1],lobby[2]),8,87.403)
    shop(wall(5),23,87.436,accent=True)
    shop(span(lobby[6],lobby[7]),8,87.392,accent=True)
    shop(span(lobby[7],lobby[0]),8,87.398,accent=True)
    shop(span(shopfront[0],shopfront[1]),18,90.311,opaque=True)
    shop(span(shopfront[1],shopfront[2]),7,90.287,accent=True)
    shop(span(shopfront[2],shopfront[3]),18,90.269,accent=True)
    shop(span(shopfront[3],shopfront[0]),7,90.294)

    def entrance(w,x,y,idx,caption):
        u = (Vector((x,y))-w.start).dot(w.axis)
        p = w.p(.204,u,0)
        z = grade(*p.xy)+.042
        entrances[str(idx)] = [round(v,3) for v in (p.x,p.y,z)]
        for i in (-1,0,1):
            c = u+i*.937
            w.sheet(doors,.249,c-.449,c+.449,z,z+2.432,blue[i%5])
            for v in (c-.446,c+.446):
                w.box(doors,.267,v,z+1.218,.147,.064,2.437,mullion)
            for h in (.079,2.415):
                w.box(doors,.272,c,z+h,.155,.91,.131,mullion)
        for h in (.785,1.539):
            w.box(doors,.341,u+.351,z+h,.178,.03,.035,al)
        doors.stem(w.p(.411,u+.351,z+.728),w.p(.411,u+.351,z+1.611),.022,.021,al,8)
        w.box(doors,.216,u,z+.003,.459,2.858,.046,al)
        if caption:
            w.box(sign,.236,u,z+2.721,.136,2.489,.44,navy)
            letters(sign,col,w,caption,.313,u,z+2.719,2.115,letter)

    entrance(wall(5),-350.0426,-303.5877,510,'6488 University Boulevard')
    entrance(span(lobby[0],lobby[1]),-350.8509,-317.6817,552,'Arbutus House')
    entrance(span(lobby[1],lobby[2]),-313.1414,-305.6644,287,None)
    entrance(span(shopfront[2],shopfront[3]),-275.6074,-304.9781,280,None)
    for x,y,z,a,b in [(-360.479,-303.088,83.424,20.725,2.745),
                      (-369.615,-310.415,83.424,2.463,12.382),
                      (-279.191,-303.639,88.685,11.922,3.081)]:
        porch.box((x,y,z),(a,b,.173),grey)
        porch.box((x,y,z-.093),(a-.031,b-.037,.074),cedar)
        for i in range(6):
            porch.box((x+(i-2.5)*a/6,y,z-.134),(.061,b-.184,.04),al)
    # Undercroft. Eight round columns and two rows of diagonal linear lights
    # support a cedar-lined, elevated wing. Circular stair at the southern end.
    for x in (-368.581,-356.399):
        for y in (-321.036,-327.447,-333.562,-345.434):
            columns.stem((x,y,78.94),(x,y,87.452),.469,.469,cast,16)
            counts['piers'] += 1
    for i in range(106):
        x = -369.707+i*.137
        porch.box((x,-332.102,87.39),(.131,28.465,.107),rng.choice((cedar,fir)))
    for y in (-320.56,-326.848,-332.93,-339.127,-344.758):
        for x in (-365.269,-359.384):
            porch.box((x,y,87.286),(4.276,.102,.063),letter,Matrix.Rotation(.101,3,'Z'))
    X,Y = -359.506,-338.896
    z0 = grade(X,Y)
    columns.stem((X,Y,z0-.152),(X,Y,87.412),.662,.663,cast,24)
    n = 46
    for i in range(n):
        a,b = i*4*pi/n,(i+1)*4*pi/n
        z,h = z0+(87.363-z0)*(i+1)/n,z0+(87.363-z0)*(i+2)/n
        def point(r,t,H):
            return (X+r*cos(t),Y+r*sin(t),H)
        tread = [point(r,t,z)[:2] for r,t in ((.614,a),(1.926,a),(1.926,b),(.614,b))]
        prism(stair,tread,z-.102,z,bronze)
        stair.add([point(1.934,t,H) for t,H in ((a,z-.13),(b,h-.13),(b,h+.994),(a,z+.994))],
                  [(0,1,2,3)],bronze)
        stair.stem(point(1.926,a,z+.994),point(1.926,b,h+.994),.042,.042,bronze,6)
        counts['treads'] += 1
    # The sheltered ground connection from University Boulevard to the CSB
    # walk keeps the imported terrain. Wooden battens terminate at the glass.
    for j in range(33):
        porch.box((-312.493+j*.136,-311.426,87.401),(.126,12.958,.116),cedar)
    for j in (-311.559,-309.026):
        porch.box((j,-311.398,87.284),(.109,10.672,.081),letter)
    for j in range(26):
        y = -318.781+j*.647
        for k in range(7):
            x = -312.452+k*.622
            vs = [(u,v,grade(u,v)+.024) for u,v in
                  ((x,y),(x+.609,y),(x+.609,y+.637),(x,y+.637))]
            walk.add(vs,[(0,1,2),(0,2,3)],pave)
    # Historic structure heights refer to the main roof, before plant.
    for x,y,z,l,b in [(-362.59,-331.66,128.01,6.896,7.448),
                      (-362.107,-315.85,128.01,5.622,4.918),
                      (-315.55,-311.634,107.157,8.913,4.123),
                      (-279.879,-311.82,107.157,4.198,3.136)]:
        screen.box((x,y,z+.525),(l,b,1.178),mid)
        screen.box((x,y,z+1.138),(l+.056,b+.062,.071),al)
        for s in (-1,1):
            screen.box((x+s*l/2,y,z+.556),(.062,b*.783,.827),black)
            for i in range(8):
                screen.box((x+s*(l/2+.053),y,z+.202+i*.101),(.106,b*.792,.053),putty)

    for f,label in [(hull,'Houses'),(panel,'Striated precast'),(glass,'Panes'),
                    (sash,'Casements'),(roof,'Roof edging'),(screen,'Rooftop units'),
                    (base,'Base panels'),(trim,'Curtain wall'),(doors,'Doors'),
                    (porch,'Canopies'),(columns,'Columns'),(stair,'Ochre spiral'),
                    (walk,'Covered passage'),(sign,'Address')]:
        ob = gm.asset(col,'Arbutus | '+label,f,origin=np.mean(f.v,axis=0))
        ob.parent = frame
        if f in (hull,columns):
            ob['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-263.893,-292.665,(-283.807,-304.192,92.845),20.091),
        (VIEWS[1],-310.982,-296.132,(-310.226,-311.118,89.67),20.835),
        (VIEWS[2],-378.097,-343.721,(-363.761,-331.856,86.713),18.786)]:
        camera(col,name,(x,y,grade(x,y)+1.642),aim,lens).parent = frame
    return dict(uid='VBL10310',roof_m={'Maple':107.32,'Arbutus':128.15},
                entrances=entrances,testing='pending',cameras=list(VIEWS),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**counts)

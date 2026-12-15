"""Ponderosa Commons North. Cedar House, Oak House and Education Centre.

Use the UBC GIS roof vertices, DP phase 2 sections and observed DSM steps.
The south passage follows route 6482, with an additional West Mall setback
for 951. Do not close the court-facing path with curtain walls.
"""
from math import pi, cos, sin
import random

import bpy
from mathutils import Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters
from WestStudies_Arbutus import SCANS, concrete


VIEWS = ('CedarUniversity','CedarCourt','CedarPedestrian')
POINTS = [(-295.760,-219.086),(-295.744,-204.410),(-343.511,-204.433),
          (-343.513,-204.035),(-370.219,-204.030),(-370.206,-258.310),
          (-341.283,-258.253),(-341.278,-258.663),(-272.844,-258.690),
          (-272.844,-244.184),(-355.624,-244.203),(-355.706,-219.125)]


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    shell, = [o for o in scene.objects if o.name.startswith('BLD_PCN_')]
    assert shell['uid']=='VBL10312'
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Ponderosa Cedar and Oak houses','CedarMall')
    col['source'] = 'UBC VBL10312, VSBL10078, VSBL10096, Phase 2 plans, UBC Today and UBC Studios'
    rng = random.Random(10312)
    pale,blue,frit,grey,cast,pave,gravel,cedar,fir,al,black,mullion,letter,navy = palette('pcn')
    old,ash,light,mid,putty,lead = concrete('pcn')
    hull,clad,trim,windows,store,doors,posts,canopy,roof,walk,racks,sign = [
        Form() for _ in range(12)]
    info = dict(windows=0,tilted=0,open_columns=0,bike_racks=0)
    entrances = {}
    p = POINTS
    west = [p[4],p[5],(-355.628,-258.279),p[10],p[11],(-355.719,-204.033)]
    crown = [(-343.511,-219.117),p[0],p[1],p[2]]
    link = [p[11],crown[0],p[2],p[3],west[5]]
    mid_south = [west[2],p[6],(-341.277,-244.2),p[10]]
    south = [p[7],p[8],p[9],mid_south[2]]

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def block(ring,low,top):
        prism(hull,ring,low,top-.224,grey)
        prism(roof,ring,top-.237,top-.168,gravel)
        for A,B in zip(ring,ring[1:]+ring[:1]):
            w = span(A,B)
            w.box(roof,.051,w.span/2,top-.136,.139,w.span,.213,mid)
            w.box(roof,.049,w.span/2,top-.033,.186,w.span,.066,al)

    block(crown,90.764,134.25)
    block(link,87.815,88.57)
    block(west,87.378,108.48)
    block(mid_south,87.389,101.772)
    block(south,87.436,105.985)

    # Residence and seminar room facades. On the tower the glazing shifts
    # every fourth storey, on Oak every second. The rear upper levels are
    # darker on Cedar and considerably lighter on the two lower wings.
    def upper(A,B,n,N,low,top,kind='oak'):
        w = span(A,B)
        dy = w.span/n
        rise = (top-low-.22)/N
        bands = 4 if kind=='cedar' else 2
        for i in range(n):
            l,r = i*dy,(i+1)*dy
            width = dy*(.587 if i%5==2 else .398)
            for row in range(N):
                z = low+row*rise
                h = z+rise
                first = (row//bands+i%3)%2==0
                u = l+(dy-width)*(.224 if first else .732)
                v = u+width
                mats = ((lead,ash,grey,old,ash) if kind=='cedar' and row<8
                        else (old,mid,light,putty,ash) if kind=='cedar'
                        else (pale[0],pale[2],putty,light,mid,pale[3]))
                for a,b in ((l,u),(v,r)):
                    d = .091 if first else .113
                    w.box(clad,d,(a+b)/2,(z+h)/2,.227,b-a-.017,rise-.015,rng.choice(mats))
                div = u+min(.496,width*.403) if first else v-min(.496,width*.403)
                w.sheet(windows,.063,u,v,z+.301,h,rng.choice(blue))
                w.box(trim,.072,(u+v)/2,z+.166,.138,width,.331,grey)
                for c in (u+.026,div,v-.026):
                    w.box(trim,.096,c,(z+h)/2,.107,.052,rise,mullion)
                for H in (z+.316,h-.033):
                    w.box(trim,.105,(u+v)/2,H,.139,width,.068,mullion)
                a,b = (u+.03,div-.021) if first else (div+.021,v-.03)
                w.box(trim,.125,(a+b)/2,z+.768,.144,b-a,.052,mullion)
                if rng.random()<.137:
                    windows.add([w.p(d,t,H) for d,t,H in ((.286,a,z+.797),(.286,b,z+.797),
                                 (.121,b,h-.035),(.121,a,h-.035))],[(0,1,2,3)],blue[0])
                    for c in (a,b):
                        trim.stem(w.p(.291,c,z+.797),w.p(.119,c,h-.041),.025,.025,mullion,5)
                    w.box(trim,.298,(a+b)/2,z+.792,.042,b-a,.057,mullion)
                    info['tilted'] += 1
                info['windows'] += 1

    for i,n in enumerate((13,4,13,4)):
        upper(crown[i],crown[(i+1)%4],n,16,90.764,134.25,'cedar')
    for i,n in enumerate((16,4,4,7,4,4)):
        upper(west[i],west[(i+1)%6],n,7,87.378,108.48)
    upper(mid_south[0],mid_south[1],5,4,87.389,101.772)
    upper(mid_south[2],mid_south[3],5,4,87.389,101.772)
    for i,n in enumerate((21,4,21,4)):
        upper(south[i],south[(i+1)%4],n,6,87.436,105.985)

    # Split the base around the central through-route and the mature tree
    # court. The northwest lobby is set back inside the upper projection.
    broad = [(-369.071,-258.334),(-341.284,-258.253),p[7],(-313.061,-258.672),
             (-313.07,-244.192),p[10],p[11],(-369.071,-219.126)]
    high = [(-369.071,-219.126),p[11],p[0],p[1],p[2],p[3],(-369.071,-204.03)]
    market = [(-307.748,-257.716),(-275.01,-257.724),(-275.018,-244.215),(-307.744,-244.197)]
    prism(hull,broad,76.814,87.441,black)
    prism(hull,high,76.814,87.934,black)
    prism(hull,crown,87.921,90.792,black)
    prism(hull,market,80.721,87.451,black)

    def curtain(A,B,n,H,accent=0,loading=False):
        w = span(A,B)
        for i in range(n):
            a,b = i*w.span/n,(i+1)*w.span/n
            c = (a+b)/2
            pos = w.p(.119,c,0)
            z = grade(*pos.xy)
            w.box(store,.054,c,z-.252,.141,b-a,.911,cast)
            if loading and i in (1,2,3,4):
                w.box(store,.086,c,z+1.919,.21,b-a,3.892,lead)
                for j in range(24):
                    w.box(trim,.194,c,z+.116+.154*j,.061,b-a-.014,.138,grey)
                w.box(store,.039,c,(z+3.836+H)/2,.132,b-a,H-z-3.836,ash)
                continue
            heights = [z+.12,H-.781,H]
            if H-z>6.375:
                heights = [z+.118,z+3.58,z+4.08,H-1.196,H]
            for lo,hi in zip(heights,heights[1:]):
                w.sheet(windows,.069,a,b,lo,hi,rng.choice(blue))
                w.box(trim,.111,c,lo,.112,b-a,.076,mullion)
            w.box(trim,.09,a,(z+H)/2,.136,.073,H-z,mullion)
            if accent and i%accent==1:
                w.box(trim,.126,a+.193,(z+H)/2,.097,.317,H-z-.103,frit[0])
        w.box(trim,.073,w.span/2,H-.057,.197,w.span,.129,al)
        return w

    w1 = curtain(broad[0],broad[1],16,87.399,7)
    w2 = curtain(broad[2],broad[3],15,87.377,4)
    curtain(broad[3],broad[4],8,87.356)
    curtain(broad[4],broad[5],23,87.347)
    curtain(broad[5],broad[6],12,87.368)
    curtain(broad[7],broad[0],21,87.362,6)
    w3 = curtain(high[1],high[2],31,87.927,7)
    curtain(high[2],high[3],7,87.884)
    curtain(high[3],high[4],24,87.871,loading=True)
    curtain(high[5],high[6],13,87.827)
    w4 = curtain(high[6],high[0],8,87.892,5)
    for i,n in enumerate((18,7,18,7)):
        curtain(market[i],market[(i+1)%4],n,87.401,5 if not i else 0)
    for a,b in zip(crown,crown[1:]+crown[:1]):
        w = span(a,b)
        n = max(1,round(w.span/1.323))
        for i in range(n):
            u,v = w.span*i/n,w.span*(i+1)/n
            w.sheet(windows,.042,u,v,88.034,90.745,blue[i%5])
            w.box(trim,.117,u,89.387,.129,.058,2.732,mullion)
        w.box(trim,.081,w.span/2,88.419,.238,w.span,.882,grey)

    def door(w,x,y,number,N,address,raised=0):
        u = (Vector((x,y))-w.start).dot(w.axis)
        pt = w.p(.171,u,0)
        z = grade(*pt.xy)+.028+raised
        entrances[str(number)] = [round(v,3) for v in (pt.x,pt.y,z)]
        for i in range(N):
            v = u+(i-.5*(N-1))*.998
            w.sheet(doors,.197,v-.485,v+.485,z,z+2.514,blue[0])
            for c in (v-.468,v+.468):
                w.box(doors,.242,c,z+1.26,.121,.069,2.521,mullion)
            for H in (.106,1.051,2.461):
                w.box(doors,.241,v,z+H,.137,.987,.101 if H>.15 else .212,mullion)
            q = v+(.371 if not i else -.371)
            for H in (.838,1.401):
                w.box(doors,.302,q,z+H,.194,.033,.033,al)
            doors.stem(w.p(.389,q,z+.765),w.p(.389,q,z+1.49),.021,.021,al,8)
        w.box(doors,.241,u,z+.018,.426,N*1.021,.035,al)
        w.box(sign,.173,u,z+2.78,.142,1.977,.391,navy)
        letters(sign,col,w,address,.254,u,z+2.781,1.528,letter)
        return u,z

    door(w1,-367.6244,-258.575,659,2,'Oak House')
    door(w2,-317.6955,-258.6729,528,2,'6445 University Blvd')
    door(w3,-317.1803,-218.7294,657,1,'Cedar House')
    u,z = door(w4,-369.0699,-214.3753,286,1,'2068 Lower Mall',.586)
    w4.box(posts,.819,u,z-.328,1.706,5.611,.659,cast)
    for j in range(4):
        d = 1.791+j*.325
        H = z-j*.1465
        w4.box(posts,d,u,H-.378,.335,5.611,.756,cast)
        w4.box(trim,d+.128,u,H+.008,.05,5.491,.015,lead)
    for s in (-1,1):
        c = u+s*2.682
        for d,H in ((.452,z),(1.798,z),(2.858,z-.471)):
            racks.stem(w4.p(d,c,H-.108),w4.p(d,c,H+.944),.029,.029,al,8)
        racks.stem(w4.p(.37,c,z+.936),w4.p(1.798,c,z+.936),.033,.033,al,10)
        racks.stem(w4.p(1.798,c,z+.936),w4.p(3.044,c,z+.391),.033,.033,al,10)
    for j in range(6):
        Y = -206.374-j*.893
        Z = grade(-370.81,Y)
        for s in (-1,1):
            racks.stem((-370.81+s*.318,Y,Z),(-370.81+s*.318,Y,Z+.621),.028,.028,al,8)
        pts = [(-370.81+.318*cos(k*pi/9),Y,Z+.621+.296*sin(k*pi/9)) for k in range(10)]
        for A,B in zip(pts,pts[1:]):
            racks.stem(A,B,.029,.029,al,7)
        info['bike_racks'] += 1
    # Thin cedar soffits and dark linear light slots under all three projections.
    for x,y,l,b,z0 in [(-310.413,-251.45,5.245,14.312,87.404),
                       (-369.668,-231.373,1.131,53.752,87.313),
                       (-273.945,-251.435,2.138,14.33,87.391),
                       (-291.389,-258.167,32.671,.855,87.383)]:
        n = round(l/.159)
        for k in range(n):
            canopy.box((x-l*.5+(k+.5)*l/n,y,z0),(l/n-.009,b,.096),rng.choice((cedar,fir)))
        if b>1:
            for k in range(3):
                canopy.box((x,y+(k-1)*b*.298,z0-.072),(.086,b*.193,.06),letter)
    for y in (-218.815,-230.889,-249.217):
        posts.stem((-369.722,y,77.861),(-369.722,y,87.384),.461,.461,cast,18)
        info['open_columns'] += 1
    # Follow the survey route in the arch and keep the main door approach open.
    for j in range(26):
        for k in range(8):
            x,y = -312.91+k*.631,-259.61+j*.64
            vs = [(X,Y,grade(X,Y)+.031) for X,Y in
                  ((x,y),(x+.619,y),(x+.619,y+.629),(x,y+.629))]
            walk.add(vs,[(0,1,2),(0,2,3)],pave)
    # UBC Today entrance photo shows a freestanding campus directory beside
    # the planting. Leave the mature tree and ground vegetation in their layers.
    u0 = 19.593
    base = grade(*w2.p(1.281,u0,0).xy)
    for c in (-.844,.844):
        w2.box(sign,1.287,u0+c,base+.811,.116,.137,1.619,al)
    for j,(caption,width) in enumerate([('Ponderosa Commons',1.342),('North',.416),
                                         ('Oak House',.571),('Faculty of Education',1.201),
                                         ('6445 University Boulevard',1.376)]):
        H = base+1.551-j*.197
        w2.box(sign,1.28,u0,H,.094,1.584,.184,navy)
        letters(sign,col,w2,caption,1.339,u0-.721+width*.5,H,width,letter)
    for x,y,H,L,B in [(-320.233,-211.842,134.25,13.174,5.765),(-334.487,-212.12,134.25,4.573,4.61),
                       (-362.492,-234.861,108.48,5.038,10.775),(-363.921,-208.023,108.48,4.061,4.318),
                       (-315.73,-249.798,105.985,9.412,4.411),(-281.579,-250.411,105.985,4.678,3.183)]:
        roof.box((x,y,H+.622),(L,B,1.621),mid)
        roof.box((x,y,H+1.461),(L+.109,B+.135,.088),al)
        for j in range(14):
            roof.box((x,y-B/2,H+.174+.078*j),(L*.712,.174,.061),ash)
    for f,title in [(hull,'Wings'),(clad,'Precast panels'),(trim,'Transoms'),(windows,'Glazing'),
                    (store,'Storefronts'),(doors,'Door sets'),(posts,'Landing and columns'),
                    (canopy,'Cedar lining'),(roof,'Roof volumes'),(walk,'Passage'),
                    (racks,'Bicycle stands and handrails'),(sign,'Directories')]:
        obj = gm.asset(col,'Ponderosa North | '+title,f,origin=np.mean(f.v,axis=0))
        obj.parent = frame
        if f in (hull,posts):
            obj['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-296.764,-277.345,(-316.841,-258.231,92.443),21.177),
        (VIEWS[1],-302.359,-238.922,(-322.662,-218.218,99.354),17.019),
        (VIEWS[2],-310.222,-263.631,(-310.469,-241.632,86.362),22.075)]:
        camera(col,name,(x,y,grade(x,y)+1.642),aim,lens).parent = frame
    return dict(uid='VBL10312',testing='pending',structure_tops=[108.48,134.25,88.57],
                entries=entrances,cameras=list(VIEWS),meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**info)

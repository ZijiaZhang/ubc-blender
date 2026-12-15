"""Sauder Powerhouse project. DP23026, proposed 11-storey envelope only.
2026 GIS governs the site. The permit floor plans distinguish the podium,
lecture rooms, sheltered public approach and tower projections.
"""
from math import sin, cos, pi
import random

import bpy
from mathutils import Vector
import numpy as np
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters, SCANS


VIEWS = ('SauderWest','SauderCourt')
STATUS = 'Planned construction | DP23026 | UnderConstruction | Unoccupied'
# A101. North spine at the foot of the slope, auditorium towards Angus.
HALL = [(-225.671,-169.799),(-229.352,-169.207),(-233.357,-166.686),
        (-239.859,-160.949),(-238.487,-172.901),(-238.520,-174.331),
        (-238.709,-175.264),(-239.217,-178.759),(-234.781,-177.249),
        (-230.704,-174.033),(-207.901,-174.018),(-197.761,-176.312),
        (-195.613,-181.228),(-190.162,-181.659),(-184.394,-195.191),
        (-180.009,-210.843),(-172.420,-205.570),(-171.797,-204.354),
        (-174.542,-188.978),(-168.064,-187.828),(-168.281,-167.714),
        (-184.471,-170.031),(-206.144,-169.989)]
# A102. Western shoulders, rounded east return and cantilevered spine.
POD = [(-214.580,-169.859),(-226.870,-169.802),(-228.123,-169.553),
       (-229.352,-169.207),(-230.549,-168.765),(-231.708,-168.231),
       (-232.822,-167.607),(-241.396,-160.482),(-238.968,-172.901),
       (-238.973,-174.330),(-239.126,-175.264),(-244.799,-191.136),
       (-233.098,-184.531),(-232.327,-184.351),(-231.543,-184.236),
       (-230.752,-184.188),(-229.961,-184.208),(-229.173,-184.294),
       (-189.424,-191.293),(-188.867,-191.489),(-188.329,-191.731),
       (-187.814,-192.018),(-187.325,-192.348),(-186.865,-192.718),
       (-186.439,-193.126),(-186.050,-193.569),(-185.699,-194.042),
       (-185.390,-194.544),(-180.009,-210.843),(-172.420,-205.570),
       (-172.298,-205.445),(-172.187,-205.311),(-172.088,-205.168),
       (-172.002,-205.017),(-171.929,-204.859),(-171.870,-204.695),
       (-171.826,-204.526),(-171.796,-204.355),(-171.781,-204.182),
       (-171.781,-204.008),(-171.797,-203.834),(-171.827,-203.663),
       (-171.872,-203.495),(-171.931,-203.332),(-174.542,-188.978),
       (-159.695,-186.338),(-165.552,-174.644),(-172.999,-158.945),
       (-180.845,-162.739),(-214.080,-163.748)]
# A104–A111. Long bay of the lecture rooms bows out to the south, the
# shoulders step inward and the mechanical end screen projects east.
CRESCENT = [(-217.056,-186.404),(-201.084,-189.245),(-195.178,-190.046),
            (-190.477,-190.329),(-186.026,-190.344),(-181.114,-190.254),
            (-174.542,-188.978),(-159.695,-186.338)]
TOWER = [(-214.080,-163.748),(-210.136,-170.283),(-209.893,-173.371),*CRESCENT,
         (-167.079,-172.924),(-167.018,-170.252),(-172.999,-158.945),(-180.845,-162.739)]
CROWN = [(-210.088,-170.347),(-209.856,-173.368),*CRESCENT,
         (-167.079,-172.924),(-167.303,-170.217)]


def build(scene):
    assert next(o for o in scene.objects if o.name.startswith('BLD_SBUS_'))['uid']=='VBL10456'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Planned construction · Sauder Powerhouse','SauderMall')
    col['source'] = 'VBL10456, DP23026 A101–111, A202, A301–304, Patkau and Acton Ostry'
    col['construction_status'] = STATUS
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('sbus')
    gm.basic('phx_silver',(.566,.593,.622),.34,.51,'Powerhouse | Fluted sheet')
    gm.basic('phx_ivory',(.699,.673,.602),.288,.467,'Powerhouse | Sunlit sheet')
    gm.basic('phx_pearl',(.699,.731,.776),.28,.32,'Powerhouse | Lunar sheet')
    gm.basic('phx_warm',(.241,.194,.139),.172,.412,'Powerhouse | Foyer tint')
    sheets = ('phx_ivory','phx_silver','phx_pearl','phx_silver',al)
    tints = (blue[4],blue[5],blue[5],blue[1],'phx_warm')
    hull,outer,slits,glass,frames,posts,soffit,roof,lobby,signs,bench = [Form() for _ in range(11)]
    rng = random.Random(10456)
    stats = dict(vertical_bays=0,facets=0,entry_posts=0)
    entries = {}

    def walls(poly):
        return [span(a,b) for a,b in zip(poly,poly[1:]+poly[:1])]

    def grade(q):
        return tin(*(world@Vector((*q,0))).xy)

    def core(ring,low,h):
        prism(hull,ring,low,h,grey)
        prism(roof,ring,h-.008,h+.067,gravel)
        prism(soffit,ring,low-.031,low+.042,wood)
        return walls(ring)

    def metal(w,a,b,z,h,m):
        width = b-a
        if width<.022 or h-z<.029:
            return
        w.box(outer,.149,.5*(a+b),.5*(z+h),.313,width-.009,h-z,m)
        n = max(1,round(width/.222))
        for k in range(n):
            w.box(slits,.319,a+(k+.5)*width/n,.5*(z+h),.047,.029,h-z,al)
        stats['facets'] += 1

    def pane(w,a,b,z,h):
        w.sheet(glass,.073,a,b,z,h,rng.choice(tints))
        w.box(frames,.122,a,(z+h)/2,.157,.052,h-z,mullion)
        w.box(frames,.123,(a+b)/2,h-.039,.158,b-a,.078,al)

    def vertical(w,z,h,nfloors,opacity=0):
        n = max(1,round(w.span/1.217))
        for j in range(n):
            a,b = w.span*j/n,w.span*(j+1)/n
            # A302, A304. Vary the head and sill heights by entire
            # floors. Blank panels continue past strips of clear glass.
            mat = rng.choice(sheets)
            if rng.random()<opacity or b-a<.67:
                metal(w,a,b,z,h,mat)
                continue
            width = (b-a)*rng.choice((.478,.528,.684,.846))
            cut = a+width
            low = rng.choice([0,0,0,1]) if nfloors>2 else 0
            high = nfloors-(rng.choice([0,0,1]) if nfloors>3 else 0)
            for k in range(nfloors):
                Z,H = z+(h-z)*k/nfloors,z+(h-z)*(k+1)/nfloors
                if low<=k<high:
                    pane(w,a,cut,Z,H)
                    if k:
                        w.box(frames,.118,(a+cut)*.5,Z+.107,.122,cut-a,.221,grey)
                else:
                    metal(w,a,cut,Z,H,mat)
            metal(w,cut,b,z,h,mat)
            w.box(slits,.231,cut,(z+h)/2,.473,.049,h-z,letter)
            stats['vertical_bays'] += 1
        for t in (z+.077,h-.079):
            w.box(outer,.137,w.span/2,t,.377,w.span+.051,.151,al)

    def band(w,z,h):
        n = max(1,round(w.span/1.413))
        for j in range(n):
            pane(w,j*w.span/n,(j+1)*w.span/n,z,h)
        w.box(frames,.127,w.span/2,z+.088,.189,w.span,.164,al)

    ground = core(HALL,82.289,89.018)
    for i,w in enumerate(ground):
        if i in (2,20,21):
            metal(w,0,w.span,84.136,88.948,'phx_silver')
        else:
            band(w,84.011,89.007)
    low_wing = core(POD,89.054,93.538)
    for w in low_wing:
        vertical(w,89.049,93.539,1,.372)
    upper_wing = core([POD[0],POD[1],*POD[2:19],*POD[44:]],93.574,101.36)
    for i,w in enumerate(upper_wing):
        vertical(w,93.574,101.36,2,.61 if i in (7,10) else .277)
    # Recessed belt below the tower and beneath its final occupied storey.
    waist = [(-212.773,-164.788),(-208.994,-170.615),(-208.831,-173.118),
             (-215.001,-185.727),(-189.338,-189.721),(-161.949,-185.559),
             (-168.276,-172.601),(-168.239,-170.115),(-173.656,-160.551),(-181.428,-163.717)]
    for w in core(waist,101.413,104.59):
        band(w,101.413,104.59)
    for i,w in enumerate(core(TOWER,104.632,127.15)):
        vertical(w,104.632,127.15,5,.566 if i in (0,2,10,12) else .344)
    screen = [(-209.287,-170.755),(-209.079,-173.929),
              (-214.931,-185.943),(-188.738,-189.651),
              (-161.357,-185.608),(-168.284,-172.475),(-168.577,-170.824)]
    for w in core(screen,127.19,130.744):
        band(w,127.19,130.744)
    for w in core(CROWN,130.789,136.36):
        metal(w,0,w.span,130.789,136.667,rng.choice(sheets))
        w.box(roof,.135,w.span*.5,136.729,.433,w.span+.082,.125,al)
    roof.box((-189.257,-177.232,137.222),(20.748,7.341,1.698),pale[2])
    for x in (-193.553,-184.42):
        roof.box((x,-184.814,136.738),(7.619,1.982,.634),al)
        roof.box((x,-184.821,137.076),(7.422,1.856,.097),blue[2])
    # Connection from level 3 to the existing Angus academic wing.
    link = [(-168.232,-175.817),(-153.693,-175.817),
            (-153.693,-172.596),(-168.232,-172.596)]
    bridge = core(link,93.834,98.412)
    for j in (0,2):
        band(bridge[j],94.19,98.271)
        bridge[j].box(soffit,.052,bridge[j].span*.5,93.969,.241,bridge[j].span,.341,grey)

    # West Mall approach. Upper floors overhang the diagonal plaza.
    # The soffit follows the surveyed southern edge and leaves the path
    # between the columns and the glazed lobby fully open.
    front = low_wing[17]
    for i in range(111):
        u = (i+.5)*front.span/111
        length = 6.614+2.136*sin(i*pi/111)
        front.box(soffit,-length*.5,u,88.987,length,.076,.089,wood)
    for u in (2.421,8.86,15.214,21.682,28.423,35.787):
        q = front.p(-1.287,u,0).xy
        z = grade(q)
        posts.stem((*q,z-.239),(*q,89.067),.284,.281,cast,14)
        posts.stem((*q,88.796),(*q,89.116),.319,.367,grey,14)
        stats['entry_posts'] += 1
    for idx,w,u in [(933,ground[7],1.588),(931,ground[13],12.835),
                    (932,ground[17],15.131),(1258,ground[21],19.499),
                    (1259,ground[20],14.036)]:
        z = grade(w.p(.851,u,0).xy)+.052
        entries[str(idx)] = [round(v,3) for v in w.p(.435,u,z)]
        w.box(lobby,.304,u,z+1.434,.371,2.351,2.903,mullion)
        for sign in (-1,1):
            c = u+sign*.557
            w.sheet(lobby,.503,c-.503,c+.503,z+.122,z+2.281,blue[5])
            w.box(lobby,.578,u+.129*sign,z+1.171,.158,.049,.672,al)
        w.sheet(lobby,.505,u-1.08,u+1.08,z+2.367,z+2.812,'phx_warm')
        w.box(lobby,.451,u,z-.036,1.046,2.528,.124,pave)
    w = ground[7]
    w.box(signs,.474,2.302,88.873,.214,4.461,.384,mullion)
    letters(signs,col,w,'UBC SAUDER',.602,2.301,88.885,2.137,letter)
    # Short curved seat. Paths and planting outside the podium are separate.
    def seat(t):
        return Vector((-231.643+13.592*t,-182.667+.411*sin(t*pi)-2.013*t))
    for j in range(12):
        w = span(seat((j+1)/12),seat(j/12))
        z = grade(w.p(0,w.span/2,0).xy)
        w.box(bench,0,w.span/2,z+.132,.642,w.span+.006,.512,cast)
        for i in range(6):
            w.box(bench,-.258+i*.103,w.span/2,z+.429,.091,w.span-.018,.082,wood)
    for f,title in [(hull,'Four linked masses'),(outer,'Sheet metal'),(slits,'Closely spaced fins'),
                    (glass,'Vertical glass'),(frames,'Aluminium'),(posts,'Circular piers'),
                    (soffit,'Cedar soffits'),(roof,'Roofs'),(lobby,'Thresholds'),(signs,'Address'),
                    (bench,'Plaza seating')]:
        o = gm.asset(col,'Powerhouse | Planned construction · '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        o['construction_status'] = STATUS
        if f in (hull,posts,bench):
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-258.921,-176.775,(-221.741,-177.022,100.135),19.339),
        (VIEWS[1],-229.476,-181.906,(-212.557,-179.836,88.517),21.461)]:
        camera(col,name,(x,y,grade((x,y))+1.642),aim,lens).parent = frame
    return dict(uid='VBL10456',construction_status=STATUS,testing='pending',doors=entries,
                cameras=list(VIEWS),meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**stats)

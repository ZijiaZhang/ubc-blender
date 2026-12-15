"""Fraser River Parkade. Memorial Road drives, mesh faces and rooftop bays."""
from math import pi, sin, cos
import random

import bpy
import numpy as np
from mathutils import Vector

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters, SCANS as BASE
from WestStudies_Parkade import SCANS as DECK


VIEWS = ('FraserParkWest','FraserParkEast','FraserParkNorth')
SCANS = {**BASE,**DECK}
FOOT = [(-319.406,55.723),(-319.404,56.987),(-378.122,57.052),
        (-378.123,55.545),(-380.104,55.547),(-380.109,51.146),
        (-383.441,51.149),(-383.447,45.369),(-383.050,45.369),
        (-383.096,4.025),(-383.550,4.025),(-383.555,-1.429),
        (-380.718,-1.432),(-380.724,-6.007),(-377.973,-6.010),
        (-377.974,-7.018),(-319.458,-7.082),(-319.457,-5.805),
        (-317.031,-5.808),(-317.026,-1.352),(-314.015,-1.355),
        (-314.065,51.455),(-317.326,51.458),(-317.321,55.721)]
SHELL = [(-315.116,.194),(-315.143,50.157),(-320.286,50.162),
         (-320.311,55.769),(-377.291,55.817),(-377.314,50.153),
         (-381.871,50.172),(-381.903,-.191),(-376.874,-.211),
         (-376.876,-5.861),(-320.307,-5.916),(-320.304,.182)]


def build(scene):
    survey = next(o for o in scene.objects if o.name.startswith('BLD_PARF_'))
    assert survey['uid']=='VBL10397'
    col = group(scene,'West | Fraser River Parkade','FraserParkadeMall')
    col['source'] = 'VBL10397, VBST10481, HRDEM, UBC Parking and Memorial Road views'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('parf')
    rng = random.Random(10397)
    hull,roof,slabs,post,mesh,rails,rooms,windows,door,drive,paint,curb,lamps,sign = [
        Form() for _ in range(14)]
    stats = dict(parking_bays=0,woven_wires=0,posts=0,lamps=0,entrances=0)
    entries = {}

    def use(name):
        key = 'Parkade | '+name
        gm.materials[key] = bpy.data.materials[key]
        gm.meters[key] = 3.047
        return key

    poured,aggregate,repair,soffit,rain = [
        use(k) for k in ('Exposed','Aggregate','Repair','Soffit','Rain')]
    gm.basic('parf_red',(.551,.039,.023),.413,.096,'Fraser Park | Barrier')
    gm.basic('parf_green',(.053,.397,.124),.314,.12,'Fraser Park | Arrow')
    gm.basic('parf_yellow',(.723,.518,.044),.515,.02,'Fraser Park | Pavement')
    gm.basic('parf_mesh',(.234,.288,.276),.414,.381,'Fraser Park | Woven wire')
    yellow,red,green,steel = 'parf_yellow','parf_red','parf_green','parf_mesh'

    def grade(q):
        return tin(*(world@Vector((*q,0))).xy)

    def side(i):
        return span(FOOT[i],FOOT[(i+1)%len(FOOT)])

    top = 86.711
    prism(hull,SHELL,74.97,top-.249,black)
    prism(roof,FOOT,top-.292,top,aggregate)
    # The two inner circulation bays rise south of the transverse seam.
    # Piecewise slope, sampled from the HRDEM deck rather than the stair roof.
    def surface(x,y):
        return top+(max(0.,min(1.,(29.-y)/17.))*.948 if -365.37<x<-331.91 else 0.)

    for a,b,z,H in [(-5.998,12.,top+.948,top+.948),(12.,29.,top+.948,top)]:
        rim = [(-365.361,a),(-331.922,a),(-331.922,b),(-365.361,b)]
        pts = [(x,y,h+j) for j in (-1.012,0.) for (x,y),h in zip(rim,(z,z,H,H))]
        roof.add(pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],aggregate)
    for i in range(len(FOOT)):
        w = side(i)
        L = w.span
        levels = (top-8.862,top-5.902,top-2.941,top)
        for j,H in enumerate(levels):
            if j==0 and i==1:
                continue
            w.box(slabs,-.544,L/2,H-.119,1.302,L,.262,soffit)
            w.box(slabs,.009,L/2,H+.236,.294,L,.831,poured if j%2 else aggregate)
            w.box(slabs,.041,L/2,H+.662,.327,L,.109,repair)
            if L>1.211:
                for k in range(2):
                    w.box(rails,-.047,L/2,H+.878+k*.214,.062,L,.047,steel)
        if L<3:
            continue
        n = max(1,round(L/5.283))
        for k in range(n+1):
            u = k*L/n
            if i==1 and (abs(u-38.15)<4.671 or abs(u-19.4)<4.201):
                continue
            z = grade(w.p(.21,u,0).xy)
            w.box(post,-.197,u,(z+top-.287)/2,.549,.481,top-z+1.309,poured)
            for H in levels:
                w.box(post,-.071,u,H+.888,.077,.061,.481,steel)
                w.box(post,-.224,u,H-.344,.678,.763,.291,poured)
            stats['posts'] += 1
        # Closely spaced vertical wire and thinner transverse bands on the
        # Lower Mall screen. Keep the horizontal openings visible through it.
        if i in (8,20):
            z = 78.483 if i==8 else 78.212
            n = round(L/.113)
            for k in range(n):
                u = (k+.5)*L/n
                w.box(mesh,.201,u,(z+top)/2,.024,.022,top-z,steel)
                stats['woven_wires'] += 1
            for k in range(39):
                H = z+(top-z)*(k+.5)/39
                w.box(mesh,.216,L/2,H,.022,L,.019,steel)
            for k in range(16):
                w.box(rails,.194,L*k/15,(z+top)/2,.088,.082,top-z+.091,al)
    # North drive mouths centred on 2880 and 7179. The driveway cuts
    # are modelled as shallow exterior recesses with a back wall.
    w = side(1)
    for idx,u,word,colour in [(428,38.151,'ENTER',green),(1112,19.408,'EXIT',red)]:
        z = grade(w.p(.198,u,0).xy)
        entries[str(idx)] = [round(v,3) for v in w.p(0,u,z)]
        w.box(drive,-.419,u,z+1.369,.132,9.12,2.876,black)
        for s in (-1,1):
            v = u+s*4.531
            w.box(drive,.119,v,z+1.553,.952,.633,3.291,cast)
            w.box(drive,.624,v,z+.62,.127,.429,1.308,yellow)
            v = u+s*2.308
            w.box(sign,.332,v,z+2.719,.238,2.812,.581,mullion)
            w.box(sign,.472,v,z+2.727,.061,2.523,.441,colour)
            letters(sign,col,w,word,.511,v,z+2.728,1.361,letter)
            w.box(drive,.396,v,z+2.171,.119,2.419,.096,yellow)
            for j in range(5):
                w.box(drive,.461,v-.958+j*.479,z+2.171,.026,.193,.101,black)
            for t in (-.978,.978):
                drive.stem(w.p(.361,v+t,z+2.223),w.p(.361,v+t,z+2.618),.011,.011,al,6)
        w.box(curb,1.551,u,z-.074,4.796,.787,.381,pave)
        w.box(drive,1.993,u,z+.624,.547,.487,1.082,navy)
        w.box(drive,2.281,u,z+.777,.047,.328,.159,letter)
        for d in (.247,3.561):
            drive.stem(w.p(d,u,z+.058),w.p(d,u,z+1.132),.094,.094,yellow,10)
        stats['entrances'] += 1
    w.box(sign,.247,29.302,81.671,.133,7.906,.971,navy)
    letters(sign,col,w,'Fraser River Parkade',.329,29.302,81.732,6.637,letter)

    # Corner stair blocks and pedestrian doors. The blocks rise independently
    # above the low walkable deck, with six horizontal levels of sill glazing.
    for x,y,dx,dy,H in [(-317.021,49.139,5.513,4.391,88.412),
                        (-318.716,-2.227,3.412,6.869,88.229),
                        (-379.247,50.338,4.251,5.912,88.379),
                        (-379.369,.124,2.797,5.121,87.483)]:
        rooms.box((x,y,(75.73+H)/2),(dx,dy,H-75.73),poured)
        rooms.box((x,y,H+.048),(dx+.199,dy+.211,.177),repair)
        for s in (-1,1):
            for j in range(5):
                h = 78.933+j*1.653
                windows.box((x+s*dx*.5,y,h),(.087,dy-.653,.991),blue[5])
                for k in range(4):
                    windows.box((x+s*(dx*.5+.047),y+(k-1.5)*(dy-.651)/3,h),
                                (.077,.065,1.106),al)
    for i,u,idx in [(21,1.664,304),(4,3.568,540),(18,3.066,571),(11,2.529,599),(1,5.406,572)]:
        w = side(i)
        z = grade(w.p(.284,u,0).xy)
        entries[str(idx)] = [round(v,3) for v in w.p(.108,u,z)]
        w.box(door,.17,u,z+1.194,.177,1.224,2.403,navy)
        w.sheet(door,.279,u-.508,u+.508,z+.126,z+2.188,blue[5])
        w.box(door,.335,u,z+1.011,.127,1.018,.098,al)
        w.box(door,.431,u,z+2.552,1.294,1.91,.181,repair)

    def stripe(x,y,X,Y,width,key):
        a = Vector((x,y,surface(x,y)+.017))
        b = Vector((X,Y,surface(X,Y)+.017))
        v = b-a
        lateral = Vector((-v.y,v.x,0)).normalized()*width*.5
        paint.add([a-lateral,b-lateral,b+lateral,a+lateral],[(0,1,2,3)],key)
    for aisle,x in enumerate((-373.757,-357.011,-340.289,-323.563)):
        for s in (-1,1):
            a,b = x+s*3.087,x+s*8.189
            for j in range(19):
                y = 1.236+j*2.566
                stripe(a,y,b,y,.081,letter)
                if j<18:
                    h = surface(b,y+1.283)
                    curb.box((b-s*.526,y+1.283,h+.079),(.176,1.823,.143),pave)
                    stats['parking_bays'] += 1
            stripe(b,1.236,b,47.424,.078,letter)
        for y,s in ((10.223,1),(39.773,-1)):
            stripe(x,y,x,y+s*3.671,.237,letter)
            for t in (-1,1):
                stripe(x,y+s*3.68,x+t*.561,y+s*2.731,.261,letter)
        for i in range(11):
            a,b = pi*i/22,pi*(i+1)/22
            stripe(x+2.331*(1-cos(a)),49.913+2.331*sin(a),
                   x+2.331*(1-cos(b)),49.913+2.331*sin(b),.215,letter)
    for y in (6.147,24.902,43.671):
        for x in (-381.833,-365.493,-348.622,-331.873,-315.261):
            z = surface(x,y)
            lamps.stem((x,y,z),(x,y,z+4.764),.083,.057,steel,9)
            for s in (-1,1):
                lamps.box((x+s*.325,y,z+4.712),(.659,.319,.169),steel)
                lamps.box((x+s*.325,y,z+4.614),(.601,.289,.042),letter)
            stats['lamps'] += 1
    for x in (-365.382,-331.866):
        for j in range(11):
            y = 1.871+j*2.183
            h = surface(x+(.107 if x<-350 else -.107),y)
            curb.box((x,y,h+.283),(.179,2.13,.623),red)
            curb.box((x,y,h+.319),(.191,.217,.308),letter)
    for f,title in [(hull,'Garage recesses'),(roof,'Roof deck'),(slabs,'Slab edges'),
                    (post,'Exposed columns'),(mesh,'Wire screens'),(rails,'Rails'),
                    (rooms,'Stair roofs'),(windows,'Stair windows'),(door,'Pedestrian exits'),
                    (drive,'Memorial lanes'),(paint,'Roof markings'),(curb,'Median and stops'),
                    (lamps,'Deck lights'),(sign,'Lane signs')]:
        o = gm.asset(col,'Fraser | '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f in (hull,roof,rooms,post,curb,slabs):
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-390.726,16.996,(-383.071,26.153,82.667),23.164),
        (VIEWS[1],-307.917,-6.394,(-315.243,6.364,82.154),22.137),
        (VIEWS[2],-352.342,70.235,(-351.403,56.991,81.953),20.662)]:
        camera(col,name,(x,y,grade((x,y))+1.642),aim,lens).parent = frame
    return dict(uid='VBL10397',testing='pending',doors=entries,cameras=list(VIEWS),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**stats)

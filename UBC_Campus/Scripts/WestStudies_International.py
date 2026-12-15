"""International House. Lasserre's double-height north and east elevations."""
from math import pi, cos, sin
import random

import numpy as np
from mathutils import Vector

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters, SCANS


VIEWS = ('IHouseWest','IHouseEast','IHouseNorth')
ROOF = [(-303.335,216.224),(-303.318,236.343),(-329.652,236.365),(-329.667,216.245)]
PLAN = [(-304.122,217.041),(-304.106,235.731),(-328.945,235.752),(-328.959,217.061)]


def build(scene):
    shell = next(o for o in scene.objects if o.name.startswith('BLD_INTL_'))
    assert shell['uid']=='VBL10371'
    col = group(scene,'West | International House','InternationalHouseMall')
    col['source'] = 'VBL10371, VBST10455, 1958 model and October 2022 Built Rain City photographs'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('intl')
    core,roof,posts,trim,glass,vents,screen,stairs,balcony,rail,entry,sign,site = [
        Form() for _ in range(13)]
    r = random.Random(10371)
    counts = dict(slot_windows=0,panes=0,vertical_slats=0)
    doors = {}

    def grade(p):
        return tin(*(world@Vector((*p,0))).xy)

    def sides(points):
        return [span(a,b) for a,b in zip(points,points[1:]+points[:1])]

    E,N,W,S = sides(PLAN)
    prism(core,PLAN,75.529,84.732,pale[0])
    prism(roof,ROOF,84.706,85.067,pale[1])
    prism(roof,ROOF,85.061,85.106,gravel)
    for w in sides(ROOF):
        w.box(roof,-.041,w.span/2,85.084,.161,w.span,.098,pale[0])
    for w in (E,N,W,S):
        for z in (77.462,78.674,79.843,80.986,81.637,82.531,84.516):
            w.box(trim,.009,w.span*.5,z,.027,w.span,.015,gravel)

    def window(w,d,a,b,z,h,n,m,colour=None):
        for j in range(n):
            u,v = a+(b-a)*j/n,a+(b-a)*(j+1)/n
            for k in range(m):
                H,T = z+(h-z)*k/m,z+(h-z)*(k+1)/m
                w.sheet(glass,d,u,v,H,T,colour or r.choice((blue[1],blue[5],blue[4])))
                w.box(trim,d+.022,(u+v)/2,T,.075,v-u,.051,al)
                counts['panes'] += 1
            w.box(trim,d+.014,u,(z+h)*.5,.115,.051,h-z,letter)
        w.box(trim,d+.014,b,(z+h)*.5,.115,.053,h-z,letter)
        w.box(trim,d+.031,(a+b)/2,z,.167,b-a,.067,al)

    def aperture(w,u,z):
        w.box(vents,.044,u,z,.112,.387,.386,pale[2])
        w.box(vents,.104,u,z,.091,.313,.313,grey)
        w.sheet(vents,.162,u-.137,u+.137,z-.137,z+.137,blue[5])
        w.box(vents,.118,u,z-.177,.164,.381,.042,al)
        counts['slot_windows'] += 1

    # Three vertical stacks of seven square lights in the stair enclosure.
    for u in (6.034,6.989,7.944):
        for j in range(7):
            aperture(E,u,78.177+j*.969)
    for u in (8.421,13.392,18.281):
        E.box(posts,.108,u,81.008,.231,.287,7.682,pale[0])
    for a,b in [(8.57,13.246),(13.537,18.135)]:
        window(E,.083,a,b,81.334,83.148,3,1,blue[5])
        window(E,.083,a,b,83.148,84.438,3,1,blue[5])
        E.box(trim,.114,(a+b)*.5,83.791,.106,.063,1.314,letter)
    window(E,.081,8.559,18.064,77.603,80.699,6,2)
    # Stair elevation behind the east mullions. The public model has no interior.
    E.box(stairs,.156,9.043,82.091,.073,.956,.095,pale[1])
    for j in range(8):
        u = 9.544+j*.197
        z = 82.113-j*.107
        E.box(stairs,.152,u,z,.077,.211,.103,pale[1])
        E.box(stairs,.169,u+.047,z+.452,.031,.023,.825,letter)
    for a,b,z,h in [(8.605,9.464,82.963,82.963),(9.464,11.103,82.963,82.107),
                    (11.103,17.168,82.107,82.107)]:
        stairs.stem(E.p(.192,a,z),E.p(.192,b,h),.056,.056,wood,6)
    E.box(posts,.136,13.329,80.983,.279,9.911,.597,pale[0])
    E.box(posts,.108,13.233,80.175,.173,10.122,.414,pale[1])
    for a,b in ((7.718,11.898),(14.542,18.466)):
        n = round((b-a)/.174)
        for j in range(n):
            u = a+(j+.5)*(b-a)/n
            if abs(u-17.337)<.634:
                continue
            E.box(screen,.551,u,78.947,.309,.061,2.703,pale[2])
            counts['vertical_slats'] += 1
    # North games room with an external first-floor rail.
    for j in range(4):
        a,b = 3.972+j*4.262,3.972+(j+1)*4.262
        window(N,.071,a+.117,b-.121,76.854,79.216,2,1)
        window(N,.071,a+.117,b-.121,79.216,80.782,3,1)
        window(N,.071,a+.117,b-.121,81.267,84.437,3,2)
        N.box(posts,.108,a,80.602,.298,.263,8.212,pale[0])
    N.box(posts,.108,21.017,80.602,.298,.27,8.212,pale[0])
    N.box(balcony,.567,12.508,81.004,1.372,17.634,.325,cast)
    for z in (81.284,82.087,82.279):
        N.box(rail,1.213,12.508,z,.061,17.579,.049,al)
    for j in range(119):
        N.box(rail,1.207,3.764+j*.1482,81.666,.022,.022,.939,letter)
    for j in range(11):
        N.box(rail,1.203,3.774+j*1.746,81.712,.054,.066,1.139,al)
    for u in (4.063,8.344,12.631,16.891,21.056):
        trim.stem(N.p(.571,u,80.503),N.p(.571,u,80.851),.089,.043,al,8)
    # Secondary elevations have horizontal bands instead of the tall grids.
    for w in (W,S):
        a,b = 1.781,w.span*.718
        n = round((b-a)/1.163)
        window(w,.084,a,b,78.724,80.504,n,1)
        window(w,.084,a,b,82.418,84.279,n,1)
        for v in (b+1.038,b+2.102,b+3.157):
            for z in (79.334,80.157,82.832,83.647):
                aperture(w,v,z)

    def door(w,u,ids,z):
        n = 2 if ids in ((772,),(1164,)) else len(ids)
        width = n*.948
        for i,idx in enumerate(ids):
            doors[str(idx)] = [round(v,3) for v in w.p(.227,u+(i-(len(ids)-1)/2)*.948,z)]
        w.box(entry,.109,u,z+1.205,.162,width+.147,2.414,al)
        for j in range(n):
            v = u+(j-(n-1)*.5)*.948
            for l,h in ((.118,.964),(1.015,2.196)):
                w.sheet(entry,.205,v-.427,v+.427,z+l,z+h,blue[5])
            w.box(entry,.245,v+(.343 if j==0 else -.343),z+1.021,.092,.052,.361,al)
        w.box(entry,.275,u,z+.036,.519,width+.094,.064,pave)
    z = grade(E.p(.767,13.248,0).xy)
    door(E,13.248,(772,),z)
    door(E,17.337,(1163,),grade(E.p(.717,17.337,0).xy))
    door(N,12.568,(225,),grade(N.p(.246,12.568,0).xy))
    for u,ids in [(3.019,(1162,)),(10.931,(1159,1160,1161)),(14.141,(1164,))]:
        door(W,u,ids,grade(W.p(.376,u,0).xy))
    E.box(entry,1.132,13.364,z+2.721,2.536,11.639,.167,pale[2])
    E.box(entry,2.371,13.364,z+2.748,.134,11.693,.294,pale[1])
    for v in (7.663,11.741,15.123,19.088):
        h = grade(E.p(2.297,v,0).xy)
        posts.stem(E.p(2.297,v,h-.084),E.p(2.297,v,z+2.686),.071,.071,al,10)
    E.box(sign,2.473,13.324,z+2.753,.112,3.461,.371,pale[1])
    letters(sign,col,E,'International House',2.537,13.324,z+2.752,3.263,mullion)
    for v,width,text in [(12.951,.724,'1783'),(13.744,.773,'West Mall')]:
        E.box(sign,.293,v,81.011,.093,width,.281,mullion)
        letters(sign,col,E,text,.348,v,81.011,width*.892,letter)
    E.box(sign,.784,9.861,z+1.388,.163,2.161,1.381,al)
    E.box(sign,.881,9.861,z+1.389,.048,2.021,1.237,wood)
    letters(sign,col,E,'International House',.914,9.861,z+1.822,1.789,letter)
    for v,d,h in [(9.293,.532,.611),(9.907,.544,.719),(10.469,.457,.582)]:
        E.box(sign,.918,v,z+1.272,.02,d,h,pale[2])
        for i in range(4):
            E.box(sign,.931,v,z+1.433-i*.091,.016,d*.781,.022,grey)
    # Timber bench and clipped hedge beside the east path.
    gm.basic('intl_leaf',(.079,.137,.058),.802,.0,'IHouse | Hedge')
    for i in range(7):
        u = 15.681+i*.469
        h = grade(E.p(2.783,u,0).xy)
        site.box(E.p(2.783,u,h+.446),(.791,.491,.912),'intl_leaf',E.rot)
    for i in range(16):
        u = 15.678+i*.209
        h = grade(E.p(2.783,u,0).xy)
        site.crown(E.p(2.783,u,h+.676),(.513,.419,.382),'intl_leaf',r,1)
    z = grade(E.p(3.838,17.316,0).xy)
    for v in (16.447,18.151):
        E.box(site,3.843,v,z+.247,.63,.066,.498,mullion)
        E.box(site,3.533,v,z+.608,.083,.072,.652,mullion)
    for j in range(5):
        E.box(site,3.619+j*.115,17.304,z+.493,.102,2.172,.057,wood)
        E.box(site,3.589,17.304,z+.572+j*.087,.044,2.172,.073,wood)
    for f,title in [(core,'Stucco'),(roof,'Eaves'),(posts,'Exposed frame'),(trim,'Silver profiles'),
                    (glass,'Office glazing'),(vents,'Square lights'),(screen,'Slatted screen'),
                    (stairs,'Stair elevation'),(balcony,'Games terrace'),(rail,'Balustrade'),
                    (entry,'Entrances'),(sign,'Nameplates'),(site,'Forecourt')]:
        o = gm.asset(col,'IHouse | '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f in (core,balcony,posts):
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-332.083,217.403,(-328.946,224.669,80.436),18.446),
        (VIEWS[1],-287.976,229.643,(-304.111,227.984,81.116),26.336),
        (VIEWS[2],-313.528,248.112,(-316.407,235.741,81.447),20.731)]:
        camera(col,name,(x,y,grade((x,y))+1.642),aim,lens).parent = frame
    return dict(uid='VBL10371',testing='pending',doors=doors,cameras=list(VIEWS),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**counts)

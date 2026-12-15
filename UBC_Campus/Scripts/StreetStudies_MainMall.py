"""Walter C. Koerner Library entry, cycle parking and Main Mall transition."""
from math import atan2, pi, cos, sin, tau
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Theatre import Crossing, SCANS

MODULE = 'MainMallWalk'
VIEWS = ['MainMallRoad','MainMallCrossing']


def bicycle(site,f,x,y,angle,k):
    R = Matrix.Rotation(angle,3,'Z')
    def point(u,v,h):
        d = R@Vector((u,v,h))
        return Vector((x+d.x,y+d.y,site.z(x+d.x,y+d.y)+h))
    def rod(a,b,r,t):
        f.stem(point(*a),point(*b),r,r,t,7)
    for u in (-.523,.523):
        def wheel(a,r):
            return (u+r*cos(a),0,.346+r*sin(a))
        for i in range(28):
            for radius,r,t in ((.324,.021,site.tar),(.296,.011,site.metal)):
                rod(wheel(tau*i/28,radius),wheel(tau*(i+1)/28,radius),r,t)
            if not i%2:
                rod((u,.037*(-1)**(i//2),.346),wheel(tau*i/28,.294),.002,site.metal)
        rod((u,-.056,.346),(u,.056,.346),.026,site.iron)
    bb,seat,stem,head = (-.094,0,.307),(-.221,0,.754),(.362,0,.767),(.402,0,.585)
    for a,b in ((bb,seat),(seat,stem),(bb,head),(stem,head)):
        rod(a,b,.021,k)
    for d in (-1,1):
        axle = (-.523,d*.046,.346)
        rod(bb,axle,.014,k)
        rod(axle,seat,.014,k)
        rod(head,(.523,d*.044,.346),.014,site.iron)
        rod(bb,(-.094+d*.139,.089*d,.319),.011,site.iron)
        f.box(point(-.094+d*.139,.124*d,.319),(.079,.111,.025),site.dark,R)
        rod((.45,d*.137,.982),(.415,d*.271,.976),.016,site.dark)
    rod((.45,-.14,.982),(.45,.14,.982),.012,site.metal)
    rod(stem,(.346,0,.916),.018,site.iron)
    rod((.346,0,.916),(.45,0,.982),.015,site.iron)
    rod(seat,(-.253,0,.911),.017,site.metal)
    f.box(point(-.234,0,.924),(.223,.127,.049),site.dark,R)
    f.box(point(-.349,0,.876),(.028,.069,.033),site.red,R)
    rod((-.096,-.082,.307),(-.096,-.095,.307),.074,site.iron)
    for d in (-1,1):
        rod((-.523,-.071,.346+d*.041),(-.096,-.083,.307+d*.068),.007,site.dark)
    site.block('Parked bicycle',point(0,0,.455),(1.68,.311,.922),angle)


def build(scene):
    col = group(scene,'467 | Main Mall · Koerner court',MODULE)
    col['reference'] = 'KLIB VBL10154, UBC pedestrian 859 and approach routes 6263, 2234, 4182, 7079'
    site = Crossing(scene,col,(-102.,-17.,89.),'Koerner court | ',6263)
    site.setup()
    # Match Koerner_Glass.py exactly in the authored façade frame. The lettering
    # is on the outside of the fascia, even when grade shifts at the threshold.
    lib = next(ob for ob in scene.objects if ob.name.startswith('BLD_KLIB_'))
    pose = site.world.inverted()@lib.matrix_world
    a,b = [pose@lib.data.vertices[i].co for i in (120,121)]
    along = (b-a).normalized()
    front = Vector((along.y,-along.x,0))
    origin = (a+b)*.5+front*8.427
    origin.z = lib['grade_m']+4.24
    site.letters('WALTER  C.  KOERNER  LIBRARY',origin,5.371,atan2(along.y,along.x),site.white)
    racks,bikes = Form(),Form()
    for side in (-1,1):
        a = .361*side
        for i in range(17):
            x = -113.614+i*1.071
            y = (-8.376+.37*(x+113.614)-.81 if side>0
                 else -26.121-.404*(x+113.614)+.815)
            r = a+pi/2
            d = Vector((cos(r),sin(r)))
            p = Vector((x,y))
            h = site.z(x,y)
            def point(u,v):
                return Vector((*(p+d*u),h+v))
            for j in (-1,1):
                u = j*.309
                racks.stem(point(u,-.074),point(u,.497),.026,.026,site.metal,12)
                racks.stem(point(u,0),point(u,.031),.067,.064,site.iron,14)
                for t in (-1,1):
                    q = point(u,.029)+Vector((-d.y,d.x,0))*t*.041
                    racks.stem(q,q+Vector((0,0,.008)),.009,.009,site.metal,6)
            for j in range(14):
                arc = [point(.309*cos(t),.497+.309*sin(t)) for t in (pi*j/14,pi*(j+1)/14)]
                racks.stem(*arc,.026,.026,site.metal,10)
            site.block('Hoop',(x,y,h+.387),(.671,.073,.792),r)
            if (i,side) in ((1,-1),(5,-1),(7,-1),(13,-1),(4,1),(10,1),(14,1)):
                colour = site.rng.choice((site.red,site.dark,site.navy,site.amber,site.iron))
                bicycle(site,bikes,x+.24,y+.053,r+(pi if i%2 else 0)+site.rng.uniform(-.041,.041),colour)
    site.put('Galvanized cycle stands and fixings',racks)
    site.put('Seven parked bicycles',bikes)
    for side in (-1,1):
        for i in range(5):
            x = -113.093+4.021*i
            y = -17.183+side*(6.83+(x+113.093)*.353)
            h = site.z(x,y)
            for a,b,r,k in ((-.074,.07,.125,site.iron),(.07,.614,.092,site.dark),(.614,.764,.086,site.opal),
                            (.764,.859,.096,site.dark)):
                site.metalwork.stem((x,y,h+a),(x,y,h+b),r,r,k,14)
            for j in range(4):
                u,v = x+.087*cos(j*pi/2),y+.087*sin(j*pi/2)
                site.metalwork.stem((u,v,h+.612),(u,v,h+.77),.008,.008,site.dark,6)
            site.block('Court lamp',(x,y,h+.406),(.19,.19,.857))
    for x,y in ((-94.782,-30.691),(-94.926,-3.442)):
        h = site.z(x,y)
        site.lamps.append([x,y])
        for a,b,r,R in ((-.089,.071,.149,.137),(.071,.675,.113,.093),(.675,4.258,.073,.049),
                        (4.244,4.314,.063,.237),(4.579,4.651,.291,.25),(4.651,4.741,.25,.06)):
            site.metalwork.stem((x,y,h+a),(x,y,h+b),r,R,site.dark,16)
        site.glass.stem((x,y,h+4.302),(x,y,h+4.579),.213,.258,site.opal,16)
        site.block('Plaza light',(x,y,h+2.321),(.158,.158,4.64))
    green = site.use('Thunderbird | Vine sunlight')
    for i,k in enumerate((site.dark,site.metal,green)):
        x,y = -94.655,-29.575+.597*i
        h = site.z(x,y)
        f = site.metalwork
        f.box((x,y,h+.392),(.608,.588,.799),site.dark)
        for j in range(12):
            f.box((x+.314,y+(j-5.5)*.048,h+.416),(.027,.031,.761),site.iron)
        f.box((x,y,h+.942),(.637,.593,.292),k)
        f.box((x+.321,y,h+.981),(.011,.379,.133),site.tar)
        f.box((x,y,h+1.107),(.648,.596,.046),site.iron)
        site.block('Sorting bay',(x,y,h+.555),(.644,.587,1.124))
    site.finish_work()
    return site.finish([('MainMallRoad',(-83.055,-16.777),(-117.21,-17.387),4.29,26.6),
                        ('MainMallCrossing',(-95.94,-24.041),(-112.996,-21.32),2.097,23.1)])

"""Lower court and stairs of Xwi7xwa Library, beside First Nations Longhouse.

The original upper surface ran through the entry. Coordinate with the TIN
cut in WestStudies_Cut. Replace four named v033 assets in the new collection.
Keep the previous longitudinal wing finishes, doors and exterior glazing.
"""
from math import cos, sin, pi, tau, hypot
import random

import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_Audain import palette, letters
from WestStudies_CIRS import span, prism
from WestStudies_Longhouse import PLAN, SCANS
from WestStudies_Cut import CENTRE,COURT,ROOF,STAIR_TOP,START,END,FIRST,LAST,local,circle,passage,flight


VIEWS = ('XwiLanding','XwiStairs','XwiRamp')


def build(scene):
    col = group(scene,'310 | West · Xwi7xwa Library approach','XwiApproach')
    col['source'] = 'VSBL10042, 6771 stairs, 6770, 6086, 6087, 100, 1113, 1114 and 2021 panorama'
    col['terrain'] = 'WestStudies_Cut.CUTS in SEC_004_012'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('xwi')
    rng = random.Random(10042)
    body,slab,deck,wall,tread,rail,poles,lights,trim,sign,stone = [Form() for _ in range(11)]
    stats = dict(risers=0,rail_panels=0,landing_m=COURT,road_m=STAIR_TOP,
                 outer_width_m=2.26,lower_court_radius_m=4.49)

    def timber(name):
        key = 'Longhouse | '+name
        gm.materials[key] = bpy.data.materials[key]
        gm.meters[key] = 2.762
        return key

    iron,silver,hewn = [timber(name) for name in ('Iron grey','Silver','Hewn')]

    def solid(f,ring,low,high,m):
        if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(ring,ring[1:]+ring[:1]))<0:
            ring = list(reversed(ring))
        prism(f,ring,low,high,m)

    def height(q):
        return tin(*(world@Vector((*q,0))).xy)

    def cap(f,uv,heights,thickness,m):
        """Closed non-horizontal contact slab with consistently split quads."""
        if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(uv,uv[1:]+uv[:1]))<0:
            uv,heights = list(reversed(uv)),list(reversed(heights))
        vs = [(*p,h+d) for d in (-thickness,0.) for p,h in zip(uv,heights)]
        f.add(vs,[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5,4),(1,2,6,5),
                  (2,3,7,6),(3,0,4,7)],m)

    def guard(a,b,z,H,n=1,posts=True,lines=4):
        w = span(a,b)
        for i in range(n+1):
            u = i*w.span/n
            h = z+(H-z)*i/n
            if posts:
                rail.stem(w.p(0,u,h-.056),w.p(0,u,h+1.039),.028,.026,mullion,8)
                rail.stem(w.p(0,u,h),w.p(0,u,h+.059),.068,.069,al,9)
        for k in range(lines+1):
            v = 1.04-.204*k
            R = .033 if k==0 else .012
            rail.stem(w.p(0,0,z+v),w.p(0,w.span,H+v),R,R,mullion,8)
        stats['rail_panels'] += n

    def sector(j):
        return 12.257+.21*cos(j*tau/56-.445)

    # Replacement for the longitudinal hall sharing the former combined
    # collider. The rest of that hall stays exactly where it was.
    solid(body,[local(*q) for q in PLAN],75.717,80.937,iron)
    # This full circular floor covers the 24-sided cut even below solid
    # portions of the annulus and the opening in the southeast stairwell.
    solid(deck,[circle(i,12.337) for i in range(56)],77.798,COURT,pave)
    for j in range(56):
        if 46<=j<53:
            continue
        A,B = sector(j),sector(j+1)
        rim = [circle(j,A),circle(j+1,B),circle(j+1,4.49),circle(j,4.49)]
        solid(slab,rim,81.537,ROOF-.055,cast)
        solid(slab,rim,ROOF-.055,ROOF,pave)
        # The open passage under the terrace is visible from the Longhouse.
        if not 8<=j<17:
            inside = [circle(j,A-.424),circle(j+1,B-.424),circle(j+1,4.524),circle(j,4.524)]
            solid(body,inside,76.229,81.541,cast)
        elif j<12:
            inside = [circle(j,A-.424),circle(j+1,B-.424),circle(j+1,8.619),circle(j,8.619)]
            solid(body,inside,76.229,81.541,cast)
        if 7<=j<=31:
            guard(circle(j,A-.182),circle(j+1,B-.182),ROOF,ROOF)
        if j%2==0:
            guard(circle(j,4.604),circle(j+1,4.604),ROOF,ROOF,lines=3)
        else:
            guard(circle(j,4.604),circle(j+1,4.604),ROOF,ROOF,posts=False,lines=3)
        for radius in (4.873,7.348,9.887):
            trim.stem((*circle(j,radius),ROOF+.002),(*circle(j+1,radius),ROOF+.002),
                      .009,.009,grey,4)
    # The two tapered shoulders bridge between the radial cuts in the roof
    # and the straight GIS stair line. Rail and retaining wall follow the run.
    for j,s in ((46,1),(53,-1)):
        rim = [circle(j,sector(j)),flight(0,s*1.166),flight(.949,s*1.166),circle(j,4.49)]
        solid(body,rim,77.718,81.557,cast)
        solid(slab,rim,81.537,ROOF,cast)
        guard(circle(j,4.586),flight(.949,s*1.242),ROOF,ROOF)
        guard(flight(.949,s*1.242),flight(.009,s*1.242),ROOF,ROOF,6)
        cheek = [flight(-.208,s*1.083),flight(.979,s*1.083),
                 flight(.979,s*1.361),flight(-.208,s*1.361)]
        solid(wall,cheek,77.889,ROOF+.083,cast)
        solid(wall,cheek,ROOF+.083,ROOF+.141,pale[1])

    # Route 6771 has STAIRS=Y. The other paths around the court have
    # STAIRS=N. Twenty-six risers in two flights with a level half landing.
    solid(tread,[flight(t,d) for t,d in ((-.213,-1.324),(.0,-1.324),(.0,1.324),(-.213,1.324))],
          77.778,STAIR_TOP,pave)
    entry = (-270.627,-99.441)
    arrive = flight(-.213,0)
    w = span(entry,arrive)
    z = height(entry)+.026
    cap(deck,[w.p(d,u,0).xy for d,u in ((-1.19,0),(1.19,0),(1.19,w.span),(-1.19,w.span))],
        [z,z,STAIR_TOP,STAIR_TOP],.152,cast)
    R = (STAIR_TOP-COURT)/26
    half = STAIR_TOP-13*R
    for a,b,z,H in ((0.,.413,STAIR_TOP,half),(.561,.974,half,COURT)):
        for j in range(13):
            t,T = a+(b-a)*j/13,a+(b-a)*(j+1)/13
            top = z-(j+1)*R
            solid(tread,[flight(t,-1.126),flight(T,-1.126),flight(T,1.126),flight(t,1.126)],
                  top-.381,top,pave if j%3 else cast)
            p,q = flight(T-.003,-1.061),flight(T-.003,1.061)
            trim.stem((*p,top+.006),(*q,top+.006),.017,.017,grey,5)
            stats['risers'] += 1
        for s in (-1,1):
            guard(flight(a,s*.987),flight(b,s*.987),z,H,3)
    solid(tread,[flight(.413,-1.128),flight(.561,-1.128),flight(.561,1.128),flight(.413,1.128)],
          half-.327,half,pave)
    for s in (-1,1):
        guard(flight(.413,s*.987),flight(.561,s*.987),half,half,posts=False)
        guard(flight(-.169,s*.987),flight(0,s*.987),STAIR_TOP,STAIR_TOP,posts=False)
    # Surveyed lower arcade. Retaining walls conceal the sides of the
    # repaired TIN. A short tapered grade transition enters from the west.
    def edge(x,s,d=.137):
        a,b = Vector(passage(x,-1)),Vector(passage(x,1))
        return tuple((a+b)*.5+(b-a)*(.5*s)+(b-a).normalized()*s*d)
    left,right = FIRST-.154,LAST+.164
    band = [edge(left,-1),edge(right,-1),edge(right,1),edge(left,1)]
    solid(deck,band,77.687,COURT+.009,pale[1])
    start = FIRST-4.083
    for j in range(6):
        a,b = start+(left-start)*j/6,start+(left-start)*(j+1)/6
        uv = [edge(a,-1),edge(b,-1),edge(b,1),edge(a,1)]
        heights = []
        for x,s in ((a,-1),(b,-1),(b,1),(a,1)):
            t = (x-start)/(left-start)
            heights.append((height(edge(start,s))+.042)*(1-t)+(COURT+.01)*t)
        cap(deck,uv,heights,.292,pale[1])
    for j in range(11):
        a,b = start+j*(right-start)/11,start+(j+1)*(right-start)/11
        if j>=2:
            trim.stem((*edge(a,-1,-.153),COURT+.015),(*edge(a,1,-.153),COURT+.015),
                      .011,.011,grey,4)
    for i,(a,b,A,B) in enumerate([(left,58.43,79.041,79.164),(58.43,62.341,79.164,80.248),
                                 (62.341,64.338,80.248,81.305)]):
        points = [edge(a,-1,.189),edge(b,-1,.189),edge(b,-1,-.117),edge(a,-1,-.117)]
        cap(wall,points,[A,B,B,A],3.587,cast)
        cap(wall,points,[A+.062,B+.062,B+.062,A+.062],.065,pave)
        guard(edge(a,-1,-.019),edge(b,-1,-.019),A+.064,B+.064,2)
    for a,b,A,B in [(67.434,69.669,78.764,79.411),(69.669,right,79.411,80.74)]:
        cap(wall,[edge(a,1,.161),edge(b,1,.161),edge(b,1,-.118),edge(a,1,-.118)],
            [A,B,B,A],3.261,cast)
        guard(edge(a,1,.019),edge(b,1,.019),A,B,2)
    end = span(edge(right,-1),edge(right,1))
    end.box(wall,-.064,end.span/2,79.818,.304,end.span,3.704,cast)
    # Floor, glazing and lighting around the lift of the courtyard. Three
    # door leaves remain in the original thresholds mesh.
    for j in range(56):
        for R in (1.708,3.683):
            trim.stem((*circle(j,R),COURT+.006),(*circle(j+1,R),COURT+.006),.013,.013,grey,4)
        if j in range(8,17) or j in range(46,53):
            continue
        w = span(circle(j+1,4.519),circle(j,4.519))
        if 17<=j<36:
            for a,b in [(78.461,80.933),(80.978,81.395)]:
                w.sheet(lights,.037,.006,w.span-.006,a,b,rng.choice((blue[4],blue[1])))
                w.box(trim,.043,w.span/2,b,.074,w.span,.063,letter)
            w.box(trim,.054,.011,79.921,.11,.042,3.02,letter)
    for a,b in [((-283.821,-78.216),(-285.021,-78.619)),
                ((-284.916,-79.918),(-285.961,-80.523)),
                ((-280.799,-81.466),(-282.228,-82.238))]:
        w = span(a,b)
        w.box(wall,-.114,w.span/2,79.833,.275,w.span+.34,3.429,pale[1])
        w.box(sign,.047,w.span/2,80.914,.09,w.span+.252,.289,navy)
    w = span((-283.821,-78.216),(-285.021,-78.619))
    letters(sign,col,w,'Xwi7xwa Library',.097,w.span/2,80.909,1.182,letter)
    # The exposed raking log structure rises around the opening. Cross
    # beams rest on the roof. The inclined centre pole terminates below.
    def point(u,v,z):
        return (*local(74.261+u,8.836+v),z)
    for k in range(4):
        c,s = cos(k*pi/2),sin(k*pi/2)
        def at(u,v,z):
            return point(u*c-v*s,u*s+v*c,z)
        poles.stem(at(-4.246,3.587,ROOF-.097),at(-1.353,1.013,86.128),
                   .209,.172,silver,12)
        poles.stem(at(-3.593,-3.593,ROOF-.14),at(-3.593,-3.593,83.112),.203,.187,hewn,10)
        for j in range(3):
            h = 82.947+j*1.014
            radius = 3.632-j*.813
            poles.stem(at(-radius-.652,-radius,h),at(radius+.692,-radius,h),.15,.162,
                       hewn if j==1 else silver,12)
    poles.stem(point(1.836,-1.416,COURT-.212),point(-.816,.619,87.024),.212,.15,hewn,12)
    # Rounded river rock and a narrow planting strip at the passage.
    for j in range(38):
        x = rng.uniform(53.998,64.157)
        q = edge(x,-1,-rng.uniform(.183,.538))
        R = rng.uniform(.041,.221)
        stone.crown((*q,COURT+.017),(R,R*.842,R*.709),rng.choice((grey,gravel,cast)),rng,1)
    for f,title in [(body,'Longhouse and library masses'),(slab,'Open terrace'),
                    (deck,'Lower plaza and link'),(wall,'Retaining walls'),(tread,'Flights'),
                    (rail,'Dark guards'),(poles,'Open timber frame'),(lights,'Lower curved windows'),
                    (trim,'Joints'),(sign,'Entrance nameplate'),(stone,'River gravel')]:
        o = gm.asset(col,'Xwi | '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f in (body,slab,deck,wall,tread,poles):
            o['collider'] = 'mesh'
    for name,p,h,aim,lens in [
        (VIEWS[0],local(65.109,19.403),COURT,(-284.311,-78.437,79.836),22.375),
        (VIEWS[1],flight(-.135,0),STAIR_TOP,(-283.597,-86.649,80.216),22.881),
        (VIEWS[2],local(55.803,18.845),COURT,(*local(66.34,19.494),79.977),24.317)]:
        camera(col,name,(*p,h+1.642),aim,lens).parent = frame
    return dict(uid='VSBL10042',testing='pending',cameras=list(VIEWS),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**stats)

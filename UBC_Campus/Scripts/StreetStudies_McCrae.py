"""Twin pedestrian crossings of Birney Avenue at McCrae Lane."""
from math import pi
from mathutils import Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Nobel import Avenue, hydrant, SCANS

MODULE = 'McCraeWalk'
VIEWS = ['McCraeRoad','McCraeCrossing']


def build(scene):
    col = group(scene,'437 | McCrae Lane · Birney Avenue',MODULE)
    col['reference'] = 'UBC crossings 3565–66 and 4828–29. Paths 772, 778. Post records 127–130.'
    site = Avenue(scene,col,(683.64,-1996.53,82.),'McCrae walk | ',4828)
    site.orient(683.64,-1996.53,-.397)
    xy,xyz = site.xy,site.xyz
    # Link the original survey posts to this module only if not already exported.
    posts = {ob['access_ref']:ob for ob in scene.objects if 'access_ref' in ob}
    for i,(x,y) in enumerate(((684.87,-1993.46),(693.57,-1996.85),(691.14,-2002.81),(682.32,-1999.25)),127):
        if i in posts:
            post = posts[i]
            if not any(c.get('godot_module') for c in post.users_collection):
                col.objects.link(post)
        else:
            z = site.z(x,y)
            for t,b,r,R in ((-.06,.884,.081,.081),(.884,.934,.082,.064),(.934,.95,.064,.027)):
                site.metalwork.stem((x,y,z+t),(x,y,z+b),r,R,site.dark,14)
            site.block('Static bollard',(x,y,z+.463),(.151,.151,.93))
    # Intersections of the two surveyed walk axes with the north curb differ
    # by 0.16 m. Maintain this offset in the two concrete header courses.
    for x,y,Y in ((0.,-1.849,4.056),(9.193,-1.833,4.229)):
        site.units(x-1.205,y,x+1.205,Y,'inset',.127)
        for u in (x-1.404,x+1.213):
            site.slab(u,y,u+.188,Y,site.cast)
        for u in (y-.849,Y+.116):
            for j in range(12):
                for t in range(4):
                    a = x-1.324+j*.22
                    b = u+t*.176
                    site.slab(a,b,a+.216,b+.172,site.clay,.012+site.rng.uniform(0,.002))
        for a,b in ((y-.113,y),(Y,Y+.11)):
            site.slab(x-1.43,a,x+1.431,b,site.cast)
        for u,v in ((-5.474,y-.858),(Y+.84,7.877)):
            for j in range(2):
                for t in range(2):
                    a = x-1.412+j*1.412
                    b = u+t*(v-u)*.5
                    site.slab(a,b,a+1.402,b+(v-u)*.5-.009,site.cast,.01)
    for x,y in ((.81,1.586),(-5.281,2.708),(-11.476,-.627)):
        site.lid(*xy(x,y),.272)
    site.curb((-12.68,3.55),(-1.654,4.051))
    site.curb((1.731,4.098),(7.61,4.259))
    site.curb((10.844,4.167),(22.55,3.47),(23.29,4.09),(23.48,5.08))
    site.curb((-1.774,-1.881),(-12.84,-2.5),(-13.44,-2.95),(-13.56,-4.77))
    site.curb((7.678,-1.824),(1.724,-1.858))
    site.curb((22.02,-4.48),(21.95,-2.71),(10.948,-1.836))
    site.lamp(2.046,5.012,-pi/2,('Birney Ave','McCrae Lane'))
    site.lamp(-11.196,-4.392,pi/2)
    site.lamp(17.928,6.118,-pi/2)
    hydrant(site,1.991,-3.813)
    darkwood = site.use('Garden | Cedar',2.181)
    wood = site.use('Science | Silvered slat')
    screen,leaves = Form(),Form()
    # Utility enclosure on the west side of the north approach. Inside is kept
    # dark so the lattice reads from both the road and the perpendicular lane.
    x,y = -3.977,11.36
    h = site.z(*xy(x,y))
    def box(u,v,t,w,d,height,k):
        screen.box((*xy(x+u,y+v),h+t),(w,d,height),k,site.R)
    box(0.,0.,.899,1.92,1.82,1.88,site.dark)
    for a in (-1,1):
        for b in (-1,1):
            box(1.103*a,b*1.066,1.197,.122,.129,2.583,darkwood)
        for t in (.202,1.876,2.37):
            box(0,a*1.067,t,2.25,.106,.128,darkwood)
        for j in range(29):
            u = (j-14)*.071
            box(u,a*1.052,1.031,.027,.047,1.601,darkwood)
            box(1.094*a,u,1.031,.047,.027,1.601,darkwood)
        for j in range(20):
            t = .298+j*.077
            box(0,a*1.081,t,2.128,.026,.023,darkwood)
            box(a*1.117,0,t,.026,2.081,.023,darkwood)
    for i in range(11):
        box((i-5)*.241,0,2.514,.096,2.819,.164,wood if i in (1,7) else darkwood)
    site.block('Screen enclosure',(*xy(x,y),h+1.211),(2.32,2.25,2.562),site.a)
    site.put('Cedar screen and exposed joists',screen,.002)
    hedge = [site.use('Science | Bent grass '+str(i)) for i in range(5)]
    for v in (5.26,-3.114):
        for i in range(34):
            u = 2.151+i*.152
            for d in (-.13,.124):
                p = xyz(u,v+d,site.rng.uniform(.156,.222))
                leaves.crown(p,(.247,.192,.284),site.rng.choice(hedge[:4]),site.rng,1)
    site.put('Clipped box borders',leaves)
    site.put('Twin paver crossings',site.tile)
    site.finish_work()
    return site.finish([('McCraeRoad',tuple(xy(-10.314,8.172)),tuple(xy(1.984,4.384)),1.223,24.74),
                        ('McCraeCrossing',tuple(xy(-.967,-5.79)),tuple(xy(-1.466,11.134)),1.421,24.3)])

"""Buchanan East. North side of the Green, C–D link and rain channel."""
from math import atan2, ceil
from mathutils import Matrix, Vector
from Campus_Access import group
from Maquette import Form
from StreetStudies_LibraryWalkway import Avenue, SCANS

MODULE = 'BuchananLinkWalk'
VIEWS = ['BuchananLinkCourt','BuchananLinkPath']

# North edge of the mound from soft landscape 2977. Eastward travel puts
# the raised grass on the right. Retain the surveyed tree at 79.16,186.74.
RIM = ((56.682,170.839),(58.957,175.098),(61.286,178.591),(63.852,181.263),
       (68.575,184.716),(72.597,187.097),(78.16,189.006),(82.176,189.595))


def seatwall(site,wood):
    # Centred quadratic transitions soften the survey corners. Arc length
    # controls the joints and slats so short bends do not squeeze the timber.
    path = [Vector(p) for p in RIM]
    samples = [path[0]]
    for i,p in enumerate(path):
        start = p if i==0 else (path[i-1]+p)*.5
        end = p if i==len(path)-1 else (p+path[i+1])*.5
        for j in range(1,21):
            t = j/20
            samples.append(start.lerp(p,t).lerp(p.lerp(end,t),t))
    steps = [0.]
    for a,b in zip(samples,samples[1:]):
        steps.append(steps[-1]+(b-a).length)
    def point(d):
        j = next((i for i in range(1,len(steps)) if steps[i]>=d),len(steps)-1)
        return samples[j-1].lerp(samples[j],(d-steps[j-1])/(steps[j]-steps[j-1]))
    def frame(d):
        p = point(d)
        v = (point(min(d+.031,steps[-1]))-point(max(0,d-.031))).normalized()
        return p,Vector((-v.y,v.x))
    wall,deck = Form(),Form()
    def segment(mesh,a,b,l,r,base,top,key):
        u,n = frame(a)
        v,m = frame(b)
        z = [site.z(*(p+d*.46)) for p,d in ((u,n),(v,m))]
        xy = (u+n*r,v+m*r,v+m*l,u+n*l)
        mesh.add([(*p,z[1 if j in (1,2) else 0]+h) for h in (base,top) for j,p in enumerate(xy)],
                 [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],key)
    length = steps[-1]
    start = 9.732
    for s,t,pitch in ((0.,start,1.52),(start,length,1.07)):
        count = ceil((t-s)/pitch)
        for j in range(count):
            a,b = s+(t-s)*j/count,s+(t-s)*(j+1)/count
            segment(wall,a,b,.438,-.003,-.141,.312,site.patch)
            segment(wall,a,b,.474,.431,.245,.305,site.metal)
            segment(wall,a,b,.518,-.022,.308,.366,site.iron)
            if s==0:
                segment(wall,a+.002,b-.002,.576,-.036,.361,.43,site.cast)
                for d in (a+.123,(a+b)*.5):
                    p,n = frame(d)
                    v = p+n*.527
                    wall.box((*v,site.z(*(p+n*.46))+.434),(.051,.097,.012),
                             site.metal,Matrix.Rotation(atan2(-n.x,n.y),3,'Z'))
            u,n = frame(a)
            v,m = frame(b)
            c = (u+v)*.5+(m+n)*.131
            site.block('Seatwall',(*c,site.z(*c)+.208),((v-u).length,.558,.454),atan2(v.y-u.y,v.x-u.x))
    count = round((length-start)/.074)
    for i in range(count):
        a,b = (start+(length-start)*j/count for j in (i,i+1))
        segment(deck,a+.003,b-.003,.583,-.044,.355,.465+site.rng.uniform(-.002,.002),wood)
    site.put('Curved cast seat wall and edge clips',wall)
    site.put('Radial hardwood battens',deck)


def runnel(site):
    stone = Form()
    dark = site.use('Garden | Slate',1.991)
    pebble = (dark,dark,dark,site.grey[0],site.grey[1],site.iron)
    # The long bed jogs outward before the staggered stepping stones.
    for x,X,y,Y in ((30.396,41.583,192.247,193.018),(41.583,45.63,190.737,193.018)):
        for a,b in site.spans(((x,y),(X,y)),1.042):
            site.strip(stone,a,b,Y-y,0,dark,.019)
        for i in range(round((X-x)*(Y-y)*34)):
            u = site.rng.uniform(x+.063,X-.06)
            v = site.rng.uniform(y+.059,Y-.058)
            r = site.rng.uniform(.049,.121)
            stone.crown(site.xyz(u,v,r*.316),(r,r*site.rng.uniform(.57,.936),r*.627),
                        site.rng.choice(pebble),site.rng,1)
    edge = ((30.318,193.057),(30.318,192.188),(41.55,192.188),(41.55,190.701),
            (43.792,190.701))
    for path in (edge,((44.289,190.701),(45.692,190.701),(45.692,193.051)),
                 ((45.692,193.051),(30.318,193.057))):
        for a,b in site.spans(path,1.802):
            site.strip(stone,a,b,.078,-.078,site.patch,.136,.193,gap=.006)
    site.put('Rain garden channel and river stone',stone)


# Garden x bounds sampled near the south and north edge of each course.
# Multiple spans on one row preserve the planting islands in hardscape 692.
BANDS = (
    (0,47.718,53.915,47.684,53.91),
    (1,47.678,53.909,47.644,53.972),
    (2,47.638,53.987,47.604,54.069),
    (3,47.597,54.085,47.793,54.167),
    (4,49.214,54.182,49.082,54.265),
    (5,48.67,54.28,48.534,54.362),
    (6,48.53,54.378,48.509,54.46),
    (7,47.838,54.475,47.817,54.497),
    (8,48.474,54.45,48.804,54.199),
    (9,48.8,54.153,48.117,53.902),
    (10,48.008,53.855,46.54,53.802),
    (11,47.088,53.802,47.33,53.802),
    (12,47.294,53.802,47.101,53.802),
    (13,47.082,53.802,46.981,53.802),
    (14,48.608,53.802,48.587,53.802),
    (15,47.627,53.802,49.245,54.301),
    (16,49.241,54.733,49.22,55.635),
    (17,47.816,56.066,48.19,56.838),
    (18,48.489,56.902,48.468,57.247),
    (19,49.501,57.311,49.362,57.655),
    (20,49.339,57.719,49.22,58.063),
    (21,49.198,58.128,47.72,58.472),
    (22,49.329,58.536,49.308,58.88),
    (23,50.265,58.944,50.245,59.371),
    (24,49.978,59.451,50.64,59.88),
    (25,50.637,59.96,50.616,60.39),
    (26,50.612,60.47,50.591,60.9),
    (27,47.504,60.98,49.087,61.464),
    (28,49.135,61.579,49.349,62.198),
    (29,49.372,62.313,49.498,62.933),
    (30,48.919,63.048,48.716,63.667),
    (31,48.679,63.782,48.477,64.533),
    (32,48.439,64.798,47.998,65.579),
    (33,47.156,65.844,47.486,66.625),
    (34,47.482,66.89,48.506,67.671),
    (35,48.502,67.936,49.526,68.716),
    (36,49.522,69.077,61.127,69.961),
    (37,48.759,51.861,48.408,51.074),
    (37,54.012,59.266,54.03,59.327),
    (37,61.128,70.368,61.132,71.252),
    (38,48.136,51.052,48.009,50.931),
    (38,54.033,59.338,53.702,59.381),
    (38,62.171,71.659,63.876,72.544),
    (39,47.99,50.908,47.887,50.771),
    (39,53.383,59.37,53.052,59.298),
    (39,63.877,73.207,63.883,74.486),
    (40,47.868,50.189,46.766,49.858),
    (40,52.809,59.274,54.088,59.144),
    (40,65.147,75.435,67.116,76.714),
    (41,46.763,49.043,45.64,48.711),
    (41,54.042,59.12,53.836,60.598),
    (41,67.116,77.663,68.506,79.535),
    (42,46.02,48.715,46.349,49.064),
    (42,53.808,59.347,54.425,59.197),
    (42,68.507,82.214,68.511,82.476),
    (43,46.816,49.501,47.145,49.719),
    (43,54.428,59.184,54.097,59.116),
    (43,69.275,82.476,68.937,82.476),
    (44,47.141,49.762,46.791,49.263),
    (44,53.811,59.103,53.829,59.409),
    (44,68.658,82.476,69.767,82.476),
    (45,46.372,49.25,46.085,49.19),
    (45,53.552,59.939,52.372,60.281),
    (45,69.81,82.476,70.038,82.476),
    (46,45.984,49.181,45.374,49.497),
    (46,52.031,60.947,51.576,60.951),
    (46,70.08,82.476,69.854,82.476),
)

def paving(site):
    def course(y,h,a,b,c,d,n,stagger,mats):
        for i in range(n):
            u,v = (i+.0035)/n,(i+.9965)/n
            if stagger:
                u,v = (i+.019)/n,(i+.981)/n
            pts = ((a+(b-a)*u,y),(a+(b-a)*v,y),(c+(d-c)*v,y+h),(c+(d-c)*u,y+h))
            site.paving.add([site.xyz(x,t,.018) for x,t in pts],[(0,1,2),(0,2,3)],site.rng.choice(mats))
    mats = (site.cast,site.cast,site.cast,site.patch)
    h = (193.365-157.428)/47
    for j,a,b,c,d in BANDS:
        stagger = a<54.43 and b<56.
        gap = .057 if stagger else .006
        y = 157.428+j*h+gap*.5
        count = max(1,round(((b-a)+(d-c))*.5/(2.8 if stagger else 2.294)))
        course(y,h-gap,a,b,c,d,count,stagger,mats)
    # The connector spans the path without blocking the branch up to C.
    for y,h,x,X,nx,ny in ((193.365,2.453,17.19,84.042,23,3),(191.517,1.846,27.67,30.05,3,1),
                         (195.818,1.728,54.939,58.261,4,2)):
        for j in range(ny):
            course(y+j*h/ny+.004,h/ny-.008,x,X,x,X,nx,False,mats)
    for x in (22.27,31.436,37.417,43.391,49.379,55.354,61.327,67.319,73.332,79.293):
        site.strip(site.paving,(x,193.378),(x,195.803),.109,-.109,site.white,.023)
    site.strip(site.paving,(54.488,185.539),(54.688,193.343),.119,-.119,site.white,.024)


def build(scene):
    col = group(scene,'586 | Buchanan East · Courtyard link',MODULE)
    col['reference'] = 'Hardscape 692, soft edges 2968, 2970, 2976–77, 2973 and 2979. UBC Studios July 2019.'
    site = Avenue(scene,col,(56.,184.,86.),'Buchanan Green | ',3933)
    site.orient(0.,0.,0.)
    wood = site.use('Piper | Bleached cedar',2.315)
    paving(site)
    runnel(site)
    seatwall(site,wood)
    # Two low plank seats pointing toward the garden. Keep the centre
    # route past the entrance to Block D unobstructed.
    for y in (183.361,184.181):
        c = site.xyz(52.748,y)
        site.metalwork.box(c+Vector((0,0,.164)),(3.112,.454,.407),site.patch)
        for j in range(5):
            site.metalwork.box(c+Vector((0,(j-2)*.107,.393)),(3.21,.098,.069),wood)
        site.block('Reed garden seat',c+Vector((0,0,.209)),(3.212,.521,.437))
    site.finish_work()
    return site.finish([('BuchananLinkCourt',(55.961,178.827),(66.643,186.879),.971,22.398),
                        ('BuchananLinkPath',(54.636,194.349),(33.065,193.907),1.41,26.531)])

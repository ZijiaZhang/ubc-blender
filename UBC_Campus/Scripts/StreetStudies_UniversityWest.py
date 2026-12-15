"""West Mall at University Boulevard, with chain-defined pedestrian approaches."""
from math import pi, sin, cos, atan2, ceil
from mathutils import Matrix, Vector
from Campus_Access import group
from StreetStudies_Nobel import Avenue, hydrant, SCANS

MODULE = 'UniversityWestWalk'
VIEWS = ['UniversityWestRoad','UniversityWestCrossing']


def chains(scene,site,path):
    # Survey post 74 anchors the east strand. If the original access record
    # exists, retain its mesh and collider, adding only links and reflectors.
    points = []
    for x,y in path:
        h = site.z(x,y)
        p = Vector((x,y,h))
        ref = 74 if abs(x+258.63)<.02 and abs(y+290.62)<.02 else None
        post = next((o for o in scene.objects if o.get('access_ref')==ref),None) if ref else None
        if post:
            if not any(c.get('godot_module') for c in post.users_collection):
                site.col.objects.link(post)
        else:
            for lo,hi,r,k in ((-.051,.744,.074,site.dark),(.744,.766,.073,site.metal),(.766,.788,.076,site.dark)):
                site.metalwork.stem((x,y,h+lo),(x,y,h+hi),r,r,k,12)
            site.block('Chain terminal',(x,y,h+.384),(.141,.141,.788))
        points.append(p+Vector((0,0,.706)))
    for a,b in zip(points,points[1:]):
        delta = b-a
        ang = atan2(delta.y,delta.x)
        def at(t):
            return a.lerp(b,t)-Vector((0,0,.951*t*(1-t)))
        for i in range(16):
            site.metalwork.stem(at(i/16),at((i+1)/16),.008,.008,site.dark,6)
        centre = at(.5)-Vector((0,0,.071))
        R = Matrix.Rotation(ang,3,'Z')@Matrix.Rotation(pi*.25,3,'Y')
        site.metalwork.box(centre,(.133,.014,.133),site.amber,R)
        site.block('Chain',at(.5)+Vector((0,0,-.074)),(delta.xy.length,.036,.657),ang)


def one_way(site,x,y,angle):
    h = site.z(x,y)
    f = site.metalwork
    f.stem((x,y,h-.083),(x,y,h+2.213),.027,.027,site.metal,10)
    R = Matrix.Rotation(angle,3,'Z')
    p = Vector((x,y,h+2.141))
    f.box(p,(.946,.036,.246),site.white,R)
    f.box(p+R@Vector((0,-.021,0)),(.93,.011,.226),site.dark,R)
    sign = 1 if angle>1 else -1
    f.add([p+R@Vector((u*sign,-.029,w)) for u,w in
           ((-.405,-.067),(.283,-.067),(.283,-.101),(.433,0),(.283,.101),(.283,.067),(-.405,.067))],
          [(0,1,5,6),(2,3,4)] if sign>0 else [(6,5,1,0),(4,3,2)],site.white)
    site.letters('ONE WAY',p+R@Vector((-.041*sign,-.034,0)),.574,angle,site.dark)
    site.block('One-way post',(x,y,h+1.09),(.078,.078,2.21))


def build(scene):
    col = group(scene,'477 | University Boulevard · West Mall',MODULE)
    col['reference'] = 'UBC crossing records 6496, 7340–46. Hardscape 769 and chain post 74.'
    site = Avenue(scene,col,(-263.,-296.,87.),'University west | ',7346)
    site.orient(-263.,-297.,0.)
    for y,Y in ((-301.66,-296.331),(-272.789,-270.256)):
        x,X = -266.558,-259.675
        # Offset stretcher courses between a pair of pale concrete headers.
        for j in range(25):
            l,r = x+(X-x)*j/25,x+(X-x)*(j+1)/25
            for i in range(-1,12):
                a = max(y,y+(i+.5*(j%2))*.517)
                b = min(Y,y+(i+1+.5*(j%2))*.517)
                if b-a>.012:
                    site.strip(site.paving,(l,a),(r,a),b-a-.002,.002,
                               site.rng.choice(site.grey[1:4]),.014,gap=.005)
        for t in (y-.243,Y+.012):
            for a,b in site.spans(((x,t),(X,t)),1.319):
                site.strip(site.paving,a,b,.221,0.,site.cast,.013,gap=.009)
    for a,b in ((-323.53,-302.25),(-296.01,-273.657),(-269.71,-253.23)):
        site.line((-263.073,a),(-263.091,b),.104,True,loss=.067)
    for i,y in enumerate((-302.321,-295.831,-273.229,-269.692)):
        site.line((-266.391,y),(-259.793,y),.19,loss=.101)
        site.teeth((-261.282 if i%2==0 else -264.794,y+(-.337 if i%2==0 else .337)),
                   (0,1 if i%2==0 else -1),width=.503,length=.877)
    for x,y in ((-258.998,-274.144),(-258.998,-293.515),(-258.998,-303.371),(-267.252,-271.704)):
        site.strip(site.paving,(x-.231,y-.427),(x+.231,y-.427),.854,0.,site.cast,.013)
        for j in range(7):
            for i in range(13):
                # Tactile shoulders use an elongated rectangular field parallel
                # to the roadway. Keep the centre free where routes pass.
                u = x+(j-3)*.057
                v = y+(i-6)*.061
                h = site.z(u,v)
                site.metalwork.stem((u,v,h+.009),(u,v,h+.021),.016,.011,site.white,6)
    for x,y in ((-264.24,-281.761),(-264.997,-274.827),(-261.518,-314.334)):
        site.lid(x,y)
    for y,Y in ((-322.73,-303.76),(-295.348,-293.774),(-287.211,-273.62),(-267.38,-253.134)):
        site.kerb(((-266.68,y),(-266.644,Y)),.077)
    for y,Y in ((-323.45,-304.735),(-267.58,-253.135)):
        site.kerb(((-259.54,Y),(-259.51,y)),.086)
    chains(scene,site,[(-258.652,-275.141-i*1.937) for i in range(8)]+[(-258.63,-290.62),
                       (-258.667,-292.477),(-258.672,-294.274)])
    chains(scene,site,[(-267.207,-274.136-i*2.008) for i in range(7)])
    one_way(site,-267.638,-286.604,0.)
    one_way(site,-267.421,-294.232,pi)
    hydrant(site,-255.056,-288.854)
    # Painted slow-zone stencil laid horizontally on the approach. Reproject
    # its actual letter vertices to the plaza grade across the width of the word.
    idx = len(site.words.v)
    site.letters('SLOW ZONE',(0,0,0),3.496,0,site.amber)
    for j in range(idx,len(site.words.v)):
        u,t,v = site.words.v[j]
        x,y = -255.137+v,-292.709-u
        site.words.v[j] = (x,y,site.z(x,y)+.032-t)
    for x in (-255.731,-254.544):
        for i in range(22):
            y = -294.611+i*.171
            site.strip(site.paint,(x,y),(x,y+.09),.031,-.032,site.amber,.03)
    for x,y in ((-269.098,-295.131),(-257.375,-276.823),(-267.836,-319.761)):
        site.lamp(x,y,0. if x<-266 else pi)
    site.finish_work()
    return site.finish([('UniversityWestRoad',(-258.022,-275.12),(-261.51,-299.286),1.179,25.1),
                        ('UniversityWestCrossing',(-251.339,-290.188),(-265.487,-294.971),.991,23.59)])

"""Museum of Anthropology public approach and meadow.

Geometry uses the v030 MuseumHall frame and terrain. Existing cultural works
remain outside this landscape study. Pending user testing.
"""
from math import ceil,sin,cos,radians,tau
from random import Random
import numpy as np
from mathutils import Matrix,Vector
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import SCANS,apron,strip,EDGE,UP,distance
from LandscapeStudies_Bosque import frond,FERN,GROUND
from LandscapeStudies_College import inside
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Meadow import Patch
from LandscapeStudies_Nest import radial
from NorthArts_Museum import POND
from Maquette import Form
from Mall_North import _mesh


MODULE = "MuseumGardens"
VIEWS = ("MuseumApproach","MuseumOverlook")
ORIGIN = Vector((-268.7804,366.1884))
TURN = Matrix.Rotation(radians(40.),2)
# Outer hardscape 749. Only flags extending up to the south edge of the
# v030 entry are added. The two planted lobes are retained at their survey.
APRON = (
    (-2.51,-27.58),(-6.09,-28.88),(-9.85,-28.74),(-12.36,-28.09),
    (-14.12,-27.35),(-16.32,-25.78),(-27.22,-25.7),(-27.268,-22.85),
    (-18.35,-22.68),(-17.48,-19.68),(-12.33,-17.94),(-9.06,-9.34),
    (-29.777,-8.986),(-29.776,-6.744),(-3.92,-6.97),(-3.95,-2.77),
    (-2.25,-2.7),(-2.093,-.671),(-1.957,-.671),(-1.957,-7.106),
    (3.081,-7.106),(3.081,-.682),(3.24,-.682),(3.16,-7.02),
    (12.74,-6.75),(13.98,-6.14),(14.86,-5.48),(15.4,-4.94),(15.98,-4.03),
    (16.38,-3.13),(16.69,-.69),(18.028,-.689),(18.028,-4.021),
    (22.708,-4.056),(22.739,-8.89),(1.,-10.19),(-1.33,-18.1),
    (.35,-19.37),(.95,-20.01),(1.44,-21.07),(1.55,-22.23),
    (1.36,-23.09),(.96,-23.87),(-.44,-25.32))
MEADOW_PATH = ((5.03,123.14),(19.85,110.44),(26.81,109.78),(33.67,110.22),
               (39.51,110.75),(59.15,113.26),(73.43,114.8))
TRACK = ((5.03,123.14),(10.7,123.3),(19.51,124.9),(58.06,131.12),
         (67.44,130.8),(76.1,130.04),(88.98,125.08),(100.28,117.98))


def garden(x,y):
    return ORIGIN+TURN@Vector((x,y))


def approach(site):
    def pt(x,y,d=0.):
        return Vector((x,y,site.hit(*garden(x,y))[0]+d))
    f=apron(APRON,pt)
    f.v=[Vector((*garden(p.x,p.y),p.z)) for p in f.v]
    site.put("Public approach",f)
    # Low reveals between the registered paving edges and the three beds.
    lip=Form()
    for contour in (APRON[7:13],APRON[13:17],APRON[22:31],APRON[33:]):
        for a,b in zip(contour,contour[1:]):
            a,b=garden(*a),garden(*b)
            n=ceil((b-a).length/.802)
            for j in range(n):
                lo,hi=[site.pt(*a.lerp(b,t),.026) for t in ((j+.005)/n,(j+.995)/n)]
                lip.box((lo+hi)*.5,((hi-lo).length,.106,.134),EDGE,
                        (hi-lo).to_track_quat('X','Z').to_matrix())
    site.put("Garden edge",lip)
    groups=0
    for oid,(x0,y0,x1,y1) in ((10301,(.257,-23.71,21.867,-8.95)),
                              (2963,(-27.436,-22.337,-9.1,-9.039)),
                              (2982,(-27.49,-6.758,16.67,-1.751))):
        g=Understory(oid)
        r=g.rng
        for i in range(ceil((x1-x0)/.653)):
            for j in range(ceil((y1-y0)/.653)):
                x=x0+.653*(i+r.uniform(.19,.81))
                y=y0+.653*(j+r.uniform(.19,.81))
                if oid==2982 and -4.3<x<3.56:continue
                u,v=garden(x,y)
                if any(site.hit(u+dx,v+dy)[1]!=6 for dx,dy in
                       ((0.,0.),(.252,0.),(-.252,0.),(0.,.252),(0.,-.252))):
                    continue
                p=site.pt(u,v,-.039)
                drift=sin(x*.719-y*.553)+sin(.193*x+.409*y)
                if drift<-.341:
                    for k in range(5):
                        frond(g,p,radial(k*2.37),r.uniform(.312,.666),r.choice(FERN))
                elif drift<.778:
                    for _ in range(3):g.shoot(p,r.uniform(.363,.619),.266,r.choice(GROUND))
                else:g.sedge(p,r.uniform(.238,.482),.217)
                groups+=1
        site.planting("Approach bed "+str(oid),g)
    return groups


def meadow(site):
    routes=[]
    f=Form()
    for path in (MEADOW_PATH,TRACK):
        for a,b in zip(path,path[1:]):
            routes.append((Vector(a),Vector(b)))
            # A light trail seam on each side, over the survey terrain.
            v=(Vector(b)-Vector(a)).normalized()
            side=Vector((-v.y,v.x))
            for sign in (-1,1):
                p,q=[ORIGIN+TURN@(Vector(t)+sign*side*.532) for t in (a,b)]
                strip(site.pt,p,q,.059,f,EDGE,.009)
    site.put("Meadow tracks",f)
    r=Random(14879)
    records=[]
    for index,(x0,y0,x1,y1) in enumerate(((1.3,92.46,24.68,114.2),
                                         (24.71,94.78,48.66,116.53),
                                         (48.71,98.05,72.73,119.27))):
        g=Patch()
        rng=r
        for _ in range(1468):
            x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
            p=Vector((x,y))
            if any(distance(p,a,b)<.965 for a,b in routes) or inside(POND,x,y):continue
            u,v=garden(x,y)
            z,kind,n=site.hit(u,v)
            if kind!=5 or n<.706:continue
            wind=Vector((.024+.018*sin(.406*x),.046+.013*cos(.611*y),0.))
            density=sin(.31*x+.457*y)+cos(.542*x-.151*y)
            scale=r.uniform(.686,1.124)+.103*density
            root=Vector((u,v,z-.016))
            g.tuft(root,r,scale,wind,.173)
            if rng.random()<.439:
                colour=None
                if density>.713 and rng.random()<.382:
                    colour=((.649,.625,.468),(.314,.218,.447),(.128,.15,.331))
                g.stalk(root,r,scale,wind,colour)
        if g.tri:
            ob=_mesh(site.col,site.frame,"Museum meadow",np.asarray(g.xyz),np.asarray(g.tri,"i"),
                     "Wells | Summer foliage",{"Patina":np.asarray(g.rgb)})
            ob.name=ob.data.name="Museum gardens | North meadow "+str(index+1)
        records.append(dict(blades=g.blades,heads=g.heads,blooms=g.flowers))
    return records


def margin(site):
    """Plant wet edges just beyond the v030 pond stones."""
    g=Understory(10041)
    r=g.rng
    for a,b in zip(POND,POND[1:]+POND[:1]):
        p,q=Vector(a),Vector(b)
        if p.y<81.2 or p.x<-.316:continue
        d=(q-p).normalized()
        side=Vector((d.y,-d.x))
        for _ in range(ceil((q-p).length*5.3)):
            v=p.lerp(q,r.random())+side*r.uniform(.438,1.148)
            if inside(POND,*v) or sin(.819*v.x+.324*v.y)<-.426:continue
            x,y=garden(*v)
            z,m,n=site.hit(x,y)
            if m not in (5,6) or n<.541:continue
            root=Vector((x,y,z-.026))
            g.sedge(root,r.uniform(.277,.576),.163)
            g.sedge(root+radial(r.uniform(0.,tau))*.072,r.uniform(.362,.647),.242)
    site.planting("Pond sedges",g)
    return g.blades


def build(scene):
    site=Garden(scene,"248 | Marine · Museum grounds",MODULE,"Museum gardens",
                "Approach 749, beds 10301 2963 2982, routes 2940 6364 and pond VWF10041.")
    planted=approach(site)
    details=meadow(site)
    blades=margin(site)
    site.view(VIEWS[0],garden(-12.013,-23.276),(*garden(-1.541,-6.537),1.571),22.46)
    site.view(VIEWS[1],garden(24.815,109.978),(*garden(20.343,76.208),1.842),28.744)
    return dict(cameras=list(VIEWS),entrance_groups=planted,north_meadow=details,bank_blades=blades)

"""Public environmental precinct silhouettes, using the surveyed three outlines."""
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Site, Form, scan_table
from RecreationStudies_Outbuildings import Cladding


MODULE='EnvironmentalSouthMall'
VIEWS=('EnvironmentalSlope','EnvironmentalRoad')
SCANS=scan_table('ENV1')

ENV1 = [
    (347.597,-3212.884),(346.024,-3209.025),(337.414,-3212.535),(338.988,-3216.393)]

ENV2 = [
    (341.471,-3175.911),(345.014,-3164.455),(331.952,-3160.415),(330.185,-3166.13),(339.742,-3169.086),
    (337.967,-3174.827)]

ENV3 = [
    (389.98,-3201.189),(388.033,-3196.876),(383.295,-3199.245),(385.28,-3203.293)]


def low(c):
    s=c.s
    p=Plan(ENV1[1],ENV1[2])
    walls=s.volume(ENV1,46.236,50.762,s.tread)
    for j,w in enumerate(walls):
        c.wall(w,48.349,50.699,c.sand,.983,3)
        w.box(c.flash,.088,w.length/2,48.344,.197,w.length+.103,.123,s.stain)
        if j in (1,3):
            # Repeated strip of opaque transom glazing.
            for i in range(3):
                a=.831+2.812*i
                s.window(w,a,a+2.053,49.329,50.208,2,(),.189,s.pearl)
                w.box(c.flash,.229,a+1.026,50.266,.389,2.281,.068,s.rail)
            for u in (.304,w.length-.315):
                c.downpipe(w,u,47.923,50.561)
    c.gable(p,9.298,4.167,50.717,51.041,c.sand,.289,c.slates)


def return_wall(c):
    s=c.s
    edge=s.volume(ENV2,46.97,52.592,s.stone)
    for i,w in enumerate(edge):
        L=w.length
        c.wall(w,49.408,52.544,c.silver,.813,5)
        for z,k in ((49.336,s.stain),(52.653,s.al)):
            w.box(c.flash,.047,L/2,z,.381,L+.251,.181,k)
        w.box(c.flash,.015,L/2,52.756,.428,L+.318,.041,s.pearl)
        # Deep masonry joints are confined to the low exterior plinth.
        n=max(1,round(L/1.496))
        for j in range(n):
            w.box(c.courses,.018,L*(j+.5)/n,48.867,.047,L/n-.018,.743,s.tread)
        if i in (0,1,3):
            w.box(c.ribs,.148,L/2,51.892,.164,L,.173,c.azure[1])
            for t in (.314,L-.334):
                c.downpipe(w,t,48.702,52.444,.215)
    # Two overlapping roof rectangles follow the inside elbow of the plan.
    p=Plan(ENV2[1],ENV2[2])
    c.deck(p,.038,13.631,.031,5.928,52.694,52.625,c.felt,1.187)
    c.deck(p,.071,3.596,5.884,11.878,52.631,52.677,c.felt,1.067)


def pad(c):
    # The current inventory is only 270 mm high. Preserve a low rim instead
    # of raising the old historical shell to full building height.
    s=c.s
    top=48.186
    walls=s.volume(ENV3,47.375,top,s.stone,False)
    surface=Form()
    ring=[(x,y,top+.001) for x,y in ENV3]
    cx,cy=(sum(p[i] for p in ring)/4 for i in (0,1))
    toe=[]
    for x,y,_ in ring:
        u,v=cx+1.207*(x-cx),cy+1.207*(y-cy)
        toe.append((u,v,s.ground(u,v)-.027))
    surface.add(ring+toe,[(0,1,2,3)]+[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)],s.tread)
    s.put(surface,'Low concrete bed',collider=True)
    for w in walls:
        w.box(c.flash,-.091,w.length/2,top+.014,.191,w.length,.066,s.tread)
        w.box(c.courses,.009,w.length/2,top-.054,.036,w.length,.044,s.stain)
    for u in (1.451,2.906):
        a=walls[0].p(0,u,top+.003)
        b=walls[2].p(0,walls[2].length-u,top+.003)
        s.beam(a,b,.017,.009,s.stain)


def build(scene):
    s=Site(scene,'ENV1','VBL10401',415,'Nurseries · Environmental south',MODULE,
           'Public survey, terrain and silhouettes for ENV1 ENV2 and ENV3. Estimated exterior finishes')
    c=Cladding(s)
    s.stats.update(roof_peak_m=51.12,return_uid='VBL10402',return_peak_m=52.776,
                   pad_uid='VBL10408',pad_top_m=48.186)
    low(c)
    return_wall(c)
    pad(c)
    c.finish()
    s.eye('EnvironmentalSlope',353.387,-3223.658,(343.552,-3212.649,49.866),28.715)
    s.eye('EnvironmentalRoad',327.769,-3151.914,(337.274,-3165.809,50.657),29.511)
    return s.finish()


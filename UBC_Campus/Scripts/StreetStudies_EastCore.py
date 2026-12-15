"""East Mall, the midblock crossing and Hospital Lane."""
from math import pi
from mathutils import Vector
from Campus_Access import group
from StreetStudies_LibraryWalkway import Avenue, luminaire, grate, hydrant, SCANS
from StreetStudies_Nobel import crossing_sign

MODULE = 'EastCoreWalk'
VIEWS = ['EastCoreRoad','EastCoreCrossing']


def table(site,x,X,y,width):
    # Light exposed aggregate table with continuous white edge strips,
    # two-part rumble markings and white raised dot shoulders.
    for i in range(5):
        a,b = x+(X-x)*i/5,x+(X-x)*(i+1)/5
        for j in range(3):
            w = width/3
            site.strip(site.paving,(a,y-width*.5+j*w),(b,y-width*.5+j*w),w-.004,.004,
                       site.rng.choice((site.cast,site.patch,site.cast)),.019,gap=.007)
    for d in (-1,1):
        m = y+d*(width*.5+.113)
        site.line((x,m),(X,m),.192)
        centre = (x+X)*.5-d*1.719
        site.teeth((centre,m+d*1.345),(0,-d),length=1.021,width=.704,pitch=1.439)
        site.line((centre-1.676,m+d*1.481),(centre+1.676,m+d*1.481),.184)
        u = x-.325 if d<0 else X+.325
        site.strip(site.paving,(u-.221,y-width*.49),(u+.221,y-width*.49),width*.98,0,site.white,.019)
        for i in range(6):
            for j in range(37):
                p = u+(i-2.5)*.065
                q = y+(j-18)*width*.025
                h = site.z(p,q)
                site.metalwork.stem((p,q,h+.018),(p,q,h+.025),.014,.011,site.cast,6)


def build(scene):
    col = group(scene,'517 | East Mall · Hospital Lane',MODULE)
    col['reference'] = 'UBC 2116, 4278, 4320–21, 5454–55, 7234–37. Hardscape 769 and Hospital Lane 2447.'
    site = Avenue(scene,col,(119.7,-500.,91.),'East Mall north | ',2447)
    site.orient(0.,0.,0.)
    table(site,116.146,123.531,-453.809,3.202)
    crossing_sign(site,124.934,-451.176,pi,-1)
    crossing_sign(site,115.413,-456.538,0.,1)
    hydrant(site,113.284,-460.548)
    for y,Y in ((-562.283,-523.164),(-507.191,-455.71),(-451.971,-432.084)):
        site.line((119.831,y),(119.779,Y),.094,True,.035)
    for path in (((116.812,-562.238),(116.314,-523.411)),
                 ((116.135,-508.829),(116.081,-456.412)),
                 ((116.091,-451.163),(116.081,-431.819)),
                 ((123.668,-431.811),(123.61,-451.061)),
                 ((123.655,-456.447),(123.647,-507.629)),
                 ((123.723,-523.247),(123.718,-562.211)),
                 ((128.423,-512.591),(144.718,-512.631)),
                 ((144.581,-516.297),(131.19,-516.25),(129.56,-516.57))):
        site.kerb(path)
    for x,y,X,Y in ((116.258,-521.443,124.106,-520.81),(116.291,-518.894,124.873,-518.013),
                    (116.074,-512.065,123.815,-509.563),(116.082,-509.729,123.73,-507.433),
                    (124.144,-512.031,124.229,-518.19),(126.447,-512.497,126.471,-517.448)):
        site.line((x,y),(X,Y),.149,loss=.37)
    for x,y,a in ((125.331,-435.44,pi),(113.428,-459.419,0.),(124.969,-474.27,pi),
                  (113.38,-483.67,0.),(125.112,-503.93,pi),(113.667,-529.429,0.),
                  (125.492,-550.637,pi),(113.731,-552.19,0.),(127.941,-517.301,pi/2)):
        luminaire(site,x,y,a)
    for x,y in ((116.325,-456.791),(123.431,-456.832),(116.382,-496.21),(123.444,-526.914)):
        grate(site,x,y)
    for x,y in ((119.798,-443.491),(121.209,-492.015),(118.824,-500.239),(120.972,-539.461)):
        site.lid(x,y,.28)
    for start,end,l,r in (((110.924,-505.64),(110.646,-458.09),1.161,-1.169),
                          ((123.732,-506.252),(123.66,-458.384),-.125,-2.531),
                          ((123.73,-561.678),(123.719,-526.143),-.12,-2.559)):
        for a,b in site.spans([start,end],1.882):
            site.strip(site.paving,a,b,l,r,site.rng.choice((site.cast,site.patch,site.cast)),.009,gap=.009)
    for i in range(8):
        y = -466.331-3.863*i
        x = 116.348 if i%2 else 123.441
        for a,b in site.spans(((x,y),(x,y+1.218)),.122):
            if site.rng.random()>.135:
                site.strip(site.repairs,a,b,.137,-.149,site.asphalt,.004)
    site.finish_work()
    return site.finish([('EastCoreRoad',(110.923,-468.683),(119.32,-451.967),1.311,23.58),
                        ('EastCoreCrossing',(124.99,-509.351),(118.109,-520.787),1.414,24.86)])

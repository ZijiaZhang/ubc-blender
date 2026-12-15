"""Sopron Lane approach to East Mall, including the short Cassiar walk."""
from math import pi, ceil
from mathutils import Vector, Matrix
from Campus_Access import group
from StreetStudies_LibraryWalkway import Avenue, grate, SCANS
from StreetStudies_Agronomy import zebra
from StreetStudies_Nobel import crossing_sign
from StreetStudies_SchoolGreen import no_entry

MODULE = 'SouthGateWalk'
VIEWS = ['SouthGateRoad','SouthGateCrossing']


def cassiar(site):
    # The panorama shows silver rails on a very short flight. Use the
    # sampled grade at each landing instead of forcing the building up.
    left,right,y = 98.231,100.147,-910.957
    west,east = [site.z(x,y) for x in (left,right)]
    rise = abs(west-east)
    count = min(6,max(3,ceil(rise/.151)))
    step = (right-left)/count
    for j in range(count):
        x = left+step*j
        if rise<.224:
            site.strip(site.paving,(x,y),(x+step,y),.91,-.91,site.cast,.015,gap=.008)
            continue
        z = max(site.z(q,r) for q in (x,x+step*.5,x+step) for r in (y-.884,y,y+.884))+.018
        depth = max(.155,rise/count+.128)
        site.paving.box((x+step*.5,y,z-depth*.5),(step-.003,1.847,depth),site.cast)
        edge = x+(step-.025 if west>east else .025)
        site.metalwork.box((edge,y,z+.002),(.038,1.804,.004),site.iron)
    for d in (-.808,.808):
        path = []
        for x,h in ((left-.272,west),(left,west),(right,east),(right+.272,east)):
            q = Vector((x,y+d,h+.922))
            path.append(q)
            if left<=x<=right:
                site.metalwork.stem(site.xyz(x,y+d,-.097),q,.022,.022,site.metal,10)
                site.metalwork.stem(site.xyz(x,y+d,.01),site.xyz(x,y+d,.046),.059,.056,site.iron,10)
        for p,q in zip(path,path[1:]):
            site.metalwork.stem(p,q,.027,.027,site.metal,12)
        for q in (path[0],path[-1]):
            site.metalwork.stem(q,q-Vector((0,0,.102)),.027,.027,site.metal,10)
        site.block('Cassiar handrail',((left+right)*.5,y+d,(west+east)*.5+.451),
                   (right-left+.487,.071,.946))
    for x,X in ((97.412,left),(right,102.613)):
        site.slab(x,y-.905,X,y+.905,site.patch)


def build(scene):
    col = group(scene,'577 | East Mall · Sopron Lane',MODULE)
    col['reference'] = 'UBC 1291, 1845, 1958–59, 4743–44, 1103–04. Sopron 703. Walks 226, 654, 660.'
    site = Avenue(scene,col,(110.,-903.,94.),'Sopron lane | ',1845)
    site.orient(0.,0.,0.)
    for path in (
        ((107.382,-892.33),(107.347,-863.173)),
        ((107.353,-919.47),(107.367,-911.541),(106.927,-909.137),(106.084,-907.571)),
        ((118.048,-863.291),(118.068,-903.721)),
        ((118.06,-907.095),(118.021,-919.552)),
        ((85.881,-898.931),(100.953,-898.932),(102.426,-898.739)),
        ((102.149,-905.253),(100.936,-905.107),(85.516,-905.123)),
        ((105.712,-896.812),(106.782,-895.121),(107.382,-892.33))):
        site.kerb(path)
    for x,y,X,Y,w in ((112.719,-863.119,112.658,-903.933,.108),
                      (112.742,-908.907,112.782,-919.446,.107)):
        site.line((x,y),(X,Y),w,True,.063)
    for x,ya,yb in ((109.063,-863.21,-891.83),(116.246,-863.38,-903.27),(116.221,-907.87,-919.176)):
        site.line((x,ya),(x,yb),.119,loss=.071)
    for j in range(6):
        site.line((109.063,-892.349-j*2.107),(109.066,-893.561-j*2.107),.113,loss=.103)
    zebra(site,(105.431,-907.598),(118.036,-905.541),8,2.911,.722)
    for x in (102.867,105.208):
        site.line((x,-905.022),(x+.076,-898.613),.137,loss=.173)
    site.line((101.967,-904.945),(102.039,-902.164),.356,loss=.118)
    site.stop(101.483,-905.592,-pi/2)
    no_entry(site,102.238,-898.246,pi/2)
    no_entry(site,102.345,-905.608,pi/2)
    crossing_sign(site,106.663,-909.277,pi,-1)
    crossing_sign(site,118.654,-903.455,0.)
    for x,y,X,Y,w in ((103.118,-896.925,103.083,-877.17,2.152),
                      (102.613,-915.517,102.64,-908.133,1.828)):
        for p,q in site.spans(((x,y),(X,Y)),1.786):
            site.strip(site.paving,p,q,-.008,-w,site.cast,.014,gap=.009)
    for p,q in site.spans(((86.216,-905.211),(100.299,-905.211),(103.747,-906.097)),1.674):
        site.strip(site.paving,p,q,-.009,-1.653,site.cast,.014,gap=.01)
    for p,q in site.spans(((118.146,-906.785),(125.003,-906.782)),1.747):
        site.strip(site.paving,p,q,2.804,.012,site.patch,.012,gap=.01)
    cassiar(site)
    x,y = 105.871,-896.139
    for a,b in ((x,y),(106.301,-879.641),(119.504,-898.649),(119.47,-918.293)):
        site.globe(site.metalwork,site.glass,a,b)
    for i,label in enumerate(('Sopron Ln','East Mall')):
        a = i*pi*.5
        R = Matrix.Rotation(a,3,'Z')
        c = site.xyz(x,y,2.873-i*.219)+R@Vector((.71,0,0))
        site.metalwork.box(c,(1.318,.054,.201),site.navy,R)
        for s in (-1,1):
            site.letters(label,c+R@Vector((0,.034*s,0)),1.057,a+(pi if s>0 else 0),site.white)
    for x,y in ((107.673,-883.437),(117.741,-910.427),(107.715,-916.719)):
        grate(site,x,y)
    site.lid(113.624,-897.494,.29)
    site.lid(110.659,-914.273,.294)
    # Slatted receptacle is on the grass beside the walk, clear of both rails.
    q = site.xyz(102.117,-909.364)
    for h,r in ((.099,.304),(.791,.319),(.86,.331)):
        site.metalwork.stem(q+Vector((0,0,h-.046)),q+Vector((0,0,h)),r,r,site.dark,28)
    for i in range(22):
        R = Matrix.Rotation(i*pi/11,3,'Z')
        site.metalwork.box(q+R@Vector((0,.278,.429)),(.068,.046,.683),site.iron,R)
    site.block('Waste bin',q+Vector((0,0,.428)),(.616,.616,.866))
    site.finish_work()
    return site.finish([('SouthGateRoad',(119.433,-905.867),(104.36,-907.853),1.18,24.661),
                        ('SouthGateCrossing',(103.693,-913.576),(99.03,-910.729),1.064,21.955)])

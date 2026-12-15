"""Toronto Road and Acadia Park entrance at Presidents Row."""
from math import pi, sin, cos, tau
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'TorontoRoad'
VIEWS = ['AcadiaGate','TorontoCrossing']


def build(scene):
    col = group(scene,'227 | Toronto Road · Presidents Row',MODULE)
    col['reference'] = 'UBC hardscape 197,203,619,627. Gate beside 10439. Routes 7597,7598,1253,2139.'
    site = RoadDetail(scene,col,(918.,-712.,98.),'Toronto | ',4497)
    z,use,rng,block,put = site.z,site.use,site.rng,site.block,site.put
    grey = [use('Southern | Aggregate '+str(i),1.719) for i in range(5)]
    wood = use('Garden | Cedar',2.31)
    white = use('Southern | Ivory enamel')
    iron = use('Science | Iron')
    graphite = use('Street | Graphite')
    black = use('Garden | Carbon')
    metal = use('Science | Galvanized tube')
    wear = use('West crossing | Worn lines')
    paint = use('Bosque | Faded road stripe')
    red = use('Agricultural | Utility red')
    amber = use('Agricultural | Ochre cap')
    cast = use('Science | Pale aggregate',1.71)
    stone = use('Garden | Coping',1.55)
    grass = [use('Science | Bent grass '+str(i)) for i in range(5)]
    blue = use('Agricultural | Tower blue')
    gate,blockwork,detail,land = Form(),Form(),Form(),Form()
    yaw = 2.113
    R = Matrix.Rotation(yaw,3,'Z')
    base = Vector((919.055,-732.608,z(919.055,-732.608)))
    def point(x,y,h):
        return base+R@Vector((x,y,h))
    def box(f,x,y,h,a,b,c,k):
        f.box(point(x,y,h),(a,b,c),k,R)
    for x in (-2.073,2.073):
        box(gate,x,0.,1.883,.192,.213,4.16,wood)
        box(gate,x,0.,.141,.216,.228,.382,iron)
        block('Gate upright',point(x,0.,1.891),(.218,.224,4.106),yaw)
        for h in (3.398,3.817):
            detail.stem(point(x,-.107,h),point(x,-.129,h),.032,.032,metal,6)
    box(gate,0.,0.,3.419,4.146,.188,.139,wood)
    for s in (-1,1):
        gate.box(point(s*1.066,0.,4.611),(2.573,.192,.153),wood,R@Matrix.Rotation(s*.591,3,'Y'))
    for j in range(-23,24):
        x = j*.084
        H = 1.75-.672*abs(x)
        box(detail,x,.007,3.479+.5*H,.027,.037,H,white)
    for j in range(20):
        h = 3.523+j*.084
        box(detail,0.,-.017,h,min(3.969,2.98*(5.222-h)),.024,.025,white)
    for r,d,k in ((.453,.072,iron),(.392,.082,wood),(.299,.092,blue)):
        detail.stem(point(0.,-.069,4.206),point(0.,-d,4.206),r,r,k,36)
    # Keep the distant crest diagrammatic. Individual carved or painted
    # insignia are unresolved. The two place names are clear.
    for text,height in (('ACADIA',4.556),('PARK',3.861)):
        site.letters(text,point(0.,-.099,height),.409 if text=='ACADIA' else .343,yaw,white)
    for x in (-.79,.79):
        detail.stem(point(x,-.01,-.081),point(x+.046,-.013,.777),.075,.067,wood,9)
        block('Entry marker',point(x,0.,.387),(.152,.151,.83),yaw)
    # Directory at the southeastern jamb. Two dressed stone cheeks enclose
    # a recessed name panel and a local plan based on UBC building groups.
    u = -2.728
    box(blockwork,u,-2.114,1.268,1.954,.372,2.807,cast)
    for side in (-1,1):
        for j in range(10):
            box(blockwork,u+.829*side,-2.135,.098+j*.267,.393,.447,.256,
                rng.choice((grey[2],grey[3],stone)))
        box(detail,u+.829*side,-2.399,2.151,.124,.113,.143,iron)
    box(blockwork,u,-2.127,2.741,2.142,.592,.157,stone)
    block('Directory',point(u,-2.114,1.327),(2.078,.481,2.866),yaw)
    for word,h,w in (('ACADIA',2.016,1.001),('PARK',1.748,.676)):
        site.letters(word,point(u,-2.313,h),w,yaw,black)
    box(detail,u,-2.318,1.077,1.008,.039,1.024,metal)
    box(detail,u,-2.342,1.077,.948,.009,.957,grey[0])
    box(detail,u,-2.353,1.487,.945,.014,.124,blue)
    def mapxy(x,y,h):
        return point(u+.00253*(x-824.),-2.354-h,1.022+.00253*(y+844.))
    for x,y,w,d in ((778,-704,49,10),(834,-704,49,10),(889,-704,49,10),
                    (801,-744,21,11),(845,-744,21,11),(889,-744,21,11),(744,-768,11,57),
                    (917,-897,12,22),(917,-949,12,22),(804,-877,11,33),(807,-928,11,47),
                    (866,-978,31,12),(890,-863,24,9),(866,-851,29,9),(789,-851,29,9)):
        detail.box(mapxy(x,y,.0),(.00253*w,.008,.00253*d),rng.choice(grass[:3]),R)
    for x,y,w,d in ((826,-722,199,6),(931,-836,7,306),(798,-816,149,5),(837,-996,184,5)):
        detail.box(mapxy(x,y,.007),(.00253*w,.006,.00253*d),white,R)
    detail.stem(mapxy(919,-732,.01),mapxy(919,-732,.019),.021,.021,red,12)
    for j in range(224):
        x,y = rng.uniform(922.14,926.014),rng.uniform(-736.491,-733.542)
        if site.hit(x,y)[1] not in (5,6):
            continue
        p = Vector((x,y,z(x,y)-.013))
        for i in range(8):
            a = rng.uniform(0,tau)
            b = Vector((cos(a)*.136,sin(a)*.136,rng.uniform(.19,.413)))
            t = Vector((-b.y,b.x,0))*.141
            land.add([p,p+b*.61-t,p+b,p+b*.61+t],[(0,1,2),(0,2,3)],rng.choice(grass))
    put('Timber gateway',gate,.006)
    put('Acadia Park monument',blockwork,.004)
    put('Lattice and wayfinding',detail)
    if land.f:
        put('Entrance grass',land)

    curb,marks,lighting = Form(),Form(),Form()
    upper = ((930.17,-699.22),(930.18,-693.09),(930.,-691.82),(928.8,-688.95),
             (927.63,-687.59),(925.53,-685.68),(924.28,-684.97),(922.74,-684.74),(837.,-684.82))
    lower = ((930.34,-966.12),(930.34,-961.24),(928.73,-959.21),(928.75,-936.25),
             (930.52,-933.53),(930.55,-910.03),(928.65,-906.76),(928.67,-889.34),
             (930.44,-885.6),(930.34,-868.15),(928.58,-865.4),(928.55,-815.84),
             (930.07,-813.07),(930.21,-776.53),(928.35,-773.32),(928.38,-743.34),
             (930.07,-741.01),(930.05,-733.85),(929.01,-730.66),(928.1,-729.2),
             (926.97,-728.1),(925.77,-727.3),(924.7,-726.76),(922.6,-726.),(920.46,-725.78))
    corner = ((921.44,-719.81),(923.75,-719.02),(925.84,-717.87),(927.2,-716.38),
              (928.04,-715.),(928.18,-702.33),(930.17,-699.22))
    east = ((937.82,-691.74),(937.66,-694.14),(937.73,-765.35),(939.72,-768.82),
            (939.55,-795.09),(937.88,-798.05),(938.01,-804.83),(938.59,-806.94),
            (940.69,-810.18),(943.47,-811.97),(946.4,-813.04))
    beyond = ((946.81,-821.4),(942.8,-822.41),(939.9,-824.24),(938.45,-826.82),
              (937.87,-829.25),(937.93,-836.41),(939.84,-839.37),(939.76,-867.34),
              (937.93,-870.17),(937.98,-877.38),(939.76,-880.21),(939.9,-907.15),
              (937.96,-910.52),(937.96,-916.88),(939.86,-919.97),(939.92,-947.34),
              (938.01,-951.12),(938.2,-957.81),(939.84,-959.97),(939.86,-971.98))
    for path in (lower,corner,upper,east,beyond):
        for a,b in site.spans(path,1.456):
            p = (a+b)*.5
            dip = abs(p.y+690.54)<1.53 or abs(p.x-927.15)<1.31 or abs(p.y+781.23)<1.85
            site.strip(curb,a,b,.159,0.,cast,.019 if dip else .068,.113,.007)
            site.strip(curb,a,b,0.,-.283,grey[2],.006)
    for path in (((927.139,-957.),(927.307,-818.),(927.072,-734.)),
                 ((927.081,-714.),(927.11,-691.818))):
        for a,b in site.spans(path,1.515):
            if site.hit(*((a+b)*.5))[1]==17:
                site.strip(curb,a,b,.713,-.713,rng.choice((cast,cast,grey[1])),.009,.0,.009)
    for x,y,s in ((927.093,-680.492,0),(934.228,-690.51,1)):
        d = Vector((1-s,s))
        n = Vector((-d.y,d.x))
        for i in range(7):
            p = Vector((x,y))+n*(i-3)*1.253
            for a,b in site.spans((p-d*1.342,p+d*1.342),.311):
                site.strip(marks,a,b,.314,-.314,rng.choice((white,white,wear)),.009)
    for path in (((925.05,-684.338),(925.05,-680.447)),((931.36,-673.863),(935.67,-673.866)),
                 ((933.91,-692.638),(937.52,-692.632)),((942.849,-680.619),(942.838,-676.587))):
        for a,b in site.spans(path,.431):
            site.strip(marks,a,b,.238,-.238,white,.009)
    for a,b in site.spans(((933.882,-692.726),(933.814,-714.54)),.44):
        site.strip(marks,a,b,.048,-.048,paint,.008)
    # Parking stripes end at the driveway flare. The bays on the south
    # side are interrupted by islands in UBC parking polygon 203.
    for lo,hi,n,y,s in ((839.,914.53,29,-714.79,-1),(847.21,856.59,4,-732.17,1),
                        (898.21,912.97,6,-732.106,1)):
        for i in range(n+1):
            x = lo+i*(hi-lo)/n
            for a,b in site.spans(((x,y),(x+.015,y+5.029*s)),.291):
                if rng.random()>.089:
                    site.strip(marks,a,b,.043,-.041,wear,.008)
    for x,y,a in ((923.442,-686.421,-pi*.5),(929.498,-674.137,pi),
                  (939.448,-692.557,0.),(923.516,-728.377,-pi*.5)):
        h = z(x,y)
        M = Matrix.Rotation(a,3,'Z')
        p = Vector((x,y,h+2.165))
        lighting.stem((x,y,h-.038),(x,y,h+2.394),.038,.034,metal,11)
        for d,w,k in ((.031,.373,metal),(.039,.366,white),(.045,.348,red)):
            lighting.add([p+M@Vector((w*cos(j*pi/4+pi/8),-d,w*sin(j*pi/4+pi/8))) for j in range(8)],
                         [tuple(range(8))],k)
        site.letters('STOP',p+M@Vector((0,-.052,0)),.555,a,white)
        block('Octagon',(x,y,h+1.148),(.093,.093,2.296))
    for x,y in ((922.433,-685.822),(939.271,-691.301)):
        h = z(x,y)
        for a,b,r,R0 in ((-.074,.19,.171,.129),(.19,1.39,.119,.104),(1.39,5.271,.104,.066)):
            lighting.stem((x,y,h+a),(x,y,h+b),r,R0,graphite,15)
        lighting.stem((x,y,h+5.271),(x,y,h+5.431),.077,.257,graphite,17)
        lighting.stem((x,y,h+5.431),(x,y,h+5.766),.246,.173,white,17)
        lighting.stem((x,y,h+5.766),(x,y,h+5.912),.308,.041,graphite,17)
        block('Street lamp',(x,y,h+2.712),(.216,.211,5.431))
    x,y = 922.433,-685.822
    p = Vector((x,y+.624,z(x,y)+3.363))
    lighting.box(p,(.046,1.119,.211),white)
    site.letters('ACADIA RD',p+Vector((.027,0,0)),.923,pi*.5,black)
    put('Toronto and Acadia curb',curb)
    put('Crossing bars and parking stalls',marks)
    put('Stop plates and streetlights',lighting)
    return site.finish([
        ('AcadiaGate',(930.827,-726.194),(919.063,-732.682),1.891,26.),
        ('TorontoCrossing',(926.804,-689.928),(922.45,-684.806),1.171,21.8)])

"""West Hampstead court. Pending user testing.

Circular pool VWF10031 and planting panels 930 and 978 within hardscape 396.
"""
from math import cos,sin,tau
import bpy
import Garden_Materials as gm
from mathutils import Vector,Matrix
from LandscapeStudies_Acadia import SCANS,rail
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import EDGE,SLAB,UP,apron
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from LandscapeStudies_Theology import rose,hedge,BOX
from LandscapeStudies_Village import WATER,SPRAY
from Maquette import Form

MODULE="HamptonGardens"
VIEWS=("HamptonPool","HamptonTerrace")
CENTRE=Vector((696.432,-1613.106))
SURFACE=90.232
CREAM="Hampstead | Cap"
CLAY="Hampstead | Brick"
SEAT="Hampstead | Cranberry"
PLAZA=((688.187,-1602.698),(693.43,-1610.85),(692.81,-1612.20),(692.88,-1613.87),
       (689.17,-1617.63),(687.74,-1615.88),(687.54,-1615.04),(687.43,-1611.35),
       (685.33,-1611.42),(685.33,-1612.68),(686.17,-1612.64),(686.31,-1614.50),
       (686.6,-1615.56),(687.21,-1617.11),(688.08,-1618.5),(685.43,-1621.615),
       (685.46,-1624.72),(688.56,-1621.63),(691.36,-1619.01),(694.24,-1615.68),
       (695.01,-1615.86),(695.6,-1616.38),(696.63,-1617.84),(698.82,-1619.91),
       (699.38,-1622.05),(699.574,-1623.67),(700.677,-1623.715),(700.19,-1620.48),
       (699.78,-1619.26),(699.31,-1618.54),(697.83,-1617.35),(696.35,-1615.64),
       (697.78,-1615.06),(698.78,-1613.78),(699.37,-1613.39),(707.85,-1613.07),
       (707.76,-1611.65),(698.87,-1611.85),(697.33,-1610.19),(696.5,-1609.9),
       (695.08,-1609.75),(691.87,-1605.14),(689.93,-1602.128))
TINTS=((.674,.461,.473),(.567,.111,.227),(.781,.648,.471))


def pool(site):
    # A level lip on a variable-height base. Stagger vertical joints across
    # successive rings rather than intersecting square masonry corners.
    f=Form()
    def xy(t,r):return CENTRE+radial(t*tau).xy*r
    def arc(n,delta,inner,outer,lo,hi,mat):
        for i in range(n):
            ends=[(i+delta+x)/n for x in (.008,.992)]
            points=[Vector((*xy(t,r),h)) for h in (lo,hi)
                    for t,r in ((ends[0],inner),(ends[0],outer),(ends[1],outer),(ends[1],inner))]
            f.add(points,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    for k in range(8):
        z=SURFACE+.047-k*.118
        arc(42,.5*(k%2),1.624,1.803,z-.114,z,CLAY if k%3 else EDGE)
    arc(24,0.,1.589,1.858,SURFACE+.048,SURFACE+.145,CREAM)
    site.put("Raised pool coping",f,True)
    water=Form()
    centre=Vector((*CENTRE,SURFACE))
    for i in range(72):
        a,b=[Vector((*xy((i+j)/72,1.653),SURFACE)) for j in range(2)]
        water.add((centre,a,b),[(0,1,2)],WATER)
    for i in range(7):
        angle=i*2.399
        radius=.343+i*.154
        points=[centre+UP*.004+radial(angle+t*.047)*(radius+.005*cos(t*.633)) for t in range(13)]
        rail(water,points,.004,SPRAY,4)
    site.put("Reflecting water",water)


def borders(site):
    f=Form()
    g=Understory(930)
    r=g.rng
    for line in (((699.371,-1611.292),(707.23,-1611.14)),
                 ((699.535,-1613.934),(707.292,-1613.687)),
                 ((690.688,-1602.001),(695.484,-1609.189))):
        hedge(f,g,site.pt,line,.536,.491)
    for i in range(276):
        x,y=r.uniform(690.462,707.725),r.uniform(-1623.042,-1601.723)
        if site.hit(x,y)[1]!=6 or abs(y+1612.491)<1.978:continue
        if (Vector((x,y))-CENTRE).length<3.508:continue
        if y>-1609.712 and x<691.641-(y+1602.127)*.674:continue
        p=site.pt(x,y,-.027)
        if i%3==1:rose(g,p,r.uniform(.611,.846),TINTS[(i//3)%3])
        elif i%3==2:g.sedge(p,r.uniform(.238,.492),.141)
        else:
            for k in range(6):
                g.shoot(p,r.uniform(.39,.793),.403,(.036,.081,.018))
    site.put("Clipped margins",f)
    site.planting("Blush flowers",g)


def gazebo(site):
    # The second circular widening of path 396 gives the probable centre.
    # Keep the pedestrian diagonal through the posts open.
    f=Form()
    centre=Vector((686.60,-1598.52,91.107))
    front=Vector((.563,-.826,0.)).normalized()
    def corner(i):
        return Matrix.Rotation((i+.5)*tau/8,3,'Z')@front
    eave=centre+UP*2.127
    for i in range(8):
        d,v=corner(i),corner(i+1)
        a=eave+d*1.763
        b=eave+v*1.763
        rot=(b-a).to_track_quat('X','Z').to_matrix()
        foot=site.pt(*a.xy,-.19)
        f.box((a+foot)*.5,(.129,.129,a.z-foot.z),CREAM,rot)
        f.box((a+b)*.5,((b-a).length+.08,.168,.236),CREAM,rot)
        for j in (i+1,i-1):
            p=a-UP*.604
            q=a+(corner(j)-d).normalized()*.613
            f.box((p+q)*.5,((p-q).length,.098,.081),CREAM,(q-p).to_track_quat("X","Z").to_matrix())
        for k in range(10):
            radius=2.109-.203*k
            base=eave+UP*(.119+k*.081)
            top=base+UP*.089
            f.add((base+d*radius,base+v*radius,top+v*(radius-.22),top+d*(radius-.22)),
                  [(0,1,2,3)],EDGE)
            f.add((base+d*radius,base+v*radius,base+v*radius-UP*.027,base+d*radius-UP*.027),
                  [(0,1,2,3)],CREAM if k==0 else EDGE)
    f.stem(eave+UP*.875,eave+UP*1.124,.16,.031,CREAM,8)
    # Low slatted chair placed off the through line.
    right=UP.cross(front)
    q=site.pt(*(centre+right*.921).xy)
    rot=right.to_track_quat('X','Z').to_matrix()
    for side in (-1.,1.):
        for depth in (-1.,1.):
            base=q+right*.258*side+front*depth*.242
            f.box(base+UP*.171,(.047,.047,.474),SEAT,rot)
    for j in range(-3,4):
        base=q+right*j*.092+UP*.409
        f.box(base,(.085,.681,.047),SEAT,rot)
        f.box(base-front*.321+UP*.319,(.085,.042,.669-.014*abs(j)),SEAT,rot)
    site.put("Octagonal shelter",f,True)


def build(scene):
    site=Garden(scene,"338 | Hampton · West Hampstead court",MODULE,"Hampton court",
                "UBCV VWF10031, hardscape 396 and routes 45, 346–348, 351–352.")
    gm.materials[BOX]=bpy.data.materials[BOX]
    gm.meters[BOX]=1.
    gm.basic(CREAM,(.549,.516,.442),.817,.0,CREAM)
    gm.basic(CLAY,(.243,.127,.086),.855,.0,CLAY)
    gm.basic(SEAT,(.391,.031,.014),.542,.0,SEAT)
    paving=apron(PLAZA,site.pt)
    paving.m=[CLAY if m==SLAB else m for m in paving.m]
    site.put("Garden landing",paving)
    pool(site)
    borders(site)
    gazebo(site)
    site.view(VIEWS[0],(703.173,-1612.425),(696.465,-1613.181,.427),26.358)
    site.view(VIEWS[1],(691.681,-1607.193),(686.614,-1598.611,1.421),27.219)
    return dict(cameras=list(VIEWS),water="VWF10031",hardscape=396)

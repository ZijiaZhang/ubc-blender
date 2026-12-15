"""Khorana Park beside Binning Road. Pending user testing."""
from math import sin,cos,tau
from mathutils import Vector
import bpy
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,park_bench,CEDAR,rail
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,ZINC,ALLOY,SLAB,EDGE
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Lower import trail
from LandscapeStudies_Nest import radial
from LandscapeStudies_Nobel import ground
from LandscapeStudies_Smith import swings,ENAMEL,RUBBER
from Maquette import Form


MODULE="BinningGardens"
VIEWS=("BinningPark","BinningTrees")
PLAY=((751.15,-1921.17),(752.2,-1918.85),(752.59,-1916.34),(750.83,-1905.50),
      (749.37,-1902.59),(746.38,-1899.89),(744.33,-1899.30),(742.02,-1899.24),
      (739.90,-1899.85),(737.26,-1901.11),(734.16,-1903.97),(732.71,-1904.24),
      (731.06,-1905.23),(728.55,-1908.09),(727.24,-1911.13))
NORTH=((731.87,-1899.64),(734.23,-1896.89),(736.09,-1893.96),
       (737.64,-1889.93),(738.01,-1888.17))
WEST=((725.88,-1906.26),(727.81,-1903.77),(731.87,-1899.64))
FLOOR="Khorana | Rubber granules"
ROOF="Khorana | Ochre"
WALL="Khorana | Red"


def picnic(site,x,y,angle):
    f=Form()
    p=site.pt(x,y)
    v=radial(angle)
    w=UP.cross(v)
    rot=v.to_track_quat("X","Z").to_matrix()
    for k in (-1.,1.):
        u=p+v*(k*.657)
        for j in (-1.,1.):
            foot=u+w*(j*.721)
            f.stem(site.pt(*foot.xy,-.154),u+w*j*.192+UP*.699,.039,.039,ZINC,8)
        f.box(u+UP*.353,(.082,1.856,.068),ZINC,rot)
        f.box(u+UP*.666,(.082,.813,.058),ZINC,rot)
    for i in range(7):
        d=p+w*((i-3)*.117)+UP*.714
        f.box(d,(1.96,.11,.042),CEDAR,rot)
        for j in (-1.,1.):
            peg=d+v*(j*.657)+UP*.018
            f.stem(peg,peg+UP*.006,.008,.008,ALLOY,6)
    for k in (-1.,1.):
        for i in range(3):
            f.box(p+w*k*(.658+.115*i)+UP*.414,(1.96,.108,.061),CEDAR,rot)
    return f


def house(site,p):
    f=Form()
    for sign in (-1.,1.):
        for j in (-1.,1.):
            q=p+Vector((sign*.754,j*.627,.0))
            f.stem(site.pt(*q.xy,-.194),q+UP*1.421,.067,.064,ENAMEL,12)
            f.stem(q+UP*1.333,p+Vector((0.,j*.627,1.884)),.047,.047,ALLOY,8)
        # Leave a serving hatch in each side panel and open both ends.
        for j in range(9):
            q=p+Vector((sign*.73,(j-4)*.128,.0))
            f.box(q+UP*.342,(.036,.124,.622),WALL)
        f.box(p+Vector((sign*.73,0.,.679)),(.284,1.268,.064),CEDAR)
        f.box(p+Vector((sign*.73,0.,1.258)),(.044,1.146,.137),WALL)
        start=p+Vector((0.,0.,1.923))
        end=p+Vector((sign*.901,0.,1.278))
        for j in range(12):
            q=(start+end)*.5+Vector((0.,(j-5.5)*.139,0.))
            f.box(q,((end-start).length,.137,.048),ROOF,(end-start).to_track_quat("X","Z").to_matrix())
    f.stem(p+Vector((0.,-.834,1.92)),p+Vector((0.,.834,1.92)),.052,.052,ENAMEL,9)
    return f


def cradle(site):
    x,y,a=745.548,-1913.371,-.397
    f=swings(site,x,y,a,2)
    axis=radial(a)
    side=UP.cross(axis)
    for i in range(2):
        p=site.pt(x,y,.489)+axis*(i*2.04-1.06)
        for z in (.17,.27):
            rail(f,[p+UP*z+axis*(.248*cos(j*tau/26))+side*(.181*sin(j*tau/26)) for j in range(27)],.028,RUBBER,7)
        for j in (-1.,1.):
            f.stem(p+axis*(.236*j)+UP*.074,p+axis*(.246*j)+UP*.261,.039,.041,RUBBER,8)
        f.stem(p-UP*.018,p+side*.167+UP*.257,.037,.032,RUBBER,8)
    return f


def build(scene):
    site=Garden(scene,"458 | Binning · Khorana Park",MODULE,"Khorana",
                "UBCV hardscape 852 and routes 2524, 4794. Equipment layout estimated.")
    for key in (ENAMEL,RUBBER):
        gm.materials[key]=bpy.data.materials[key]
        gm.meters[key]=1.
    gm.basic(FLOOR,(.075,.125,.119),.944,0.,FLOOR)
    gm.basic(ROOF,(.739,.379,.04),.568,0.,ROOF)
    gm.basic(WALL,(.459,.059,.023),.615,0.,WALL)
    site.put("Rubber surface",ground(site,(PLAY,),FLOOR,.024))
    site.put("Swings",cradle(site))
    site.put("Play house",house(site,site.pt(736.272,-1908.512)))
    for i,(x,y,yaw) in enumerate(((736.799,-1900.252,-.583),(740.572,-1898.265,-.232))):
        site.put("Table "+str(i+1),picnic(site,x,y,yaw),True)
    for i,path in enumerate((NORTH,WEST)):
        site.put("McCrae "+str(i+1),trail(site,path,2.193,SLAB,EDGE))
    borders=Understory(13536)
    r=borders.rng
    # Follow the planted margin beyond the rubber surface and preserve the lawn.
    for x,y,w,h in ((737.5,-1893.4,3.7,3.3),(752.5,-1898.46,3.06,4.22),
                    (747.24,-1925.68,4.63,2.4),(725.511,-1903.77,1.9,3.3)):
        for j in range(216):
            q=radial(j*2.399)*r.random()**.5
            pt=site.pt(x+q.x*w,y+q.y*h,-.03)
            if site.hit(*pt.xy)[1]!=6:continue
            if j%3:borders.sedge(pt,r.uniform(.201,.374),.14)
            else:
                for k in range(4):
                    borders.shoot(pt,r.uniform(.326,.733),.289,r.choice(((.036,.078,.026),(.064,.139,.044))))
    site.planting("Walk perimeter",borders)
    site.view(VIEWS[0],(728.217,-1903.385),(737.76,-1909.026,.997),27.19)
    site.view(VIEWS[1],(734.294,-1896.825),(741.131,-1902.105,.739),24.48)
    return dict(cameras=list(VIEWS),hardscape=852,routes=[2524,4794])

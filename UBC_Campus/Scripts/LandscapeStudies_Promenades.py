"""Jim Taylor Park climbing frames, Old Barn pool and fountain. Pending user testing."""
from math import tau,pi,cos,sin
from mathutils import Vector
import bpy
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,CEDAR,rail,park_bench
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,EDGE,ZINC,ALLOY
from LandscapeStudies_Cypress import spray
from LandscapeStudies_Nest import radial
from LandscapeStudies_Nobel import ground
from LandscapeStudies_Pathways import FLASH
from LandscapeStudies_Village import WATER
from LandscapeStudies_Wordsworth import water_assets
from LandscapeStudies_Engineering import Understory
from Maquette import Form


MODULE="TaylorGardens"
VIEWS=("TaylorWalk","TaylorPark")
PLAY=((-54.38,-999.54),(-51.88,-999.26),(-49.18,-998.06),(-47.7,-996.57),(-46.98,-994.32),
      (-47.62,-992.05),(-49.05,-990.5),(-51.7,-989.21),(-54.19,-988.84),(-56.7,-989.12),
      (-59.39,-990.31),(-60.87,-991.81),(-61.6,-994.06),(-60.95,-996.33),(-59.52,-997.88),
      (-56.88,-999.17))
BASINS=(((-81.18,-1035.44),(-83.53,-1035.47),(-83.49,-1038.07),(-81.14,-1038.03)),((-82.67,-996.57),(-82.55,-1001.57),(-76.87,-1001.44),(-77,-996.44)))
COLOUR={
    "Taylor | Leaf green":(.024,.233,.085),
    "Taylor | Waxed rope":(.055,.043,.029),
    "Taylor | Lake blue":(.014,.082,.315),
    "Taylor | Sun":(.763,.409,.023),
    "Taylor | Red":(.617,.033,.014)}
GREEN,ROPE,BLUE,YELLOW,RED=COLOUR
CHIP="Garden | Earth"


def play_materials(new=False):
    gm.materials[CHIP]=bpy.data.materials[CHIP]
    gm.meters[CHIP]=1.43
    for name,rgb in COLOUR.items():
        # Blender discards unused colours when the previous edition closes.
        if new or name not in bpy.data.materials:gm.basic(name,rgb,.436,.066,name)
        else:
            gm.materials[name]=bpy.data.materials[name]
            gm.meters[name]=1.


def spillway(site,start):
    """Swept, double-sided slide with a rolled rim and covered launch."""
    f=Form()
    c=start+Vector((0.,1.011,0.))
    points=[]
    faces=[]
    section=((- .431,.261),(-.427,.312),(-.363,.294),(-.267,.047),
             (-.218,.016),(0.,0.),(.218,.016),(.267,.047),(.363,.294),
             (.427,.312),(.431,.261),(.327,-.011),(0.,-.053),(-.327,-.011))
    n=len(section)
    for i in range(69):
        t=i/68.
        u=radial(-pi*.5+t*1.55*pi)
        p=c+u*1.011-UP*(1.416*(.5-.5*cos(pi*t)))
        points.extend(p+u*x+UP*z for x,z in section)
        if not i:continue
        k=i*n
        faces.extend((k+j-n,k+j,k+(j+1)%n,k+(j+1)%n-n) for j in range(n))
    faces.extend((tuple(range(n)),tuple(reversed(range(n*68,n*69)))))
    f.add(points,faces,GREEN)
    f.stem(site.pt(*c.xy,-.142),c+UP*.317,.078,.077,ZINC,10)
    hood=[]
    for k in range(15):
        a=pi*k/14
        p=start+Vector((0.,.441*cos(a),.223+.683*sin(a)))
        q=p+Vector((.453,.036,-.038))
        hood.append(p)
        if k:f.add((prev,p,q,last),[(0,1,2,3),(3,2,1,0)],GREEN)
        prev,last=p,q
    rail(f,hood,.033,GREEN,8)
    return f


def frame(site):
    f=Form()
    p=site.pt(-56.242,-995.426,1.762)
    for i in range(13):
        f.box(p+Vector(((i-6)*.121,.0,-.038)),(.114,1.536,.079),CEDAR)
    for sign in (-1.,1.):
        for side in (-1.,1.):
            q=p+Vector((sign*.736,side*.739,0.))
            base=site.pt(*q.xy,-.153)
            top=q+UP*1.011
            f.box((base+top)*.5,(.153,.156,top.z-base.z),CEDAR)
            f.stem(top,top+UP*.018,.106,.102,GREEN,8)
        f.box(p+Vector((0.,sign*.738,.88)),(1.428,.106,.136),CEDAR)
        if sign>0:
            for j in range(10):f.box(p+Vector(((j-4.5)*.131,.728,.384)),(.076,.071,.808),CEDAR)
    # The southwest net is anchored across the base of the ramp.
    def net(a,t):
        u=p+Vector((a,-.737,.0))
        q=site.pt(p.x+a*1.21,p.y-2.09,.081)
        return u.lerp(q,t)-UP*(.145*sin(pi*t))
    for j in range(8):
        rail(f,[net((j-3.5)*.171,k/11.) for k in range(12)],.014,ROPE,6)
    for j in range(11):
        rail(f,[net(-.59,j/10.),net(.59,j/10.)],.015,ROPE,6)
    centre=site.pt(p.x-1.117,p.y+.139)
    f.stem(centre-UP*.093,centre+UP*2.619,.049,.049,GREEN,9)
    rail(f,[centre+UP*(j*.013)+radial(j*5.5*tau/148)*.274 for j in range(149)],.024,GREEN,8)
    site.put("Wooden platform and cargo net",f)
    site.put("Green spiral",spillway(site,p+Vector((.758,.0,.0))))
    bars=Form()
    for sign in (-1.,1.):
        a=site.pt(-52.416,-995.27+sign*.419,2.168)
        b=site.pt(-49.535,-995.27+sign*.419,2.168)
        for q in (a,b):
            bars.box(q-UP*1.135,(.143,.143,2.512),CEDAR)
        bars.stem(a,b,.041,.041,GREEN,9)
        if sign>0:
            for i in range(10):
                q=a.lerp(b,i/9.)
                bars.stem(q,q-Vector((0.,.841,.0)),.017,.017,GREEN,7)
            bars.box(a+Vector((-.057,-.418,-1.731)),(.398,.934,.117),CEDAR)
    site.put("Overhead bars",bars)


def basin(site,label,outline,height):
    wall,wet=Form(),Form()
    points=[Vector((*u,height)) for u in outline]
    wet.add(points,[(0,1,2),(0,2,3)],WATER)
    for a,b in zip(points,points[1:]+points[:1]):
        n=round((b-a).length/.63)
        for j in range(n):
            c=a.lerp(b,(j+.5)/n)
            rot=(b-a).to_track_quat("X","Z").to_matrix()
            wall.box(c-UP*.314,((b-a).length/n-.004,.168,.774),EDGE,rot)
            wall.box(c+UP*.073,((b-a).length/n-.006,.21,.058),ALLOY,rot)
    origin=sum(points,Vector((0.,0.,0.)))*.25+UP*.009
    spray(wet,origin,Understory(10076+len(label)).rng)
    site.put(label+" coping",wall,True)
    site.put(label+" jets",wet)


def build(scene):
    site=Garden(scene,"528 | Promenades · Jim Taylor Park",MODULE,"Taylor",
                "UBCV 840 and VWF10076, VWF10077. Jim Taylor Park play survey.")
    play_materials(True)
    water_assets()
    site.put("Chipped bark",ground(site,(PLAY,),CHIP,.033))
    frame(site)
    basin(site,"Terrace",BASINS[0],91.451)
    basin(site,"North",BASINS[1],91.592)
    site.view(VIEWS[0],(-74.428,-1003.934),(-79.688,-999.017,.45),23.82)
    site.view(VIEWS[1],(-52.412,-988.496),(-54.34,-995.111,1.586),23.457)
    return dict(cameras=list(VIEWS),hardscape=840,water=["VWF10076","VWF10077"])

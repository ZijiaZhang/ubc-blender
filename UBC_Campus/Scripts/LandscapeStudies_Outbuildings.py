"""UBC Mundell Park. Play structure beside the lawn. Pending user testing."""
from math import pi,sin,cos,ceil
from mathutils import Vector,Matrix
from LandscapeStudies_Acadia import SCANS,IRON,rail
import Garden_Materials as gm
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,EDGE,ZINC,ALLOY
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nobel import ground
from LandscapeStudies_Promenades import play_materials,CHIP,GREEN
from Maquette import Form


MODULE="MundellPlay"
VIEWS=("MundellClimb","MundellPath")
MINT="Mundell | Pale green polymer"
GROUNDS=((297.56,-2078.21),(291.85,-2078.81),(290.37,-2079.4),(288.68,-2080.68),
         (287.21,-2084.07),(287.27,-2085.76),(287.54,-2087.77),(289.61,-2090.73),
         (291.52,-2091.51),(293.69,-2091.98),(298.77,-2091.91))


def borders(site):
    f=Form()
    g=Understory(838)
    r=g.rng
    for a,b in zip(GROUNDS[:-1],GROUNDS[1:]):
        a,b=Vector(a),Vector(b)
        d=(b-a).to_3d()
        rot=d.to_track_quat('X','Z').to_matrix()
        n=ceil(d.length/.895)
        # A low planting curb on the three sides away from the path.
        exterior=d.normalized().cross(UP).xy
        for i in range(n):
            u=a.lerp(b,(i+.5)/n)
            p=site.pt(*u)
            f.box(p-UP*.041,(d.length/n-.006,.151,.247),EDGE,rot)
            for j in range(2):
                u1=a.lerp(b,(i+.15+.61*j)/n)
                for offset in (.317,.739,1.207):
                    q=site.pt(*(u1+exterior*(offset+r.uniform(-.077,.077))),-.026)
                    if site.hit(*q.xy)[1]!=6:continue
                    if offset<.5:g.sedge(q,r.uniform(.155,.399),r.random()<.247)
                    else:
                        for _ in range(3):
                            g.shoot(q,r.uniform(.338,.573),.285,
                                    r.choice(((.036,.091,.024),(.025,.094,.064),(.074,.122,.051))))
    site.put("Planting curb",f)
    site.planting("Low perimeter",g)


def bridge(f,a,b,width,hump,mat):
    """Segmented polymer climbing panel, following a raised cosine profile."""
    along=(b-a).xy.to_3d().normalized()
    across=UP.cross(along)
    def point(t,w):
        return a.lerp(b,t)+UP*(hump*sin(pi*t))+across*w
    for i in range(23):
        u,v=point(i/23.,0.),point((i+1)/23.,0.)
        d=(v-u).normalized()
        m=Matrix((d,across,d.cross(across))).transposed()
        f.box((u+v)*.5,((v-u).length+.006,width,.085),mat,m)
        if i%3==1:
            for sign in (-1.,1.):
                p=(u+v)*.5+across*sign*(width*.214+(.038 if i%2 else -.045))
                n=d.cross(across)
                f.stem(p+n*.035,p+n*.076,.075,.048,mat,9)
    for side in (-width*.493,width*.493):
        rail(f,[point(j/23.,side) for j in range(24)],.057,mat,8)


def entry(f,site,p,front):
    # Stair run between the powder coated rails. The opposite side has an arch ladder.
    side=UP.cross(front)
    rot=Matrix((front,side,UP)).transposed()
    start=p+side*.776
    landing=site.pt(*(start+side*1.564).xy,.053)
    for j in range(7):
        f.box(start.lerp(landing,j/7.)+side*.111-UP*.042,(.693,.234,.077),IRON,rot)
    for sign in (-1.,1.):
        u=front*sign*.35
        a,b=start+u,landing+u
        f.stem(a-UP*.053,b-UP*.137,.039,.037,ALLOY,8)
        rail(f,[b-UP*.106,b+UP*.708,a+UP*.709,a],.029,ZINC)
    def arch(t,transverse):
        top=p+side*transverse-front*.771
        bottom=site.pt(*(top-front*1.441).xy,-.13)
        return top.lerp(bottom,t)-front*(.321*sin(t*pi))+UP*(.41*sin(t*pi))
    for u in (-.339,.339):rail(f,[arch(t/20.,u) for t in range(21)],.036,ZINC,10)
    for i in range(1,8):f.stem(arch(i/8.,-.34),arch(i/8.,.34),.022,.022,ALLOY,10)

def runout(f,site,p,offset):
    # Parallel tapered shells, rolling out to a shallow curve towards the lawn.
    section=((- .367,.249),(-.338,.268),(-.294,.236),(-.232,.039),(-.195,.016),
             (0.,.0),(.195,.016),(.232,.039),(.294,.236),(.338,.268),(.367,.249),
             (.297,.014),(.24,-.042),(.0,-.053),(-.24,-.042),(-.297,.014))
    n=len(section)
    count=37
    def position(t,w,z):
        yaw=.631*t
        r=4.42+offset+w
        return p+Vector((r*sin(yaw),r*cos(yaw)-4.42,z))
    end=position(1.,0.,.0)
    dz=site.pt(*end.xy,.304).z-p.z
    coords,faces=[],[]
    for i in range(count+1):
        t=i/count
        drop=dz*(.5-.5*cos(pi*t))
        coords.extend(position(t,w,z+drop) for w,z in section)
        if i:
            j=n*i
            faces.extend((j+k-n,j+k,j+(k+1)%n,j+(k+1)%n-n) for k in range(n))
    faces.extend((tuple(range(n)),tuple(reversed(range(n*count,n*(count+1))))))
    f.add(coords,faces,MINT)
    for w in (-.178,.178):
        base=position(.913,w,dz)
        f.stem(site.pt(*base.xy,-.109),base+UP*.008,.034,.031,IRON,8)


def platforms(site):
    east=Vector((1.,0.,0.))
    north=Vector((0.,1.,0.))
    high=site.pt(290.768,-2082.194,1.355)
    low=site.pt(291.832,-2087.235,1.156)
    steel,panel=Form(),Form()
    for k,p in enumerate((high,low)):
        steel.box(p-UP*.039,(1.542,1.547,.08),IRON)
        for sign in (-1.,1.):
            for side in (-1.,1.):
                q=p+Vector((side*.743,sign*.746,0.))
                base=site.pt(*q.xy,-.132)
                steel.stem(base,q+UP*.853,.046,.043,IRON,12)
                steel.stem(q+UP*.85,q+UP*.888,.051,.046,MINT,12)
            if k:
                q=p+east*sign*.742
                steel.stem(q-north*.745+UP*.809,q+north*.743+UP*.809,.031,.031,IRON,9)
                for j in range(13):
                    if sign>0 and 2<j<10:continue
                    foot=q+north*(j-6)*.108
                    steel.stem(foot,foot+UP*.809,.015,.015,ALLOY,7)
        if k:
            pole=p+east*1.048
            rail(steel,[site.pt(*pole.xy,-.097),pole+UP*.811,p+east*.74+UP*.811],.036,ZINC,10)
        else:
            for sign in (-1.,1.):
                runout(panel,site,p+east*.741,sign*.373)
                rail(steel,[p+north*sign*.744+east*u+UP*z for u,z in
                    ((.746,.826),(.45,.873),(.288,.759),(.249,.218))],.031,MINT,9)
    entry(steel,site,high,east)
    bridge(panel,high-north*.753,low+north*.753,1.126,.354,MINT)
    toe=site.pt(low.x,low.y-2.402,.076)
    bridge(panel,low-north*.754,toe,1.126,.297,MINT)
    for p in (high-north*.754,low+north*.754,low-north*.754):
        rail(steel,[p+east*(.708*cos(pi*i/18))+UP*(.218+.668*sin(pi*i/18))
                    for i in range(19)],.034,GREEN,8)
    site.put("Platforms ladder stairs and sliding pole",steel,True)
    site.put("Twin slides and raised climbing panels",panel,True)


def build(scene):
    site=Garden(scene,"578 | Outbuildings · Mundell Park",MODULE,"Mundell Play",
                "UBCV hardscape 838 and planting 144. October 2026 photographic record.")
    play_materials()
    gm.basic(MINT,(.239,.479,.087),.373,.037,MINT)
    site.put("Wood chips",ground(site,(GROUNDS,),CHIP,.036))
    borders(site)
    platforms(site)
    site.view(VIEWS[0],(299.326,-2083.022),(292.931,-2084.532,1.008),24.72)
    site.view(VIEWS[1],(299.943,-2089.543),(292.987,-2085.513,.956),25.91)
    return dict(cameras=list(VIEWS),hardscape=838,bed=144,approach=3112)

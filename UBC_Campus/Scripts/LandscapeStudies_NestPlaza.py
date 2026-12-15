"""Southern Nest and Alumni Centre approaches. UBCV landscape_soft in Garden metres."""
from math import sin,cos,tau,ceil
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS
from LandscapeStudies_College import inside
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,ALLOY,EDGE,ZINC
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk,leaf
from Maquette import Form

MODULE="NestPlanting"
VIEWS=("NestGarden","AlumniGarden")
BEDS={
    2639:((199.791,-285.492),(207.107,-283.038),(194.545,-279.079),(194.537,-283.790)),
    2635:((207.203,-289.924),(208.099,-287.992),(199.41,-287.96),(191.769,-286.7),
          (188.43,-285.851),(187.753,-288.346),(173.583,-284.337),(173.238,-285.741),
          (189.193,-289.994),(192.320,-288.315),(195.075,-287.664),(197.651,-287.957),
          (205.934,-290.269)),
    2613:((180.67,-310.4),(173.583,-294.664),(158.76,-290.84),(155.91,-293.55),
          (156.41,-294.94),(167.97,-307.23)),
    2616:((182.72,-300.76),(183.562,-297.602),(176.1,-295.417),(180.544,-305.497),
          (182.81,-305.42),(182.49,-303.52))}
# Preserve the large central elm 5301 and the small cherry 5431.
ROOTS=((198.032,-282.386,.728),(180.316,-299.425,.372))
DARK=((.019,.054,.016),(.025,.074,.021),(.034,.086,.014),(.038,.086,.026))
LIGHT=((.064,.119,.018),(.084,.143,.021),(.103,.156,.028),(.109,.174,.037))


def twig(g,base,height,bright):
    """Long recumbent outer branch with paired elliptical leaves and a lighter tip."""
    r=g.rng
    a=tau*r.random()
    along=radial(a)
    side=UP.cross(along)
    p=base+UP*(height*.64)+along*.054
    q=base+UP*height+along*r.uniform(.143,.236)
    end=q+along*.159+side*r.uniform(-.072,.072)+UP*r.uniform(-.091,.052)
    stem=(.088,.049,.014)
    stalk(g,base,p,.011,stem)
    stalk(g,p,q,.006,stem)
    stalk(g,q,end,.004,stem)
    for j in range(8):
        node=p.lerp(q,(j+.33)/4.) if j<4 else q.lerp(end,(j-3.67)/4.)
        for sign in (-1.,1.):
            d=radial(a+sign*r.uniform(.65,1.42))
            length=r.uniform(.063,.119)*(1.0-.027*j)
            v=d*length+UP*r.uniform(-.021,.046)
            middle=node+v*.51+UP*.011
            s=(UP.cross(d)+UP*r.uniform(-.54,.54))*length*r.uniform(.185,.281)
            lip=middle+UP*.008
            tint=r.choice(LIGHT if (j>=6 and bright) else DARK)
            g.part([node,lip-s,middle,lip+s,node+v],
                   [(0,1,2),(2,1,4),(0,2,3),(2,4,3)],tint,
                   [.46,.914,.739,1.163,1.201])


def planting(site,key):
    poly=BEDS[key]
    g=Understory(616000+key)
    r=g.rng
    xs,ys=zip(*poly)
    # The raised bridge crosses two narrow retaining strips. Preserve the
    # daylight at the centre and expose the base of the existing directory.
    spacing=.307 if key==2613 else .237
    y=min(ys)+.122
    while y<max(ys):
        x=max(min(xs),165.)+r.uniform(0.,spacing)
        while x<max(xs):
            a,b=x+r.uniform(-.069,.069),y+r.uniform(-.074,.074)
            x+=spacing
            if key==2635 and (a<175.21 or 192.88<a<201.71):continue
            if not all(inside(poly,a+u,b+v) for u,v in ((-.16,0.),(.16,0.),(0.,-.16),(0.,.16))):continue
            if any((a-u)**2+(b-v)**2<radius**2 for u,v,radius in ROOTS):continue
            z,m,n=site.hit(a,b)
            if m!=6 or n<.721:continue
            root=Vector((a,b,z-.022))
            bright=key==2635 or sin(a*2.3)+cos(b*1.32)+r.uniform(-1.,1.)>.55
            height=(.47 if key==2639 else .338 if key==2635 else .426)
            height+=.046*sin(a*2.8+b*.74)+.041*cos(b*3.85)+r.uniform(-.05,.065)
            twig(g,root,height,bright)
            if key==2635 and 186.35<a<191.45:
                # Larger lime leaves clustered on the inside of the road turn.
                for j in range(3):
                    end=root+UP*(height+r.uniform(.037,.222))+radial(j*2.4)*.156
                    stalk(g,root,end,.01,(.103,.114,.022))
                    for k in range(5):
                        leaf(g,root.lerp(end,.47+.123*k),radial(k*2.4+j*1.58),
                             r.uniform(-.074,.045),r.uniform(.134,.218),.121,r.choice(LIGHT))
            elif r.random()<.37:
                g.shoot(root,height*.86,.188,r.choice(DARK))
        y+=spacing
    site.planting("Evergreen verge "+str(key),g)


def curb(site):
    path=((189.193,-289.994),(192.32,-288.315),(195.075,-287.664),
          (197.651,-287.957),(205.934,-290.269),(207.203,-289.924),(207.696,-289.253))
    f=Form()
    for a,b in zip(path,path[1:]):
        a,b=Vector(a),Vector(b)
        d=(b-a).normalized()
        w=Vector((-d.y,d.x))
        n=ceil((b-a).length/.451)
        for j in range(n):
            ends=[]
            for pt in (a.lerp(b,j/n)+d*.0015,a.lerp(b,(j+1)/n)-d*.0015):
                p=site.pt(*pt)
                ends.extend([p+Vector((w.x*u,w.y*u,h)) for u,h in
                             ((-.018,-.089),(-.018,.094),(.005,.119),(.119,.119),(.132,-.066))])
            f.add(ends,[(i,i+1,i+6,i+5) for i in range(4)]+[(0,4,3,2,1),(5,6,7,8,9)],EDGE)
    site.put("Roundabout curb",f)


def railing(site):
    # Trace the exposed southern edge of walk 692. The extant terrain supplies
    # the walking surface. Set the shoes slightly into the planted side.
    edge=((188.497,-285.954),(191.769,-286.794),(197.658,-287.948),(207.945,-288.084))
    f=Form()
    for a,b in zip(edge,edge[1:]):
        a,b=Vector(a),Vector(b)
        parts=ceil((b-a).length/1.72)
        for i in range(parts):
            p=site.pt(*a.lerp(b,i/parts))
            q=site.pt(*a.lerp(b,(i+1)/parts))
            for h,r,k in ((.042,.037,ZINC),(.151,.014,ALLOY),(1.018,.023,ALLOY)):
                f.stem(p+UP*h,q+UP*h,r,r,k,10)
            count=ceil((q-p).length/.117)
            for j in range(count):
                foot=p.lerp(q,j/count)
                if j:
                    f.stem(foot+UP*.149,foot+UP*1.018,.007,.007,ALLOY,6)
                else:
                    f.stem(foot-UP*.145,foot+UP*1.018,.021,.021,ALLOY)
                    f.stem(foot-UP*.026,foot+UP*.092,.051,.049,ZINC)
    f.stem(q-UP*.145,q+UP*1.018,.021,.021,ALLOY)
    site.put("Silver garden rail",f,True)


def build(scene):
    site=Garden(scene,"616 | University Commons · Nest plaza gardens",MODULE,"Nest plaza",
                "UBCV 2613, 2616, 2635, 2639 and hardscape 692. UBC Studios July 2019 and June 2022.")
    for key in BEDS:planting(site,key)
    curb(site)
    railing(site)
    site.view(VIEWS[0],(200.92,-294.16),(198.027,-282.832,.877),27.73)
    site.view(VIEWS[1],(175.842,-295.232),(176.015,-285.822,.621),24.12)
    return dict(cameras=list(VIEWS),beds=list(BEDS))

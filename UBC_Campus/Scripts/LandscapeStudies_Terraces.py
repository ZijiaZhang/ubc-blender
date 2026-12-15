"""Hawthorn Park and Eagles Park play terraces. Pending user testing."""
from math import sin,cos,tau,pi
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,rail,park_bench,slide,IRON
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,ZINC,ALLOY,EDGE
from LandscapeStudies_Nest import radial
from LandscapeStudies_Nobel import ground
from LandscapeStudies_Promenades import play_materials,GREEN,YELLOW,BLUE,RED,CHIP
from Maquette import Form


MODULE="HawthornGardens"
VIEWS=("HawthornPark","EaglesPlay")
EAST=((-136.39,-1097.3),(-138.69,-1101.65),(-140.14,-1103.53),(-142.05,-1105.19),(-142.44,-1105.99),
      (-142.5,-1108.17),(-141.3,-1110.95),(-139.31,-1111.93),(-137.79,-1112.19),(-134.82,-1111.65),
      (-133.1,-1110.26),(-131.39,-1107.47),(-130.94,-1105.22),(-131.07,-1103.11),(-132.67,-1099.74))
WEST=((-162.27,-1114.02),(-156.7,-1109.31),(-156.18,-1108.25),(-155.85,-1105.33),(-156.13,-1102.69),
      (-156.99,-1101.04),(-159.32,-1098.67),(-160.94,-1097.75),(-162,-1097.68),(-163.39,-1098.08),
      (-165.17,-1099.51),(-166.25,-1102.03),(-166.48,-1103.78),(-165.99,-1109.14),(-165.43,-1110.96),
      (-164.76,-1112.15))
EAGLE=((10.49,-1100.54),(9.07,-1100.07),(7.21,-1100.22),(5.87,-1100.9),(4.66,-1102.32),
      (4.16,-1104.12),(4.34,-1105.6),(5.26,-1107.22),(6.44,-1108.15),(7.87,-1108.61),
      (9.73,-1108.46),(11.35,-1107.54),(12.27,-1106.36),(12.73,-1104.94),(12.59,-1103.08),
      (11.91,-1101.75))


def spring(f,p):
    f.stem(p-UP*.096,p+UP*.057,.139,.129,IRON,12)
    rail(f,[p+UP*(.054+.298*i/81)+radial(tau*i/14)*.095 for i in range(82)],.019,IRON,7)


def rider(site,x,y,a):
    p=site.pt(x,y)
    f=Form()
    d=radial(a)
    w=UP.cross(d)
    rot=d.to_track_quat('X','Z').to_matrix()
    spring(f,p)
    f.box(p+UP*.386,(.742,.273,.08),BLUE,rot)
    f.box(p+UP*.552+d*.254,(.169,.217,.289),RED,rot)
    for sign in (-1.,1.):
        q=p+w*sign*.155+UP*.411
        f.stem(q-d*.286,q+d*.266+UP*.038,.101,.137,RED,16)
    for h in (.243,.699):
        t=p+d*.252+UP*h
        f.stem(t-w*.237,t+w*.237,.022,.022,IRON,9)
        for sign in (-1.,1.):f.stem(t+w*sign*.137,t+w*sign*.249,.027,.027,YELLOW,8)
    return f


def low_deck(site):
    f=Form()
    origin=site.pt(8.894,-1105.239)
    f.stem(origin-UP*.11,origin+UP*2.137,.069,.055,BLUE,13)
    f.stem(origin+UP*.191,origin+UP*.256,1.073,1.073,IRON,36)
    for start in (.087,2.2,4.3):
        for j in range(18):
            angle=start+j*.073
            d=radial(angle)
            base=origin+d*1.079
            t=UP.cross(d).to_track_quat("X","Z").to_matrix()
            # Round openings in the red curved wall, built as short strips.
            opening=.169
            gap=max(0.,opening**2-((j-8.5)*.0788)**2)**.5
            for lo,hi in ((.249,.664-gap),(.664+gap,1.)) if gap else ((.249,1.),):
                f.box(base+UP*((lo+hi)/2),(.0794,.041,hi-lo),RED,t)
        for a in (start-.046,start+1.295):
            p=origin+radial(a)*1.08
            f.stem(site.pt(*p.xy,-.114),p+UP*1.071,.04,.036,BLUE,9)
    f.box(origin+Vector((-.217,1.274,.227)),(.651,.791,.071),BLUE)
    for i in (-1.,1.):
        f.box(origin+Vector((-.217+i*.342,1.309,.39)),(.048,.737,.502),YELLOW)
    return f


def tower(site,x,y,h,colour,deck=BLUE):
    p=site.pt(x,y,h)
    f=Form()
    f.box(p-UP*.038,(1.276,1.241,.076),deck)
    for sign in (-1.,1.):
        for end in (-1.,1.):
            q=p+Vector((sign*.614,end*.592,.0))
            f.stem(site.pt(*q.xy,-.146),q+UP*.898,.044,.044,ZINC,10)
            f.stem(q+UP*.894,q+UP*.956,.048,.041,colour,9)
        rail(f,[p+Vector((.621*cos(pi*k/14),sign*.593,.417+.481*sin(pi*k/14))) for k in range(15)],.029,colour)
    slide(f,site.pt,p+Vector((.563,0.,.012)),(1.,.0),h*1.837,colour)
    # Curving approach with individually spaced treads.
    def arch(t,w):
        q=p+Vector((-.613-1.426*t,w,.0))
        return q+UP*((site.pt(*q.xy).z-p.z)*t+.604*sin(pi*t))
    for w in (-.361,.361):rail(f,[arch(i/18.,w) for i in range(19)],.035,ZINC)
    for j in range(7):
        f.stem(arch(j/7.,-.361),arch(j/7.,.361),.022,.022,colour,9)
    return f


def wave(site):
    f=Form()
    p=site.pt(-136.215,-1103.638)
    for sign in (-1.,1.):
        q=p+Vector((sign*1.018,0.,0.))
        f.stem(site.pt(*q.xy,-.16),q+UP*1.85,.043,.043,ZINC,10)
    for j in range(26):
        a,b=(j/26.,(j+1)/26.)
        def point(t,z):
            return p+Vector(((t-.5)*2.028,.217*sin(2*tau*t),z+.089*sin(2*tau*t)))
        u=point(a,.815)
        v=point(b,.815)
        f.box((u+v)*.5,((u-v).length,.046,1.389),BLUE,(v-u).to_track_quat("X","Z").to_matrix())
        if j%2==1:
            q=point(a,.341+.826*(j%7)/7.)
            f.stem(q,q+Vector((.0,-.11,.029)),.077,.061,YELLOW,7)
    p=site.pt(-137.762,-1108.699)
    q=p+Vector((.112,.0,.409))
    f.stem(p-UP*.17,q,.074,.063,ZINC,11)
    f.stem(q,q+UP*.22,.194,.438,GREEN,22)
    rail(f,[q+UP*.221+radial(i*tau/24.)*.434 for i in range(25)],.031,GREEN,8)
    return f


def seesaw(site):
    p=site.pt(-162.075,-1103.876)
    f=Form()
    for sign in (-1.,1.):
        q=p+Vector((.846*sign,.0,.0))
        spring(f,q)
        f.box(q+UP*.478,(.389,.333,.071),BLUE)
        q-=Vector((sign*.173,.0,.0))
        f.box(q+UP*.55,(.114,.113,.379),RED)
        f.stem(q+Vector((.0,-.19,.73)),q+Vector((.0,.19,.73)),.023,.023,YELLOW,9)
    f.box(p+UP*.392,(2.393,.296,.091),RED)
    return f


def build(scene):
    site=Garden(scene,"538 | Terraces · Hawthorn and Eagles",MODULE,"Hawthorn play",
                "UBCV 844, 853, 851. October 2026 playground survey. Siting within beds inferred.")
    play_materials()
    site.put("Play terraces",ground(site,(EAST,WEST,EAGLE),CHIP,.039))
    site.put("Blue slide and arch",tower(site,-137.913,-1106.426,1.348,BLUE))
    site.put("Climbing panel and bowl",wave(site))
    site.put("Small platform",tower(site,-162.445,-1108.511,.864,RED,YELLOW))
    site.put("Spring seesaw",seesaw(site))
    for i,(x,y,a) in enumerate(((-159.46,-1102.798,1.84),(-163.282,-1101.482,.571),
                                (5.901,-1104.651,.756),(9.85,-1101.936,-.328))):
        site.put("Rider "+str(i+1),rider(site,x,y,a))
    site.put("Eagles spiral panels",low_deck(site))
    site.put("East seat",park_bench(site.pt,13.6,-1104.857,1.29),True)
    site.put("Hawthorn seat",park_bench(site.pt,-154.713,-1107.183,-1.558),True)
    site.view(VIEWS[0],(-144.953,-1103.245),(-136.195,-1105.587,1.048),27.931)
    site.view(VIEWS[1],(3.488,-1101.257),(8.938,-1104.122,.714),25.384)
    return dict(cameras=list(VIEWS),hardscape=[844,853,851])

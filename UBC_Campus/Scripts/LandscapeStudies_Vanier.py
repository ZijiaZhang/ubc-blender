"""Place Vanier recreation grounds, v034. Pending user testing.

The two court footprints and the outer fence follow GIS 961, 962 and 963.
The lawn outside the commonsblock remains open in the centre.
"""
from math import ceil,cos,pi,sin,tau
from random import Random
from mathutils import Matrix,Vector
import Garden_Materials as gm
from LandscapeStudies_Acadia import CEDAR,IRON,SCANS,rail
from LandscapeStudies_College import blossom
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import EDGE,UP,ZINC,ALLOY,strip
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk
from LandscapeStudies_Village import pave,GROUND
from Maquette import Form


MODULE = "VanierGardens"
VIEWS = ("VanierCourts","VanierLawn","VanierNet")
BLUE = "Vanier courts | Blue acrylic"
GREEN = "Vanier courts | Fern acrylic"
WHITE = "Vanier courts | Taping"
FENCE = "Vanier courts | Wire"
COURTS = (
    ((-492.945,-275.022),(-481.991,-275.018),(-482.022,-250.862),(-492.976,-250.909)),
    ((-508.106,-275.055),(-497.214,-275.069),(-497.235,-250.994),(-508.072,-251.013)))
BOUNDARY = ((-512.586,-281.362),(-478.189,-281.403),(-478.207,-244.575),(-512.59,-244.555))


def cloth(f,pt,a,b,colour,lift,width):
    """A thin tape tracking the ground beneath the painted court."""
    strip(pt,a,b,width,f,colour,lift)


def hard_court(pt,solid):
    f=Form()
    lines=Form()
    net=Form()
    def surface(corners,tint,lift,n,m):
        a,b,c,d=map(Vector,corners)
        pts=[]
        faces=[]
        for j in range(m+1):
            for i in range(n+1):
                p=a.lerp(b,i/n).lerp(d.lerp(c,i/n),j/m)
                h=len(pts)
                pts.append(pt(*p,lift))
                if j and i:
                    faces.extend(((h-n-2,h-n-1,h),(h-n-2,h,h-1)))
        f.add(pts,faces,tint)
    surface(BOUNDARY,GREEN,.014,88,96)
    for court in COURTS:
        surface(court,BLUE,.024,36,72)
        a,b,c,d=map(Vector,court)
        def q(u,v):
            t=.5+v/24.08
            return a.lerp(b,u).lerp(d.lerp(c,u),t)
        for u in (.0025,.126,.874,.9975):
            cloth(lines,pt,q(u,-11.886),q(u,11.886),WHITE,.034,.054)
        for v in (-11.886,11.886):
            cloth(lines,pt,q(0.,v),q(1.,v),WHITE,.034,.087)
            cloth(lines,pt,q(.5,v),q(.5,v*.989),WHITE,.034,.053)
        for v in (-6.406,6.406):
            cloth(lines,pt,q(.126,v),q(.874,v),WHITE,.034,.054)
        cloth(lines,pt,q(.5,-6.406),q(.5,6.406),WHITE,.034,.055)
        # Two steel posts, white headband, woven net, draw strap and cleat.
        ends=[pt(*q(t,0.),.0) for t in (-.079,1.079)]
        for p in ends:
            net.stem(p-UP*.116,p+UP*1.153,.047,.047,FENCE,11)
            net.stem(p+UP*1.152,p+UP*1.186,.049,.039,ZINC,10)
            net.stem(p,p+UP*.064,.093,.086,ALLOY,11)
            net.box(p+UP*.623,(.121,.122,.093),ZINC)
        def at(t,v):
            p=ends[0].lerp(ends[1],t)
            h=.928+.159*(2*t-1)**2
            return p+UP*(.104+v*(h-.104))
        for i in range(86):
            lo,hi=i/86,(i+1)/86
            p,q=at(lo,1.),at(hi,1.)
            net.add((p,q,q-UP*.056,p-UP*.056),[(0,1,2,3)],WHITE)
            for j in range(12):
                a,b=at(lo,j/12),at(hi,j/12)
                net.add((a,b,b+UP*.004,a+UP*.004),[(0,1,2,3)],FENCE)
        for i in range(187):
            t=i/186
            a,b=at(t,0.),at(t,1.)
            k=Vector((.003,0.,0.))
            net.add([a-k,a+k,b+k,b-k],[(0,1,2,3)],FENCE)
        net.box(at(.5,.46),(.046,.018,.934),WHITE)
        solid(at(.5,.45),((ends[1]-ends[0]).length,.068,1.02))
    return f,lines,net


def enclosure(pt):
    frame,wire=Form(),Form()
    def panel(a,b,h):
        p,q=Vector(a),Vector(b)
        length=(q-p).length
        parts=ceil(length/2.708)
        for j in range(parts+1):
            c=pt(*p.lerp(q,j/parts))
            frame.stem(c-UP*.088,c+UP*(h+.037),.042,.042,FENCE,8)
            frame.stem(c+UP*(h+.037),c+UP*(h+.061),.045,.033,ZINC,7)
        def at(t,z):return pt(*p.lerp(q,t/length),z)
        for z in (.093,h*.532,h):
            rail(frame,[at(j*length/parts,z) for j in range(parts+1)],.024,FENCE,7)
        # Diagonal strands are clipped at post lines, lower edge and cap.
        # The aperture is coarsened for distance while retaining an open view.
        for side in (-1.,1.):
            for j in range(-ceil(h/.159),ceil((length+h)/.159)+1):
                x=j*.159
                c0=max(0.,x if side>0. else x-(h-.093))
                c1=min(length,x+(h-.093) if side>0. else x)
                if c1-c0<.02:continue
                a=at(c0,.093+side*(c0-x))
                b=at(c1,.093+side*(c1-x))
                w=UP*.003
                wire.add((a-w,b-w,b+w,a+w),[(0,1,2,3)],FENCE)
    a,b,c,d=BOUNDARY
    panel(a,b,3.599)
    panel(b,c,2.818)
    panel(c,(-478.431,-244.574),3.599)
    panel((-479.983,-244.57),(-510.789,-244.557),3.599)
    panel((-512.352,-244.556),d,3.599)
    panel(d,a,2.816)
    return frame,wire


def picnic(pt,x,y,angle):
    f=Form()
    rot=Matrix.Rotation(angle,3,'Z')
    base=pt(x,y,.0)
    def p(a,b,c):return base+rot@Vector((a,b,c))
    for j in range(6):
        f.box(p(.0,(j-2.5)*.135,.753),(1.921,.123,.057),CEDAR,rot)
    for i in (-1,1):
        for j in range(3):
            f.box(p(.0,(.694+.111*(j-1))*i,.453),(1.912,.103,.054),CEDAR,rot)
        for j in (-1,1):
            a=p(i*.644,j*.649,.0)
            f.stem(pt(*a.xy,-.104),p(i*.644,j*.265,.71),.034,.034,IRON,9)
            f.stem(p(i*.644,j*.63,.412),p(.0,j*.29,.718),.018,.018,IRON,7)
            f.stem(p(i*.644,j*.74,.411),p(i*.644,j*.74,.488),.009,.009,ZINC,7)
        f.box(p(i*.644,0.,.393),(.064,1.683,.073),IRON,rot)
        f.box(p(i*.644,0.,.693),(.064,.746,.064),IRON,rot)
    return f


def planting(site):
    for oid,x0,y0,x1,y1 in ((2431,-482.92,-82.32,-478.22,-69.11),
                            (2394,-459.75,-125.41,-439.86,-121.696),
                            (11297,-512.16,-285.04,-478.69,-281.94)):
        g=Understory(oid)
        r=g.rng
        for _ in range(round((x1-x0)*(y1-y0)*2.13)):
            x,y=r.uniform(x0,x1),r.uniform(y0,y1)
            if site.hit(x,y)[1]!=6:continue
            p=site.pt(x,y,-.036)
            h=r.uniform(.392,.993) if oid!=11297 else r.uniform(.226,.674)
            for j in range(4):g.shoot(p,h*r.uniform(.769,1.06),.314,r.choice(GROUND))
            if oid!=11297 and sin(x*.852+y*.307)>.383:
                q=p+radial(r.uniform(.0,tau))*.183+UP*h
                stalk(g,p,q,.018,(.092,.068,.039))
                for i in range(4):
                    blossom(g,q+radial(tau*i/4)*.046,r.uniform(.029,.048),
                            r.choice(((.634,.167,.281),(.531,.061,.137),(.684,.358,.343))))
        site.planting("Bed "+str(oid),g)


def build(scene):
    site=Garden(scene,"258 | Vanier · Tennis courts and lawn",MODULE,"Vanier grounds",
                "UBCV 961/962/963, lawn 2410, 802 and planted edges. UBC Student Housing.")
    for key,tint in ((WHITE,(.683,.699,.661)),(BLUE,(.056,.172,.216)),
                     (GREEN,(.068,.143,.087)),(FENCE,(.025,.044,.034))):
        gm.basic(key,tint,.713,.35 if key==FENCE else .013,key)
    def proxy(p,size):
        import bpy
        ob=bpy.data.objects.new("Vanier | Net contact",None)
        site.col.objects.link(ob)
        ob.parent=site.frame
        ob.location=p
        ob.empty_display_size=.023
        ob["collider"]="box"
        ob["size_m"]=list(size)
    surfaces,lines,nets=hard_court(site.pt,proxy)
    site.put("Tennis surface",surfaces)
    site.put("Linework",lines)
    site.put("Two nets",nets)
    frame,wire=enclosure(site.pt)
    site.put("Fence rails",frame,True)
    site.put("Fence weave",wire)
    for i,x in enumerate((-512.57,-480.14)):
        site.put("Court entrance "+str(i+1),pave(site.pt,x,-244.49,x+1.913,-234.814,[]))
    for i,(x,y,a) in enumerate(((-487.84,-82.181,-.202),(-488.47,-108.439,.289),
                               (-515.01,-101.356,1.289),(-514.81,-91.724,1.588))):
        site.put("Picnic table "+str(i+1),picnic(site.pt,x,y,a),True)
    planting(site)
    site.view(VIEWS[0],(-479.413,-242.22),(-494.81,-263.81,1.54),21.163)
    site.view(VIEWS[1],(-484.18,-96.473),(-488.17,-108.49,.824),22.513)
    site.view(VIEWS[2],(-504.743,-273.863),(-499.039,-260.61,.976),22.173)
    return dict(cameras=list(VIEWS),courts=[961,962],gates=2,tables=4)

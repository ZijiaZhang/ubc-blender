"""UBC Farm. Two greenhouse profiles, Children's Greenhouse and yurt."""
from math import pi, sin, cos, hypot, atan2
from mathutils import Matrix
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Farm import slope
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='FieldHouseMall'
UID='VBL10015'
VIEWS=('FieldHouseFront','FieldHouseGrove')
TINTS={'Footing':(1.112,1.063,.932),'Paver':(1.418,1.371,1.286),
       'Gravel':(.917,.901,.859)}
SCANS={**ESB_SCANS,**{'FRM3 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((63.199,-2036.188),(54.541,-2023.100),(47.893,-2027.499),(56.550,-2040.586))
GLASS=((93.808,-2088.668),(91.267,-2085.151),(86.101,-2088.882),(88.643,-2092.399),
      (93.808,-2088.668),(100.908,-2099.041),(93.975,-2088.861),(88.935,-2092.292),
      (95.868,-2102.473))
TUNNEL=((90.745,-2105.751),(82.235,-2093.370),(76.158,-2097.546),(84.667,-2109.928))
YURT=((39.351,-2045.638),(38.495,-2045.028),(37.956,-2044.756),(37.144,-2044.497),
      (36.382,-2044.338),(35.802,-2044.341),(35.002,-2044.487),(34.410,-2044.818),
      (33.782,-2045.225),(33.071,-2045.862),(32.323,-2046.972),(31.955,-2047.951),
      (31.916,-2048.731),(31.889,-2049.473),(31.942,-2050.180),(32.215,-2050.955),
      (32.668,-2051.751),(33.493,-2052.599),(34.515,-2053.200),(35.515,-2053.499),
      (36.173,-2053.612),(36.985,-2053.597),(38.457,-2053.214),(39.655,-2052.426),
      (40.395,-2051.586),(40.707,-2051.046),(40.844,-2050.415),(40.934,-2050.066),
      (41.103,-2049.490),(41.123,-2048.283),(40.934,-2047.818),(40.595,-2047.069),
      (40.078,-2046.452),(39.751,-2046.114))


class Greenhouse:
    def __init__(self,e):
        self.e=e
        self.f=Facade(e)
        self.dark=e.use('Garden | Slate')
        self.translucent=[e.paint('Glazing '+str(i),c,.296,.349) for i,c in enumerate(
            [(.319,.384,.353),(.363,.437,.412),(.277,.349,.343),(.417,.483,.449)])]
        self.cover=e.paint('Poly cover',(.582,.594,.548),.606,.061)
        self.frame=e.paint('Frame',(.427,.483,.484),.369,.561)
        self.rail=e.paint('Rails',(.632,.639,.597),.379,.481)

    def gable(self,name,p,high,z,drop,base,door=None,frost=False):
        e=self.e
        f=self.f
        ax=Axis(e,p[0],p[0],p[1])
        a=Face(p[0],p[1]).length
        b=Face(p[1],p[2]).length
        top=high-.055
        h=top-drop
        body,lights=Form(),Form()
        lower=z+.196
        e.body(body,p,z-.896,lower,base,base,base)
        e.body(body,p,lower,h,self.translucent[0],f.ash,base)
        roof=self.cover if frost else self.translucent[1]
        n=max(3,round(a/.851))
        m=max(3,round(b/1.042))
        for j in range(2):
            a0,a1=(h,top) if not j else (top,h)
            v0,v1=b*j/2,b*(j+1)/2
            slope(body,ax,-.047,a+.047,v0,v1,a0,a1,.067,roof)
            for i in range(n+1):
                x=i*a/n
                slope(lights,ax,x-.021,x+.021,v0,v1,a0+.057,a1+.057,.056,self.rail)
            for k in range(1,max(2,round(b/2.606))):
                r=k/max(2,round(b/2.606))
                ax.box(lights,a/2,v0+r*(v1-v0),a0+r*(a1-a0)+.059,a+.085,.038,.051,self.frame)
        ax.box(lights,a/2,b/2,top+.046,a+.168,.183,.111,self.rail)
        for x,s in [(0,-1),(a,1)]:
            body.add([ax.v(x,0,h),ax.v(x,b,h),ax.v(x,b/2,top)],
                     [(0,1,2) if s==1 else (0,2,1)],roof)
            for j in range(m+1):
                v=b*j/m
                t=h+drop*min(v,b-v)*2/b
                ax.box(lights,x+s*.061,v,(t+lower)*.5,.074,.052,t-lower,self.rail)
            for t in [lower+.042,(h+lower)/2,h]:
                ax.box(lights,x+s*.056,b/2,t,.076,b+.046,.056,self.rail)
        for i in (0,2):
            w=Face(p[i],p[i+1])
            L=w.length
            for j in range(n):
                w.box(lights,L*(j+.5)/n,.024,(h+lower)/2,L/n-.018,.057,h-lower-.046,
                      self.cover if frost else e.rng.choice(self.translucent))
                w.box(lights,L*j/n,.071,(h+lower)/2,.047,.052,h-lower,self.frame)
                e.stats['windows']+=1
            for t in [lower+.025,(h+lower)/2,h]:
                w.box(lights,L/2,.094,t,L,.081,.071,self.rail)
        if door:
            ident,sign,v=door
            x=a if sign==1 else 0.
            height=min(2.143,h-z+drop*.373)
            ax.box(lights,x+sign*.153,v,z+height/2,.127,1.164,height,self.dark)
            ax.box(lights,x+sign*.232,v,z+height/2,.088,1.041,height-.112,f.glass[1])
            for t in (.076,height*.448,height-.056):
                ax.box(lights,x+sign*.303,v,z+t,.108,1.162,.069,self.rail)
            ax.box(lights,x+sign*.381,v-.439,z+1.056,.119,.046,.297,self.rail)
            e.stats['doors'][str(ident)]=1
        e.asset(name+' shell',body,solid=True)
        e.asset(name+' bars and lights',lights)

    def tunnel(self,name,p,high,z,base):
        e=self.e
        ax=Axis(e,p[0],p[0],p[1])
        a=Face(p[0],p[1]).length
        b=Face(p[1],p[2]).length
        spring=z+.785
        arc=[(b*.5*(1+cos(j*pi/24)),spring+(high-spring-.049)*sin(j*pi/24)) for j in range(25)]
        edges=[(b,z-.489)]+arc+[(0,z-.489)]
        veil,hoops=Form(),Form()
        for x,s in [(0.,-1),(a,1)]:
            veil.add([ax.v(x,v,t) for v,t in edges],
                     [tuple(range(27)) if s>0 else tuple(range(26,-1,-1))],self.cover)
        for j,(v,h) in enumerate(edges[:-1]):
            w,t=edges[j+1]
            veil.add([ax.v(0,v,h),ax.v(0,w,t),ax.v(a,w,t),ax.v(a,v,h)],[(0,1,2,3)],
                     self.cover if j not in (0,25) else self.translucent[1])
            for k in range(13):
                x=k*a/12
                hoops.stem(ax.v(x,v,h),ax.v(x,w,t),.024,.024,self.rail,8)
        for v in (0,b):
            ax.box(hoops,a/2,v,spring,a+.138,.094,.091,self.frame)
            ax.box(hoops,a/2,v,z+.018,a+.112,.144,.211,base)
        for s in (-1,1):
            v=3.889+s*.918
            ax.box(hoops,a+.039,v,z+1.817,.091,.872,.883,self.dark)
            for j in range(9):
                ax.box(hoops,a+.138,v,z+1.467+j*.091,.113,.793,.061,self.rail)
        ax.box(hoops,a+.081,3.889,z+1.113,.195,1.113,2.226,self.frame)
        ax.box(hoops,a+.215,3.889,z+1.071,.091,.991,2.136,self.cover)
        ax.box(hoops,a+.289,4.278,z+1.031,.066,.051,.253,self.dark)
        e.stats['doors']['353']=1
        e.asset(name+' film',veil,solid=True)
        e.asset(name+' ribs and end vents',hoops)

def build(scene):
    e=Exterior(scene,'FRM3',UID,'332 | Ross Drive · farm glasshouses and yurt',MODULE)
    e.col['sources']='UBC GIS, UBC Farm, Scout Magazine, UBC Facilities and Google public views'
    p,height=e.survey(RING)
    e.code,e.uid='FRM4','VBL10009'
    q,peak=e.survey(GLASS)
    e.code,e.uid='FRM5','VBL10012'
    r,arch=e.survey(TUNNEL)
    e.code,e.uid='YURT','VBL10391'
    u,tall=e.survey(YURT)
    e.code,e.uid='FRM3',UID
    footing,paver,gravel=[e.scan(k,v) for k,v in TINTS.items()]
    g=Greenhouse(e)
    g.gable('Children’s Greenhouse',p,height,78.046,.716,footing,(322,-1,5.662),True)
    g.gable('Greenhouse 1',q[5:],peak,77.213,1.753,footing)
    g.gable('Greenhouse 1 extension',q[:4],peak-.317,77.272,1.496,footing,(318,1,4.769))
    g.tunnel('Greenhouse 2',r,arch,76.789,footing)
    benches=Form()
    ax=Axis(e,q[0],q[0],q[1])
    wood=e.paint('Cedar trim',(.531,.318,.139),.613,.037)
    honey=e.paint('Fir doors',(.469,.222,.059),.678,.017)
    dark=e.paint('Dark wood',(.174,.109,.057),.686,.011)
    cloth=e.paint('Canvas',(.347,.294,.236),.712,.029)
    pale=e.paint('Canvas roof',(.698,.654,.561),.739,.016)
    for y,w in [(1.876,3.237),(5.996,.619)]:
        ax.box(benches,5.114,y,78.184,.717,w,.064,wood)
        for s in (-1,1):
            for a in (-1,1):
                ax.box(benches,5.114+s*.314,y+a*(w/2-.083),77.722,.047,.047,.896,g.frame)
        ax.collider('Bench',5.114,y,77.728,.701,w,.974)
    e.asset('Glasshouse bench timber and legs',benches)
    # Canvas yurt on a timber lattice plinth. Preserve every measured
    # chord, including the two short chords on the ramp side.
    centre=(36.514,-2048.952)
    cx,cy=centre
    deck=76.672
    spring=deck+2.204
    shell,trim=Form(),Form()
    e.body(shell,u,75.386,deck-.048,dark,wood,footing)
    e.body(shell,u,deck-.048,spring,cloth,cloth,wood)
    ring=[]
    for i,a in enumerate(u):
        b=u[(i+1)%len(u)]
        w=Face(a,b)
        L=w.length
        top=[(cx+(x-cx)*.154,cy+(y-cy)*.154,tall-.093) for x,y in (a,b)]
        lower=[(cx+(x-cx)*1.035,cy+(y-cy)*1.035,spring-.031) for x,y in (a,b)]
        shell.add(lower+top[::-1],[(0,1,2,3)],pale)
        trim.stem(lower[0],top[0],.011,.011,g.cover,6)
        trim.stem(lower[0],lower[1],.081,.081,pale,10)
        ring.append(top[0])
        w.box(trim,L/2,.049,deck-.054,L+.017,.127,.087,wood)
        w.box(trim,L/2,.033,deck+.068,L+.017,.079,.042,dark)
        # Slats end at the floor rim and disappear into the graded gravel.
        n=max(1,round(L/.204))
        for j in range(n):
            for d in (-1,1):
                a0=j*L/n
                trim.stem(w.pt(a0,.094,deck-.119),w.pt(a0+d*.607,.094,deck-.783),
                          .027,.027,wood,5)
        # Keep short GIS chords on the canvas itself. Their physical width
        # cannot accommodate three separate overlays with 6 mm joints.
        if L>.06:
            parts=min(3,max(1,round(L/.18)))
            for j in range(parts):
                w.box(trim,L*(j+.5)/parts,.009,deck+1.039,L/parts-.006,.031,1.867,cloth)
    shell.add(ring,[tuple(range(len(ring)))],g.f.glass[2])
    trim.crown((cx,cy,tall-.077),(.702,.701,.148),g.f.glass[1],e.rng,2)
    e.asset('Canvas roof and circular floor',shell,solid=True)
    e.asset('Valance, seams and timber lattice',trim)
    openings=Form()
    for ident,x,y in [(320,40.078,-2046.452),(940,39.294,-2053.054)]:
        d=Axis(e,(x,y),centre,(x,y))
        d.box(openings,.072,0,deck+1.055,.217,1.132,2.125,wood)
        d.box(openings,.193,0,deck+1.036,.078,.952,2.024,honey)
        for z in (.102,1.134,2.018):
            d.box(openings,.254,0,deck+z,.054,.979,.078,wood)
        d.box(openings,.301,-.378,deck+1.017,.116,.063,.075,g.f.silver)
        e.stats['doors'][str(ident)]=1
    for t in (-.187,1.842,3.136,4.457):
        a,b=cx+4.539*cos(t),cy+4.539*sin(t)
        d=Axis(e,(a,b),centre,(a,b))
        d.box(openings,.084,0,deck+1.289,.126,1.399,1.151,dark)
        d.box(openings,.157,0,deck+1.289,.059,1.281,1.092,g.f.glass[0])
        for j in range(3):
            v=-.589+j*.391
            for s in (-1,1):
                openings.stem(d.v(.206,v,.791+deck+(.994 if s<0 else 0.)),
                              d.v(.206,v+.383,.791+deck+(.994 if s>0 else 0.)),.018,.018,wood,6)
        openings.stem(d.v(.257,-.757,deck+1.911),d.v(.257,.757,deck+1.911),.064,.064,cloth,12)
    e.asset('Two fir doors and diamond sash',openings)
    deckwork,rails=Form(),Form()
    for i,a,b,width,run in [(6045,(40.078,-2046.452),(47.285,-2043.494),1.738,7.798),
                            (5563,(39.294,-2053.054),(42.389,-2058.089),2.032,1.896)]:
        d=Axis(e,a,a,b)
        h0=deck-.024
        h1=e.ground(*b)+.032 if i==6045 else h0
        n=round(run/.142)
        for k in range(n):
            x=(k+.5)*run/n
            t=h0+(h1-h0)*x/run
            d.box(deckwork,x,0,t-.049,run/n-.004,width,.098,wood)
        phi=atan2(h1-h0,run)
        deckwork.box(d.v(run/2,0,(h0+h1)/2-.148),(hypot(run,h1-h0),width,.179),
                     dark,d.r@Matrix.Rotation(-phi,3,'Y'))
        for s in (-1,1):
            y=s*(width/2-.059)
            rails.stem(d.v(0,y,h0+.942),d.v(run,y,h1+.942),.055,.055,wood,8)
            for j in range(n+1):
                t=h0+(h1-h0)*j/n
                r=.087 if j%9==0 or j==n else .041
                d.box(rails,run*j/n,y,t+.437,r,r,.973,wood)
            d.collider('Ramp side '+str(i),run/2,y,(h0+h1)/2+.481,run,.087,1.037)
        if i==5563:
            end=d.ground(run+1.169,0)
            for j in range(4):
                t=h0-(j+1)*(h0-end)/4
                d.box(deckwork,run+(j+.5)*.301,0,t-.107,.314,width,.214,wood)
            for s in (-1,1):
                y=s*(width/2-.059)
                rails.stem(d.v(run,y,h0+.942),d.v(run+1.211,y,end+.936),.052,.052,wood,8)
                d.box(rails,run+1.162,y,end+.467,.083,.083,.993,wood)
    e.asset('Deck planks, approach and steps',deckwork,solid=True)
    e.asset('Timber balusters and railings',rails)
    return e.finish([ax.view('FieldHouseFront',17.789,8.729,4.038,7.022,79.243,21.782),
                     ('FieldHouseGrove',47.731,-2057.527,(39.767,-2049.831,78.199),23.284)],
                    uids=[UID,'VBL10009','VBL10012','VBL10391'],ramp=6045)

"""Three detached nursery volumes, with different roof profiles and datums."""
from math import cos, pi, sin
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Site, Form, scan_table
from RecreationStudies_Outbuildings import Cladding


MODULE='OperationsNurseryMall'
VIEWS=('NurserySouth','NurseryEast')
SCANS=scan_table('BONR')
WEST=[(333.739,-3097.945),(349.864,-3102.6),(352.84,-3092.292),(336.714,-3087.637)]
CENTRE=[(377.833,-3088.12),(374.602,-3069.729),(368.424,-3070.813),(371.656,-3089.205)]
EAST=[(388.759,-3086.153),(385.383,-3067.586),(378.653,-3068.81),(382.029,-3087.376)]


def nursery(c):
    s=c.s
    p=Plan(*WEST[:2])
    walls=s.volume(WEST,48.749,54.196,s.stain)
    for i,w in enumerate(walls):
        c.wall(w,51.319,54.161,c.cedar,.259,1)
        w.box(s.trim,.093,w.length/2,51.241,.198,w.length+.194,.174,s.stone)
        if i in (0,2):
            for u in (1.112,w.length-1.152):
                c.downpipe(w,u,50.88,54.031)
            for x in (.937,5.344,9.751,14.158):
                s.window(w,x,x+1.716,52.118,53.528,2,(53.141,),.184,s.pearl)
    c.gable(p,16.783,10.73,54.227,55.747,c.cedar,.414,c.slates)
    for j in (1,3):
        w=walls[j]
        s.window(w,.756,3.063,52.121,53.629,3,(53.161,),.184,s.dark)
        s.window(w,7.587,9.907,52.121,53.629,3,(53.161,),.184,s.dark)
        center=w.length/2
        ground=s.ground(*w.p(.321,center,0).xy)
        s.door(w,tuple(w.p(0,center,0).xy),ground+.026,2,.205,True)
        w.box(c.flash,.547,center,ground+2.612,1.138,3.328,.137,s.rail)
        for t in (-1,1):
            u=center+t*1.231
            s.beam(w.p(.148,u,ground+2.045),w.p(.933,u,ground+2.522),.077,.076,s.al)


def tunnel(c,plan,W,apex,tones):
    s=c.s
    p=Plan(*plan[:2])
    L=p.w.length
    s.volume(plan,49.84,51.524,s.stain)
    film=Form()
    # Rounded end of the translucent cover fades to a straighter skirt.
    def arc(j):
        a=j*pi/20.
        return (W*.5*(1.-cos(a)),51.526+(apex-51.526)*sin(a))
    for x,sgn in ((0.,-1),(L,1)):
        for j in range(1,20):
            a,b=arc(j),arc(j+1)
            film.add([p.p(x,*q) for q in (arc(0),b,a)],[tuple(range(3))[::sgn]],tones[2])
        for y in (W*.5-1.108,W*.5+1.108):
            p.box(c.flash,x+.063*sgn,y,52.256,.106,.123,2.628,s.al)
        for y in (W*.5-.524,W*.5+.524):
            p.box(film,x+.049*sgn,y,52.208,.083,1.037,2.221,tones[4])
            p.box(c.flash,x+.091*sgn,y,52.146,.041,1.021,.084,s.pearl)
        p.box(c.flash,x+.089*sgn,W*.5,53.362,.127,2.398,.146,s.rail)
        p.box(c.flash,x+.098*sgn,W*.5,52.101,.048,.065,2.331,s.al)
    for i in range(15):
        x0,x1=(L*t/15 for t in (i,i+1))
        k=s.rng.choice(tones[1:5])
        for j in range(20):
            a,b=arc(j),arc(j+1)
            film.add([p.p(x,*q) for x,q in ((x0,a),(x1,a),(x1,b),(x0,b))],[(0,1,2,3)],k)
    for i in range(16):
        x=i*L/15
        for j in range(20):
            s.line(p.p(x,*arc(j)),p.p(x,*arc(j+1)),.023 if 0<i<15 else .045,s.pearl)
    for j in (0,4,10,16,20):
        s.line(p.p(0,*arc(j)),p.p(L,*arc(j)),.034,s.al)
    for y in (.098,W-.098):
        s.solid('Tunnel side',p.p(L/2,y,52.181),(.248,L,3.247),p.w.r)
    for x in (.106,L-.106):
        s.solid('Tunnel end',p.p(x,W/2,52.176),(W,.249,3.193),p.w.r)
    s.put(film,'Diffuse curved nursery film')


def build(scene):
    s=Site(scene,'BONR','VBL10337',375,'Nurseries · Operations nursery',MODULE,
           'UBC BONR three polygons. VBST10422 VBST10674 VBST10675. NRCan and University Archives')
    c=Cladding(s)
    s.stats.update(roof_peak_m=55.826,arched_apices_m=[54.381,54.553],displaced_pin_omitted=True)
    nursery(c)
    tones=c.range('Milky film',(.485,.568,.559),.482,.026)
    tunnel(c,CENTRE,6.272,54.381,tones)
    tunnel(c,EAST,6.84,54.553,tones)
    c.finish()
    s.eye('NurserySouth',360.843,-3108.278,(346.876,-3096.27,53.487),26.591)
    s.eye('NurseryEast',393.594,-3098.242,(379.497,-3080.177,52.691),24.716)
    return s.finish()


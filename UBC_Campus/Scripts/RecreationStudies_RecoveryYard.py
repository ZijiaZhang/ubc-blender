"""Two small public exterior studies on the Nurseries Road survey."""
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Site, scan_table
from RecreationStudies_Outbuildings import Cladding


MODULE='RecoveryYardMall'
VIEWS=('CompostExterior','RecoveryExterior')
SCANS=scan_table('COMP')

COMP = [
    (469.525,-3091.713),(475.405,-3073.728),(462.988,-3069.668),(457.108,-3087.653)]

MARF = [
    (480.995,-2978.515),(481.695,-2976.063),(476.407,-2974.553),(475.707,-2977.006)]


def hall(c):
    s=c.s
    siding=c.range('Moss metal',(.098,.157,.124),.597,.238)
    p=Plan(COMP[0],COMP[1])
    walls=s.volume(COMP,49.197,56.643,s.stone)
    for j,w in enumerate(walls):
        c.wall(w,52.341,56.612,siding,.805,4)
        w.box(c.flash,.136,w.length/2,52.262,.278,w.length+.038,.143,s.stain)
        w.box(c.flash,.159,w.length/2,56.471,.338,w.length+.173,.193,s.pearl)
        n=round(w.length/2.316)
        for i in range(n):
            a,b=(w.length*t/n for t in (i,i+1))
            w.box(c.courses,.029,(a+b)/2,51.594,.062,b-a-.024,1.239,s.tread)
            w.box(c.weather,.059,(a+b)/2,51.129,.009,b-a-.025,.203,s.stain)
            if i<n-1:
                w.box(c.ribs,.169,b,54.449,.209,.125,4.194,siding[0])
        if not j%2:
            w.box(c.flash,.423,w.length/2,56.368,.204,w.length+.441,.181,s.al)
            for u in (.361,w.length-.371):
                c.downpipe(w,u,50.973,56.271,.298)
        else:
            for i in range(3):
                u=1.677+3.545*i
                s.window(w,u,u+2.433,54.714,55.658,3,(),.267,s.pearl)
    c.gable(p,18.922,13.064,56.631,57.91,siding,.376,c.silver)


def booth(c):
    s=c.s
    p=Plan(MARF[1],MARF[2])
    L=p.w.length
    # The current photographed cabin is set above visible concrete footings.
    for x in (.393,L/2,L-.396):
        for y in (.264,2.294):
            p.box(s.site,x,y,53.733,.517,.486,.994,s.stone)
            p.box(c.flash,x,y,54.217,.576,.539,.099,s.rail)
    walls=s.volume(MARF,54.242,56.847,s.stain)
    for w in walls:
        c.wall(w,54.361,56.739,c.silver,.721,5)
        w.box(c.flash,.063,w.length*.5,54.281,.196,w.length+.105,.168,s.al)
        for h in (56.654,56.728,56.802):
            w.box(c.flash,.116,w.length*.5,h,.125,w.length+.247,.064,s.pearl)
    s.solid('Concrete skirt',p.p(L/2,1.274,53.798),(2.484,L-.227,1.239),p.w.r)
    c.deck(p,-.121,L+.129,-.139,2.711,56.956,56.898,c.silver)
    w=walls[1]
    s.window(w,1.271,2.789,55.276,56.279,2,(),.206,s.white)
    for u in (3.427,4.529):
        w.box(c.flash,.199,u,55.464,.143,.084,2.218,s.pearl)
    w.box(c.courses,.164,3.978,55.469,.075,1.078,2.182,c.silver[4])
    s.window(w,3.867,4.149,55.728,56.143,1,(),.242,s.white,False)
    # Short weathered timber porch, with the approach blended into the survey ground.
    timber=c.range('Silvered decking',(.204,.164,.132),.834,.033)
    left,right=3.109,4.909
    m=(left+right)/2
    top=54.369
    for j in range(9):
        w.box(c.courses,.197+.15*j,m,top-.036,.143,right-left,.079,s.rng.choice(timber))
    for u in (left+.084,right-.074):
        w.box(c.courses,.794,u,54.261,1.364,.131,.199,timber[0])
        for d in (.153,1.387):
            w.box(c.ribs,d,u,54.518,.103,.109,1.713,s.rng.choice(timber))
        w.box(c.ribs,.783,u,55.347,1.419,.148,.077,timber[2])
        for j in range(7):
            w.box(c.ribs,.319+.15*j,u,54.84,.047,.053,.958,timber[4])
    s.solid('Porch platform',w.p(.786,m,top-.076),(1.407,right-left,.152),w.r)
    for t in (left+.068,right-.068):
        s.solid('Porch return',w.p(.825,t,54.878),(1.37,.127,1.122),w.r)
    a=w.p(2.747,m,0.)
    a.z=s.ground(*a.xy)+.021
    b=w.p(1.473,m,top)
    rise=top-a.z
    if rise>.123:
        n=max(1,round(rise/.169))
        for i in range(n):
            d=2.747-1.274*(i+.5)/n
            w.box(c.courses,d,m,a.z+rise*(i+1)/n-.069,1.274/n+.009,1.698,.133,s.rng.choice(timber))
        s.beam(w.p(2.712,left+.084,a.z+.849),w.p(1.387,left+.084,55.32),.106,.083,timber[1])
        w.box(c.ribs,2.695,left+.078,a.z+.422,.097,.119,.921,timber[2])
    s.strip(a,b,1.671,depth=.064)


def build(scene):
    s=Site(scene,'COMP','VBL10364',405,'Nurseries · Recovery buildings',MODULE,
           'Public COMP and MARF outlines. UBC VBST10448 and VBST10234. 2025 DP25024 Appendix D')
    s.stats.update(roof_peak_m=57.989,cabin_uid='VBL10203',cabin_roof_m=56.964)
    c=Cladding(s)
    hall(c)
    booth(c)
    c.finish()
    s.eye('CompostExterior',481.706,-3063.426,(468.159,-3076.903,54.275),25.391)
    s.eye('RecoveryExterior',483.419,-2966.834,(479.051,-2975.308,55.357),33.495)
    return s.finish()


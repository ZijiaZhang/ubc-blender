"""Marine Commonsblock, and the taller east side of the quad."""
from math import ceil
from RecreationStudies_Estate import Estate
from RecreationStudies_Fabric import Site, Run, scan_table
from RecreationStudies_Marine import Marine


MODULE='MarineCommonsMall'
VIEWS=('MarineCommons','MarineFour')
SCANS=scan_table('MAR3')

MAR3 = [
    (-486.934,-473.702),(-486.934,-460.182),(-509.1,-460.192),(-508.987,-456.989),(-545.809,-457.01),
    (-545.801,-472.341),(-547.577,-472.34),(-547.576,-473.808),(-547.006,-473.807),(-546.997,-482.294),
    (-528.54,-482.325),(-528.542,-487.95),(-492.178,-488.018),(-492.198,-473.7)]

MAR4 = [
    (-413.093,-481.203),(-413.006,-478.369),(-426.055,-478.376),(-426.097,-480.504),(-428.888,-480.537),
    (-428.882,-490.282),(-426.175,-490.289),(-426.176,-493.857),(-428.743,-493.854),(-428.733,-503.857),
    (-430.666,-503.853),(-430.667,-511.507),(-425.29,-511.531),(-425.266,-520.563),(-418.356,-520.561),
    (-418.356,-519.319),(-410.922,-519.366),(-410.926,-522.188),(-412.073,-522.188),(-412.038,-524.249),
    (-415.276,-524.25),(-415.273,-533.936),(-413.044,-533.936),(-413.044,-535.91),(-412.442,-535.91),
    (-412.442,-538.613),(-399.531,-538.61),(-399.532,-536.614),(-397.088,-536.613),(-397.091,-527.091),
    (-399.375,-527.092),(-399.376,-523.424),(-396.908,-523.424),(-396.931,-513.368),(-398.015,-513.272),
    (-398.017,-505.277),(-400.904,-505.277),(-400.906,-497.942),(-415.545,-497.864),(-415.408,-496.522),
    (-414.971,-496.577),(-414.809,-494.823),(-413.379,-494.823),(-413.38,-493.125),(-410.048,-493.124),
    (-410.051,-483.291),(-412.532,-483.291),(-412.533,-481.184)]


def commons(c):
    s=c.s
    ashlar=Estate(s)
    cedar=[s.basic('Sheltered cedar '+str(i),(.369*t,.182*t,.074*t),.766)
           for i,t in enumerate((.87,.92,.96,1.,1.039,1.124))]
    roof=s.basic('Standing seam roof',(.067,.079,.091),.547,.372)

    def sheet(x0,x1,y0,y1,h):
        def p(x,y,d=0.):
            return (x,y,h(y)+d)
        ring=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        s.shell.add([p(x,y,t) for t in (-.213,0.) for x,y in ring],
                    [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],roof)
        count=ceil((x1-x0)/.635)
        for i in range(count+1):
            x=x0+i*(x1-x0)/count
            s.beam(p(x,y0,.011),p(x,y1,.011),.031,.028,s.dark)
            if i<count:
                s.beam(p(x+.31,y0,-.238),p(x+.31,y1,-.238),.593,.078,s.rng.choice(cedar))
        for x in (x0,x1):
            s.beam(p(x,y0,-.19),p(x,y1,-.19),.119,.369,s.dark)
        for y in (y0,y1):
            c.caps.box(((x0+x1)/2,y,h(y)-.148),(x1-x0+.093,.141,.326),s.dark)
            c.caps.box(((x0+x1)/2,y,h(y)-.352),(x1-x0+.02,.082,.109),c.timber)

    def ridge(y):
        return 89.175+(y+473.446)*.087

    def south(y):
        return 86.973+(y+478.662)*.222

    def north(y):
        return 88.377-(y+473.446)*.169

    def court(y):
        return 86.413-(y+473.446)*.157

    sheet(-548.329,-508.242,-473.446,-454.965,north)
    sheet(-508.501,-485.611,-473.446,-458.652,court)
    sheet(-548.341,-528.446,-483.894,-478.662,south)
    sheet(-529.641,-490.891,-489.704,-478.662,south)
    sheet(-548.824,-485.341,-478.662,-473.446,ridge)
    # Exposed end of the high west roof where the courtyard wing steps down.
    shoulder=Run((-508.711,-473.446),(-508.711,-460.191))
    for j in range(10):
        a,b=(shoulder.length*t/10 for t in (j,j+1))
        y0,y1=shoulder.o.y+a,shoulder.o.y+b
        s.glass.add([shoulder.p(.012,u,h(y)) for u,y,h in
                     ((a,y0,court),(b,y1,court),(b,y1,north),(a,y0,north))],
                    [(0,1,2,3)],s.rng.choice(s.daylight))
        shoulder.box(c.frames,.061,a,(court(y0)+north(y0))/2,.133,.068,north(y0)-court(y0),s.dark)
        s.stats['panes']+=1

    # Full-height glazing is split at every change of roof gradient.
    walls=s.volume(MAR3,77.924,80.779,s.stone)
    for j,w in enumerate(walls):
        cuts=[0.,w.length]
        dy=w.p(0,1,0).y-w.o.y
        if abs(dy)>.3:
            cuts.extend(t for t in ((y-w.o.y)/dy for y in (-478.662,-473.446))
                        if .022<t<w.length-.022)
            cuts.sort()
        for x0,x1 in zip(cuts,cuts[1:]):
            p=w.p(0,(x0+x1)/2,0)
            h=south if p.y<-478.662 else ridge if p.y<-473.446 else north if p.x<-509 else court
            if j==2:
                h=north
            n=max(1,round((x1-x0)/1.363))
            for i in range(n):
                a,b=(x0+(x1-x0)*t/n for t in (i,i+1))
                h0,h1=h(w.p(0,a,0).y)-.208,h(w.p(0,b,0).y)-.208
                w.panel(s.shell,a,b,80.648,h0,h1,0,s.black)
                w.panel(s.glass,a+.023,b-.023,80.757,h0-.061,h1-.061,.042,s.rng.choice(s.daylight))
                s.stats['panes']+=1
                for u,v in ((a,h0),(b,h1)):
                    w.box(c.frames,.098,u,(80.703+v)/2,.179,.051,v-80.703,s.dark)
                s.beam(w.p(.096,a,h0-.054),w.p(.096,b,h1-.054),.177,.083,s.dark)
                for z in (80.769,83.119,85.144,87.347):
                    if z<min(h0,h1)-.107:
                        w.box(c.frames,.092,(a+b)/2,z,.17,b-a,.072,s.dark)
            s.solid('Glazed wall contact',w.p(-.101,(x0+x1)/2,82.328),
                    (.31,x1-x0+.04,3.728),w.r)

    # Clerestory above the two lower wings. The east return is open below.
    for x0,x1,y,fn in ((-546.854,-492.212,-478.661,south),
                           (-509.112,-545.731,-473.445,north),
                           (-486.991,-509.112,-473.445,court)):
        w=Run((x0,y),(x1,y))
        c.ribbon(w,.026,w.length-.025,fn(y)-.131,ridge(y)-fn(y)-.121,
                 round(w.length/1.436),.043,s.dark,None)
    for i in range(11):
        x=-544.88+i*5.659
        s.beam((x,-478.433,ridge(-478.433)-.411),(x,-473.603,ridge(-473.603)-.411),
               .204,.342,cedar[3])
    # Local ashlar fin, flared wood struts and the single round post.
    for x0,x1,y,z in ((-495.183,-486.227,-473.592,88.985),(-547.112,-541.623,-473.116,89.54)):
        c.faces.box(((x0+x1)/2,y,(z+79.77)/2),(x1-x0,.484,z-79.77),s.stone)
        for w in (Run((x0,y-.241),(x1,y-.241)),Run((x1,y+.241),(x0,y+.241)),
                  Run((x1,y-.241),(x1,y+.241))):
            ashlar.ashlar(w,80.381,z,.258)
        s.solid('Stone blade',((x0+x1)/2,y,(z+79.77)/2),(x1-x0,.52,z-79.77))
    s.put(ashlar.stones,'Hewn block screens')
    s.trim.stem((-487.624,-478.036,80.095),(-487.624,-478.036,88.477),.217,.193,cedar[2],14)
    s.solid('Timber post',(-487.624,-478.036,84.126),(.393,.393,8.694))
    for j,h in ((1,court),(3,north),(11,south)):
        w=walls[j]
        n=round(w.length/5.488)
        for i in range(n):
            u=w.length*(i+.5)/n
            if j==3 and abs(u-7.091)<1.51:
                continue
            z=h(w.p(1.072,u,0).y)-.391
            s.beam(w.p(.464,u,80.365),w.p(1.227,u,z),.253,.323,s.rng.choice(cedar))
            s.beam(w.p(.031,u,z-.092),w.p(1.471,u,z),.352,.219,cedar[2])
            w.box(s.site,.455,u,80.52,.427,.401,.602,s.stone)
            s.solid('Battered timber',w.p(.666,u,82.066),(.778,.338,3.81),w.r)
    for j,p in ((3,(-516.109,-458.11)),(12,(-492.196,-475.131))):
        w=walls[j]
        s.door(w,p,s.ground(*p)+.023,1,.243)


def four(c):
    s=c.s
    # Historical partitions are shared diagonals inside the modern perimeter.
    tower=MAR4[31:42]+MAR4[7:18]
    wall=s.volume(tower,77.116,129.185,c.grey)
    for j,w in enumerate(wall):
        kind={1:'corner',3:'rib',4:'slit',5:'pair',6:'ochre',10:'pair',12:'corner',14:'rib',
              15:'corner',16:'pair',17:'corner',19:'slit',21:'pair'}.get(j,'return')
        c.high(w,80.787,129.185,18,kind,6 if j in (10,21) else 0)
    c.head(-414.374,-508.198,11.914,7.351,129.185,131.44)
    c.portal(wall[17],(-421.37,-518.287))
    c.portal(wall[3],(-401.187,-508.057))
    for pts,bottom,top,faces in ((MAR4[41:]+MAR4[:8],80.572,94.69,{3:'brick',8:'end',11:'arcade'}),
                                 (MAR4[17:32],81.029,96.65,{3:'brick',8:'end',11:'brick'})):
        for i,w in enumerate(s.volume(pts,77.19,top,c.grey)[:-1]):
            c.low(w,bottom,top,5,faces.get(i,'return'))


def build(scene):
    s=Site(scene,'MAR3','VBL10088',355,'Marine · Commonsblock and east tower',MODULE,
           'MAR3 and MAR4 outlines. VBST10089 VBST10248 VBST10657 VBST10684. NRCan and UBC Properties')
    s.stats.update(roof_peak_m=89.175,east_uid='VBL10217',east_deck_m=129.185,
                   east_head_m=131.44,north_wing_m=94.69,south_wing_m=96.65)
    c=Marine(s)
    commons(c)
    four(c)
    c.finish()
    s.eye('MarineCommons',-467.579,-480.467,(-492.171,-474.793,84.662),24.128)
    s.eye('MarineFour',-455.217,-497.342,(-422.011,-507.362,98.753),19.427)
    return s.finish()


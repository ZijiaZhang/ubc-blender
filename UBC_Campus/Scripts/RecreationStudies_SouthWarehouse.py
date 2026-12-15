"""South Campus Warehouse, the old relocated Field House."""
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Site, Run, scan_table
from RecreationStudies_Outbuildings import Cladding


MODULE='SouthWarehouseMall'
VIEWS=('WarehouseStreet','WarehouseSide')
SCANS=scan_table('SCWH')

SCWH = [
    (318.456,-2826.538),(290.537,-2785.782),(261.899,-2805.513),(289.576,-2846.436)]


def lattice(c,w,u,width,lo,hi,panels,old=False):
    s=c.s
    a=u-width/2
    pitch=width/panels
    for j in range(panels):
        b=a+j*pitch
        if old:
            c.wall(w.interval(b+.024,b+pitch-.024),lo,hi,c.cedar,.893,1,.203,False)
        else:
            s.window(w,b+.042,b+pitch-.042,lo+.047,hi-.042,3,
                     tuple(lo+(hi-lo)*i/4 for i in (1,2,3)),.177,s.rail,False)
        w.box(c.flash,.222,b,(lo+hi)/2,.176,.084,hi-lo,s.pearl)
    w.box(c.flash,.222,a+width,(lo+hi)/2,.176,.084,hi-lo,s.pearl)
    for z in (lo,hi):
        w.box(c.flash,.219,u,z,.247,width+.137,.097,s.pearl)
    w.box(c.flash,.242,u,hi+.093,.358,width+.316,.081,s.rail)


def shed(c,tar,w,z,front=False):
    s=c.s
    L=w.length
    w.box(c.courses,.022,L/2,(z+57.871)/2,.068,L,z-57.871,tar[2])
    n=round(L/.663)
    for j in range(n):
        a,b=L*j/n,L*(j+1)/n
        w.panel(c.courses,a+.006,b-.006,57.993,z-.049,z-.049,.058,s.rng.choice(tar))
        k=s.rng.choice(c.silver) if front else tar[4]
        w.box(c.ribs,.096,a,(z+57.946)*.5,.081,.082,z-57.946,k)
        if j%3==0:
            w.box(c.weather,.137,a,58.271,.009,.081,.708,s.stain)
    w.box(c.flash,.117,L/2,z-.059,.283,L+.205,.152,s.pearl)
    w.box(c.flash,.085,L/2,58.231,.183,L+.142,.11,s.stain)


def build(scene):
    s=Site(scene,'SCWH','VBL10077',385,'Nurseries · South Campus Warehouse',MODULE,
           'UBC SCWH and VBST10078. DP25024 Appendix D pp 8 9 11. 1947 Field House')
    c=Cladding(s)
    tar=c.range('Aged felt siding',(.035,.033,.032),.886,.012)
    p=Plan(*SCWH[:2])
    s.stats.update(roof_peak_m=68.29,low_end_m=64.981,eave_m=67.621)
    walls=s.volume(SCWH,55.892,64.779,s.stain)
    # Local section has a shallow ridge, with a step over the short return.
    c.deck(p,-.167,5.861,-.173,35.207,64.921,64.981,c.felt)
    main=[p.xy(5.784,0),SCWH[1],SCWH[2],p.xy(5.784,35.033)]
    s.volume(main,64.756,67.619,tar[3],False)
    c.gable(Plan(*main[:2]),43.624,34.947,67.621,68.207,tar,.163,c.felt)
    front=walls[1]
    shed(c,tar,front,67.637,True)
    shed(c,tar,walls[3],64.914)
    for j in (0,2):
        w=walls[j]
        low=5.784
        if not j:
            a,b=w.interval(0,low),w.interval(low,w.length)
        else:
            a,b=w.interval(w.length-low,w.length),w.interval(0,w.length-low)
        shed(c,tar,a,64.914)
        shed(c,tar,b,67.649)
        c.downpipe(a,a.length-.412,57.82,64.835)
        for i in range(8):
            u=(i+.5)*b.length/8
            lattice(c,b,u,2.257,60.557,63.325,2)
            s.window(b,u-1.093,u+1.093,63.419,64.993,2,(64.172,),.178,s.pearl,False)
            if i in (2,6):
                b.box(s.lights,.39,u,65.431,.79,.062,.067,s.rail)
                b.box(s.lights,.751,u,65.348,.219,.242,.109,s.pearl)
                b.box(s.lights,.752,u,65.289,.196,.21,.027,s.white)
        c.downpipe(b,b.length-.444,58.096,67.506)
        for z in (65.849,66.042):
            b.box(c.flash,.189,b.length*.5,z,.182,b.length,.099,s.pearl)
    for z in (65.849,66.042):
        front.box(c.flash,.188,front.length*.5,z,.184,front.length+.103,.101,s.white)
    for u in (2.076,5.927,9.921,13.713):
        lattice(c,front,u,2.296,60.769,62.734,2)
        s.window(front,u-1.116,u+1.116,62.836,64.551,2,(63.703,),.189,s.pearl,False)
    for i,u in enumerate((22.896,26.973,31.055)):
        lattice(c,front,u,2.125,62.621,64.47,2,i==0)
    lattice(c,front,18.681,4.983,62.667,64.54,4)
    # White weathered boarding under the tall gridded lights.
    fill=c.range('Chalked timber',(.505,.488,.439),.844,.012)
    for j in range(20):
        front.box(c.courses,.193,16.694+.21*j,60.314,.09,.203,4.304,s.rng.choice(fill))
    for u in (16.532,18.681,20.818):
        front.box(c.flash,.248,u,60.341,.134,.123,4.394,s.stain)
    for z in (58.366,60.354,62.483):
        front.box(c.flash,.261,18.681,z,.107,4.269,.092,s.al)
    s.door(front,(275.383,-2796.677),s.ground(275.383,-2796.677)+.041,1,.361,True)
    for u in (15.785,21.642):
        front.box(c.flash,.154,u,62.819,.32,.143,6.174,s.pearl)
    for u in (4.078,11.181,18.225,25.206,31.644):
        lattice(c,walls[3],u,2.323,60.371,62.661,2)
    # Weathered timber and precast blocks along the outer gravel margin.
    for i in range(3):
        x,y=55.287+i*2.157,4.119
        q=p.xy(x,y)
        z=s.ground(*q)-.067
        p.box(s.site,x,y,z+.463,1.987,.865,.926,s.stone)
        s.solid('Block stop',p.p(x,y,z+.463),(.864,1.988,.926),p.w.r)
        for d in (-.622,.622):
            p.box(c.flash,x+d,y,z+.951,.229,.249,.075,s.stain)
    c.finish()
    s.eye('WarehouseStreet',269.853,-2785.34,(276.6,-2796.011,62.434),20.864)
    s.eye('WarehouseSide',297.689,-2788.79,(303.424,-2805.767,62.471),23.218)
    return s.finish()


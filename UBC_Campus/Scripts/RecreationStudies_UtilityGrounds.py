"""Public outer envelopes at Stadium Road and University Boulevard."""
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Form, Site, scan_table
from RecreationStudies_Outbuildings import Cladding


MODULE='UtilityGroundsMall'
VIEWS=('ResearchExterior','WaterExterior')
SCANS=scan_table('GASG')

GASG = [
    (-101.915,-1381.032),(-101.913,-1362.671),(-113.163,-1362.671),(-113.165,-1381.031)]

PUMP = [
    (-171.49,-256.498),(-171.487,-243.729),(-179.916,-243.727),(-179.92,-256.496)]


def stadium(c):
    s=c.s
    walls=s.volume(GASG,82.613,87.498,s.stone)
    p=Plan(*GASG[:2])
    # Generic stepped roof and simple opaque panels on the surveyed exterior.
    for j,w in enumerate(walls):
        c.wall(w,84.661,87.439,c.sand,.838,4)
        w.box(c.flash,.089,w.length/2,84.561,.207,w.length+.087,.143,s.stain)
    p.rectangle(s,-.002,18.364,0.,6.593,87.462,89.468,c.azure[1],False)
    for j in range(19):
        p.box(c.ribs,(j+.5)*18.364/19,-.035,88.424,.087,.096,1.933,c.azure[3])
        p.box(c.ribs,(j+.5)*18.364/19,6.607,88.424,.071,.083,1.933,c.azure[1])
    c.deck(p,-.146,18.467,-.124,6.784,89.619,89.572,c.slates)
    c.deck(p,-.091,18.441,6.456,11.376,88.769,87.874,c.silver)
    for x,order in ((0.,-1),(18.364,1)):
        c.courses.add([p.p(x,y,z) for y,z in ((6.559,87.371),(11.254,87.371),
                                              (11.254,87.811),(6.559,88.704))],
                      [tuple(range(4))[::order]],c.sand[2])


def scrim(c,w,n,is_west):
    s=c.s
    L=w.length
    lo=92.724
    # The visual screen is separate from the dark backing lights. Very
    # narrow verticals break the long horizontal ribbons into fine modules.
    w.box(c.courses,.097,L/2,96.112,.171,L,6.714,c.azure[1])
    a,b=(.789,L-.911) if is_west else (.325,L-1.719)
    s.window(w,a,b,94.341,98.404,n,(95.341,97.842),.223,s.dark,False)
    s.beam(w.p(.287,a+.625,94.574),w.p(.287,b-.632,98.247),.116,.126,s.al)
    s.beam(w.p(.287,a+.625,98.247),w.p(.287,b-.632,94.574),.116,.126,s.al)
    for i in range(n+1):
        u=i*L/n
        w.box(c.ribs,.423,u,96.118,.162,.058,6.743,s.rail)
        for j in range(3):
            w.box(c.flash,.291,u,93.818+j*2.321,.296,.078,.085,s.dark)
    for j in range(58):
        z=lo+.057+.1162*j
        w.box(c.ribs,.451,L/2,z,.071,L,.037 if 14<j<48 else .084,
              c.slates[2] if j%4 else c.slates[1])
    for i in range(n*5):
        w.box(c.ribs,.486,(i+.5)*L/(n*5),96.121,.037,.016,6.756,s.al)
    for z in (92.736,94.734,95.818,97.438,98.657,99.483):
        w.box(c.flash,.437,L/2,z,.196,L+.109,.057,s.rail)
    # Lower street glazing is a closed facade with a recessed concrete curb.
    span=(1.307,L-.376) if is_west else (.177,L-1.939)
    s.window(w,*span,89.981,92.644,n-2,(),.103,s.dark,False)
    for i in range(1,n-2):
        u=span[0]+i*(span[1]-span[0])/(n-2)
        if i%3==0:
            w.box(c.flash,.149,u,91.274,.109,.118,2.664,s.rng.choice(c.sand))
    w.box(c.flash,.236,L/2,92.679,.683,L+.631,.114,s.dark)
    w.box(c.courses,.119,L/2,89.796,.331,L+.022,.411,s.stain)


def boulevard(c):
    s=c.s
    p=Plan(*PUMP[:2])
    walls=s.volume(PUMP,88.362,98.701,s.dark)
    for j,w in enumerate(walls):
        L=w.length
        if j in (2,3):
            scrim(c,w,13 if j==2 else 8,j==2)
        else:
            n=12 if not j else 8
            for i in range(n):
                a,b=(L*t/n for t in (i,i+1))
                for z0,z1 in ((89.701,92.692),(92.714,94.709),(94.727,97.426),(97.447,99.454)):
                    w.box(c.courses,.061,(a+b)/2,(z0+z1)/2,.128,b-a-.024,z1-z0,c.slates[1+(i+j)%3])
                w.box(c.ribs,.143,a,94.692,.044,.026,9.467,s.rail)
        w.box(c.flash,.172,L/2,99.492,.716,L+.671,.136,s.rail)
        w.box(s.shell,-.029,L/2,99.086,.193,L,.836,s.dark)
    c.deck(p,.142,12.647,.113,8.326,98.799,98.718,c.felt,1.188)


def build(scene):
    s=Site(scene,'GASG','VBL10410',445,'Campus · Research and boulevard exteriors',MODULE,
           'Public external silhouettes. UBC DP19019 A301 and UBC Facilities 2021 street photographs')
    c=Cladding(s)
    s.stats.update(roof_peak_m=89.643,secondary_uid='VBL10420',secondary_parapet_m=99.56)
    stadium(c)
    boulevard(c)
    c.finish()
    s.eye('ResearchExterior',-122.873,-1353.847,(-109.528,-1368.979,86.979),26.541)
    s.eye('WaterExterior',-190.381,-265.569,(-178.349,-253.076,94.713),24.916)
    return s.finish()


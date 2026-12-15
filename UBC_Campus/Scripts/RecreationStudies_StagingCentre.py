"""Nurseries Road, low exterior shell on the public SERC survey footprint."""
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Site, scan_table
from RecreationStudies_Outbuildings import Cladding


MODULE='StagingCentreMall'
VIEWS=('StagingNorth','StagingEast')
SCANS=scan_table('SERC')

SERC = [
    (492.544,-3039.052),(493.038,-3026.337),(485.055,-3026.026),(484.603,-3035.472),(484.447,-3038.729),
    (484.447,-3038.737)]


def build(scene):
    s=Site(scene,'SERC','VBL10123',395,'Nurseries · Staging research centre',MODULE,
           'UBC SERC. VBST10143 combined with the current plan and NRCan DEM and DSM')
    s.stats.update(roof_peak_m=56.543,eave_m=55.453)
    c=Cladding(s)
    p=Plan(*SERC[:2])
    walls=s.volume(SERC,49.443,55.486,s.stone)
    for i,w in enumerate(walls):
        if w.length<.105:
            continue
        c.wall(w,51.646,55.447,c.silver,.927,5)
        w.box(c.flash,.092,w.length/2,51.563,.212,w.length+.044,.137,c.slates[0])
        w.box(c.flash,.074,w.length/2,51.284,.159,w.length+.016,.066,s.stain)
        if i in (0,2,3):
            w.box(c.flash,.192,w.length/2,55.198,.447,w.length,.174,s.al)
            w.box(c.flash,.398,w.length/2,55.235,.099,w.length+.123,.174,s.rail)
        if i in (0,2):
            for u in (.401,w.length-.418):
                c.downpipe(w,u,51.105,55.176,.247)
    c.gable(p,12.725,8.047,55.453,56.461,c.silver,.374,c.azure)
    for i,spans in ((0,[(.964,3.487),(4.379,6.902),(7.799,10.322)]),
                    (1,[(.789,3.419),(4.482,7.112)]),(5,[(2.005,5.966)])):
        w=walls[i]
        for a,b in spans:
            s.window(w,a,b,53.159,54.611,3,(54.16,),.203,s.pearl)
            w.box(s.trim,.248,(a+b)/2,54.739,.508,b-a+.226,.146,c.azure[2])
            w.box(s.trim,.218,(a+b)/2,53.092,.344,b-a+.153,.128,c.slates[1])
            for t in (a-.055,b+.055):
                w.box(s.trim,.146,t,53.88,.274,.092,1.536,s.pearl)
    # Less exposed side is left as plain folded panels.
    w=walls[2]
    for i in range(3):
        a=1.567+2.191*i
        w.box(s.trim,.162,a,52.703,.104,2.077,2.186,c.azure[3])
        for z in (51.646,53.776):
            w.box(s.trim,.207,a,z,.136,2.094,.062,s.al)
        for u in (a-.978,a+.978):
            w.box(s.trim,.209,u,52.716,.113,.052,2.172,s.rail)
    for i in (0,1,5):
        w=walls[i]
        n=round(w.length/1.516)
        for j in range(n):
            p0,p1=(w.p(.149,w.length*t/n,0) for t in (j,j+1))
            u,v=w.p(.874,w.length*j/n,0),w.p(.874,w.length*(j+1)/n,0)
            a=[(p.x,p.y,s.ground(*p.xy)+.017) for p in (p0,u,v,p1)]
            s.site.add(a,[(0,1,2,3)],c.dust[j%4])
            for k in range(17):
                x=w.length*(j+s.rng.uniform(.011,.983))/n
                pos=w.p(s.rng.uniform(.22,.861),x,0)
                level=s.ground(*pos.xy)+.025
                w.box(s.site,s.rng.uniform(.211,.838),x,level,.034,.048,.021,s.rng.choice(c.dust))
    c.finish()
    s.eye('StagingNorth',493.948,-3013.754,(488.451,-3027.362,53.677),29.066)
    s.eye('StagingEast',506.614,-3039.296,(492.055,-3033.149,53.312),30.625)
    return s.finish()


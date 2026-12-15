"""Environmental precinct. Roof silhouettes and exterior planes only."""
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Site, scan_table
from RecreationStudies_Outbuildings import Cladding
from RecreationStudies_EnvironmentalCourt import outbuilding


MODULE='EnvironmentalNorthMall'
VIEWS=('EnvironmentalNorth','EnvironmentalEdge')
SCANS=scan_table('ENV6')

RETURN0 = [
    (375.12,-3187.974),(377.263,-3180.751),(367.658,-3178.052),(365.436,-3185.513)]

RETURN1 = [
    (358.848,-3179.084),(359.721,-3176.385),(351.148,-3173.845),(350.196,-3176.465)]

RETURN2 = [
    (365.515,-3170.432),(366.656,-3166.652),(355.355,-3163.13),(354.085,-3167.019)]

RETURN3 = [
    (375.834,-3173.607),(377.501,-3167.892),(372.024,-3166.543),(370.278,-3172.099)]

ENV7 = [
    (356.813,-3200.604),(352.547,-3190.43),(350.193,-3191.417),(349.747,-3190.354),(335.407,-3196.368),
    (335.982,-3197.739),(332.079,-3199.375),(336.216,-3209.241)]


def hall(c):
    s=c.s
    k=c.range('Painted steel',(.212,.241,.227),.611,.196)
    walls=s.volume(ENV7,46.631,52.979,s.stone)
    for j,w in enumerate(walls):
        L=w.length
        c.wall(w,49.128,52.906,k,.787,4)
        w.box(c.flash,.103,L/2,49.081,.263,L+.191,.148,s.tread)
        w.box(c.flash,.086,L/2,52.971,.371,L+.188,.203,s.stain)
        w.box(c.flash,.079,L/2,53.119,.416,L+.271,.083,s.al)
        if j in (0,3,6,7):
            count=round(L/3.37)
            for i in range(count):
                a,b=(L*t/count for t in (i,i+1))
                w.box(c.ribs,.177,a,50.997,.193,.163,3.773,k[1])
                w.box(c.courses,.033,(a+b)/2,48.543,.076,b-a-.028,1.041,s.tread)
                if j in (3,7):
                    s.window(w,a+.476,b-.359,51.364,52.318,3,(),.214,s.pearl)
                    w.box(c.flash,.238,(a+b)/2,52.414,.344,b-a-.522,.103,c.slates[1])
            for u in (.407,L-.491):
                c.downpipe(w,u,48.287,52.841,.214)
    p=Plan(ENV7[7],ENV7[0])
    c.deck(p,.121,p.w.length-.14,.148,10.485,53.066,53.012,c.felt,1.207)
    for j in (1,5):
        w=walls[j]
        w.box(c.ribs,.118,w.length/2,51.407,.171,w.length,.107,s.al)


def build(scene):
    s=Site(scene,'ENV6','VBL10413',435,'Nurseries · Environmental north',MODULE,
           'Public survey VBST10676 four silhouettes and VBST10024. Current UBC footprint. NRCan heights')
    c=Cladding(s)
    s.stats.update(roof_peak_m=50.717,detached_parts=4,hall_uid='VBL10019',hall_roof_m=53.161)
    for outline,k in ((RETURN0,c.silver),(RETURN1,c.sand),(RETURN2,c.azure),(RETURN3,c.silver)):
        outbuilding(c,outline,k,50.707)
    hall(c)
    c.finish()
    s.eye('EnvironmentalNorth',383.801,-3156.457,(370.428,-3173.627,49.924),27.691)
    s.eye('EnvironmentalEdge',321.821,-3209.931,(338.136,-3202.245,50.728),24.049)
    return s.finish()


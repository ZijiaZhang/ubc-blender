"""Small raised public-facing office and four detached low silhouettes."""
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Site, scan_table
from RecreationStudies_Outbuildings import Cladding


MODULE='EnvironmentalCourtMall'
VIEWS=('EnvironmentalCourt','EnvironmentalPlanting')
SCANS=scan_table('ENV4')

ENV4 = [
    (332.741,-3192.752),(327.732,-3181.468),(324.431,-3182.933),(329.44,-3194.218)]

OUT0 = [
    (393.128,-3240.349),(396.542,-3228.889),(394.334,-3228.231),(390.92,-3239.691)]

OUT1 = [
    (371.414,-3232.946),(375.034,-3221.74),(372.826,-3221.083),(369.207,-3232.289)]

OUT2 = [
    (376.716,-3235.277),(380.258,-3223.96),(378.05,-3223.302),(374.509,-3234.619)]

OUT3 = [
    (387.754,-3238.417),(391.168,-3226.957),(388.96,-3226.298),(385.546,-3237.759)]


def office(c):
    s=c.s
    p=Plan(*ENV4[:2])
    walls=s.volume(ENV4,47.438,51.729,s.stone)
    for j,w in enumerate(walls):
        c.wall(w,49.074,51.687,c.sand,.356,1,.063)
        w.box(c.flash,.144,w.length/2,49.021,.314,w.length+.165,.151,s.stain)
        if j in (0,2):
            for u in (.286,w.length-.284):
                c.downpipe(w,u,48.602,51.495,.22)
        spans=[(1.138,3.394),(4.857,7.113),(8.646,10.902)] if j in (0,2) else [(.819,2.697)]
        for a,b in spans:
            s.window(w,a,b,49.798,51.112,2,(50.686,),.183,s.pearl)
            w.box(c.flash,.211,(a+b)/2,49.729,.297,b-a+.124,.067,s.rail)
            w.box(c.flash,.252,(a+b)/2,51.235,.544,b-a+.286,.114,c.azure[1])
    c.deck(p,-.236,12.574,-.237,3.853,51.844,51.968,c.silver)
    for y in (-.176,3.788):
        p.box(c.flash,6.169,y,51.715,12.732,.152,.182,c.azure[3])


def outbuilding(c,pts,k,top):
    s=c.s
    edge=s.volume(pts,46.212,top-.142,s.stain)
    for w in edge:
        c.wall(w,top-2.466,top-.141,k,.678,4)
        for z in (top-.123,top-2.438):
            w.box(c.flash,.106,w.length/2,z,.171,w.length+.244,.108,k[0])
        for u in (.074,w.length-.074):
            w.box(c.flash,.128,u,top-1.284,.187,.127,2.411,k[2])
    s.shell.add([(*p,top-.032) for p in pts],[tuple(range(4))],c.slates[3])
    for w in edge:
        w.box(c.flash,-.016,w.length/2,top-.047,.285,w.length+.182,.114,s.al)
    # Shallow raised seams use the true trapezoidal survey endpoints.
    a,b=edge[0],edge[2]
    for i in range(1,15):
        s.beam(a.p(0,a.length*i/15,top-.029),b.p(0,b.length*(1-i/15),top-.029),
               .027,.038,c.slates[2],c.flash)


def build(scene):
    s=Site(scene,'ENV4','VBL10400',425,'Nurseries · Environmental court',MODULE,
           'UBC public outlines and contours. VBST10497 and the four parts of VBST10677')
    c=Cladding(s)
    s.stats.update(roof_peak_m=51.989,secondary_uid='VBL10406',detached_parts=4,part_peak_m=50.056)
    office(c)
    for ring,k in ((OUT0,c.silver),(OUT1,c.azure),(OUT2,c.silver),(OUT3,c.sand)):
        outbuilding(c,ring,k,50.056)
    # A weathered gravel strip and low tufts break up the office's plinth.
    w=Plan(*ENV4[:2]).w
    plants=c.range('Roadside grass',(.117,.141,.052),.946,.003)
    for i in range(19):
        a,b=(w.length*t/19 for t in (i,i+1))
        points=[]
        for d,u in ((.114,a),(.638,a),(.638,b),(.114,b)):
            p=w.p(d,u,0)
            p.z=s.ground(*p.xy)+.017
            points.append(p)
        s.site.add(points,[(0,1,2,3)],c.dust[i%5])
        if i%4:
            for j in range(9):
                p=w.p(s.rng.uniform(.191,.487),s.rng.uniform(a,b),0.)
                h=s.ground(*p.xy)
                s.site.stem((p.x,p.y,h-.022),(p.x+s.rng.uniform(-.173,.173),
                            p.y+s.rng.uniform(-.159,.159),h+s.rng.uniform(.092,.361)),
                            .035,.003,s.rng.choice(plants),4)
    c.finish()
    s.eye('EnvironmentalCourt',336.193,-3177.314,(329.217,-3187.343,50.123),24.766)
    s.eye('EnvironmentalPlanting',364.468,-3217.867,(374.461,-3227.034,48.854),27.172)
    return s.finish()


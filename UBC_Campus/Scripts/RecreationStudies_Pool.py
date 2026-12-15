"""Exterior of the 2017 UBC Aquatic Centre, MacInnes Field.

Reference the as-built envelope to UBCV VBL10071. Read the older DP 13011
elevations for proportions, including the distinct soffit and roof folds.
"""
from math import ceil, cos, sin

from mathutils import Vector
from RecreationStudies_Fabric import Form, Run, Site, scan_table

MODULE = 'PoolMall'
VIEWS = ('PoolNorth','PoolSouth')
SCANS = scan_table('AQUA')


def build(scene):
    s = Site(scene,'AQUA','VBL10071',109,'University · UBC Aquatic Centre',MODULE,
             'UBCV VBL10071, MJMA + AOA DP 13011 A100 A104 A200 A300, UBC Properties and UBC Studios E13')
    assert len(s.pts)==12 and abs(s.peak-102.532)<.002
    sw,fold,ridge,se,ne,nw = [s.point(p) for p in (
        (303.217,-169.820),(327.743,-168.818),(357.649,-164.823),
        (393.687,-162.362),(393.685,-95.806),(303.221,-95.757))]
    X = [v[0] for v in (sw,fold,ridge,se)]
    stone,black,al,dark,white = s.stone,s.black,s.al,s.dark,s.white
    satin = s.basic('White powder coat',(.641,.677,.692),.274,.376)
    shade = s.basic('Shadow panel',(.268,.323,.356),.41,.36)
    join = s.basic('Batten recess',(.073,.117,.141),.50,.31)
    black_alu = s.basic('Perforated black',(.018,.022,.026),.46,.51)
    blue = s.basic('Cobalt marker',(.003,.065,.347),.36,.25)
    ink = s.basic('Ink',(.005,.015,.048),.49,.17)
    acid = s.basic('Frit strip',(.286,.406,.453),.305,.081)
    skylight = s.basic('Rooflight',(.166,.244,.28),.164,.43)
    field = [s.basic('Berm '+str(i),k) for i,k in enumerate(
        ((.052,.082,.012),(.111,.169,.023),(.166,.202,.054),(.072,.113,.019)))]
    folded, roof, frit, berm = (Form() for _ in range(4))
    s.stats.update(folded_panels=0, rooflights=0, grass_tufts=0, cycle_hoops=0)
    # Pin the roof perimeter to the six GIS corners. Top, drip edge and
    # glass head have their own profiles. The drip edge folds inwards.
    north = [(x,nw[1]+(ne[1]-nw[1])*(x-X[0])/(X[3]-X[0])) for x in X]
    south = [sw,fold,ridge,se]
    levels = (96.305,96.305,s.peak,99.241)
    top_n = [Vector((*p,z)) for p,z in zip(north,levels)]
    top_s = [Vector((*p,z)) for p,z in zip(south,levels)]
    eave_s = [Vector(p) for p in (
        (304.277,-169.027,95.428),(327.743,-167.617,91.815),
        (354.989,-164.337,97.852),(392.845,-161.958,94.79))]
    eave_n = [Vector(p) for p in (
        (304.277,-96.559,95.428),(327.743,-96.421,91.817),
        (354.989,-96.222,97.851),(392.845,-96.185,94.795))]

    def skin(a,b,c,d,pitch,material,depth=.019):
        """Continuous folded cladding. Adjacent strips share their edges."""
        n = max(1,round(max((b-a).length,(d-c).length)/pitch))
        for i in range(n):
            p,q = i/n,(i+1)/n
            t0,t1 = a.lerp(b,p),a.lerp(b,q)
            b0,b1 = c.lerp(d,p),c.lerp(d,q)
            folded.add([b0,b1,t1,t0],[(0,1,2),(0,2,3)],material)
            s.beam(b0,t0,depth,depth,al,folded)
            s.stats['folded_panels'] += 1
        s.beam(a,b,.11,.088,satin,folded)
        s.beam(c,d,.064,.054,al,folded)

    for i in range(3):
        skin(top_s[i],top_s[i+1],eave_s[i],eave_s[i+1],.447,satin,.042)
        skin(top_n[i+1],top_n[i],eave_n[i+1],eave_n[i],.447,satin,.042)
        a,b,c,d = top_s[i],top_s[i+1],top_n[i],top_n[i+1]
        roof.add([a,b,d,c],[(0,1,2),(0,2,3)],s.roof)
        if i>0:
            for j in range(1,93):
                t = j/93
                u,v = a.lerp(c,t),b.lerp(d,t)
                s.beam(u,v,.047,.049,satin,roof)
    skin(top_n[0],top_s[0],eave_n[0],eave_s[0],.399,satin,.032)
    skin(top_s[3],top_n[3],eave_s[3],eave_n[3],.491,satin,.042)
    # A104's central slot and the four-by-thirty glazed divisions visible
    # in the tilted view. The service roof is level to the west of the slot.
    x,y = 353.479,-130.237
    roof.box((x,y,101.834),(6.094,55.78,1.213),s.pearl)
    roof.box((x,y,102.463),(5.981,55.642,.091),dark)
    for i in range(4):
        for j in range(30):
            roof.box((x+(i-1.5)*1.47,y+(j-14.5)*1.846,102.513),(1.404,1.788,.037),skylight)
            s.stats['rooflights'] += 1
    for x,y,dx,dy in ((316.734,-109.01,8.643,4.713),(316.734,-150.764,8.034,2.274)):
        roof.box((x,y,96.71),(dx,dy,.812),s.pearl)
        roof.box((x,y,97.136),(dx+.117,dy+.117,.092),white)
        for k in range(5):
            roof.box((x,y-dy/2,96.467+k*.122),(dx-.502,.13,.079),shade)
    for x in (311.41,322.189):
        roof.box((x,-131.778,96.353),(.101,34.247,.123),s.stain)
    for y in (-114.702,-148.839):
        roof.box((316.793,y,96.353),(10.814,.101,.123),s.stain)

    # The interior of the centre is deliberately closed by the shaded
    # exterior glass. Every pane is independent to preserve its own UVs.
    def curtain(a,b,z0,z1,base,n,heads=(),tilt=0.,mullion=None,bands=False):
        w = Run(a,b)
        pitch = w.length/n
        tone = mullion or s.pearl
        s.solid('Curtain glass',w.p(-.107,w.length/2,(base+max(z0,z1))/2),
                (.351,w.length+.024,max(z0,z1)-base+.211),w.r)
        w.panel(s.shell,0,w.length,85.286,base,base,.004,s.stain)
        w.box(s.trim,.011,w.length/2,base,.259,w.length,.081,dark)
        for i in range(n):
            u,v = pitch*i,pitch*(i+1)
            za,zb = z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n
            def point(l,h,end):
                return w.p(.03+tilt*(h-base)/(end-base),l,h)
            limits = [(base,base)]+[(z,z) for z in heads]+[(za,zb)]
            for (l0,l1),(h0,h1) in zip(limits,limits[1:]):
                assert min(h0-l0,h1-l1)>.042
                s.glass.add([point(u,l0,za),point(v,l1,zb),point(v,h1,zb),point(u,h0,za)],
                            [(0,1,2,3)],s.rng.choice(s.daylight))
                s.stats['panes'] += 1
                s.beam(point(u,h0,za),point(v,h1,zb),.081,.052,tone)
            s.beam(point(u,base,za),point(u,za,za),.117,.07,tone)
            if bands:
                for t in (.996,1.028,1.064,1.101,1.137):
                    left,right = point(u,base+t,za),point(v,base+t,zb)
                    push = w.r.col[0]*.012
                    s.beam(left+push,right+push,.019,.012,acid,frit)
                for j in range(7):
                    w.box(frit,.057,u+pitch*(.1+j*.133),base+1.221,.014,.072,.059,acid)
        s.beam(point(w.length,base,z1),point(w.length,z1,z1),.117,.069,tone)
        return w

    # The west face leans back below the long flat eave. Glazing at the
    # southwest entry is recessed to the actual automatic-door location.
    west = curtain((306.515,-96.765),(306.515,-164.988),93.652,93.652,
                   87.211,32,(90.904,),tilt=-.543,mullion=al)
    skin(eave_n[0],eave_s[0],Vector((307.029,-96.765,93.652)),
         Vector((307.029,-164.988,93.652)),.358,white,.028)
    west.box(s.trim,-.279,62.687,91.008,.093,10.238,.116,white)
    s.sign(west,62.493,91.401,-.251,9.32,'UBC AQUATIC CENTRE',ink)
    entry = Run((306.652,-164.982),(306.652,-168.331))
    s.wall(entry,86.214,93.923,black)
    s.door(entry,(306.652,-166.847),88.221,1)
    s.window(entry,.126,3.22,90.625,93.826,2,d=.095,sill=False)
    s.window(entry,.042,1.164,88.31,90.493,1,d=.094,sill=False)
    s.window(entry,2.547,3.216,88.31,90.493,1,d=.094,sill=False)
    s.trim.box((306.509,-166.598,93.754),(1.419,3.326,.21),white)
    s.trim.box((306.334,-166.787,90.579),(.862,3.344,.102),al)
    s.strip((298.239,-166.847,88.186),(306.705,-166.847,88.217),3.179,seams=9)
    for side in (-1,1):
        s.site.box((302.478,-166.847+side*1.597,88.166),(8.411,.126,.092),s.stain)
    for i in range(12):
        s.site.box((300.428+i*.077,-166.847,88.201),(.031,3.139,.015),dark)
    # Distinct peak above the glass entrance, the low return over the
    # foyer, then the rising translucent competition-pool facade.
    s0,s1,s2,s3,s4 = [Vector(p) for p in (
        (306.657,-168.322,93.861),(309.989,-168.203,94.497),
        (327.743,-167.433,91.642),(354.989,-161.849,96.782),
        (392.826,-161.849,93.936))]
    lip = eave_s[0].lerp(eave_s[1],(s1.x-s0.x)/(s2.x-s0.x))
    skin(eave_s[0],lip,s0,s1,.374,white,.029)
    skin(lip,eave_s[1],s1,s2,.374,white,.029)
    skin(eave_s[1],eave_s[2],s2,s3,.428,white,.027)
    skin(eave_s[2],eave_s[3],s3,s4,.428,white,.027)
    skin(Vector((307.029,-164.988,93.652)),s0,eave_s[0],Vector((304.542,-168.764,95.17)),
         .316,white,.029)
    # Fine aquamarine source line along the deep soffit, visible in the
    # arrival photograph. The light housing is independent of the glazing.
    for a,b in ((s0,s1),(s1,s2),(s2,s3),(s3,s4)):
        s.beam(a,b,.142,.119,al,s.lights)
        drop = Vector((0.,-.066,-.059))
        s.beam(a+drop,b+drop,.044,.037,white,s.lights)
    curtain(tuple(s0.xy),tuple(s1.xy),s0.z,s1.z,88.161,2,(90.704,),mullion=al,bands=True)
    curtain(tuple(s1.xy),tuple(s2.xy),s1.z,s2.z,88.161,9,(90.704,),mullion=al,bands=True)
    curtain(tuple(s2.xy),tuple(s3.xy),s2.z,s3.z,88.165,13,(90.826,),bands=True)
    before = Vector((378.923,-161.849,94.987))
    after = Vector((381.017,-161.849,94.831))
    curtain(tuple(s3.xy),tuple(before.xy),s3.z,before.z,89.053,11,(91.617,),bands=True)
    curtain(tuple(after.xy),tuple(s4.xy),after.z,s4.z,89.053,6,(91.617,),bands=True)
    portal = Run(tuple(before.xy),tuple(after.xy))
    s.wall(portal,86.818,94.936,dark)
    s.door(portal,(379.965,-161.849),89.714,1)
    s.window(portal,.073,2.004,92.121,94.793,2,sill=False)
    s.strip((379.965,-173.121,88.891),(379.965,-169.112,89.03),3.854,seams=4)
    s.strip((379.965,-169.112,89.03),(379.965,-167.016,89.714),3.854,
            stairs=4,depth=.32,rails=(-1,1))
    s.strip((379.965,-167.016,89.714),(379.965,-161.853,89.714),3.854,
            rails=(-1,1),depth=.705,seams=5)
    for x in (377.957,381.973):
        s.site.box((x,-164.431,89.379),(.163,5.15,.743),stone)
        s.site.box((x,-164.431,89.783),(.189,5.201,.079),s.tread)

    # North arcade and service doors facing the student gymnasium. The
    # ramp route rises towards the transit stop at the eastern end.
    n0,n1,n2,n3 = [Vector(p) for p in (
        (306.515,-96.765,93.652),(327.743,-96.637,91.609),
        (354.989,-96.352,96.812),(392.826,-96.303,94.214))]
    for i,(a,b) in enumerate(zip((n0,n1,n2),(n1,n2,n3))):
        skin(eave_n[i+1],eave_n[i],b,a,.431,white,.022)
    north_low = Run(tuple(n1.xy),tuple(n0.xy))
    s.wall(north_low,85.734,91.625,s.stone)
    s.door(north_low,(312.837,-96.804),86.985,1,metal=True)
    s.door(north_low,(322.199,-96.648),87.091,1,metal=True)
    s.window(north_low,6.812,13.414,88.16,90.996,4,(89.965,))
    s.window(north_low,15.939,21.139,87.434,91.541,3,(90.601,))
    north_low.panel(s.shell,0,north_low.length,91.603,91.632,93.687,.005,s.pearl)
    s.door(west,(306.497,-100.378),87.091,1,metal=True)
    n_door = Run((330.289,-96.628),tuple(n1.xy))
    s.wall(n_door,85.628,91.785,stone)
    s.door(n_door,(329.029,-96.649),87.16,1)
    curtain(tuple(n2.xy),(330.289,-96.628),n2.z,92.061,87.31,12,(90.53,))
    n_east = Run(tuple(n3.xy),tuple(n2.xy))
    s.wall(n_east,85.921,94.212,s.stain)
    n_east.panel(s.shell,.001,n_east.length,94.186,n3.z,n2.z,0.,shade)
    s.door(n_east,(382.052,-96.323),89.422,1,metal=True)
    for a,b in ((.143,9.46),(12.1,37.671)):
        n_east.box(s.trim,.033,(a+b)/2,92.12,.081,b-a,4.123,black)
        for i in range(24):
            n_east.box(s.trim,.138,(a+b)/2,90.147+i*.175,.177,b-a,.081,shade)
        for j in range(ceil((b-a)/2)):
            n_east.box(s.trim,.191,a+j*2,92.123,.117,.081,4.24,al)

    # On the transit side the three GIS entrance markers sit on the
    # adjoining walk. Constrain their jambs to the wall and retain offsets.
    east = Run(tuple(s4.xy),tuple(n3.xy))
    s.wall(east,85.979,94.434,black_alu)
    skin(eave_s[3],eave_n[3],s4,n3,.461,white,.026)
    s.window(east,4.718,61.732,92.113,94.185,27,d=.131,tone=s.pearl)
    stops = ((396.449,-119.686),(396.839,-110.423),(395.347,-145.805))
    for xy in stops:
        h = s.ground(east.o.x,xy[1])+.087
        s.door(east,xy,h,1,d=.202,metal=True)
        s.strip((394.359,xy[1],s.ground(394.359,xy[1])+.027),(392.913,xy[1],h),1.564)
    for j in range(447):
        y = east.o.y+.069+j*.1464
        if all(abs(y-p[1])>.769 for p in stops):
            h = s.ground(392.976,y)-.123
            s.trim.box((392.933,y,(h+92.005)/2),(.199,.056,92.005-h),dark)
    s.trim.box((392.941,-129.075,92.081),(.354,65.528,.196),s.pearl)

    # E13 shows a blue 37 marker, wave stands and a grassy bank before
    # the stairs. Keep it clear of the primary east-west footway.
    x,y = 386.661,-175.247
    z = s.ground(x,y)
    s.site.box((x,y,z+1.331),(.392,.208,2.781),blue)
    s.site.box((x,y,z+.045),(.519,.376,.128),dark)
    s.solid('Marker',(x,y,z+1.331),(.392,.208,2.781))
    s.sign(Run((x-.231,y-.112),(x+.231,y-.112)),.231,z+2.451,.003,.308,'37')
    for x0,y,count in ((328.371,-175.92,7),(365.638,-175.89,8),(382.321,-175.516,4)):
        for i in range(count):
            x = x0+i*.747
            z = s.ground(x,y)
            for dx in (-.233,.233):
                s.line((x+dx,y,z-.059),(x+dx,y,z+.718),.032)
                s.line((x+dx,y,z-.022),(x+dx,y,z+.033),.09,dark)
            prev = (x-.233,y,z+.717)
            for j in range(1,11):
                a = j*.31415927
                nxt = (x-.233*cos(a),y,z+.717+.176*sin(a))
                s.line(prev,nxt,.032)
                prev = nxt
            if i+1<count:
                s.line((x+.233,y,z+.062),(x+.514,y,s.ground(x+.747,y)+.062),.033)
            s.stats['cycle_hoops'] += 1
        sx = x0+(count-1)*.3735
        s.solid('Cycle stand',(sx,y,s.ground(sx,y)+.443),(count*.747,.112,.893))
    for _ in range(1734):
        x,y = s.rng.uniform(337.,377.457),s.rng.uniform(-173.619,-165.496)
        if y > -169.058+.172*(x-337.) or s.tin.hit(*(s.M@Vector((x,y,0))).xy)[1]<0:
            continue
        z = s.ground(x,y)
        for i in range(6):
            a = s.rng.uniform(0.,6.283)
            r = s.rng.uniform(.051,.158)
            h = s.rng.uniform(.045,.145)
            u,v = r*cos(a),r*sin(a)
            berm.add([(x-.074*v,y+.074*u,z-.011),(x+.077*v,y-.077*u,z-.011),
                      (x+u*.62,y+v*.62,z+h),(x+u,y+v,z+h*.864)],
                     [(0,1,2),(2,1,3)],s.rng.choice(field))
        s.stats['grass_tufts'] += 1
    s.put(folded,'Folded cladding and ribbed soffits')
    s.put(roof,'Split roof and central skylight')
    s.put(frit,'Visibility markings')
    s.put(berm,'Grass at the south bank')
    s.eye('PoolNorth',404.348,-85.56,(383.63,-96.496,94.561),20.4)
    s.eye('PoolSouth',299.472,-186.321,(317.52,-168.181,92.415),21.1)
    s.stats['controller_legs'] = [
        ['AQUA main',299.2,-166.847,305.727,-166.847,0.,88.189,88.213],
        ['AQUA south steps',379.965,-172.674,379.965,-162.932,0.,88.911,89.712]]
    return s.finish()

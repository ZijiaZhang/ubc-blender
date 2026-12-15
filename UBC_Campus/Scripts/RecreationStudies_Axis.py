"""Axis and Stirling House, Iona Drive."""
from RecreationStudies_Chancellor import Flats
from RecreationStudies_Fabric import Site, Run, scan_table
from RecreationStudies_Estate import Plan

MODULE='AxisMall'
VIEWS=('AxisEntry','StirlingEntry')
SCANS=scan_table('AXIS')

AXIS = [
    (242.251,216.56),(242.243,226.008),(234.143,226.001),(234.143,225.498),(227.102,225.492),
    (227.101,226.162),(219.461,226.155),(219.465,222.306),(217.837,222.305),(217.844,214.232),
    (217.872,214.232),(217.872,213.828),(218.95,213.829),(218.955,207.228),(217.44,207.227),
    (217.443,203.837),(217.893,203.838),(217.898,197.707),(225.263,197.713),(225.266,195.019),
    (239.241,195.031),(239.24,196.705),(243.292,196.709),(243.285,204.203),(242.409,204.202),
    (242.407,206.851),(241.248,206.849),(241.243,213.063),(242.517,213.064),(242.514,216.561)]

STIR = [
    (255.128,277.479),(255.131,279.813),(249.938,279.819),(249.935,277.549),(244.444,277.557),
    (244.443,276.812),(241.913,276.815),(241.914,277.597),(224.293,277.619),(224.291,276.084),
    (218.935,276.091),(218.929,271.473),(220.231,271.472),(220.228,269.051),(219.782,269.051),
    (219.764,255.625),(220.12,255.625),(220.12,254.855),(222.142,254.852),(222.14,252.707),
    (233.242,252.693),(233.242,253.231),(246.779,253.214),(246.778,252.545),(258.092,252.671),
    (258.083,254.715),(260.137,254.708),(260.14,260.172),(261.25,260.161),(261.255,263.793),
    (260.114,263.795),(260.122,270.646),(261.214,270.644),(261.222,276.096),(255.96,276.103),
    (255.962,277.478)]


def axis(c):
    s=c.s
    # Concert's SK5.01 and SK6.02 name the occupied slab and elevator
    # separately. UBC's single maximum closely tracks the lower one.
    roof=126.15
    step=(roof-88.68)/14
    walls=s.volume(AXIS,83.811,roof,c.sand)
    for j,w in enumerate(walls):
        length=w.length
        w.box(c.ems,.028,length*.5,roof+.04,.243,length,.118,s.al)
        if j in (1,3,5,8,12,16,19,22,26):
            if j==3:
                c.stone(w,84.903,94.193)
            elif j==19:
                c.stone(w.interval(2.859,11.722),84.751,94.171)
            for i in range(14):
                h=88.68+i*step
                w.box(c.details,.011,length*.5,h,.046,length,.021,c.joint)
                u=2 if j!=19 else 4
                if j in (3,12,19,26):
                    c.floor(w,u,h,step,.106,.417,True)
                    if i%2==1:
                        w.box(c.details,.21,length*.5,h+step-.052,.619,length,.143,s.al)
                else:
                    c.floor(w,u,h,step,.542,.812)
            if j not in (1,3,12,19):
                c.floor(w,2,85.428,3.221,.297,.408,True)
        if j in (6,14,24,28):
            for i in range(15):
                z=88.68+(i-1)*step if i else 85.474
                c.bay(w,.293,w.length-.311,z+.468,z+step-.123,2)
        if j in (0,17):
            c.stone(w,84.695,88.689)
            c.floor(w,2,85.334,3.219,.191,.573,True)
            for i in range(14):
                c.floor(w,2,88.68+i*step,step,.411,.642)
    # A full-height stack at each exterior corner and two lower suites at
    # the middle of the side walls.
    for j,a,b in ((1,1.101,7.883),(8,.311,5.324),(16,.373,5.929),(22,.297,6.166)):
        w=walls[j]
        for i in range(14):
            c.balcony(w,a,b,88.68+i*step,1.713)
    for j in (12,26):
        for i in range(2):
            c.balcony(walls[j],.104,walls[j].length-.101,88.68+i*step,1.29)
    # Paired granite portals and two offset timber soffits on the north.
    w=walls[3]
    pin=(229.108,225.494)
    z=s.ground(*pin)+.411
    s.door(w,pin,z,1)
    c.bay(w,.214,3.978,z+.062,z+2.796,4,True)
    c.bay(w,5.667,6.769,z+.071,z+2.796,1)
    for x in (.12,4.218,6.981):
        w.box(c.details,.176,x,89.766,.485,.513,8.931,s.stone)
    c.awning(w,3.263,7.934,3.175,z+3.241)
    c.awning(w,8.043,15.174,3.283,z+3.068)
    for j in (1,):
        c.bay(walls[j],.457,walls[j].length-.432,z+.058,z+2.743,5,True)
    a=w.p(4.295,5.024,0)
    s.strip((a.x,a.y,s.ground(*a.xy)+.026),w.p(2.772,5.024,z),4.437,3,rails=(-1,1))
    s.strip(w.p(2.777,5.024,z),w.p(.05,5.024,z),4.457,seams=2)
    ramp=w.p(2.278,15.403,0)
    s.strip((ramp.x,ramp.y,s.ground(*ramp.xy)+.021),w.p(2.278,7.246,z),1.615,rails=(-1,))
    c.marker(w,10.98,3.867,s.ground(*w.p(3.868,10.98,0).xy),2.964,'axis','6090 IONA DRIVE')
    # West secondary entrance with paired ground level steps.
    q=walls[12]
    u=q.length/2
    t=q.p(.042,u,0)
    g=s.ground(*t.xy)+.871
    s.door(q,tuple(t.xy),g,2)
    for x in (.346,u+1.259):
        c.bay(q,x,x+1.591,g+.066,g+2.265,2)
    c.awning(q,.213,q.length-.177,2.551,g+2.733,s.dark)
    a=q.p(4.233,u,0)
    s.strip((a.x,a.y,s.ground(*a.xy)+.021),q.p(2.088,u,g),3.052,6,rails=(-1,1))
    s.strip(q.p(2.088,u,g),q.p(.021,u,g),3.057,seams=2)
    r=walls[19]
    c.bay(r,2.948,6.877,85.361,88.346,3,True)
    c.bay(r,7.35,11.459,85.363,88.337,3,True)
    for j in (1,5,17,21):
        w=walls[j]
        c.awning(w,-.489,w.length+.511,2.253,127.982,s.al)
        w.box(c.ems,.074,w.length/2,126.964,.213,w.length,1.692,c.sand)
    p=Plan((217.9,195.032),(239.222,195.032))
    plant=p.rectangle(s,6.865,18.286,7.319,23.671,126.101,130.342,s.roof,False)
    for w in plant:
        w.box(c.ems,.019,w.length*.5,130.392,.192,w.length,.101,s.al)
        for j in range(12):
            w.box(c.ems,.063,w.length*.5,128.364+j*.105,.174,w.length*.775,.079,s.pearl)
    p.rectangle(s,9.169,16.715,11.671,19.447,130.338,132.07,s.roof,False)
    s.eye('AxisEntry',232.147,238.029,(228.242,225.657,91.13),21.51)


def stirling(c):
    s=c.s
    c.frame=s.al
    # The north porch extends away from the actual door below the upper slab.
    edge=[Run(a,b) for a,b in zip(STIR,STIR[1:]+STIR[:1])]
    street=STIR[:5]+[(244.444,273.836),(239.739,273.844),(239.735,277.597)]+STIR[8:]
    lower=s.volume(street,82.101,86.671,s.tread)
    w=lower[5]
    pin=(242.168,273.841)
    g=s.ground(*pin)+.068
    s.door(w,pin,g,1)
    for a,b in ((.124,1.642),(2.977,4.548)):
        c.bay(w,a,b,g+.079,g+2.649,2,True)
    # Six translucent fields in depth carried on three dark rails.
    green=s.basic('Translucent canopy',(.257,.385,.374),.198,.329)
    for x in (-.376,2.349,5.074):
        w.box(c.details,3.251,x,86.486,6.499,.133,.167,c.paint)
    for i in range(7):
        w.box(c.details,1.076*i,2.349,86.498,.071,5.594,.11,c.paint)
        if i<6:
            for u in (.9865,3.7115):
                w.box(c.details,1.076*(i+.5),u,86.527,1.059,2.693,.029,green)
    for x in (.126,4.591):
        w.box(c.details,3.894,x,85.014,.494,.514,3.138,s.stone)
        c.stone(Run(tuple(w.p(4.14,x-.257,0).xy),tuple(w.p(4.14,x+.257,0).xy)),83.618,86.426)
        s.solid('Portico pier',w.p(3.894,x,85.041),(.494,.516,3.162),w.r)
    a=w.p(5.318,2.274,0)
    s.strip((a.x,a.y,s.ground(*a.xy)+.022),w.p(.029,2.274,g),3.692,seams=4)
    c.marker(w,7.861,5.323,s.ground(*w.p(5.323,7.861,0).xy),3.044,'STIRLING HOUSE','6080 Iona Drive')
    levels=(86.671,89.528,92.381,95.237,98.094,100.947,103.789)
    # The upper storey steps back behind projecting southeast and southwest
    # decks. Outer stone piers give way to pale render on the upper levels.
    s.volume(STIR,levels[0],levels[-1],c.clay,False)
    for j,w in enumerate(edge):
        if w.length<2.43:
            continue
        length=w.length
        if j not in (3,5):
            c.stone(w,83.752,89.513)
            n=max(1,round(length/3.419))
            c.floor(w,n,83.674,2.863,.499,.919)
        if j in (1,3,5,7,9,10,14,19,21,23,26,28,30,32,33):
            n=max(1,round(length/3.625))
            for i,z in enumerate(levels[:-1]):
                h=levels[i+1]-z
                tall=j in (3,5,14,21,28,32)
                c.floor(w,n,z,h,.109 if tall else .481,.457 if tall else .749,tall)
                w.box(c.details,.031,length/2,z,.098,length,.037,c.joint)
            w.box(c.ems,.184,length/2,levels[-1],.729,length+.012,.189,s.tread)
        if j in (1,10,26,32):
            for z in levels[1:-1]:
                c.balcony(w,.057,length-.063,z,1.681,True)
    for j in (19,23,7):
        w=edge[j]
        for x in (.236,w.length-4.977):
            for z in levels[1:-1]:
                c.balcony(w,x,x+4.691,z,1.943,True)
            c.awning(w,x-.356,x+5.004,2.297,103.859,s.pearl)
            for u in (x+.28,x+4.435):
                w.box(c.details,1.527,u,96.673,.311,.279,14.239,c.clay)
    p=Plan((219.767,252.638),(258.064,252.638))
    upper=p.rectangle(s,4.961,37.044,4.126,21.243,103.781,106.845,c.clay,False)
    for i,w in enumerate(upper):
        c.floor(w,8 if not i%2 else 4,103.828,3.002,.158,.461,True)
        w.box(c.ems,.321,w.length/2,106.961,.991,w.length+1.412,.225,s.tread)
        c.edge(w,1.126,.021,w.length-.021,103.949,True)
    p.box(c.ems,21.121,12.534,107.061,18.126,8.412,.218,s.stone)
    # Planted terrace edge. Varied foliage facets stay above the parapet.
    greens=[s.basic('Roof planting '+str(j),rgb,.913)
            for j,rgb in enumerate(((.071,.098,.034),(.147,.163,.057),(.068,.079,.035)))]
    for a,b in (((224.351,254.727),(256.734,254.727)),((221.818,257.589),(221.818,273.191)),
                ((258.375,259.131),(258.375,270.923))):
        w=Run(a,b)
        w.box(c.ems,0,w.length*.5,104.051,.782,w.length,.486,s.stone)
        for i in range(round(w.length/.154)):
            x=s.rng.uniform(.153,w.length-.149)
            y=s.rng.uniform(-.267,.267)
            c.ems.stem(w.p(y,x,104.266),w.p(y+.097,x+.064,104.439+s.rng.uniform(.022,.537)),
                       .277,.081,s.rng.choice(greens),5)
    s.eye('StirlingEntry',247.779,291.138,(242.471,276.436,89.014),22.6)


def build(scene):
    s=Site(scene,'AXIS','VBL10314',295,'Iona · Axis and Stirling House',MODULE,
           'UBC AXIS STIR. Concert SK5 and SK6. Iona Drive and NRCan surface observations')
    s.stats.update(roof_peak_m=132.07,axis_main_m=126.15,stirling_uid='VBL10289',stirling_peak_m=107.17)
    c=Flats(s)
    axis(c)
    stirling(c)
    c.finish()
    return s.finish()


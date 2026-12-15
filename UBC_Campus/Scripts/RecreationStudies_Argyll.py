"""Argyll House West and East. Independent road fronts and roof steps."""
from RecreationStudies_Chancellor import Flats
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Run, Site, scan_table

MODULE='ArgyllMall'
VIEWS=('ArgyllWest','ArgyllEast')
SCANS=scan_table('ARGW')

ARGW = [
    (343.11,269.564),(343.114,276.833),(332.814,276.836),(332.813,273.801),(326.933,273.803),
    (326.934,276.531),(314.74,276.534),(314.737,265.637),(315.654,265.753),(315.657,250.752),
    (317.509,250.75),(317.508,247.194),(314.946,247.195),(314.943,239.372),(318.996,239.372),
    (318.99,237.594),(327.024,237.597),(327.022,238.853),(332.625,238.857),(332.624,237.566),
    (336.382,237.565),(336.378,236.482),(344.588,236.481),(344.589,238.362),(345.185,238.362),
    (345.182,247.587),(344.255,247.585),(344.255,251.025),(344.458,251.026),(344.457,251.827),
    (343.542,251.826),(343.553,269.546)]

ARGE = [
    (489.984,271.282),(489.989,276.735),(479.194,276.746),(479.198,271.78),(473.188,271.782),
    (473.184,277.347),(462.202,277.349),(462.226,269.063),(462.471,269.075),(462.433,252.474),
    (462.095,252.472),(462.093,251.22),(463.926,251.223),(463.922,247.366),(461.213,247.347),
    (461.174,241.781),(460.503,241.78),(460.491,235.782),(464.633,235.782),(464.625,236.42),
    (469.643,236.423),(469.646,238.005),(473.206,238.004),(473.21,238.798),(479.188,238.815),
    (479.189,237.758),(483.03,237.771),(483.023,236.159),(491.349,236.184),(491.328,247.636),
    (488.785,247.662),(488.856,250.892),(490.851,250.896),(490.848,253.475),(490.343,253.464),
    (490.394,271.289)]


def entry(c,w,pin,z,west):
    s=c.s
    u=(pin[0]-w.o.x)*w.r[0][1]+(pin[1]-w.o.y)*w.r[1][1]
    direction=-1 if west else 1
    s.door(w,pin,z,1,.208)
    for dx in (-1.014,1.014):
        c.bay(w,u+dx-.376,u+dx+.376,z+.067,z+2.371,1)
    c.awning(w,u-3.166,u+3.186,3.166,z+2.749,s.rail)
    for x in (u-1.737,u+1.737):
        w.box(c.details,.134,x,z+1.238,.536,.422,2.913,s.stone)
        seat=Run(tuple(w.p(.394,x-.211,0).xy),tuple(w.p(.394,x+.211,0).xy))
        c.stone(seat,z-.204,z+2.554)
    a=w.p(4.264,u,0)
    g=s.ground(*a.xy)+.028
    s.strip((a.x,a.y,g),w.p(3.299,u,z),3.071,3 if z>g+.143 else 0,rails=(-1,1))
    s.strip(w.p(3.299,u,z),w.p(.111,u,z),3.068,seams=3)
    x=u+direction*4.574
    c.marker(w,x,3.227,s.ground(*w.p(3.227,x,0).xy),3.973,
             'ARGYLL HOUSE','WEST    6018 Iona Drive' if west else 'EAST    5958 Iona Drive')
    if not west:
        for a in (2.64,3.736):
            for b in (x-1.473,x+1.473):
                w.box(c.details,a,b,z+1.343,.095,.096,2.317,s.rail)
        w.box(c.details,3.203,x,z+2.464,1.682,3.983,.079,c.tint)
        for j in range(9):
            w.box(c.details,3.203,x-1.952+j*.488,z+2.514,1.709,.063,.067,c.paint)
    for side in (-1,1):
        x=u+side*2.238
        y=1.861
        c.joints.stem(w.p(y,x,z-.188),w.p(y,x,z+.425),.286,.377,s.stain,10)
        for j in range(21):
            a=w.p(y+s.rng.uniform(-.203,.203),x+s.rng.uniform(-.184,.184),z+.396)
            b=a.copy()
            b.z+=s.rng.uniform(.193,.571)
            c.joints.stem(a,b,.129,.03,c.green,5)


def frontage(c,w,west,base,step):
    s=c.s
    if west:
        pin=(343.377,265.808)
        start,end,crown=3.649,w.length,2.321
        slots=(5.619,8.712,11.171,14.019,16.56)
    else:
        pin=(462.459,264.076)
        start,end,crown=0.,12.813,14.193
        slots=(1.698,4.993,7.879,10.561)
    c.stone(w.interval(start,end),base-.686,base+5*step)
    for i in range(1,5):
        z=base+i*step
        for j,u in enumerate(slots):
            width=1.866 if j%2==0 else 1.53
            if i==1 and abs(u-(14.019 if west else 4.993))<.25:
                width=2.678
            c.bay(w,u-width/2,u+width/2,z+.523,z+2.336,2,False,.181)
            w.box(c.details,.104,u,z+2.433,.337,width+.278,.152,s.tread)
        u=1.024 if west else w.length-1.059
        c.bay(w,u-.902,u+.893,z+.212,z+2.431,2)
        c.balcony(w,u-.963,u+.991,z,.978,True)
    for z in (base+step*5,base+step*6):
        c.floor(w,5,z,step,.079,.563,True)
    for u in (crown-.174,crown+.174):
        w.box(c.details,.417,u,base+10.506,.874,1.369,21.499,s.stone)
    chimney=Run(tuple(w.p(.835,crown-.861,0).xy),tuple(w.p(.835,crown+.861,0).xy))
    c.stone(chimney,base-.223,base+20.815,.08)
    for j in range(7):
        w.box(c.ems,.352,crown,base+21.073+j*.123,1.061,1.256,.071,c.paint)
    w.box(c.ems,.316,crown,base+21.913,1.497,1.722,.108,c.paint)
    entry(c,w,pin,base+.131,west)


def house(c,west):
    s=c.s
    points=ARGW if west else ARGE
    base,top,peak=(86.048,106.439,109.118) if west else (86.651,107.104,109.587)
    step=(top-base)/7.
    # Low stone perimeter returns remain exposed below terraces at either end.
    walls=s.volume(points,base-2.917,base+2*step,s.tread)
    front=30 if west else 8
    if west:
        high=[(315.739,242.107),(327.081,242.107),(327.089,244.191),(332.562,244.185),
              (332.562,241.885),(344.562,241.885),(344.562,247.612),(343.521,247.612),
              (343.554,269.528),(340.288,269.528),(340.288,273.826),(318.042,273.826),
              (318.042,269.273),(315.65,269.273)]
    else:
        high=[(462.077,241.891),(473.293,241.891),(473.293,244.312),(479.164,244.312),
              (479.164,241.607),(490.841,241.607),(490.841,247.608),(490.291,247.608),
              (490.311,269.455),(488.147,269.455),(488.147,273.591),(465.207,273.591),
              (465.207,269.065),(462.469,269.065)]
    for i,w in enumerate(walls):
        if i==front or w.length<2.344:
            continue
        if w.length>3.259:
            c.stone(w,base-1.746,base+step*2-.106)
        for k in range(2):
            c.floor(w,max(1,round(w.length/3.918)),base+step*k,step,.728,.836)
        if w.length>3.443:
            c.edge(w,-.095,.071,w.length-.071,base+2*step+.015,True)
        w.box(c.details,.136,w.length/2,base+2*step-.026,.319,w.length+.182,.178,s.al)
    core=s.volume(high,base+step*2-.031,top,c.clay,False)
    frontage(c,walls[front],west,base,step)
    for i,w in enumerate(core):
        if w.length<2.149:
            continue
        n=max(1,round(w.length/3.86))
        for k in range(2,7):
            z=base+step*k
            if i==8 and west:
                c.bay(w,.441,3.799,z+.477,z+2.598,3)
            elif i==13 and not west:
                c.bay(w,w.length-4.091,w.length-.528,z+.47,z+2.547,3)
            else:
                c.floor(w,n,z,step,.167 if k==6 else .531,.762,k==6)
            if i in (0,4,10):
                x=.188 if i==0 else w.length-4.933
                c.balcony(w,x,x+4.724,z,1.865 if i==10 else 2.151,True)
            if (i==13 and west) or (i==8 and not west):
                for x in (.329,w.length-5.116):
                    c.balcony(w,x,x+4.86,z,1.684,True)
        w.box(c.details,.469,w.length/2,top-.072,1.041,w.length+.769,.204,s.tread)
        c.edge(w,-.131,.118,w.length-.118,top+.054,True)
        if i==10 and not west:
            w.box(c.details,1.531,.323,base+step*4.5,.29,.307,step*5,c.clay)
        if i in (0,4,10):
            c.awning(w,.061,w.length-.061,2.266,top-.019,s.al)
    x,y=(329.061,257.194) if west else (476.416,257.264)
    p=Plan((x,y),(x+1,y))
    crown=p.rectangle(s,-4.129,4.42,-5.183,4.332,top-.019,peak-.11,s.roof,False)
    for w in crown:
        w.box(c.ems,.06,w.length*.5,peak-.064,.232,w.length+.186,.128,s.al)
        for i in range(10):
            w.box(c.ems,.087,w.length/2,top+.437+i*.109,.179,w.length*.641,.061,s.rail)


def build(scene):
    s=Site(scene,'ARGW','VBL10298',305,'Iona · Argyll House West and East',MODULE,
           'UBC 6018 and 5958 Iona Drive, linework, NRCan surface and entry photographs')
    s.stats.update(roof_peak_m=109.118,east_uid='VBL10288',east_peak_m=109.587)
    c=Flats(s)
    c.frame=c.paint
    c.green=s.basic('Entry foliage',(.077,.117,.039),.823)
    house(c,True)
    house(c,False)
    c.finish()
    s.eye('ArgyllWest',355.601,259.768,(343.427,263.682,90.754),21.184)
    s.eye('ArgyllEast',449.857,261.876,(462.416,263.513,91.654),21.34)
    return s.finish()


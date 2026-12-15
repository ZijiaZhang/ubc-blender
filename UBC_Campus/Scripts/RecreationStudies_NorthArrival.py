"""Rec North. Metal soffit folds, linear luminaires and undercroft reveals."""
from math import ceil
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Form, Run, scan_table
from RecreationStudies_RecNorth import _profile


MODULE='NorthArrivalMall'
VIEWS=('NorthPorch','NorthScreen')
SCANS=scan_table('North lining')


def soffits(s):
    f=Form()
    pal=[s.basic('Anodized pans '+str(i),(.055*t,.059*t,.061*t),.371,.493)
         for i,t in enumerate((.86,.932,.998,1.04,1.08))]
    milk=s.basic('Warm strip',(.871,.691,.401),.273,.082)
    # The oblique north corner terminates against a taller soffit.
    def corner(x):
        return -37.7174+(x-191.7811)*12.5789/27.4234
    def inner(x):
        return -29.282-(x-210.169)*7.861/3.29 if x<213.459 else -37.143
    for x0,x1,n in ((210.169,213.459,12),(213.459,218.505,18),(218.505,219.2045,3)):
        for j in range(n):
            u=x0+(x1-x0)*j/n+.004
            v=x0+(x1-x0)*(j+1)/n-.004
            y0=inner(u)
            y1=inner(v)
            if min(corner(u)-y0,corner(v)-y1)<.067:
                continue
            f.add([(u,y0,97.815),(u,corner(u),97.815),(v,corner(v),97.815),(v,y1,97.815)],
                  [(0,1,2,3)],s.rng.choice(pal))
    # Continuous edge markers sit against metal, below the existing glazing.
    def ribbon(a,b,z):
        w=Run(a,b)
        w.box(f,-.057,w.length*.5,z,.211,w.length,.083,s.black)
        w.box(s.lights,.047,w.length*.5,z-.016,.034,w.length-.036,.046,milk)
        w.box(s.lights,-.065,w.length*.5,z-.046,.076,w.length-.033,.018,milk)
        for j in range(1,ceil(w.length/2.497)):
            w.box(f,.071,j*2.497,z,.024,.026,.051,s.rail)
    ribbon((219.2045,-25.1385),(191.7811,-37.7174),97.797)
    ribbon((219.2045,-25.1385),(218.505,-37.143),93.186)
    ribbon((218.505,-37.143),(213.459,-37.143),93.178)
    ribbon((213.459,-37.143),(210.169,-29.282),93.178)
    ribbon((191.671,-71.7945),(223.344,-72.234),93.183)
    # Metal panels across the public passage. Retain the seven original
    # paired downlights and stop shy of the longitudinal trim strips.
    for i in range(128):
        y=-66.966+.297*i
        if min(abs(y+32.266+j*5.336) for j in range(7))<.14:
            continue
        f.box((220.911,y,93.225),(4.715,.288,.022),s.rng.choice(pal))
        f.box((220.911,y-.142,93.218),(4.698,.011,.031),s.rail)
        if i%13==0:
            for x in (219.979,221.813):
                f.stem((x,y,93.212),(x,y,93.189),.035,.036,s.black,9)
    for i in range(51):
        x=192.01+.328*i
        y0=-71.7945-(x-191.671)*.013867
        f.box((x,(y0-66.715)/2,93.209),(.319,-66.715-y0,.026),s.rng.choice(pal))
    s.put(f,'Folded portal soffits')


def passage(s):
    f=Form()
    glass=s.basic('Edge of laminated glass',(.038,.091,.087),.271,.367)
    zinc=s.basic('Powder coated plates',(.148,.156,.169),.406,.714)
    def walk(x,y):
        z=_profile(-y)
        if -y<38:
            z-=max(0.,min(1.,(38+y)/8.))*max(0.,223.-x)*.032
        return max(z,s.ground(x,y)+.018)
    for x,y0,y1 in ((222.853,-37.283,-67.704),(219.022,-41.188,-62.334)):
        n=ceil((y0-y1)/1.48)
        sign=1 if x>220 else -1
        for j in range(n+1):
            y=y0+(y1-y0)*j/n
            z=walk(x,y)
            f.box((x,y,z+.037),(.118,.142,.064),zinc)
            for h in (.186,.748):
                f.box((x+sign*.026,y,z+h),(.042,.071,.068),s.rail)
                s.line((x,y,z+h),(x+sign*.081,y,z+h),.014,s.al)
            if j==n:
                continue
            v=y+(y1-y0)/n
            q=walk(x,v)
            for h in (.127,.937):
                s.beam((x+sign*.046,y-.021,z+h),(x+sign*.046,v+.021,q+h),.016,.013,glass,f)
            s.beam((x+sign*.311,y,z+.067),(x+sign*.311,v,q+.067),.078,.114,zinc,f)
    # Individual fittings along the west reveal catch the light at eye level.
    w=Run((218.505,-62.561),(218.505,-37.143))
    n=round(w.length/1.403)
    for j in range(n+1):
        u=w.length*j/n
        y=w.o.y+u
        z=walk(218.783,y)
        w.box(f,.099,u,(93.144+z)*.5,.158,.046,93.144-z,zinc)
        w.box(f,.144,u,z+.093,.147,.073,.179,s.rail)
        for t in (.144,.816):
            v=w.p(.134,u,z+t)
            s.line(v,w.p(.166,u,z+t),.016,s.al)
    # Paired short frit bands applied only on the glass alongside the walk.
    for j in range(101):
        u=(j+.5)*w.length/101
        z=walk(218.782,w.o.y+u)
        for h in (1.062,1.134):
            w.box(f,.098,u,z+h,.008,.124,.029,s.pearl)
    s.put(f,'Glazing fittings and rail shoes')


def corner(s):
    w=Run((191.7811,-37.7174),(191.689,-66.636))
    for i in range(15):
        u=i*22.55/14
        for z in (86.008,89.711,94.397,97.622):
            w.box(s.trim,.274,u,z,.148,.163,.061,s.rail)
            for t in (-.038,.038):
                s.line(w.p(.332,u+t,z),w.p(.367,u+t,z),.013,s.rail)
        if i<14:
            a,b=u+.087,u+22.55/14-.087
            w.box(s.trim,.113,(a+b)/2,85.725,.234,b-a,.141,s.stain)
    for x in (185.433,190.844):
        for i in range(20):
            y=-64.619+i*1.284
            z=s.ground(x,y)
            s.site.box((x,y,z+.054),(.082,1.278,.139),s.stain)
    for i in range(66):
        x=s.rng.uniform(185.811,190.361)
        y=s.rng.uniform(-63.881,-39.756)
        z=s.ground(x,y)
        for j in range(5):
            s.site.stem((x,y,z-.023),(x+s.rng.uniform(-.232,.25),y+s.rng.uniform(-.226,.195),
                         z+s.rng.uniform(.17,.653)),.043,.005,s.rng.choice(s.tufts),4)


def build(scene):
    s=Addition(scene,'North lining','VBL10441',485,'Recreation North · Portal and walk',MODULE,
               'RecNorthMall geometry and UBC Properties Trust DSC2293 DSC2343 DSC3366 DSC3331',
               (213.716,-48.123,89.137))
    s.tufts=[s.basic('Sedge tips '+str(i),rgb,.866) for i,rgb in enumerate(
        ((.091,.143,.019),(.183,.214,.056),(.147,.191,.061)))]
    soffits(s)
    passage(s)
    corner(s)
    s.stats.update(frit_tabs=202,portal_view=True)
    s.eye('NorthPorch',220.744,-31.673,(220.358,-49.364,89.465),23.474,z=86.147)
    s.eye('NorthScreen',207.779,-17.161,(214.649,-33.349,92.324),22.157)
    return s.finish()


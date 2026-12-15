"""TENN · Walks and the two cuts through the ends of the weathering-steel hall."""
from math import sin
import numpy as np
from Mall_North import _mesh
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Run, scan_table
from RecreationStudies_Lamps import Lamps
from RecreationStudies_Hedges import Clipped


MODULE='TennisArrivalMall'
VIEWS=('TennisPorch','TennisTerrace')
SCANS=scan_table('Tennis arrival')


def shade(s):
    # Fit 12 crowns on the strip between the East Mall walk and hardscape 473.
    # Interpolate local levels from the TIN so adjacent crowns follow the slope.
    beds=Clipped()
    beds.r.seed(10090)
    for i in range(12):
        y0=-1118.247-2.942*i
        x0=139.604+.067*sin(2.34*i)
        lo=s.ground(x0,y0-1.471)
        hi=s.ground(x0,y0+1.471)
        k=1.946+.071*sin(i*1.87)
        start=len(beds.xyz)
        beds.run((16.,0.,.614),(.891,3.158,1.365))
        for j in range(start,len(beds.xyz)):
            u,v,z=beds.xyz[j]
            ground=(lo+hi)*.5+(hi-lo)*v/2.942
            beds.xyz[j]=(x0+(u-16)*1.622,y0+v,ground+k*z)
        s.solid('Practice court hedge',(x0,y0,(lo+hi)*.5+1.064),(1.176,2.945,2.331))
    ob=_mesh(s.col,s.frame,'Court hedge',np.asarray(beds.xyz),np.asarray(beds.faces,'i'),
             'Wells | Summer foliage',{'Patina':np.asarray(beds.rgb)})
    ob.name=ob.data.name=s.key('East Mall hedge')
    s.stats.update(hedge_sprays=beds.sprays,hedge_leaves=beds.leaves)


def porch(s,lamps,z):
    run=Run((289.374,-1093.817),(233.425,-1093.86))
    for i in range(25):
        a=41.868+.571*i
        b=a+.571
        def p(d,u,h):
            return run.p(d,u,z-.205+max(0.,u-run.length+16.4)*.258+h)
        # The v022 soffit steps in small increments along the slope.
        s.beam(p(.108,a,.036),p(.108,b,.036),.138,.136,s.dark)
        s.beam(p(.172,a,.009),p(.172,b,.009),.047,.049,s.al)
        s.beam(p(.121,a,-.025),p(.121,b,-.025),.039,.029,s.black)
        if i in (15,18,21,24):
            lamps.disc(*p(-.807,a+.119,-.067),r=.078)
    for j in range(6):
        x=246.491+j*.719
        for dy in (-.389,.389):
            y=-1090.905+dy
            h=s.ground(x,y)
            s.trim.stem((x,y,h-.085),(x,y,h+.024),.102,.087,s.rail,12)
            for t in (-.055,.055):
                s.trim.stem((x+t,y,h+.014),(x+t,y,h+.042),.016,.016,s.dark,6)
    # Split the canopy edge into folded metal pans and light its underside.
    w=Run((233.296,-1101.977),(159.637,-1102.025))
    w.box(s.trim,1.563,w.length/2,z+2.959,.053,w.length,.138,s.dark)
    for i in range(13):
        u=.528+i*6.034
        g=s.ground(*w.p(1.174,u,0).xy)
        w.box(s.trim,1.174,u,g+.031,.275,.276,.142,s.stain)
        w.box(s.trim,1.174,u,g+.111,.224,.232,.039,s.al)
        w.box(s.trim,1.174,u,z+2.854,.223,.348,.107,s.rail)
        if not i:
            continue
        for j in range(5):
            m=u-(j+.5)*6.034/5
            w.box(s.trim,1.594,m,z+2.957,.041,1.194,.132,s.al)
            w.box(s.trim,.417,m,z+2.883,2.252,1.193,.03,s.pearl)
        lamps.box(w,.361,u-3.017,z+2.836,1.014)


def thresholds(s,lamps,z):
    rear=s.ground(235.984,-1154.462)+.081
    for w,u,h in ((Run((247.534,-1095.859),(233.423,-1095.859)),5.702,z),
                  (Run((233.373,-1154.462),(249.072,-1154.462)),2.611,rear)):
        # Keep the previously fitted three doors, glass and pull bars.
        for j in (-1,0,1):
            m=u+j*.99
            w.box(s.trim,.229,m,h+.103,.013,.794,.148,s.rail)
            w.box(s.trim,.239,m,h+2.194,.029,.738,.056,s.dark)
            for side in (-1,1):
                w.box(s.trim,.22,m+side*.402,h+1.134,.012,.018,1.946,s.dark)
        for side in (-1,1):
            w.box(s.trim,.261,u+1.613*side,h+1.196,.086,.069,2.393,s.dark)
        for j in range(6):
            w.box(s.trim,.121+.041*j,u,h+.032,.022,3.003,.008,s.rail)
    # Broad recessed rear canopy at the southern Garden edge.
    for i in range(10):
        x=234.156+1.549*i
        for j in range(4):
            y=-1169.023+4.183*j
            s.trim.box((x,y,rear+4.018),(1.531,4.161,.034),s.pearl)
            if i in (1,4,7):
                lamps.disc(x,y,rear+3.947,.126)
    s.trim.box((233.395,-1162.749,rear+4.048),(.072,16.739,.164),s.al)


def build(scene):
    s=Addition(scene,'Tennis arrival','VBL10090',535,'Tennis · Court and evening porch',MODULE,
               'TENN, UBC hardscape 473 and 967, SHAPE images 02, 09 and 21, East Mall court oblique',
               (218.104,-1119.311,95.59))
    lamps=Lamps(s)
    z=s.ground(241.832,-1095.859)+.08
    porch(s,lamps,z)
    thresholds(s,lamps,z)
    shade(s)
    s.stats.update(covered_bays=12,thresholds=2,retained_cycle_hoops=6)
    s.eye('TennisPorch',239.066,-1087.752,(241.746,-1095.046,97.826),23.161)
    s.eye('TennisTerrace',142.137,-1116.656,(145.299,-1130.54,96.489),23.96)
    return s.finish()


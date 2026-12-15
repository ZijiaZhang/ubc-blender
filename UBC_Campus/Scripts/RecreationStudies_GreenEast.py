"""Green College east residences, administration and guest buildings."""
from RecreationStudies_Residence import Houses
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Run, Site, scan_table

MODULE = 'GreenEastMall'
VIEWS = ('GreenEast','GreenGuest','GreenPrincipal')
SCANS = scan_table('GRN5')


def east(c):
    s = c.s
    p = Plan((59.738,411.342),(28.886,429.510))
    # Three gallery levels step down with the fall of the courtyard.
    c.row(p,0.,18.768,9.057,73.998,81.71,5)
    c.row(p,18.75,35.803,8.977,72.752,80.493,4)
    r = Plan(p.xy(35.664,-1.387),p.xy(56.278,-1.717))
    c.row(r,.041,20.546,9.871,71.494,79.301,5,(10.787,438.971))
    s.strip(p.p(20.808,-1.184,72.752),p.p(18.762,-1.184,73.998),1.467,7,rails=(1,))
    s.strip(p.p(35.709,-.737,71.494),p.p(33.57,-.737,72.752),1.423,8,rails=(1,))
    for x,base,top in ((2.758,71.231,76.737),(20.978,69.979,75.449),(38.879,68.415,74.283)):
        back = p.rectangle(s,x-1.876,x+1.876,8.692,10.114,base-.917,top,c.sand)
        for z in (base+.63,base+3.497):
            c.window(back[2],1.878,z,2.668,1.488,3,True,c.green)
        c.hip(p,x-2.161,x+2.161,7.12,10.542,top-.113,top+1.883)
    # Projecting exterior stair and shelter at the westward jog.
    x0,x1 = 37.67,42.112
    a = Plan(p.xy(x1,-9.089),p.xy(x1,-2.637))
    c.gable(a,-.166,6.766,-.238,4.633,74.076,76.168,c.sand)
    g = s.ground(*p.xy(38.743,-2.676))+.036
    mid = (g+71.494)/2
    s.strip(p.p(38.763,-2.763,g),p.p(38.763,-6.826,mid),1.769,10,rails=(-1,1))
    s.strip(p.p(40.919,-6.826,mid),p.p(40.919,-2.761,71.494),1.769,10,rails=(-1,1))
    for x in (x0+.193,x1-.193):
        for y in (-8.876,-5.938,-2.783):
            z = s.ground(*p.xy(x,y))
            p.box(c.post,x,y,(z+74.073)/2,.209,.212,74.145-z,c.fir[3])
            p.box(c.post,x,y,z+.254,.513,.555,.815,s.stone)
            s.solid('Flanking pier',p.p(x,y,z+1.757),(.351,.347,3.516),p.w.r)
    p.box(c.deck,39.9,-7.787,mid-.11,4.388,1.989,.218,c.fir[3])
    s.solid('Stair landing',p.p(39.9,-7.787,mid-.11),(1.989,4.388,.22),p.w.r)
    s.strip(p.p(40.919,-2.787,71.494),p.p(40.919,-.755,71.494),1.831,rails=(-1,1))
    # A South to B East, timber bridge over open paving.
    b = Run((59.381,410.706),(62.522,407.586))
    b.box(c.deck,0,b.length/2,74.037,1.917,b.length,.261,c.fir[1])
    s.solid('East bridge',b.p(0,b.length/2,74.037),(1.917,b.length,.261),b.r)
    for side in (-.849,.849):
        c.balustrade(b,side,0.,b.length,74.292)
        b.box(c.post,side,b.length/2,76.671,.143,b.length,.187,c.fir[2])
        for u in (.108,b.length-.108):
            b.box(c.post,side,u,75.378,.181,.184,2.592,c.fir[3])
    axis = Plan(tuple(b.p(.967,0,0).xy),tuple(b.p(.967,b.length,0).xy))
    c.gable(axis,0,b.length,-.241,2.178,76.737,77.763)
    s.eye('GreenEast',37.702,440.952,(31.379,428.258,72.391),21.28)


def administration(c):
    s = c.s
    f = Plan((15.657,440.591),(23.596,439.157))
    pts = [(0.,.719),(8.069,.719),(8.081,3.938),(8.795,3.938),(8.794,11.593),
           (7.284,11.593),(7.285,13.902),(7.818,13.902),(7.818,15.561),
           (.196,15.561),(.196,12.139),(-.504,12.139),(-.504,2.871),(0.,2.871)]
    walls = f.mass(s,pts,65.443,69.861,c.sand)
    for w in walls:
        w.box(c.post,.023,w.length/2,66.796,.081,w.length,1.049,s.stone)
    for j,pin in ((0,(19.002,440.718)),(8,(20.143,455.594))):
        s.door(walls[j],pin,s.ground(*pin)+.038,1)
    c.window(walls[8],2.249,67.332,3.035,1.929,4,True,c.green)
    for i in (3,11):
        w = walls[i]
        for j in range(3):
            c.window(w,w.length*(j+.5)/3,67.506,w.length/3-.715,1.736,2,True,c.green)
        c.downpipe(w,.182,66.943,69.859)
    axis = Plan(f.xy(8.204,0),f.xy(8.204,15.561))
    c.gable(axis,.012,15.579,-.457,8.797,69.852,72.128,c.sand)
    c.window(walls[0],6.121,68.184,2.557,1.314,3,True,c.green)
    c.peaked(walls[8],3.827,69.721,3.585,1.133)
    w = f.edge((7.818,15.561),(.196,15.561))
    w.box(c.post,.183,5.217,68.944,.096,1.553,.263,c.green)
    s.sign(w,5.217,68.943,.248,1.371,'GREEN COLLEGE')


def guest(c):
    s = c.s
    p = Plan((9.566,442.043),(3.034,446.072))
    outline = [(-.539,1.726),(7.674,1.726),(7.674,.867),(15.677,.867),
               (15.677,2.809),(16.934,2.809),(16.934,6.304),(15.616,6.304),
               (15.616,7.897),(6.586,7.852),(6.585,9.339),(-.539,9.338)]
    walls = p.mass(s,outline,64.415,73.764,c.rough)
    c.gable(p,-.742,15.931,.291,8.427,73.761,77.71)
    c.gable(p,-.677,6.592,-.238,9.512,73.749,77.481)
    c.hip(p,13.482,17.391,2.458,6.696,73.701,75.861)
    for j in (0,2,5,8,10,11):
        w = walls[j]
        w.box(s.site,.059,w.length/2,66.621,.122,w.length,2.591,s.stone)
        if j:
            n = 2 if w.length>6.5 else 1
            for k in range(n):
                u = w.length*(k+.5)/n
                for z in (68.336,71.347):
                    c.window(w,u,z,min(2.857,w.length/n-.772),1.783,3,True,c.green)
    pin = (4.768,442.974)
    s.door(walls[0],pin,s.ground(*pin)+.028,1)
    c.window(walls[0],2.073,68.679,2.669,1.628,3,True,c.green)
    c.window(walls[0],2.073,71.435,2.669,1.628,3,True,c.green)
    edge = p.edge((0.,.218),(15.737,.218))
    for u in (2.354,5.521,9.635,13.491):
        c.projecting(edge,u,2.348,74.061,75.424)
    c.gallery(walls[0],2,70.701,1.518)
    s.eye('GreenGuest',7.139,454.874,(3.468,444.703,71.357),22.4)


def principal(c):
    s = c.s
    f = Plan((-37.908,462.097),(-33.588,459.574))
    pts = [(0,0),(5.003,0),(5.003,-.579),(7.9,-.579),(7.901,-1.223),
           (11.053,-1.223),(11.054,-.503),(22.534,-.486),(22.534,1.179),
           (23.361,1.179),(23.361,5.299),(22.631,5.299),(22.631,6.899),
           (14.277,6.899),(14.277,9.265),(16.714,9.265),(16.714,18.547),
           (12.888,19.642),(8.516,18.889),(8.579,9.19),(10.567,9.19),(10.567,7.351),
           (5.673,7.022),(5.672,7.298),(0.,7.299)]
    walls = f.mass(s,pts,64.403,73.393,c.rough)
    for j,w in enumerate(walls):
        w.box(c.post,.052,w.length/2,66.362,.113,w.length,1.902,s.tread)
        if j in (0,4,6,9,12,15,16,17,18,21,23,24):
            n = max(1,round(w.length/3.987))
            for i in range(n):
                u = (i+.5)*w.length/n
                for z in (68.023,70.926):
                    if not (j==0 and z<70):
                        c.window(w,u,z,min(2.224,w.length/n-.823),1.634,2,True,c.green)
        if j in (0,6,15,18):
            c.downpipe(w,.147,s.ground(*w.p(.17,.147,0).xy),73.25)
    pin = (-21.469,461.939)
    s.door(walls[13],pin,s.ground(*pin)+.053,1)
    for j in range(14):
        walls[0].box(c.post,.133,2.532,67.425+.173*j,.092,4.104,.163,c.green)
    c.gable(f,-.229,22.93,-.804,7.433,73.349,77.056)
    cross = Plan(f.xy(16.722,4.431),f.xy(16.722,19.43))
    c.gable(cross,-.086,14.573,-.46,8.443,73.322,76.747)
    garage = Plan(f.xy(5.471,-.026),f.xy(5.471,7.217))
    c.gable(garage,-.996,7.53,-.077,5.936,73.28,75.754)
    f.box(c.tall,9.458,-.764,71.357,2.277,1.246,8.137,c.sand)
    f.box(c.tall,9.458,-.764,75.903,1.533,.987,1.312,s.tread)
    f.box(c.tall,9.458,-.764,76.578,1.674,1.106,.212,s.stone)
    for j in (5.06,12.395,17.642):
        c.projecting(f.edge((0.,-.637),(22.832,-.637)),j,2.346,73.718,75.113)
    s.eye('GreenPrincipal',-14.226,447.181,(-24.347,456.825,71.286),21.6)


def auxiliary(c):
    # 2023 GRN7 auxiliary VBST10714. Preserve the height above local grade.
    s = c.s
    points = [(80.054,476.993),(85.690,476.136),(86.344,480.482),(80.816,481.170)]
    f = Plan(*points[:2])
    h = s.ground(83.241,478.685)+3.
    walls = s.volume(points,h-4.1,h-.711,c.rough)
    for w in walls:
        w.box(c.post,.052,w.length/2,h-2.935,.159,w.length,.867,s.stone)
        c.timber(w,h-2.502,h-.748,4)
    c.hip(f,-.195,5.896,-.22,4.547,h-.727,h)
    pin = tuple(walls[0].p(0,2.841,0).xy)
    s.door(walls[0],pin,s.ground(*pin)+.031,2,.167,True)
    c.downpipe(walls[2],.206,h-3.112,h-.781)
    s.stats.update(auxiliary_structure='VBST10714',auxiliary_top_m=h)


def build(scene):
    s = Site(scene,'GRN5','VBL10174',245,'Green College · East and guest residences',MODULE,
             'VBL10174 VBL10200 VBL10180 VBL10190. UBC Green College residential grounds and archival elevations')
    s.stats.update(roof_peak_m=81.71,admin_uid='VBL10200',admin_top_m=72.128,
                   principal_uid='VBL10190',principal_top_m=77.056,guest_uid='VBL10180',guest_top_m=77.71)
    c = Houses(s)
    east(c)
    administration(c)
    guest(c)
    principal(c)
    auxiliary(c)
    c.finish()
    return s.finish()

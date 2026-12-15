"""Cecil Green Park House, 6251 Cecil Green Park Road.

Joinery, exterior conservatory, covered porch and garden terraces. Local u
runs east along the porch. The garden steps ascend towards decreasing v.
"""
from math import ceil, sin, cos, pi
from mathutils import Vector
from RecreationStudies_Fabric import Site, Run, Form, scan_table
from RecreationStudies_Estate import Plan, Estate

MODULE = 'GreenParkMall'
VIEWS = ('GreenParkEntry','GreenParkTerrace')
SCANS = scan_table('CGPH')
BASE = 63.379
MID = 67.246
EAVE = 70.589


def main_house(f,c):
    s = c.s
    cornice,arches = Form(),Form()
    upper = [(-8.091,2.963),(0.,2.954),(0.,0.),(9.059,.072),(9.06,-2.749),
             (11.092,-2.748),(11.762,-3.305),(15.158,-3.346),(15.867,-2.671),
             (21.169,-2.672),(21.166,-.118),(31.972,-.164),(32.019,12.878),
             (17.823,12.974),(17.745,21.679),(9.333,21.682),(9.334,15.314),
             (7.938,15.314),(7.043,16.012),(3.9,16.012),(2.925,15.272),
             (-.164,15.272),(-.164,18.291),(-8.089,18.285)]
    lower = [(-8.079,3.738),(9.059,3.731)]+upper[3:16]+[(9.333,15.196),
             (7.119,15.196),(6.327,15.922),(3.94,15.922),(3.058,15.218),
             (0.,15.218),(0.,16.147),(-.988,16.147),(-1.883,17.189),
             (-5.981,17.189),(-6.981,16.147),(-8.079,16.147)]
    bottom = f.mass(s,lower,60.052,MID-.114,s.stain)
    top = f.mass(s,upper,MID-.121,EAVE,c.cream_light,False)
    for w in bottom:
        c.ashlar(w,61.417,MID-.176,.327)
    for w in top:
        c.timber(w,MID-.042,EAVE-.093,max(1,round(w.length/.619)))
        w.box(cornice,.041,w.length/2,MID+1.197,.147,w.length+.113,.17,c.frame)
        w.box(cornice,.054,w.length/2,MID-.156,.271,w.length+.235,.182,c.trim)
        w.box(cornice,.088,w.length/2,MID-.264,.32,w.length+.264,.076,c.frame)
    # Casement groups in the Tudor band. Narrow facets preserve the deep
    # brown timber frame around the projected bays.
    for j,w in enumerate(top):
        if w.length<1.421:
            continue
        n = max(1,round(w.length/4.22))
        for i in range(n):
            mid = w.length*(i+.5)/n
            width = min(3.311,w.length/n-.73)
            c.window(w,mid,MID+1.265,width,1.648,max(1,round(width/.751)),True,c.soap,.168)
    def ground_windows(w,n,b=BASE+.872,h=1.986):
        for i in range(n):
            width = min(3.264,w.length/n-.582)
            c.window(w,w.length*(i+.5)/n,b,width,h,round(width/.79),True,c.soap,.142)
    def arch(w,u,z,width):
        # Shallow fanlight with a curved wood bead and divided upper light.
        c.window(w,u,z,width,2.392,3,False,c.soap,.178)
        for i in range(17):
            d = i/16
            p = w.p(.241,u+width*(d-.5),z+1.746+.319*sin(pi*d))
            if i:
                s.beam(prev,p,.062,.054,c.soap,arches)
            if i%4==0:
                s.beam(p,w.p(.241,u+width*(d-.5),z+2.401),.048,.041,c.soap,arches)
            prev = p
    ground_windows(bottom[0].interval(.079,7.946),2)
    arch(bottom[5],bottom[5].length/2,BASE+.604,2.758)
    ground_windows(bottom[7],2)
    for j,n in ((9,3),(10,4),(11,4),(12,2)):
        ground_windows(bottom[j],n,BASE+.897,1.749)
    # Public floor plan places the actual single door in the porch return.
    # The GIS point is near the outer landing of the approach stairs.
    porch = bottom[1]
    actual = tuple(porch.p(0,1.663,0).xy)
    s.door(porch,actual,BASE,1,.192,label='Porch return')
    s.stats['porch_to_pin_m'] = round((Vector(actual)-Vector((-54.544,528.166))).length,3)
    for edge in (.414,2.899):
        c.window(porch,edge,BASE+.203,.487,2.041,1,True,c.frame,.18)
    for x in (.391,1.391,6.724,8.617):
        w = f.rectangle(s,x-.242,x+.242,.122,.693,62.291,MID-.144,s.stain)
        for wall in w:
            c.ashlar(wall,62.597,MID-.171,.292)
        f.box(cornice,x,.394,66.933,.738,.857,.269,s.stone)
    # Front and side rainwater runs and ornamental fascia.
    for i in (0,4,8,10,11,12,14):
        w = bottom[i]
        c.downpipe(w,.144,s.ground(*w.p(.162,.144,0).xy),EAVE-.233)
    for u in (1.782,5.073,8.136):
        f.box(arches,u,1.76,66.796,.147,.147,.585,c.iron)
        f.box(arches,u,1.76,66.399,.293,.293,.36,s.lamp)
        f.box(arches,u,1.76,66.194,.346,.346,.065,c.iron)
    # The octagonal lights facing the garden sit behind the terrace.
    n = f.edge((17.741,21.684),(9.334,21.682))
    arch(n,n.length/2,BASE+.358,3.308)
    for u in (1.388,n.length-1.388):
        c.window(n,u,BASE+.572,1.211,2.147,2,True,c.soap,.178)
    for start,end in (((-1.883,17.189),(-5.981,17.189)),
                      ((6.327,15.922),(3.94,15.922))):
        w = f.edge(start,end)
        arch(w,w.length/2,BASE+.562,w.length-.476)
    for x in (.668,8.251):
        w = f.edge((x+.629,15.219),(x-.629,15.219))
        s.door(w,f.xy(x,15.219),BASE,1,.137)
    f.box(cornice,4.574,18.109,MID-.188,9.821,5.162,.314,c.frame)
    for x in (-.182,3.829,6.234,9.154):
        f.box(cornice,x,20.172,65.168,.28,.323,3.89,c.frame)
        f.box(cornice,x,20.172,66.733,.576,.488,.331,c.trim)
        s.solid('Terrace post',f.p(x,20.172,65.181),(.327,.292,3.971),f.w.r)
    s.put(cornice,'Timber portal and cornices')
    s.put(arches,'Curved window heads')


def roofs(f,c):
    s = c.s
    # Separate hips on the staggered western, eastern and garden wings.
    c.hip(f,-8.683,18.482,2.39,18.59,EAVE,77.178)
    c.hip(f,-.499,9.891,-.518,11.479,EAVE-.032,75.133)
    c.hip(f,14.217,32.821,-.691,13.479,EAVE-.152,75.717)
    c.hip(f,8.757,18.372,9.568,22.084,EAVE-.012,74.545)
    c.hip(f,8.594,21.853,-3.037,7.813,EAVE-.073,75.624)
    # Secondary projecting bay. The small transverse ridge and two triangular
    # ends provide a clear break in the long swept roof over the library.
    a,b = f.p(10.383,-3.634,EAVE),f.p(16.872,-3.634,EAVE)
    d,e = f.p(10.383,5.331,EAVE),f.p(16.872,5.331,EAVE)
    p,q = f.p(13.606,-3.634,74.076),f.p(13.606,5.331,74.076)
    c.face(d,a,p,q)
    c.face(b,e,q,p)
    c.paints.add([a,b,p],[(0,1,2)],c.cream_light)
    for pt in (a,b,q):
        s.beam(p,pt,.164,.209,c.trim,c.paints)
    for i in range(-3,4):
        x = 13.606+i*.776
        s.beam(f.p(x,-3.674,EAVE-.027),f.p(x,-3.674,74.042-abs(i)*.801),
               .14,.122,c.frame,c.paints)
    c.dormer(f.edge((-8.09,2.949),(.019,2.949)),4.13,-1.179,71.033,3.236,1.722,4,True)
    c.dormer(f.edge((0.,0.),(9.059,.072)),4.822,-1.255,71.127,3.074,1.752,3,True)
    for u in (2.154,7.793):
        c.dormer(f.edge((21.166,-.118),(31.972,-.164)),u,-1.198,71.051,2.902,1.629,3,True)
    for u in (6.803,15.541):
        c.dormer(f.edge((13.868,18.39),(-8.001,18.39)),u,-1.998,71.427,3.476,1.893,4,True)
    # Wide stone stacks with stepped coping, referenced to the UBC top.
    for x,y,z in ((-7.347,9.493,75.894),(.341,6.692,77.21),(9.346,9.681,77.064),
                  (18.476,3.703,76.542),(29.283,10.281,75.562)):
        walls = f.rectangle(s,x-.689,x+.689,y-.558,y+.558,69.798,z-.298,s.stain,False)
        for w in walls:
            c.ashlar(w,70.512,z-.337,.321)
        f.box(c.stones,x,y,z-.238,1.573,1.296,.144,c.rock[1])
        f.box(c.stones,x,y,z-.094,1.702,1.377,.188,c.rock[3])
        for dx in (-.294,.294):
            f.box(c.stones,x+dx,y,z+.006,.379,.573,.023,s.black)
    s.stats['stacks'] = 5


def conservatory(f,c):
    s = c.s
    glass = Form()
    pts = [(-8.014,3.741),(-8.014,10.022),(-12.825,9.949),(-14.637,7.969),
           (-14.636,5.707),(-12.767,3.753)]
    walls = f.mass(s,pts,61.473,66.493,s.dark)
    apex = f.p(-10.899,6.812,68.142)
    for i,w in enumerate(walls):
        c.ashlar(w,61.973,63.937)
        if i:
            s.window(w,.064,w.length-.064,64.026,66.303,max(2,round(w.length/.811)),
                     (65.838,),.129,c.frame)
        a,b = w.p(.013,0.,66.572),w.p(.013,w.length,66.572)
        n = max(2,ceil(w.length/.963))
        for j in range(n):
            p,q = a.lerp(b,j/n),a.lerp(b,(j+1)/n)
            glass.add([p,q,apex],[(0,1,2)],s.rng.choice(s.daylight))
            s.beam(p,apex,.061,.096,c.frame,c.paints)
        w.box(c.paints,.062,w.length/2,66.462,.177,w.length,.235,c.frame)
    s.put(glass,'Faceted conservatory roof')


def site(f,c):
    s = c.s
    tile,deck,plants,lights = Form(),Form(),Form(),Form()
    red = [s.basic('Terracotta '+str(i),(.219*k,.084*k,.049*k),.812)
           for i,k in enumerate((.787,.912,.981,1.036,1.142))]
    green = [s.basic('Japonica '+str(i),rgb,.813) for i,rgb in enumerate((
        (.069,.148,.017),(.068,.091,.026),(.113,.174,.036),
        (.121,.159,.017),(.024,.067,.013),(.053,.111,.019)))]
    brass = s.basic('Patina',(.128,.137,.082),.431,.417)
    def terrace(x0,x1,y0,y1,h,paved=False):
        width,depth = x1-x0,y1-y0
        x,y = (x0+x1)/2,(y0+y1)/2
        f.box(deck,x,y,h-.873,width,depth,1.746,s.stone)
        s.solid('Terrace',f.p(x,y,h-.868),(depth,width,1.736),f.w.r)
        nx = ceil(width/(.297 if paved else 1.391))
        ny = ceil(depth/(.311 if paved else 1.243))
        for i in range(nx):
            for j in range(ny):
                mat = s.rng.choice(red) if paved else s.tread
                f.box(tile,x0+(i+.5)*width/nx,y0+(j+.5)*depth/ny,h,
                      width/nx-.008,depth/ny-.008,.026,mat)
    def parapet(a,b,z,h):
        w = f.edge(a,b)
        w.box(deck,0,w.length/2,z+h*.469,.453,w.length,h,s.stain)
        for wall in (w,Run(f.xy(*b),f.xy(*a))):
            c.ashlar(Run(tuple(wall.p(.223,0,0).xy),tuple(wall.p(.223,wall.length,0).xy)),
                     z-.091,z+h-.081,.243)
        w.box(deck,0,w.length/2,z+h,.633,w.length+.126,.103,s.tread)
        s.solid('Stone balustrade',w.p(0,w.length/2,z+h*.5),(.523,w.length,h+.124),w.r)
    def lantern(x,y,h):
        f.box(lights,x,y,h+.513,.117,.117,1.047,brass)
        f.box(lights,x,y,h+1.113,.261,.261,.331,s.lamp)
        f.box(lights,x,y,h+1.307,.333,.333,.083,brass)
        lights.stem(f.p(x,y,h+1.337),f.p(x,y,h+1.591),.246,.021,brass,4)
        for a in (-.126,.126):
            for b in (-.126,.126):
                f.box(lights,x+a,y+b,h+1.143,.029,.029,.373,brass)
    # Five front steps between granite cheeks. GIS pin is on this landing.
    terrace(0.,9.058,.042,3.807,BASE,True)
    g = s.ground(*f.xy(5.148,-1.739))+.034
    s.strip(f.p(5.148,-1.739,g),f.p(5.148,.044,BASE),3.791,5,rails=(),depth=.293)
    for x in (3.034,7.281):
        parapet((x,-1.767),(x,.138),g,1.407)
        lantern(x,-1.465,g+1.423)
    # Upper north terrace, red tiles beneath the framed glazed cover.
    upper = 63.128
    terrace(-9.842,9.356,17.18,20.608,BASE,True)
    terrace(.0,9.345,15.207,17.18,BASE,True)
    terrace(-9.853,9.352,20.608,23.757,upper,True)
    terrace(9.352,17.808,21.671,23.757,upper,True)
    terrace(17.808,22.196,12.952,23.757,upper,True)
    terrace(1.691,22.196,23.757,25.566,upper,True)
    s.strip(f.p(5.592,21.212,upper),f.p(5.592,20.612,BASE),6.307,2,depth=.181)
    for a,b,y in ((-9.738,1.694,23.689),(1.694,3.535,25.517),(9.196,15.223,25.517),
                  (15.223,22.163,25.517)):
        parapet((a,y),(b,y),upper,.827)
    # Transparent canopy is represented with reflected sky panels. The
    # continuous support beam follows its outer edge above the parapet.
    for a,b,y0,y1 in ((1.715,9.355,20.488,25.478),(9.355,17.822,21.637,25.478),
                      (17.822,22.111,17.023,25.478)):
        n = ceil((b-a)/.81)
        for j in range(n):
            x,u = a+(b-a)*j/n,a+(b-a)*(j+1)/n
            deck.add([f.p(x,y0,66.995),f.p(u,y0,66.995),f.p(u,y1,66.366),f.p(x,y1,66.366)],
                     [(0,1,2,3)],s.rng.choice(s.daylight))
            s.beam(f.p(x,y0,66.957),f.p(x,y1,66.329),.093,.143,c.frame,deck)
        f.box(deck,(a+b)/2,y1,66.188,b-a,.198,.333,c.trim)
    for x in (1.863,3.391,9.333,13.249,17.729,21.992):
        f.box(deck,x,25.447,65.086,.196,.188,2.418,c.frame)
        f.box(deck,x,25.447,66.017,.376,.354,.148,c.trim)
    # Field-surveyed terrace boundary 731. The lower walkway is wider than
    # the house. Preserve both central openings for the descending stairs.
    low = 61.933
    terrace(-14.584,26.762,28.303,30.762,low)
    s.strip(f.p(6.339,28.31,low),f.p(6.339,25.532,upper),5.429,8,depth=.228)
    for x in (3.396,9.281):
        parapet((x,25.572),(x,28.162),low,1.628)
        lantern(x,27.918,low+1.647)
    for a,b in ((-14.484,2.534),(10.062,26.748)):
        parapet((a,30.714),(b,30.714),low,.729)
    g = s.ground(*f.xy(6.341,35.084))+.027
    s.strip(f.p(6.341,35.084,g),f.p(6.341,30.763,low),7.315,13,depth=.264)
    s.guard(f.p(6.341,35.086,g),f.p(6.341,30.744,low),1.019,False)
    for side in (-1,1):
        for j in range(12):
            y = 31.396+j*.654
            x = 6.341+side*(4.469+s.rng.uniform(.013,.624))
            h = s.ground(*f.xy(x,y))
            plants.crown(f.p(x,y,h+.136),(.631,.479,.434),s.rng.choice(c.rock),s.rng,1)
            size = s.rng.uniform(.527,1.069)
            for k in range(7):
                q = x+side*.61+.366*cos(k*2.51)
                p = y+.381*sin(k*2.51)
                plants.crown(f.p(q,p,h+size*.574),(.451,.489,size*.763),s.rng.choice(green),s.rng,1)
    s.put(lights,'Garden lanterns')
    s.put(tile,'Terracotta and terrace paving')
    s.put(deck,'Glazed canopy and stair cheeks')
    s.put(plants,'Garden stair banks')


def build(scene):
    s = Site(scene,'CGPH','VBL10342',215,'Cecil Green Park · Main house',MODULE,
             'VBL10342, VBST10427, landscape_hard 731, CGPH floor plan 2026, UBC garden photographs')
    s.lamp = s.basic('Warm glass',(.834,.693,.417),.243,.16)
    s.stats.update(roof_peak_m=77.21,porch_level_m=BASE)
    f = Plan((-59.167,530.439),(-58.217,529.925))
    c = Estate(s)
    main_house(f,c)
    roofs(f,c)
    conservatory(f,c)
    site(f,c)
    c.finish()
    s.eye('GreenParkEntry',*f.xy(-6.155,-21.71),f.p(8.134,.008,68.382),23.5)
    s.eye('GreenParkTerrace',*f.xy(3.856,47.245),f.p(5.726,16.911,67.218),24.6)
    return s.finish()

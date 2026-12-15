"""Panhellenic House. Shallow hip roofs, zinc bays and the inset entrance on Wesbrook."""
from math import atan2, ceil, pi
from mathutils import Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'PanhellenicMall'
UID = 'VBL10313'
VIEWS = ('PanhellenicWest','PanhellenicNorth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'PANH | Ochre brick': (CAST,[1.484,.883,.449]),
    'PANH | Capstone': (CAST,[1.79,1.757,1.691]),
    'PANH | Granite': (CAST,[1.127,1.216,1.277]),
    'PANH | Weatherboard': (CAST,[.819,.797,.753]),
    'PANH | Brown shingles': (CAST,[.406,.289,.228]),
    'PANH | Cedar soffit': ('Architecture/fine_grained_wood_base.jpg',[2.543,1.607,.949]),
}
PARTS = (
    ((523.0225,-1194.2279),-1.544046,39.2806,26.2750,[
        (534.0562,-1182.7857),(533.8576,-1175.3547),(523.4810,-1175.6316),(523.5301,-1177.3327),
        (523.5360,-1177.6881),(521.2821,-1177.7479),(521.1991,-1174.6300),(517.1197,-1174.7386),
        (509.5149,-1174.9422),(509.9489,-1191.1388),(519.8787,-1190.8735),(520.0648,-1197.8381),
        (509.9841,-1198.1081),(510.4150,-1214.2124),(522.2913,-1213.8948),(522.2046,-1210.6560),
        (524.3883,-1210.5984),(524.4496,-1212.9177),(534.6266,-1212.6457),(534.4379,-1205.5687),
        (536.4667,-1205.5149),(536.2373,-1196.9575),(534.7279,-1197.0463),(534.6781,-1197.0527),
        (534.4478,-1190.8166),(534.4805,-1190.8147),(535.9490,-1190.7687),(535.7345,-1182.7414),
    ]),
)


def hip(e,frame,width,depth,h0,h1,ridge,roof,fascia,soffit,overhang=.275):
    """Longitudinal hip with gutter and projecting soffit, local X ridge."""
    w = width*.5+overhang
    d = depth*.5+overhang
    r = min(ridge*.5,w-.071)
    surf = e.form('Hipped roofs')
    edges = e.form('Rakes and fascia')
    # Local d in Face points south so walk along positive X first.
    p = [frame.point(u,v,z) for u,v,z in
         ((-w,d,h0),(w,d,h0),(w,-d,h0),(-w,-d,h0),(-r,0,h1),(r,0,h1))]
    surf.add(p,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],roof)
    for i in range(4):
        a,b = p[i],p[(i+1)%4]
        e.span(edges,a,b,.101,.19,fascia)
        e.span(edges,a,p[4+(i in (1,2))],.097,.098,roof)
        e.span(edges,a+Vector((0,0,-.144)),b+Vector((0,0,-.144)),.132,.077,fascia)
    e.span(edges,p[4],p[5],.169,.111,roof)
    frame.put(edges,0,0,h0-.149,2*w,2*d,.092,soffit)


def build(scene):
    e = Exterior(scene,'Panhellenic House',MODULE,UID,'PANH',
                 'VBL10313 HRDEM, VanMar construction views, UBC Sororities, Wesbrook 2024',SCANS)
    clay,cap,stone,siding,roof,wood = e.scans
    trim = e.paint('White window frames',(.839,.811,.765),.326,.174)
    rib = e.paint('Standing seam',(.044,.062,.075),.334,.513)
    zinc = e.paint('Preweathered panels',(.128,.167,.189),.388,.547)
    leaf = e.paint('Clipped box',(.069,.093,.026),.779,.041)
    deep = e.paint('Shadow green',(.031,.048,.013),.74,.029)
    cladding = e.form('Siding and zinc')
    units = e.form('Horizontal joints')
    walls = e.form('Entrance walls',True)
    hedge = e.form('Street hedge')
    base = 93.808
    upper = 103.129
    top = 105.896
    p = PARTS[0][4]
    e.prism(p,91.457,upper,clay)
    e.prism(p,upper,top,siding)
    # The roofs intersect along two short valleys on the eastern spine.
    # Retain the gap above the landscaped west-facing court.
    ang = .02675
    hip(e,Face(526.971,-1194.362,ang+pi/2),37.262,18.31,105.924,107.91,27.027,roof,rib,wood,.259)
    for x,y in ((517.734,-1182.817),(518.419,-1205.978)):
        hip(e,Face(x,y,ang),17.028,16.521,105.876,107.771,7.148,roof,rib,wood,.47)
    e.vents.box((526.651,-1190.977,107.928),(1.081,1.68,.593),rib)
    e.vents.box((526.651,-1190.977,108.229),(1.117,1.756,.091),e.zinc)
    rows = [97.217,100.166,103.165]
    def zinc_bay(f,c,width,d):
        f.put(cladding,c,d*.5,101.382,width,d,8.858,zinc)
        for h in (97.012,97.381,99.731,100.167,102.527,103.158,105.728):
            f.put(cladding,c,d+.024,h,width+.033,.079,.041,rib)
        lite = width*.37
        for k in range(13):
            u = c+width*(k/12-.5)
            f.put(cladding,u,d+.014,101.376,.032,.033,8.817,rib)
        for z in rows:
            for s in (-1,1):
                mid = c+s*(width*.5-lite*.5-.315)
                e.window(f,mid-lite*.5,mid+lite*.5,z+.787,z+2.261,
                         [mid+s*lite*.192],1,d=d+.053,mat=trim)
            e.window(f,c-width*.5+lite+.344,c+width*.5-lite-.344,
                     z+1.811,z+2.266,3,d=d+.046,mat=trim)
        for s in (-1,1):
            u = c+s*width*.248
            e.window(f,u-width*.198,u+width*.198,base+.311,96.706,3,2,mat=trim)
        f.put(cladding,c,d*.5,96.941,width,.053+d,.102,wood)

    for i in range(len(p)):
        f,L = edge(p,i)
        if L<1.249:
            continue
        # Each storey has a distinct sill, even along the recessed court.
        f.put(cladding,L*.5,.021,upper-.028,L,.104,.083,e.zinc)
        for j in range(16):
            f.put(units,L*.5,.02,upper+.148+j*.162,L,.043,.034,siding)
        if i==10:
            continue
        if i in (8,12,20,26):
            width = 8.352 if i in (8,12) else L-.193
            zinc_bay(f,L*.5,width,.814 if i in (8,12) else .052)
            if L<10:
                continue
            us = [1.881,L-1.881]
        else:
            n = max(1,round(L/3.786))
            us = [(j+.5)*L/n for j in range(n)]
        for t in us:
            width = min(1.71,L/len(us)*.691)
            for z in (base,*rows):
                e.window(f,t-width*.5,t+width*.5,z+.759,z+2.318,
                         [t+.149*width],mat=trim)
        if i in (1,6,7,8,12,13,17):
            for j in range(33):
                f.put(units,L*.5,.016,base+.134+j*.274,L,.017,.014,siding)
        if L>4:
            e.flash.stem(f.point(.123,.098,base+.23),f.point(.123,.098,105.798),.039,.039,rib,9)
    entrance,z = e.door(624,519.9701,-1194.2915,ang-pi*.5,colour=e.alloy)
    for u in (-1.988,1.988):
        e.window(entrance,u-1.327,u+1.327,z+.135,z+2.348,2,mat=e.alloy,clear=True)
    e.window(entrance,-3.331,3.331,z+2.461,z+3.001,5,mat=trim,clear=True)
    entrance.put(e.body,0,.648,z+3.183,6.932,1.375,.206,zinc)
    for h in rows:
        e.window(entrance,-3.031,3.031,h+.308,h+2.375,5,2,mat=trim)
        entrance.put(cladding,0,.208,h+.051,6.489,.441,.49,zinc)
    # Route 2360 runs on a shallow diagonal between the lawn polygons.
    walk = Face(519.97,-1194.292,-pi*.5+.0545)
    paving = e.form('Entrance paving')
    for k in range(32):
        for side in (-1,1):
            pts = []
            for u,v in ((-.376,.011),(.376,.011),(.376,.569),(-.376,.569)):
                x,y = walk.point(u+.382*side,(k+1)*.573-v,0).xy
                pts.append((x,y,e.ground(x,y)+.018))
            paving.add(pts,[(0,1,2,3)],stone if k%4==0 else cap)
    for side in (-1,1):
        for j in range(2):
            h = e.ground(*walk.point(side*1.317,12.516+j*1.616,0).xy)
            walk.put(walls,side*1.317,12.516+j*1.616,h+.326,.398,1.619,.947,stone)
            walk.put(units,side*1.317,12.516+j*1.616,h+.862,.447,1.617,.139,cap)
    marker = Face(*walk.point(-3.126,14.823,0).xy,ang-pi*.5)
    h = e.ground(*marker.origin.xy)
    marker.put(walls,0,0,h+.331,3.91,.406,1.018,stone)
    marker.put(units,0,0,h+.897,4.035,.501,.176,cap)
    marker.put(e.signs,0,.211,h+.478,2.876,.052,.586,cap)
    e.letters(marker,'PANHELLENIC HOUSE',0,.248,h+.478,2.539,rib)
    wall = Face(*walk.point(-1.318,13.707,0).xy,ang)
    wall.put(walls,0,0,h+.611,2.004,.407,1.549,stone)
    wall.put(units,0,0,h+1.417,2.142,.534,.161,cap)
    wall.put(e.signs,0,.214,h+.923,.89,.05,.512,cap)
    e.letters(wall,'2770',0,.254,h+.932,.56,rib)
    for i in (8,12):
        f,L = edge(p,i)
        for j in range(23):
            u = (j+.5)*L/23
            g = e.ground(*f.point(u,2.621,0).xy)
            f.put(hedge,u,2.621,g+.719,.738,1.07,1.231,deep)
            for d in (2.142,2.836,3.158):
                hedge.crown(f.point(u,d,g+1.104),(.491,.341,.391),leaf,e.rng,1)
    e.stats.update(roof_ridge_m=107.91,exposed_levels=4)
    return e.finish(((VIEWS[0],501.264,-1195.305,(516.648,-1193.959,97.286),21),
                     (VIEWS[1],500.032,-1168.84,(513.911,-1178.92,99.231),22)))

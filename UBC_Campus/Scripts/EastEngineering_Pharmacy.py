"""2405 Wesbrook Mall. The Pharmacy cantilevers and the Agronomy Road facade.

GIS 10110 describes the maximum cantilever. The lower occupied shell is
set back on each side and open above the entrance court and loading lane.
"""
from math import ceil, cos, pi, sin, tau

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'PharmacyMall'
UID = 'VBL10110'
VIEWS = ('PharmacyNorth','PharmacyEast','PharmacySouth','PharmacyWest')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'PHRM | Poured wall': (CAST,[1.331,1.283,1.274]),
    'PHRM | Form lines': (CAST,[.946,.887,.839]),
    'PHRM | Paving': (CAST,[1.214,1.231,1.259]),
    'PHRM | Granite band': (CAST,[.543,.577,.613]),
    'PHRM | Roof': (CAST,[.386,.394,.409]),
}
P = [
    (447.8019,-869.9464),(447.8044,-831.4720),(342.5357,-831.5348),(342.5180,-839.0667),
    (344.4084,-839.0504),(344.4072,-843.8503),(342.5193,-843.8515),(342.5579,-858.1164),
    (344.5890,-858.1220),(344.5974,-863.0266),(342.5504,-863.0062),(342.5525,-870.0229),
    (352.6442,-869.9846),(352.6511,-872.5651),(400.0855,-872.3987),(400.0753,-869.8960),
]

# Recess measured in metres from the westernmost plane. Columns run
# north to south. Their widths correspond to 5,3,3,3,3,3,5 lights.
REVEALS = (
    (2.51,4.243,3.287,.741,2.293,3.841,2.532),
    (2.51,3.196,4.379,4.353,2.375,4.458,4.578),
    (0.,4.383,0.,0.,4.232,3.414,0.),
    (4.64,1.326,4.615,4.631,1.263,4.659,4.646),
    (5.217,3.457,5.266,5.266,3.327,5.116,5.116),
)
LEVELS = (102.817,107.493,112.165,116.84,121.511,124.778)


def build(scene):
    e = Exterior(scene,'Pharmaceutical Sciences',MODULE,UID,'PHRM',
                 'VBL10110, NRCan DSM, Saucier + Perrotte / HCMA A4 and A3, Viracon and UBC Properties',SCANS)
    cast,shadow,flags,granite,roofing = e.scans
    mirror = e.paint('Mirrored silver',(.384,.496,.584),.112,.694)
    sky = e.paint('Blue reflective',(.184,.302,.418),.133,.667)
    dusk = e.paint('Smoked return',(.048,.083,.113),.155,.526)
    bronze = e.paint('Anodised seam',(.211,.206,.191),.301,.575)
    nickel = e.paint('Satin nickel',(.607,.639,.671),.303,.674)
    ink = e.paint('Dark anodised',(.029,.036,.044),.348,.411)
    iron = e.paint('Metal soffit',(.188,.201,.228),.452,.448)
    pale = e.paint('Pale louver',(.526,.546,.574),.355,.397)
    leaf = e.paint('Shaded ground cover',(.037,.084,.022),.809,.011)
    sage = e.paint('Spiraea',(.126,.224,.047),.765,.018)
    roof = e.form('Penthouse and roof walks')
    mechanical = e.form('Ducts and exhaust stacks')
    metal = e.form('Structured metal returns')
    cant = e.form('Offset west bays',True)
    castwork = e.form('Sloped concrete',True)
    ties = e.form('Cast board impressions')
    site = e.form('Plaza details')
    rail = e.form('Bicycle parking')
    plants = e.form('North planting')
    dock = e.form('Loading and service equipment')
    rng = e.rng
    X = 348.611
    west = Face(X,P[2][1],-pi/2)
    south = Face(X,P[11][1],0.)
    north = Face(P[1][0],P[1][1],pi)
    east,EW = edge(P,0)
    NS = P[1][0]-X
    tray = LEVELS[0]
    top = LEVELS[-1]
    e.prism([P[0],P[1],(X,P[2][1]),(X,P[11][1])],tray,top,ink)
    # The edge joints sit forward of the glass. Most windows have a
    # shallow transom and an occasional projecting bottom awning light.
    def glazed(f,a,b,z,t,n,d=.041,kind='day',ledge=False):
        step = (b-a)/n
        for i in range(n):
            u = a+(i+.5)*step
            pane = e.glass[rng.choice((0,0,1,2,3,4))]
            if kind=='mirror':
                pane = rng.choice((mirror,mirror,mirror,sky))
            if kind=='smoke':
                pane = rng.choice((dusk,e.glass[3],e.glass[4]))
            if kind=='cap':
                pane = rng.choice((sky,dusk,e.glass[3]))
            h = t-z
            x0,x1 = u-step/2+.013,u+step/2-.013
            e.glazing.add((f.point(x0,d,z+.016),f.point(x1,d,z+.016),
                           f.point(x1,d,t-.016),f.point(x0,d,t-.016)),[(0,1,2,3)],pane)
            e.stats['lights'] += 1
            f.put(e.frames,x0-.013,d+.003,z+h/2,.037,.088,h,ink)
            if kind!='cap':
                f.put(e.frames,u,d+.013,z+1.412,step,.047,.024,ink)
                if (i+n)%2==0:
                    f.put(e.frames,u,d+.019,z+1.912,step,.04,.019,ink)
                    if ledge and rng.random()<.393:
                        f.put(e.frames,u,d+.056,z+1.284,step-.088,.194,.219,e.black)
                        q = f.point(u,d+.127,z+1.634)
                        e.frames.box(q,(step-.096,.052,.694),dusk,
                                     f.R@Matrix.Rotation(-.257,3,'X'))
                        f.put(e.flash,u,d+.214,z+1.29,step-.084,.077,.033,bronze)
        f.put(e.frames,b,d+.011,(z+t)/2,.053,.074,t-z,ink)
        for zz in (z,t):
            f.put(e.flash,(a+b)/2,d+.023,zz,b-a+.041,.12,.055,bronze)
    # Each of the west boxes has a ribbed underside, side flashings,
    # metal end plates and its own glazing plane, including the top caps.
    breaks = [0.,7.514,12.326,17.068,21.892,26.582,31.483,38.481]
    for j,row in enumerate(REVEALS):
        z,t = LEVELS[j:j+2]
        for k,recess in enumerate(row):
            u,v = breaks[k:k+2]
            c = (u+v)/2
            d = X-P[2][0]-recess
            w = v-u
            west.put(cant,c,d*.5-.011,(z+t)/2,w-.013,d+.038,t-z-.012,iron)
            for sign in (-1,1):
                west.put(metal,c+sign*(w/2-.027),d+.069,(z+t)/2,.055,.126,t-z,nickel)
                for i in range(1,16):
                    west.put(metal,c+sign*(w/2-.004),d*.5,z+(t-z)*i/16,.022,d,.019,bronze)
            for h in (z,t):
                west.put(metal,c,d+.069,h,w+.028,.132,.062,nickel)
            for i in range(1,ceil(w/.578)):
                west.put(metal,u+i*.578,d*.5,z-.001,.017,d,.018,ink)
            if k in (0,6):
                f = north if k==0 else south
                a,b = (NS,NS+d) if k==0 else (-d,0.)
                glazed(f,a,b,z+.038,t-.044,max(1,round(d/1.527)),.053,'smoke')
            kind = 'cap' if j==4 else 'mirror' if recess<1.58 else 'day'
            glazed(west,u+.031,v-.031,z+.036,t-.038,5 if k in (0,6) else 3,d+.082,kind,True)
    # North and south use the 3.2 m glass module with two 1.6 m panes.
    # At the two atria, let the rear dark panels give way
    # to overlapping angled clear panels and folded metal reveals.
    for j,(z,t) in enumerate(zip(LEVELS,LEVELS[1:])):
        for f in (north,south):
            n = 31
            for i in range(n):
                a,b = i*NS/n,(i+1)*NS/n
                kind = ('cap' if j==4 else 'day' if f==north else 'smoke')
                glazed(f,a,b,z+.025,t-.038,2,.105,kind,f==north)
                f.put(metal,a,.115,(z+t)/2,.098,.194,t-z,bronze)
        for i in range(8):
            a,b = i*EW/8,(i+1)*EW/8
            glazed(east,a,b,z+.042,t-.047,3,.061,'cap' if j==4 else 'day')
            east.put(metal,a,.086,(z+t)/2,.078,.163,t-z,nickel)
        if j in (1,2,3):
            for a in (372.287,412.373):
                x = a+(j%2)*.341
                y = -870.291
                p = [(x-2.117,y,z-.154),(x+2.123,y-.31,z+.387),
                     (x+1.784,y+.048,t+.593),(x-2.322,y-.289,t-.323)]
                q = [(xx,-869.986,zz) for xx,yy,zz in p]
                metal.add(p+q,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],sky)
                for a1,b1 in zip(p,p[1:]+p[:1]):
                    e.span(metal,a1,b1,.129,.112,nickel)
    e.stats['projecting_bays'] = len(REVEALS)*len(REVEALS[0])

    # Ground floor. The south loading court runs deeply into the block
    # under the slab. On the west, the doors lie 14 m behind the tips
    # of the upper seminar rooms. Preserve that sheltered approach.
    ground = [
        (447.457,-868.92),(447.476,-832.983),(356.691,-833.067),
        (356.696,-850.417),(347.352,-856.929),(347.374,-869.588),
        (369.046,-869.597),(370.341,-868.911),(416.639,-868.919),
        (416.625,-861.692),(421.611,-861.713),(421.614,-856.977),
        (434.505,-856.968),(434.497,-868.926),
    ]
    e.prism(ground,93.908,tray-.034,ink)
    for x,y,sx,sy in ((348.021,-835.17,1.844,2.046),(348.104,-839.519,.794,1.618)):
        e.body.box((x,y,99.033),(sx,sy,7.721),iron)
    for x0,x1,y0,y1 in ((345.49,356.742,-850.713,-831.668),
                         (416.424,434.628,-869.793,-857.079)):
        for i in range(1,ceil((y1-y0)/.639)):
            y = y0+i*.639
            metal.box(((x0+x1)/2,y,tray-.027),(x1-x0,.037,.086),bronze)
            if i%7==3:
                metal.box(((x0+x1)/2,y,tray-.103),(x1-x0-.137,.117,.082),e.opal)
    # Formed concrete widens above the sloping grass bank. Side joints
    # follow the taper of the wall, including the concrete return.
    lo = [(347.352,-856.929,95.89),(347.374,-869.588,95.89),
          (356.698,-869.589,95.89),(356.696,-850.417,95.89)]
    hi = [(345.786,-852.647,tray),(345.792,-869.919,tray),
          (356.698,-869.93,tray),(356.696,-848.177,tray)]
    castwork.add(lo+hi,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],cast)
    for i in range(1,47):
        a,b,c,d = [Vector(l).lerp(Vector(h),i/47) for l,h in zip(lo,hi)]
        for p,q in ((a,b),(b,c),(a,d)):
            e.span(ties,p,q,.017,.011,shadow)
    for i in (4,5,6):
        f,L = edge(ground,i)
        f.put(ties,L/2,.06,99.204,L,.146,7.108,cast)
        for j in range(46):
            f.put(ties,L/2,.133,96.082+.146*j,L,.013,.009,shadow)
    for i in (1,2,7,8,9,10,11,12,13,0):
        f,L = edge(ground,i)
        a = 0.
        while a<L-.001:
            b = min(a+3.176,L)
            gx,gy,_ = f.point((a+b)*.5,.16,0)
            z = e.ground(gx,gy)
            if i==1 and 28<a<54:
                f.put(ties,(a+b)/2,.082,(tray+z)*.5,b-a,.172,tray-z+.077,cast)
                for j in range(47):
                    f.put(ties,(a+b)/2,.168,96.017+.144*j,b-a,.021,.011,shadow)
            elif i in (8,9,10,11,12) or (i==0 and a<15):
                f.put(ties,(a+b)/2,.038,(tray+z)/2,b-a-.016,.11,tray-z+.124,ink)
                if i==0:
                    glazed(f,a,b,tray-2.886,tray-.161,2,.109,'smoke')
            else:
                e.window(f,a,b,z+.026,tray-.113,2,2,.05,ink,True)
            a = b
    for idx,x,y,a,n in ((714,447.469,-841.0244,pi/2,2),(636,356.6988,-845.2856,-pi/2,3),
                         (984,443.2583,-868.9632,0.,1),(985,434.512,-856.9981,-pi/2,1),
                         (986,425.01,-856.98,0.,1),(987,416.535,-868.993,0.,1),
                         (988,414.502,-868.966,0.,1),(989,355.218,-869.613,0.,1)):
        f = Face(x,y,a)
        p = f.point(0.,.235,0.)
        f,h = e.door(idx,p.x,p.y,a,n,nickel if n>1 else ink,n>1)
        if n>1:
            f.put(e.signs,0.,.21,h+2.631,n*1.011+.127,.128,.352,ink)
            e.letters(f,'Pharmaceutical Sciences',0.,.281,h+2.632,n*.842)
            for k in range(n):
                u = (k-(n-1)*.5)*1.011
                f.put(e.flash,u,.249,h+1.413,.864,.023,.039,e.white)
            if idx==714:
                e.letters(f,'2405',1.535,.181,h+1.687,.503)
    # Rolling door and covered equipment within the lowered dock.
    f = Face(428.948,-857.021,0.)
    h = e.ground(428.948,-857.42)
    f.put(dock,0.,.13,h+2.117,5.372,.121,4.278,iron)
    for j in range(30):
        f.put(dock,0.,.209,h+.077+.141*j,5.194,.074,.119,e.alloy)
    for u in (-2.764,2.764):
        f.put(dock,u,.173,h+2.177,.197,.31,4.416,ink)
    for x in (422.538,424.393,426.139,431.944,433.781):
        z = e.ground(x,-858.168)
        dock.stem((x,-858.168,z),(x,-858.168,z+1.113),.09,.09,nickel,10)
    for x in (418.62,420.05,432.939):
        y = -865.046
        h = e.ground(x,y)
        dock.box((x,y,h+.679),(1.322,1.375,1.167),e.navy)
        dock.box((x,y,h+1.314),(1.397,1.437,.152),ink)
        e.box('Recycling bin',(x,y,h+.696),(1.339,1.37,1.39))
    # Grade in the west grass triangle and the service dip is already
    # present in the terrain. Use its height for individual rail feet.
    for i in range(82):
        x = 331.008+i*.148
        y = -869.642+.026*i/8
        h = e.ground(x,y)
        site.box((x,y,h+.531),(.029,.046,1.094),nickel)
        if i:
            e.span(site,q,(x,y,h+1.078),.051,.056,nickel)
        q = (x,y,h+1.078)
    e.pavement(329.971,356.621,-849.834,-834.115,flags,1.52)
    e.pavement(447.672,454.065,-851.061,-829.824,flags,1.214)
    e.pavement(408.074,447.609,-832.731,-826.574,flags,1.507)
    for y in (-837.241,-841.913,-848.729):
        for i in range(27):
            x = 330.496+i*.963
            site.box((x,y,e.ground(x,y)+.031),(.97,.126,.018),granite)
    for x,y,n,dx,dy in ((333.141,-828.88,16,.851,.004),(449.86,-865.649,9,0.,.897)):
        for i in range(n):
            xx,yy = x+i*dx,y+i*dy
            z = e.ground(xx,yy)
            loop = [(xx+(0 if dx else .362),yy+(.362 if dx else 0),z)]
            for k in range(11):
                r = .362*cos(pi*k/10)
                loop.append((xx+(0 if dx else r),yy+(r if dx else 0),z+.521+.362*sin(pi*k/10)))
            loop.append((xx-(0 if dx else .362),yy-(.362 if dx else 0),z))
            for a,b in zip(loop,loop[1:]):
                rail.stem(a,b,.031,.031,e.alum,8)
        e.box('Bicycle parking',(x+dx*(n-1)/2,y+dy*(n-1)/2,e.ground(x,y)+.457),
              ((n-1)*dx+.127 if dx else .744,(n-1)*dy+.127 if dy else .744,.916))
    for i in range(254):
        x = rng.uniform(351.,403.875)
        y = -829.33+rng.uniform(.18,1.434 if x>389 else 3.496)
        h = e.ground(x,y)
        plants.crown((x,y,h+.288),(.58,.561,.421),leaf if i%4 else sage,rng,1)
    for x in (334.46,335.822,337.187):
        y = -850.411
        h = e.ground(x,y)
        site.box((x,y,h+.21),(1.337,.59,.462),cast)
        for j in range(6):
            site.box((x,y-.239+j*.098,h+.464),(1.331,.087,.052),iron)

    # Two long clerestories divide the plant into three major banks.
    # The DSM resolves the major roof levels. The individual ducts and
    # fan screens are interpreted from the distant aerial silhouette.
    roof.box((398.176,-850.773,124.798),(98.944,37.856,.126),roofing)
    for cx in (373.087,411.226):
        roof.box((cx,-850.562,125.46),(5.138,30.342,1.369),iron)
        for i in range(4):
            for j in range(12):
                p = (cx+(i-1.5)*1.268,-850.562+(j-5.5)*2.511,126.151)
                roof.box(p,(1.246,2.475,.058),e.glass[(i+j)%4])
        for i in range(5):
            roof.box((cx+(i-2)*1.268,-850.562,126.194),(.079,30.361,.131),nickel)
        for j in range(13):
            roof.box((cx,-850.562+(j-6)*2.511,126.189),(5.184,.082,.123),nickel)
    for x,y,w,l,h in ((359.403,-851.386,17.805,23.158,126.691),
                      (391.85,-849.561,30.141,22.117,128.699),
                      (431.288,-847.255,29.809,16.95,126.532)):
        roof.box((x,y,(124.827+h)/2),(w,l,h-124.827),iron)
        roof.box((x,y,h+.011),(w+.138,l+.149,.154),pale)
        for s in (-1,1):
            f = Face(x,y+s*l/2,0. if s<0 else pi)
            for i in range(5):
                e.grille(f,(i-2)*w/5,h-.875,w/5-.161,1.315,13)
    for x,y,h in ((363.011,-862.143,130.554),(380.411,-842.067,131.821),
                   (421.728,-844.936,130.382),(439.264,-842.961,130.659)):
        for i in (-1,0,1):
            a = x+i*1.912
            mechanical.stem((a,y,126.149),(a,y,h-.796),.591,.596,pale,16)
            mechanical.stem((a,y,h-.811),(a,y,h),.613,.442,pale,16)
            mechanical.stem((a,y,h),(a,y,h+.012),.392,.392,ink,16)
            for k in range(3):
                mechanical.stem((a,y,h-1.135-k*.473),(a,y,h-1.076-k*.473),.651,.651,e.alloy,16)
    for x in (386.57,393.14,399.814):
        y = -861.29
        mechanical.box((x,y,127.1),(6.128,5.548,4.473),iron)
        mechanical.stem((x,y,129.33),(x,y,130.195),2.275,2.372,e.zinc,24)
        mechanical.stem((x,y,130.192),(x,y,130.223),2.207,2.209,ink,24)
        for k in range(12):
            R = Matrix.Rotation(tau*k/12,3,'Z')
            mechanical.box(Vector((x,y,130.267))+R@Vector((1.189,0.,0.)),
                           (1.985,.158,.094),iron,R)
    return e.finish((
        (VIEWS[0],385.241,-815.731,(363.45,-831.513,106.351),19.671),
        (VIEWS[1],453.683,-828.612,(447.508,-842.135,100.029),19.377),
        (VIEWS[2],409.682,-880.226,(428.719,-859.683,99.457),23.914),
        (VIEWS[3],325.913,-844.794,(344.066,-850.711,107.622),15.142)))

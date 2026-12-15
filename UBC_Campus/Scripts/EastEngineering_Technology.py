"""Technology Enterprise Facility III, 6190 Agronomy Road.

Preserve the two distinct street elevations below the taller metal
setback, the elevated intake fins and the lower delivery annex.
"""
from math import atan2, ceil, pi

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'TechnologyMall'
UID = 'VBL10346'
VIEWS = ('TechnologyWest','TechnologyNorth','TechnologySouth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'TEF3 | Warm cream': (CAST,[1.687,1.591,1.389]),
    'TEF3 | Base course': (CAST,[1.245,1.186,1.104]),
    'TEF3 | Fire clay': (CAST,[1.179,.542,.319]),
    'TEF3 | Burnt clay': (CAST,[.921,.447,.312]),
    'TEF3 | Red bond': (CAST,[1.044,.513,.339]),
    'TEF3 | Shaded brick': (CAST,[.927,.394,.233]),
    'TEF3 | Walk': (CAST,[1.207,1.164,1.146]),
    'TEF3 | Roof': (CAST,[.623,.616,.602]),
}
P = [(168.7771,-842.7892),(168.7430,-834.1159),(163.0436,-834.1378),
     (163.0353,-831.8954),(138.3617,-831.8518),(138.3622,-834.1444),
     (132.1162,-834.1405),(132.1203,-835.2255),(130.8390,-835.2305),
     (130.8428,-840.7953),(129.1227,-840.7945),(129.1466,-886.1047),
     (132.4308,-886.1037),(132.4393,-888.3881),(138.6541,-888.3639),
     (138.6591,-889.5048),(149.1295,-889.4646),(149.1489,-894.4594),
     (156.8075,-894.4293),(156.7770,-886.7864),(158.7747,-886.7783),
     (158.7602,-883.2121),(159.7328,-883.2083),(159.7192,-879.8769),
     (160.3366,-879.8745),(160.3303,-878.2165),(159.7514,-878.2190),
     (159.7344,-873.7692),(160.2749,-873.7666),(160.2677,-871.9994),
     (159.8333,-872.0006),(159.8168,-867.6778),(160.3013,-867.6761),
     (160.2943,-865.9021),(159.7006,-865.9047),(159.6835,-861.6043),
     (160.2392,-861.6030),(160.2326,-859.7772),(159.7534,-859.7795),
     (159.7379,-855.8979),(163.5734,-855.8839),(163.5479,-849.4906),
     (165.1196,-849.4848),(165.1173,-848.9864),(167.6451,-848.9759),
     (167.6211,-842.7929)]


def build(scene):
    e = Exterior(scene,'Technology Enterprise Facility III',MODULE,UID,'TEF3',
                 'UBCV TEF3, HRDEM 1 m, Floorspace October 2025, A003 Acton Ostry',SCANS)
    buff,cast,warm,old,red,shade,walk,roofmat = e.scans
    cream = e.paint('Stone coping',(.632,.564,.425),.529,.062)
    silver = e.paint('Pale zinc',(.513,.553,.604),.387,.544)
    alloy = e.alloy
    putty = e.paint('Mortar',(.386,.297,.241),.811,.02)
    green = e.paint('Painted canopy',(.037,.152,.11),.459,.239)
    timber = e.paint('Oiled maple',(.35,.157,.064),.602,.087)
    leaf = e.paint('Shaded leaves',(.033,.083,.013),.791,.013)
    tip = e.paint('New leaves',(.11,.194,.033),.791,.011)
    dark = e.paint('Skylight',(.096,.164,.194),.261,.417)
    clay = e.form('Clay brick courses')
    trim = e.form('Parapet details')
    fins = e.form('Rounded stainless shafts')
    metal = e.form('Metal storey panels')
    roof = e.form('Exposed roof and parapets')
    duct = e.form('Louvred roof penthouses')
    porch = e.form('Awnings and rafters')
    street = e.form('Outdoor seating and bike hoops')
    foliage = e.form('Hedging and grasses')
    rng = e.rng
    low = 95.517
    # Step the lower south service enclosure down below the main beam.
    e.prism(P[:16]+[(149.127,-889.461)]+P[19:],low,113.651,shade)
    e.prism(P[16:20],low,105.573,cast)
    upper = P[:3]+P[5:7]+[P[13],(156.76,-888.298)]+P[19:]
    e.prism(upper,113.607,121.294,silver)

    def running(f,L,holes,lo,hi):
        # Clip the face at every opening. Course ends are stopped by
        # the actual jambs instead of carrying a decal across the frame.
        e.stats.setdefault('brick_faces',0)
        rows = round((hi-lo)/.088)
        dy = (hi-lo)/rows
        dx = .273
        for j in range(rows):
            z = lo+j*dy
            spans = [(0.,L)]
            for a,b,h0,h1 in holes:
                if h1<=z or z+dy<=h0:
                    continue
                remaining = []
                for p,q in spans:
                    if p<a:
                        remaining.append((p,min(q,a)))
                    if q>b:
                        remaining.append((max(p,b),q))
                spans = remaining
            for p,q in spans:
                if q-p<.013:
                    continue
                clay.add([f.point(x,.125,h) for x,h in ((p,z),(q,z),(q,z+dy),(p,z+dy))],
                         [(0,1,2,3)],putty)
                u = (int(p/dx)-1+(j%2)*.5)*dx
                while u<q:
                    a,b = max(p,u+.004),min(q,u+dx-.004)
                    u += dx
                    if b-a<.012:
                        continue
                    d = rng.uniform(.13,.138)
                    clay.add([f.point(x,d,h) for x,h in ((a,z+.004),(b,z+.004),
                             (b,z+dy-.004),(a,z+dy-.004))],[(0,1,2,3)],
                             rng.choice((shade,warm,old,old,red,red,red,red,warm)))
                    e.stats['brick_faces'] += 1
        for a,b,z0,z1 in holes:
            for u in (a,b):
                f.put(trim,u,.058,(z0+z1)/2,.042,.184,z1-z0+.036,old)
            f.put(trim,(a+b)/2,.076,z1,b-a+.023,.169,.062,old)

    def pier(f,u,h):
        f.put(trim,u,.132,107.117,.59,.511,13.537,old)
        for dz,w,t in ((-.92,.812,.098),(-.687,.796,.083),(-.45,.744,.072)):
            f.put(trim,u,.279,h+dz,w,.384,t,buff)
        f.put(trim,u,.224,h+.192,.483,.439,1.169,cast)
        f.put(trim,u,.219,h+.824,.391,.365,.185,cream)
        for side in (-1,1):
            f.put(trim,u+side*.125,.453,h+.366,.043,.08,.713,cream)
        f.put(trim,u,.184,100.513,.852,.489,.132,buff)
        e.stats['piers'] = e.stats.get('piers',0)+1

    def storefront(f,u,w,z):
        e.window(f,u-w/2,u+w/2,z+.391,z+3.627,3,3,d=.079,mat=silver,clear=True)
        f.put(trim,u,.158,z+.202,w+.127,.323,.385,cast)
        f.put(trim,u,.109,z+3.823,w+.189,.363,.267,cream)
    def street_face(i,n,count,omit=()):
        f,L = edge(P,i)
        holes = []
        span = L/n
        for k in range(n):
            a,b = k*span,(k+1)*span
            u = (a+b)*.5
            if k not in omit:
                storefront(f,u,span-.734,96.216)
            for j in range(3):
                z = 101.11+j*4.041
                for m in range(count):
                    w = (span-1.036)/count
                    center = a+.518+w*(m+.5)
                    size = w-.682
                    e.window(f,center-size/2,center+size/2,z,z+2.453,2,d=.044,mat=silver)
                    f.put(trim,center,.117,z+.639,size,.089,.054,silver)
                    holes.append((center-size/2-.045,center+size/2+.045,z-.097,z+2.538))
            f.put(trim,u,.033,100.322,span-.013,.477,.367,cast)
            pier(f,a+.081,113.674)
            f.put(trim,u,.081,113.656,span,.303,.129,buff)
        pier(f,L-.124,113.674)
        running(f,L,holes,100.513,113.589)
        return f,L
    west,W = street_face(10,7,2)
    north,N = street_face(3,4,3,(1,3))
    # A suspended plane across the projecting retail front, with small
    # perimeter beams and inclined hangers back to the concrete datum.
    def canopy(f,left,right,z,reach,n):
        pitch = (right-left)/n
        f.put(porch,(left+right)/2,reach,z,right-left+.124,.163,.196,e.zinc)
        for j in range(n):
            u = left+j*pitch
            f.put(porch,u+pitch/2,reach/2,z+.031,pitch-.034,reach,.037,dark)
            f.put(porch,u,reach/2,z,.109,reach+.113,.152,silver)
            if j%2==0:
                porch.stem(f.point(u,.173,z+1.328),f.point(u,reach-.184,z+.076),.017,.017,e.alloy,9)
        f.put(porch,right,reach/2,z,.101,reach+.093,.141,silver)
    canopy(north,.035,N-.033,100.131,2.307,14)
    canopy(west,.062,9.444,100.169,1.937,6)
    for i,x,y,ang in ((146,156.789,-891.024,pi/2),(262,135.183,-834.148,pi),
                      (950,165.469,-848.984,0.),(951,158.76,-883.311,pi/2),
                      (952,158.76,-884.447,pi/2),(953,149.143,-891.009,-pi/2),
                      (954,147.525,-889.477,0.),(978,130.834,-839.058,-pi/2),
                      (979,139.307,-831.874,pi),(980,154.271,-831.892,pi)):
        e.door(i,x,y,ang,1,silver,i in (262,978,979,980))
    main,z = e.door(798,164.541,-834.126,pi,2,silver)
    e.window(main,-3.842,-1.117,z+.127,z+3.742,2,d=.097,mat=silver,clear=True)
    e.window(main,-1.09,1.096,z+2.517,z+3.748,2,d=.107,mat=silver,clear=True)
    canopy(main,-4.049,1.358,100.267,3.147,4)
    main.put(e.signs,-1.361,3.224,100.068,5.47,.103,.499,e.navy)
    e.letters(main,'6190 AGRONOMY ROAD',-1.364,3.299,100.076,3.928)

    # The silver upper levels are set back behind both brick parapets.
    # Continuous bands meet at the northwest corner above the storefronts.
    def ribbon(f,L,n):
        step = L/n
        for i in range(n):
            a,b = step*i,step*(i+1)
            u = (a+b)*.5
            for j in range(2):
                z0 = 113.759+j*3.813
                e.window(f,a+.046,b-.052,z0+.143,z0+2.378,5,d=.121,mat=silver)
                f.put(trim,u,.198,z0+1.662,b-a,.113,.061,pearl)
                for k in range(5):
                    f.put(metal,a+(k+.5)*step/5,.073,z0+3.149,step/5-.014,.172,1.362,pearl)
            f.put(metal,u,.081,121.327,step+.046,.308,.141,e.alloy)
            if i:
                pt = f.point(a,.142,113.608)
                fins.stem(pt,pt+Vector((0.,0.,8.532)),.416,.416,silver,18)
                for k in range(5):
                    v = pt+Vector((0.,0.,1.764*k+1.148))
                    fins.stem(v,v+Vector((0.,0.,.049)),.424,.424,e.zinc,18)
    pearl = e.paint('Chalky silver',(.558,.578,.592),.447,.423)
    ribbon(Face(132.118,-834.167,-pi/2),54.146,8)
    ribbon(Face(168.73,-834.119,pi),36.641,6)
    ribbon(Face(132.439,-888.382,0.),24.245,4)
    # Rear vertical shafts carry to the roof. The four visibly projecting
    # risers are centered on individual offsets of the east boundary.
    for i in (24,28,32,36):
        f,L = edge(P,i)
        f.put(fins,L/2,.057,109.098,L,.245,25.139,silver)
        for j in range(123):
            f.put(fins,L/2,.214,96.886+j*.201,L-.183,.126,.089,e.alloy)
        for s in (-1,1):
            f.put(fins,L/2+s*(L-.164)/2,.215,109.02,.124,.28,25.185,pearl)
    for i in (0,22,26,30,34,38,40,44):
        f,L = edge(P,i)
        for j in range(6):
            z0 = 96.546+4.123*j
            if j>0:
                e.window(f,.131,L-.131,z0+.303,z0+2.737,max(2,round(L/1.185)),2,d=.108,mat=pearl)
            f.put(metal,L/2,.071,z0+3.463,L-.033,.175,1.353,red if j<4 else pearl)
        f.put(trim,L*.5,.143,121.304,L+.122,.291,.162,silver)
    for i in (1,5,8,13,15):
        f,L = edge(P,i)
        for j in range(3):
            h = 101.123+4.044*j
            e.window(f,.386,L-.386,h,h+2.464,max(2,round(L/1.361)),2,d=.103,mat=silver)
            f.put(trim,L/2,.065,h+3.245,L-.012,.206,1.417,red)
        if i in (13,15):
            e.grille(f,L*.5,99.361,L*.541,.784,8,.13)
    # Raised equipment occupies a narrower run along the centre and a
    # second bank in the northeast corner, as on the 1 m surface model.
    for x0,x1,y0,y1,h in ((132.553,159.522,-886.712,-834.254,121.329),
                           (159.634,167.501,-848.823,-834.271,121.341),
                           (129.242,132.134,-885.872,-840.903,113.698),
                           (138.422,162.933,-834.109,-831.944,113.687),
                           (149.253,156.673,-894.296,-889.537,105.623)):
        roof.box(((x0+x1)*.5,(y0+y1)*.5,h),(x1-x0,y1-y0,.096),roofmat)
        for y in (y0,y1):
            roof.box(((x0+x1)/2,y,h+.082),(x1-x0,.128,.173),e.zinc)
        for k in range(1,ceil((x1-x0)/2.481)):
            roof.box((x0+k*2.481,(y0+y1)*.5,h+.059),(.035,y1-y0,.034),alloy)
    for x,y,w,d,h in ((146.738,-853.632,7.278,17.036,124.144),
                      (149.126,-863.815,7.681,5.718,123.442),
                      (163.046,-843.322,6.168,8.954,124.275)):
        duct.box((x,y,(h+121.26)/2),(w,d,h-121.26),e.alloy)
        duct.box((x,y,h+.077),(w+.164,d+.146,.189),silver)
        for s in (-1,1):
            f = Face(x+s*w/2,y,s*pi/2)
            e.grille(f,0.,h-1.362,d-.642,1.802,16,.051)
        for j in range(3):
            a = x+(j-1)*1.214
            duct.stem((a,y,h+.071),(a,y,h+.531),.463,.463,alloy,16)
            duct.stem((a,y,h+.515),(a,y,h+.564),.39,.39,e.slate,16)
    for y in (-838.419,-846.261,-852.865,-859.527,-866.728,-872.972,-879.891,-885.937):
        for x in (132.971,134.006):
            duct.stem((x,y,121.196),(x,y,122.975),.247,.261,pearl,12)
            duct.stem((x,y,122.91),(x,y,123.061),.316,.316,e.alloy,12)
            duct.stem((x,y,123.054),(x,y,123.069),.261,.261,e.black,12)

    # Paving along route 599 from Agronomy and 1453 on East Mall.
    e.pavement(123.977,127.354,-886.487,-835.911,walk)
    e.pavement(131.157,138.313,-833.971,-826.449,walk)
    e.pavement(138.33,162.978,-831.739,-826.446,walk)
    e.pavement(163.103,168.887,-834.001,-825.512,walk)
    e.pavement(143.229,148.979,-894.997,-889.623,walk)
    e.pavement(160.49,164.154,-883.109,-856.013,walk)
    # Rings, bench seats and a low planted edge below the ground-floor
    # glazing. Leave room at every door and at the west corner path.
    def cafe(x,y):
        h = e.ground(x,y)
        street.stem((x,y,h),(x,y,h+.732),.072,.044,e.steel,10)
        street.stem((x,y,h+.708),(x,y,h+.769),.391,.391,timber,22)
        e.box('Cafe table',(x,y,h+.376),(.72,.72,.749))
        for s in (-1,1):
            u = x+s*.682
            h0 = e.ground(u,y)
            for j in range(6):
                street.box((u-.17+.068*j,y,h0+.426),(.057,.466,.04),timber)
                street.box((u+s*.205,y,h0+.45+j*.063),(.044,.446,.052),timber)
            for v in (-.176,.176):
                for w in (-.161,.161):
                    street.stem((u+v,y+w,h0-.031),(u+v,y+w,h0+.429),.017,.017,e.steel,7)
            e.box('Outdoor seat',(u,y,h0+.353),(.43,.459,.764))
    for x in (142.449,145.338,148.017,158.146):
        cafe(x,-829.946)
    for i in range(6):
        x,y = 134.153+.703*i,-828.371
        z0 = e.ground(x,y)
        a = Vector((x,y,z0+.792))
        b = a+Vector((0.,.685,0.))
        for pt in (a,b):
            street.stem(pt-Vector((0.,0.,.839)),pt,.031,.031,e.zinc,9)
        street.stem(a,b,.031,.031,e.zinc,9)
    e.box('Bike hoops',(135.918,-828.026,e.ground(135.918,-828.026)+.393),(3.58,.748,.834))
    for a,b in ((-884.431,-868.551),(-865.487,-851.787),(-849.437,-844.021)):
        for j in range(ceil((b-a)*4.256)):
            y = a+j*.235
            x = rng.uniform(127.876,128.477)
            z0 = e.ground(x,y)
            p = Vector((x,y,z0+rng.uniform(.451,.717)))
            foliage.stem((x,y,z0-.028),p,.029,.017,old,6)
            foliage.crown(p,(.479,.491,.441),leaf,rng,1)
            for k in range(13):
                R = Matrix.Rotation(j+k*2.399,3,'Z')
                q = p+R@Vector((.383,0.,-.114+.031*k))
                v = R@Vector((.126,.041,.087))
                w = R@Vector((0.,.048,.026))
                foliage.add((q,q+v*.47-w,q+v,q+v*.47+w),[(0,1,2),(0,2,3)],tip if k>9 else leaf)
    north.put(e.signs,N*.5,2.392,100.088,4.038,.146,.652,e.slate)
    e.letters(north,'FIREHOUSE',N*.5,2.479,100.169,3.057,cream)
    e.letters(north,'SUBS',N*.5,2.479,99.891,.892,cream)
    # Corner window bay below the setback.
    corner = Face(130.841,-835.244,-pi/2)
    storefront(corner,1.825,3.202,96.228)
    for h in (101.108,105.149,109.19):
        e.window(corner,1.241,4.557,h,h+2.494,3,d=.259,mat=silver)
    return e.finish((
        (VIEWS[0],119.561,-830.147,(132.76,-845.315,106.149),20.109),
        (VIEWS[1],161.252,-817.741,(158.246,-832.319,101.854),22.147),
        (VIEWS[2],142.309,-904.716,(147.532,-889.469,104.845),19.741)))

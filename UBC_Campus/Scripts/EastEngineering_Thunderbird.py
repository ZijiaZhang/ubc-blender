"""6085 Thunderbird Boulevard and the old Main Substation.

The parkade is a three-part survey. Its isolated western footprints are
kept separate from the primary slab. Upper parking and PV are exterior
details and the interior driving lanes remain closed.
"""
from math import atan2, ceil, cos, pi, sin

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'ThunderbirdGarage'
UID = 'VBL10113'
VIEWS = ('GarageNorth','GarageSouth','GarageEast','SubstationWest')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'PART | Sandstone': (CAST,[1.522,1.146,.836]),
    'PART | Cast concrete': (CAST,[1.307,1.327,1.296]),
    'PART | Mineral deposit': (CAST,[.837,.779,.715]),
    'PART | Upper deck': (CAST,[.813,.816,.826]),
    'PART | Lower slab': (CAST,[.406,.429,.442]),
    'PART | Pavement': (CAST,[1.201,1.183,1.124]),
    'PART | Substation panels': (CAST,[1.342,1.369,1.313]),
}
P = [
    (300.5075,-952.5364),(298.6810,-949.8258),(291.1259,-954.7460),(292.9725,-957.4828),
    (300.5075,-952.5364),(280.9877,-951.2711),(279.3213,-948.6774),(269.3622,-955.3045),
    (271.1269,-957.7700),(280.9877,-951.2711),(448.5832,-888.0569),(448.5844,-885.7180),
    (438.4818,-885.7245),(438.4788,-884.5656),(407.1188,-884.4334),(407.1187,-885.7732),
    (402.1971,-885.7626),(402.1990,-882.7122),(391.8893,-882.7115),(391.8880,-885.6730),
    (387.1962,-885.6530),(387.1974,-884.7669),(361.4461,-884.6965),(361.4462,-885.9510),
    (356.4452,-885.9583),(356.4496,-882.6200),(346.0647,-882.6290),(346.0655,-885.7304),
    (341.4199,-885.7228),(341.4227,-884.8428),(332.3071,-884.8575),(332.3074,-885.5933),
    (323.0578,-885.5877),(323.0539,-882.9790),(318.8369,-882.9771),(318.8460,-885.9356),
    (315.4949,-889.5437),(310.1287,-889.4970),(310.0827,-894.6914),(312.9210,-894.6802),
    (312.9145,-899.7794),(312.0082,-899.7801),(312.0001,-925.7625),(313.1854,-925.7621),
    (313.2049,-939.8512),(309.1802,-939.8576),(309.1789,-950.3070),(312.6215,-950.3208),
    (312.6319,-958.9917),(341.2451,-959.0014),(341.2500,-958.4756),(346.0707,-958.4618),
    (346.0702,-961.1915),(356.4854,-961.2015),(356.4802,-958.4662),(361.6100,-958.4666),
    (361.6100,-959.0107),(386.9386,-959.0467),(386.9370,-958.4516),(391.7762,-958.4494),
    (391.7751,-961.1147),(402.1297,-961.1148),(402.1335,-958.4808),(407.3826,-958.4802),
    (407.3803,-959.1283),(430.7671,-959.1521),(430.7666,-958.2571),(437.3229,-958.2759),
    (437.3220,-960.0783),(441.3452,-960.0770),(441.3433,-955.9896),(445.7841,-951.5101),
    (450.7394,-951.5024),(450.7423,-946.6454),(448.4851,-946.6493),(448.4976,-936.4456),
    (449.2544,-936.4460),(449.2786,-907.2147),(448.5676,-907.2162),(448.5680,-898.0363),
    (451.8667,-898.0444),(451.8678,-888.0530),
]
SUB = [
    (286.1912,-923.5919),(286.1659,-891.3477),(274.2473,-891.3574),(274.2725,-923.6015),
]


def build(scene):
    e = Exterior(scene,'Thunderbird Parkade and Main Substation',MODULE,UID,'PART',
                 'UBC PART / MSUB, UBC Parking, Sunport Structures, NRCan HRDEM',SCANS)
    ochre,cast,deposit,deck,slab,pave,concrete = e.scans
    charcoal = e.paint('Exposed steel',(.045,.048,.052),.358,.464)
    zinc = e.paint('Hot dip',(.398,.427,.436),.371,.494)
    warm = e.paint('Amber concrete',(.477,.256,.097),.579,.071)
    light = e.paint('Thermoplastic lines',(.731,.738,.727),.569,.096)
    yellow = e.paint('Chrome yellow',(.782,.448,.046),.443,.197)
    dark = e.paint('Under deck',(.022,.024,.028),.645,.014)
    red = e.paint('Signal red',(.538,.046,.024),.414,.232)
    blue = e.paint('Parking blue',(.029,.089,.269),.396,.213)
    cells = (e.paint('PV blue',(.011,.022,.049),.187,.592),
             e.paint('PV silver',(.016,.035,.063),.172,.596))
    green = e.paint('Privet',(.032,.081,.022),.765,.019)
    sage = e.paint('Rosemary',(.081,.166,.043),.719,.032)
    ribs = e.form('Vertical dividers and screens')
    ledges = e.form('Parapet and floor edges')
    streaks = e.form('Drip stains')
    surface = e.form('Upper deck')
    striping = e.form('Layout and arrows')
    PV = e.form('1584 solar collectors')
    beams = e.form('Solar canopy frame')
    gates = e.form('Entry islands',True)
    fittings = e.form('Garage hardware')
    beds = e.form('Perimeter planting')
    utility = e.form('Main Substation',True)
    rng = e.rng
    zdeck = 109.762
    e.stats['substation_uid'] = 'VBL10192'
    e.stats['roof_PV'] = 1584
    # Keep the cast slab accurately stepped and the perimeter open
    # behind the spandrels. The inner shadow wall closes the street end
    # of the parking aisles several metres behind the exterior columns.
    e.prism(P[10:],zdeck-.347,zdeck,deck)
    core = [(443.697,-951.432),(443.712,-890.362),(318.87,-890.42),(318.884,-954.179),
            (440.498,-954.236)]
    e.prism(core,94.331,zdeck-.316,dark)
    for i in range(3):
        z = 100.35+3.123*i
        surface.box((380.314,-922.228,z),(134.974,72.139,.293),slab)

    # Two narrow opposing ramps and a raised centre. The parking bands
    # transition smoothly from the perimeter to the plateau.
    def height(x,y):
        if not -940.176<y<-903.941:
            return zdeck
        return zdeck+2.369*max(0.,min(1.,(x-332.51)/42.138,(433.512-x)/33.936))
    for a,b in ((332.51,374.648),(374.648,399.576),(399.576,433.512)):
        y0,y1 = -940.149,-903.967
        z0,z1 = height(a,-923.),height(b,-923.)
        surface.add([(a,y0,z0),(b,y0,z1),(b,y1,z1),(a,y1,z0),
                     (a,y0,zdeck-.111),(b,y0,zdeck-.111),(b,y1,zdeck-.111),(a,y1,zdeck-.111)],
                    [(0,1,2,3),(0,4,5,1),(2,6,7,3)],deck)
        for y in (y0,y1):
            e.span(ledges,(a,y,z0+.456),(b,y,z1+.456),.273,.948,warm)
            e.span(ledges,(a,y,z0+1.094),(b,y,z1+1.094),.06,.059,zinc)
    for j in range(4):
        y = -949.253+j*18.105
        for sign in (-1,1):
            for i in range(47):
                x = 319.589+i*2.643
                h = height(x,y)+.023
                striping.box((x,y+sign*6.329,h),(.089,5.136,.036),light)
            for i in range(5):
                x = 331.494+i*23.85
                h = height(x,y)+.036
                striping.box((x,y+sign*1.519,h),(2.482,.176,.036),light)
                for s in (-1,1):
                    striping.add(((x+sign*1.937,y+sign*1.519,h+.024),
                                  (x+sign*.766,y+sign*1.519+s*.684,h+.024),
                                  (x+sign*.986,y+sign*1.519,h+.024)),
                                 [(0,1,2) if s*sign>0 else (2,1,0)],light)
    for i in range(10,len(P)):
        f,L = edge(P,i)
        f.put(ledges,L/2,-.053,zdeck+.507,L+.032,.341,1.042,ochre)
        f.put(e.flash,L/2,-.024,zdeck+1.059,L+.074,.376,.084,cast)

    # Canopies are represented with separate modules, common purlins,
    # diagonal frame ties, gutter returns and circular soffit lamps.
    # The supplier records 1,584 individual 475 W modules.
    for y in (-931.132,-912.914):
        for x in (355.448,405.706):
            w,l = 49.782,17.982
            z = 116.128
            for j in range(9):
                yy = y+(j-4)*1.993
                h = z+(.081*(yy-y))
                beams.box((x,yy-1.01,h-.182),(w,.107,.234),zinc)
                for i in range(44):
                    xx = x+(i-21.5)*1.126
                    PV.box((xx,yy,h),(1.107,1.968,.048),cells[(i//7+j//5)%2],Matrix.Rotation(.081,3,'X'))
                # The silver bus bars are continuous fine strips.
                for k in range(4):
                    dy = (k-1.5)*.489
                    PV.box((x,yy+dy,h+.028+.081*dy),(w-.338,.012,.009),zinc)
            for i in range(45):
                xx = x+(i-22)*1.126
                e.span(beams,(xx,y-l/2,z-l*.0405),(xx,y+l/2,z+l*.0405),.024,.069,e.alloy)
            for j in range(7):
                xx = x+(j-3)*8.231
                f = Face(xx,y,pi/2)
                for s in (-1,1):
                    yy = y+s*8.594
                    h = height(xx,yy)
                    t = z+.081*(yy-y)-.559
                    beams.box((xx,yy,(h+t)/2),(.271,.319,t-h),charcoal)
                    beams.box((xx,yy,h+.217),(.529,.483,.497),cast)
                    e.span(beams,(xx,yy,t-1.016),(xx,yy-s*1.31,t-s*.11),.189,.179,charcoal)
                    if j in (0,3):
                        q = Vector((xx,yy,t-.118))
                        e.span(beams,(xx+2.644,yy,h+.703),q,.185,.189,charcoal)
                e.span(beams,(xx,y-l*.5,z-l*.0405-.362),(xx,y+l*.5,z+l*.0405-.362),.264,.478,charcoal)
                beams.stem((xx,y,z-.675),(xx,y,z-.624),.207,.207,e.opal,12)
            for s in (-1,1):
                yy = y+s*l/2
                beams.box((x,yy,z+.081*(yy-y)-.143),(w,.144,.291),e.alloy)

    # Each edge follows a chord in the largest original polygon.
    # The piers continue past the spandrel shadow gaps. Some are cross-
    # braced and the longer uninterrupted slabs show darker runoff.
    cream = e.paint('Pale limestone',(.648,.607,.54),.681,.047)
    sandy = e.paint('Peach precast',(.676,.417,.248),.636,.068)
    terra = e.paint('Brick',(.425,.191,.091),.779,.029)
    levels = (100.073,103.276,106.482,109.694)
    def bands(f,L,n,brace,openings):
        w = L/n
        for j,z in enumerate(levels):
            f.put(ledges,L/2,-.132,z+.286,L+.024,.347,1.274,sandy)
            f.put(ledges,L/2,-.214,z-.391,L+.03,.373,.109,ochre)
            for dz in (-.214,.778):
                f.put(streaks,L/2,.048,z+dz,L,.021,.037,deposit)
            if j!=3:
                for h in (1.014,1.364):
                    f.put(fittings,L/2,.023,z+h,L-.063,.034,.031,zinc)
                for k in range(ceil(L/1.718)):
                    f.put(fittings,(k+.5)*L/ceil(L/1.718),.023,z+1.128,.032,.036,.484,zinc)
            for i in range(n*3):
                u = w/3*(i+.5)
                f.put(ledges,u,-1.796,z-.39,.161,3.446,.218,deposit)
                h = rng.uniform(.09,.628)
                f.put(streaks,u,.061,z+.77-h/2,rng.uniform(.011,.052),.023,h,deposit)
        for i in range(n+1):
            u = i*w
            p = f.point(u,-.188,0.)
            z = e.ground(p.x,p.y)
            f.put(ledges,u,-.201,(z+111.34)/2,.826,.912,111.551-z,cream)
            e.box('Cast pier',f.point(u,-.201,(z+111.34)/2),(.822,.912,111.551-z),f.R)
            if i<n and i not in openings:
                h = max(z+1.035,98.125)
                f.put(ledges,u+w/2,-.075,(h+z)/2,w-.371,.401,h-z,ochre)
                e.box('Low wall',f.point(u+w/2,-.075,(h+z)/2),(w-.369,.401,h-z),f.R)
            if i<n and i in brace:
                for j in (0,1):
                    z0,z1 = 97.119+j*6.417,103.516+j*6.417
                    for a,b in ((u+.432,u+w-.432),(u+w-.432,u+.432)):
                        e.span(ribs,f.point(a,.108,z0),f.point(b,.108,z1),.118,.129,zinc)
        for i in range(n):
            if i in openings:
                for j in range(3):
                    f.put(fittings,(i+.5)*w,-.762-j*1.529,99.574,1.496,.321,.103,e.opal)
    for i,n,brace,openings in ((11,1,(),()),(13,4,(0,3),(2,)),(21,3,(1,),(1,)),
                               (29,1,(),()),(31,1,(),()),(41,3,(0,),(2,)),
                               (43,2,(),()),(47,1,(),()),(48,3,(),(0,1)),
                               (56,3,(0,2),(1,)),(64,3,(0,2),(2,)),(74,1,(),()),
                               (76,3,(0,2),(1,)),(78,1,(),())):
        f,L = edge(P,i)
        bands(f,L,n,brace,openings)
    for i in (15,19,23,27,39,50,54,58,62,66):
        f,L = edge(P,i)
        bands(f,L,1,(),(0,) if i in (27,50,58) else ())
    # Brick and glass stair enclosures with white concrete side walls.
    for i in (17,25,45,52,60,80):
        f,L = edge(P,i)
        h = 113.192 if i not in (45,80) else 112.87
        f.put(e.body,L/2,-2.258,(95.08+h)/2,L,4.528,h-95.08,cream)
        f.put(ledges,L/2,-2.144,h+.103,L+.421,4.994,.215,cast)
        for u in (.913,L-.933):
            f.put(ribs,u,.117,104.894,1.776,.298,h-96.872,terra)
            for j in range(124):
                f.put(streaks,u,.273,97.268+j*.127,1.783,.017,.012,ochre)
        for j in range(5):
            z = 97.19+j*3.128
            e.window(f,1.823,L-1.842,z+.135,z+3.062,4,1,.081,e.alloy,True)
            f.put(ribs,L/2,.131,z+.034,L-3.631,.208,.181,cream)
        for sign in (-1,1):
            u = .271 if sign<0 else L-.271
            f.put(e.flash,u,.312,98.968,.159,.117,.379,e.opal)
    # Chamfered lift towers mark the two corners toward the paths.
    for i,cx,cy in ((35,317.612,-890.227),(70,443.378,-951.989)):
        f,L = edge(P,i)
        f.put(e.body,L/2,-2.628,104.961,L+.039,5.286,17.979,cream)
        for j in range(5):
            z = 97.17+j*3.171
            e.window(f,.328,L-.302,z+.105,z+3.046,4,1,.101,zinc,True)
        f.put(ledges,L/2,-1.849,114.019,L+.807,5.604,.224,cast)
        f.put(ledges,L/2,.898,100.064,L+.41,2.131,.183,e.alloy)
        for x,y,w,d in ((cx-5.031,cy-1.762,4.833,5.223),(cx+3.44,cy+3.154,4.243,5.134)) if i==35 else (
                         (cx+4.527,cy+2.985,5.147,4.847),(cx-3.97,cy-5.619,4.051,4.351)):
            e.body.box((x,y,105.112),(w,d,17.446),cream)
            ledges.box((x,y,113.93),(w+.221,d+.233,.172),cast)
    for idx,x,y,a in ((92,443.793,-953.751,-pi/4),(93,317.089,-887.768,-.754*pi),
                      (266,391.693,-959.027,-pi/2),(268,393.466,-882.685,pi),
                      (664,345.977,-884.581,-pi/2),(665,346.561,-961.224,0.),
                      (666,449.439,-887.997,pi),(990,309.12,-941.294,-pi/2)):
        f = Face(x,y,a)
        p = f.point(0.,.297,0.)
        f,z = e.door(idx,p.x,p.y,a,1,charcoal,idx in (92,93,666))
        f.put(e.signs,0.,.213,z+2.596,1.222,.094,.321,blue)
        e.letters(f,'PARK',0.,.274,z+2.599,.709)
    # Two south mouths, their ticket islands and the vertical address.
    f = Face(323.799,-959.002,0.)
    for j,letter in enumerate('6085'):
        e.letters(f,letter,-1.636,.382,102.496-j*.411,.231,e.black)
    for x,text,colour in ((317.828,'Do Not Enter',red),(329.512,'Enter',charcoal)):
        g = Face(x,-959.023,0.)
        g.put(e.signs,0.,.143,100.071,3.871,.149,.489,colour)
        e.letters(g,text,0.,.231,100.076,1.986 if x<320 else 1.013)
        for s in (-1,1):
            u = s*1.876
            g.put(e.signs,u,-.437,99.512,3.134,.113,.349,charcoal)
            e.letters(g,'Clearance   2.1 m',u,-.369,99.516,1.912)
            z = e.ground(x+u,-956.137)
            gates.box((x+u,-956.051,z+.688),(.376,.473,1.316),yellow)
            fittings.box((x+u,-956.047,z+1.237),(.399,.499,.137),charcoal)
            g.put(fittings,u,-2.603,z+.999,.235,.048,.224,e.black)
    g = Face(323.703,-964.787,0.)
    h = e.ground(323.703,-964.787)
    g.put(gates,0.,0.,h+1.328,1.296,.193,2.721,blue)
    for d,r,m in ((.157,.471,yellow),(.193,.427,e.navy)):
        fittings.stem(g.point(0.,d-.04,h+2.806),g.point(0.,d,h+2.806),r,r,m,24)
    e.letters(g,'P',0.,.224,h+2.8,.421)
    e.letters(g,'UBC Parking',0.,.116,h+2.191,1.103)
    g.put(e.signs,.0,.106,h+1.857,1.291,.032,.357,e.white)
    e.letters(g,'Thunderbird',.0,.141,h+1.927,1.034,e.navy)
    e.letters(g,'6085 Thunderbird Blvd',.0,.142,h+1.777,.996,e.navy)
    for text,z in (('Monday - Friday',1.476),('Weekends',.982),('Holidays',.644),('ubcparking.com',.172)):
        e.letters(g,text,0.,.128,h+z,.871)
    for x0,x1,y0,y1 in ((313.509,321.783,-966.382,-958.832),(325.153,333.681,-966.329,-958.879),
                          (303.47,312.13,-920.337,-917.478),(449.278,460.65,-922.972,-920.479),
                          (372.766,374.351,-965.278,-958.711),(391.208,392.098,-964.779,-961.108)):
        e.pavement(x0,x1,y0,y1,pave)
    for x,sgn in ((315.714,-1),(319.471,-1),(327.429,1),(331.317,1)):
        z = e.ground(x,-963.548)+.072
        striping.box((x,-963.548,z),(.196,1.571,.027),light)
        striping.add(((x,-963.548+sgn*1.582,z+.017),(x-.563,-963.548+sgn*.718,z+.017),
                      (x+.563,-963.548+sgn*.718,z+.017)),[(0,1,2) if sgn==1 else (0,2,1)],light)

    # A pair of detached strips recorded as part of PART is west of
    # the garage. Only the low concrete curbs are represented pending
    # placement of the newer SHED pavilion.
    for ring in (P[:4],P[5:9]):
        for i in (1,3):
            f,L = edge(ring,i)
            z = e.ground(*ring[i])
            f.put(ledges,L*.5,-.027,z+.051,L,.188,.14,cast)
    # Low, flat-roofed utility block. Exterior only.
    e.prism(SUB,95.953,100.899,concrete)
    utility.box((280.229,-907.489,100.976),(12.18,32.429,.194),slab)
    for i in range(4):
        f,L = edge(SUB,i)
        n = 13 if i%2==0 else 5
        for j in range(n):
            u = (j+.5)*L/n
            f.put(utility,u,.068,98.912,L/n-.024,.191,4.073,concrete)
            f.put(streaks,u,.171,97.012,L/n-.013,.054,.346,deposit)
            if i in (0,2) and j in (1,5,10):
                e.grille(f,u,99.123,1.532,1.441,15,.232)
            for _ in range(2):
                h = rng.uniform(.147,.729)
                f.put(streaks,u+rng.uniform(-.844,.844),.169,100.806-h/2,.026,.018,h,deposit)
        f.put(e.flash,L*.5,.098,100.972,L+.318,.311,.256,e.zinc)
    f,h = e.door(797,281.082,-923.762,0.,1,e.alloy,False)
    f.put(utility,0.,.567,h+2.621,1.921,1.232,.104,e.zinc)
    f.put(e.signs,-1.241,.118,h+1.923,.65,.056,.329,blue)
    e.letters(f,'2446',-1.241,.164,h+1.922,.459)
    e.pavement(280.163,282.141,-926.574,-923.713,pave)
    for a,b,c,d,n in ((322.522,324.631,-963.648,-960.14,26),
                      (334.14,344.672,-960.673,-959.742,46),
                      (357.182,371.87,-961.318,-960.021,69),
                      (375.167,390.461,-962.578,-959.794,87),
                      (402.533,430.569,-961.356,-959.838,97),
                      (450.211,453.404,-949.032,-924.683,91),
                      (450.187,453.044,-918.943,-898.896,69)):
        for i in range(n):
            x,y = rng.uniform(a,b),rng.uniform(c,d)
            z = e.ground(x,y)
            beds.crown((x,y,z+.363),(.614,.591,.544),green,rng,1)
            for j in range(4):
                beds.crown((x+.427*cos(i+j*1.57),y+.427*sin(i+j*1.57),z+.416),
                           (.231,.231,.248),green if j else sage,rng,0)
    return e.finish((
        (VIEWS[0],341.891,-874.943,(352.071,-882.631,103.749),20.311),
        (VIEWS[1],323.129,-969.632,(329.096,-959.011,100.297),22.173),
        (VIEWS[2],459.539,-942.483,(444.471,-953.111,103.772),20.487),
        (VIEWS[3],268.347,-929.749,(277.655,-918.799,98.824),22.571)))

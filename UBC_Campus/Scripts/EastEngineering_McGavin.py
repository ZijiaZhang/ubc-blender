"""Gerald McGavin and Donald Rix, two research buildings on Agronomy Road.

Both long facades follow the jogs in the surveyed outlines. Do not average
away the six and seven pairs of projecting shafts respectively.
"""
from math import atan2, ceil, pi

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'McGavinMall'
VIEWS = ('McGavinWest','McGavinLane','RixFront','RixSouth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'GMCG | White sandblast': (CAST,[1.962,1.952,1.961]),
    'GMCG | Older precast': (CAST,[1.573,1.532,1.496]),
    'GMCG | Damp joint': (CAST,[.872,.817,.758]),
    'GMCG | Walk': (CAST,[1.237,1.239,1.24]),
    'GMCG | Aggregate': (CAST,[.591,.59,.573]),
}
GMCG = [
    (157.6230,-760.9343),(157.6401,-758.2184),(150.9939,-758.1763),(150.9970,-757.5165),
    (142.8560,-757.4634),(142.8350,-760.7876),(138.8112,-760.7615),(138.8125,-766.1928),
    (137.8216,-766.1926),(137.8223,-768.0062),(138.7465,-768.0061),(138.7481,-772.3186),
    (137.9111,-772.3187),(137.9119,-774.0531),(138.7628,-774.0525),(138.7639,-778.3851),
    (137.9609,-778.3852),(137.9622,-780.3486),(138.8521,-780.3472),(138.8533,-784.5112),
    (137.9859,-784.5110),(137.9868,-786.4583),(138.8135,-786.4584),(138.8144,-790.5464),
    (138.0790,-790.5472),(138.0800,-792.6305),(138.9072,-792.6298),(138.9093,-796.7795),
    (137.9935,-796.7807),(137.9945,-798.5979),(138.8226,-798.5976),(138.8226,-799.2217),
    (138.3323,-799.2215),(138.3467,-804.5046),(138.5673,-804.5030),(146.9708,-804.5565),
    (146.9725,-804.2742),(151.1667,-804.3015),(151.1652,-804.5918),(154.1436,-804.6114),
    (154.1446,-804.3412),(161.6147,-804.3887),(161.6526,-798.5705),(162.4528,-798.5758),
    (162.4648,-796.7384),(161.6297,-796.7326),(161.6576,-792.4969),(162.2547,-792.5007),
    (162.2660,-790.6901),(161.6609,-790.6865),(161.6886,-786.4168),(162.2598,-786.4204),
    (162.2740,-784.3915),(161.6701,-784.3876),(161.6969,-780.2453),(162.3052,-780.2494),
    (162.3162,-778.4374),(161.4726,-778.4328),(161.5002,-774.1358),(162.3249,-774.1417),
    (162.3371,-772.2273),(161.5391,-772.2221),(161.5666,-767.9998),(162.2698,-768.0044),
    (162.2804,-766.3123),(161.4395,-766.3069),(161.4741,-760.9592),
]
RIX = [
    (196.6785,-755.9821),(196.6746,-752.7431),(177.9541,-752.7650),(177.9647,-761.6658),
    (176.9389,-761.6674),(176.9405,-763.4939),(177.4720,-763.4934),(177.4770,-767.6141),
    (177.0104,-767.6140),(177.0123,-769.6491),(177.4328,-769.6485),(177.4380,-773.7454),
    (176.9714,-773.7454),(176.9724,-775.4901),(177.4918,-775.4888),(177.4973,-779.7683),
    (177.0670,-779.7683),(177.0700,-781.7904),(177.4941,-781.7894),(177.4990,-785.9723),
    (176.9134,-785.9724),(176.9157,-788.0043),(177.4709,-788.0039),(177.4758,-791.9524),
    (177.0212,-791.9530),(177.0231,-794.0221),(177.4553,-794.0209),(177.4596,-798.0619),
    (177.0140,-798.0628),(177.0161,-800.1592),(177.4930,-800.1590),(177.5006,-806.3730),
    (188.7586,-806.3597),(188.7581,-806.1114),(201.3569,-806.0964),(201.3490,-799.7657),
    (201.7977,-799.7654),(201.7960,-798.0837),(201.1044,-798.0852),(201.0991,-793.7945),
    (201.4556,-793.7949),(201.4540,-791.9298),(201.1919,-791.9309),(201.1876,-787.7256),
    (201.4095,-787.7258),(201.4073,-785.8129),(201.1147,-785.8136),(201.1099,-781.6647),
    (201.6374,-781.6632),(201.6349,-779.8339),(201.0354,-779.8345),(201.0304,-775.4647),
    (201.5632,-775.4637),(201.5613,-773.7355),(201.1444,-773.7358),(201.1394,-769.5426),
    (201.4248,-769.5426),(201.4230,-767.5608),(201.1183,-767.5608),(201.1129,-763.4025),
    (201.4914,-763.4021),(201.4893,-761.6274),(201.2965,-761.6280),(201.2900,-755.9764),
]


def build(scene):
    e = Exterior(scene,'McGavin and Rix',MODULE,'VBL10043','GMCG',
                 'UBCV buildings VBL10043 and VBL10129, HRDEM 1m, Colliers McGavin 2026',SCANS)
    e.col['source_uid_2'] = 'VBL10129'
    e.stats['adjacent'] = 'VBL10129'
    buff,cast,damp,walk,roofing = e.scans
    rose = e.paint('Red oxide',(.216,.046,.036),.469,.248)
    older = e.paint('Weathered oxide',(.262,.068,.054),.488,.189)
    navy = e.paint('Blue spandrel',(.028,.092,.158),.349,.254)
    red = e.paint('Vermilion canopy',(.584,.033,.011),.434,.319)
    yellow = e.paint('Painted yellow',(.763,.423,.022),.511,.221)
    pearl = e.paint('Bright aluminium',(.572,.594,.612),.346,.543)
    jade = e.paint('Backpainted glass',(.032,.121,.14),.281,.401)
    seams = e.paint('Shadow gap',(.07,.057,.054),.432,.213)
    louver = e.paint('Dull grey',(.308,.317,.329),.462,.541)
    timber = e.paint('Oiled slats',(.296,.148,.059),.613,.152)
    green = e.paint('Laurel',(.031,.082,.017),.789,.019)
    tip = e.paint('Spring growth',(.12,.199,.048),.81,.017)
    rng = e.rng
    panels = e.form('Cassette skins')
    shafts = e.form('Projecting fins')
    flash = e.form('Sills and brackets')
    roof = e.form('Roof and coping')
    hvac = e.form('Headhouses and intakes')
    awning = e.form('Entrance covers')
    paving = e.form('Landscape and cast curbs')
    furniture = e.form('Directory posts and benches')
    hedges = e.form('Clipped hedges')
    e.prism(GMCG,95.508,109.552,cast)
    e.prism(RIX,95.19,112.488,cast)

    def cladding(f,a,b,z0,z1,mat,n):
        step = (b-a)/n
        f.put(panels,(a+b)/2,.038,(z0+z1)/2,b-a,.069,z1-z0,seams)
        for i in range(n):
            u = a+(i+.5)*step
            colour = older if mat==rose and rng.random()<.261 else mat
            f.put(panels,u,.089,(z0+z1)/2,step-.015,.088,z1-z0-.017,colour)
        f.put(flash,(a+b)/2,.13,z1,b-a+.026,.104,.034,e.zinc)

    def ventilator(points,i,high,slat=True):
        f,L = edge(points,i)
        start = e.ground(*f.point(L/2,0.,0.).xy)
        lo = start+.129
        f.put(shafts,L/2,.011,(lo+high)*.5,L,.142,high-lo,cast)
        if slat:
            e.grille(f,L/2,(high+lo)/2,L-.596,high-lo-.518,round((high-lo)/.151),.125)
        else:
            cladding(f,.226,L-.226,lo+.233,high-.31,pearl,3)
        for v in (.104,L-.102):
            f.put(shafts,v,.126,(lo+high)/2,.221,.367,high-lo,buff)
            for j in range(1,ceil((high-lo)/2.147)):
                h = lo+2.147*j
                f.put(flash,v,.31,h,.233,.025,.017,damp)
            for j in range(3):
                t = rng.uniform(.063,.493)
                f.put(flash,v-.072+j*.035,.313,high-.5*t,.014,.011,t,damp)
        f.put(flash,L*.5,.087,high,L+.191,.445,.116,pearl)
        e.stats['shafts'] = e.stats.get('shafts',0)+1

    def frame(f,a,b,z0,z1,clear=False):
        w = b-a
        e.window(f,a,b,z0,z1,(a+w*.211,b-w*.211),1,.069,pearl,clear)
        for h in (z0+.492,z1-.426):
            f.put(flash,(a+b)/2,.131,h,w,.116,.051,pearl)
        f.put(flash,(a+b)/2,.192,z0-.076,w+.13,.382,.074,e.alloy)

    # Three storeys on East Mall with pale shaft edges, metal intake
    # blades, coloured sill panels and silver-framed blue-green glass.
    for i in (*range(8,29,4),*range(43,64,4)):
        ventilator(GMCG,i,109.719)
    for i in (*range(10,27,4),*range(45,62,4),6,32,41,65):
        f,L = edge(GMCG,i)
        tall = i in (32,41,6,65)
        for j in range(3):
            z = 96.312+j*4.262
            if i==26 and j==0:
                continue
            if tall:
                frame(f,.241,L-.241,z+.215,z+3.981)
                f.put(panels,.091,.109,z+2.071,.204,.241,4.133,buff)
                f.put(panels,L-.09,.108,z+2.072,.201,.239,4.132,buff)
                f.put(panels,L/2,.08,z+4.082,L,.298,.159,buff)
            else:
                cladding(f,.01,L-.01,z-.113,z+.76,rose,3)
                frame(f,.05,L-.05,z+.785,z+3.322)
                cladding(f,.01,L-.01,z+3.373,z+4.168,rose,3)
        f.put(panels,L/2,.068,109.329,L,.249,.54,buff if tall else rose)
    # The south and north end walls have different steps at the loading
    # side. Narrow returns are left clear of repeated window patterns.
    for i in (1,3,5,34,36,38,40,66):
        f,L = edge(GMCG,i)
        for j in range(3):
            z = 96.28+j*4.261
            n = max(1,round(L/4.991))
            for k in range(n):
                a,b = k*L/n+.198,(k+1)*L/n-.194
                if i in (34,40) and k==0:
                    frame(f,a,b,z+.376,z+3.833)
                else:
                    cladding(f,a-.136,b+.146,z-.064,z+.815,rose,2)
                    frame(f,a,b,z+.86,z+3.327)
                    cladding(f,a-.136,b+.146,z+3.379,z+4.159,rose,2)
    f,z = e.door(687,138.901,-794.913,-pi/2,2,pearl)
    for v in (-1.427,1.427):
        e.window(f,v-.316,v+.316,z+.192,z+2.648,1,d=.134,mat=pearl,clear=True)
    e.window(f,-1.872,1.872,z+2.516,z+3.92,4,d=.111,mat=pearl,clear=True)
    e.door(145,157.659,-759.635,pi/2,colour=e.alloy,glass=False)
    # The canopy is pitched down over the entrance. Each pane projects
    # between separate silver rafters. Keep the route centre free below.
    def porch(f,z,w,span,title,number):
        for i in range(7):
            u = (i/6-.5)*w
            e.span(awning,f.point(u,.098,z+4.026),f.point(u,span,z+2.826),.082,.123,pearl)
            if i<6:
                v = u+w/12
                e.span(awning,f.point(v,.14,z+4.018),f.point(v,span,z+2.817),w/6-.037,.042,e.glass[1])
        f.put(awning,0.,span,z+2.816,w+.196,.194,.133,e.alloy)
        for u in (-w*.5,w*.5):
            e.span(awning,f.point(u,.222,z+2.414),f.point(u,span-.141,z+2.743),.092,.095,pearl)
        f.put(e.signs,.0,.242,z+2.632,w-.284,.091,.308,e.navy)
        e.letters(f,title,.0,.303,z+2.637,w-.677)
        f.put(e.signs,w/2-.313,.234,z+1.671,.584,.079,.263,e.steel)
        e.letters(f,number,w/2-.313,.281,z+1.671,.424)
    porch(f,z,3.823,2.477,'GERALD McGAVIN BUILDING','2386')

    # At Rix the projection pitch remains close to 6.1 m but there is
    # one extra bay on each side and a fourth occupied level.
    for i in (*range(4,29,4),*range(36,61,4)):
        f,L = edge(RIX,i)
        u = f.point(L*.5,-.157,0.)
        shafts.stem((u.x,u.y,96.021),(u.x,u.y,112.783),.399,.399,pearl,20)
        for j in range(94):
            z = 100.065+j*.134
            shafts.stem((u.x,u.y,z),(u.x,u.y,z+.073),.47,.47,louver,16)
        e.stats['shafts'] += 1
    for i in (*range(6,27,4),*range(38,59,4),2,30,34,62):
        f,L = edge(RIX,i)
        for j in range(4):
            z = 96.019+j*4.061
            n = 2 if L>7.81 else 1
            for k in range(n):
                a,b = L*k/n,L*(k+1)/n
                cladding(f,a+.023,b-.021,z+.045,z+.749,navy,3)
                e.window(f,a+.152,b-.152,z+.801,z+3.333,(a+.628,a+.368*(b-a),a+.632*(b-a),b-.628),2,d=.134,mat=pearl)
                cladding(f,a+.023,b-.021,z+3.378,z+4.076,navy,3)
        f.put(panels,L/2,.086,112.384,L,.244,.372,buff)
    for i,n in ((31,2),(33,2),(63,1)):
        f,L = edge(RIX,i)
        for j in range(4):
            z = 96.052+j*4.057
            for k in range(n):
                a,b = k*L/n,(k+1)*L/n
                if j==0 and ((i==1 and k==n-1) or (i==33 and k==0)):
                    continue
                cladding(f,a+.182,b-.182,z+.074,z+.666,navy,3)
                frame(f,a+.218,b-.218,z+.721,z+3.366)
                cladding(f,a+.182,b-.182,z+3.414,z+4.038,navy,3)
            for k in range(n+1):
                f.put(shafts,k*L/n,.13,z+2.06,.366,.342,4.114,buff)
    east,z = e.door(441,196.686,-754.814,pi/2,2,pearl)
    e.window(east,-1.117,1.783,z+2.492,z+3.918,3,d=.092,mat=pearl,clear=True)
    e.window(east,1.156,1.789,z+.187,z+2.427,1,d=.113,mat=pearl,clear=True)
    for j in range(3):
        a = z+4.154+j*4.063
        frame(east,-1.137,1.977,a,a+3.81,True)
    # The red hood wraps the north-east corner. Slender columns carry its
    # outer edge above the entry path. The rear canopy projects over loading.
    awning.box((199.951,-754.239,99.376),(6.691,3.714,.154),red)
    awning.box((202.291,-760.123,99.382),(2.552,8.347,.151),red)
    for x,y in ((203.02,-753.12),(203.028,-762.881),(197.252,-753.047)):
        z0 = e.ground(x,y)
        awning.stem((x,y,z0-.063),(x,y,99.41),.083,.083,red,14)
        e.box('Red column',(x,y,(99.41+z0)/2),(.153,.153,99.41-z0))
    east.put(e.signs,.312,.207,z+2.708,2.879,.069,.302,navy)
    e.letters(east,'DONALD RIX BUILDING',.312,.26,z+2.711,2.358)
    f,L = edge(RIX,1)
    for i in range(74):
        f.put(shafts,L/2,.033,96.123+.222*i,L,.089,.211,cast if i%5 else buff)
    for j in range(3):
        z0 = 100.873+j*4.057
        for a,b in ((1.278,5.778),(7.472,11.478),(13.762,16.179)):
            frame(f,a,b,z0,z0+2.623)
    f.put(awning,12.191,1.275,99.327,12.831,2.462,.139,red)
    for u in (6.013,9.11,12.23,15.418,18.449):
        e.span(awning,f.point(u,.171,98.664),f.point(u,2.417,99.235),.118,.164,red)
    e.door('North service',187.229,-752.745,pi,2,pearl)
    for x in (181.626,185.791,188.772):
        p = Vector((x,-751.247,e.ground(x,-751.247)))
        furniture.stem(p,p+Vector((0.,0.,1.014)),.1,.1,yellow,12)
        e.box('North post',p+Vector((0.,0.,.506)),(.196,.196,1.017))

    e.door(946,180.4847,-752.76,pi,colour=e.alloy,glass=False)
    e.door(949,190.4435,-806.116,0.,colour=e.alloy)

    # The two HRDEM peaks are elongated north-south plant enclosures,
    # rising to 113.8 and 116.2 m respectively above the lower roofs.
    for ring,high in ((GMCG,109.631),(RIX,112.571)):
        for i in range(len(ring)):
            f,L = edge(ring,i)
            f.put(roof,L/2,.044,high-.102,L+.073,.214,.237,buff)
            f.put(roof,L/2,.039,high+.024,L+.119,.272,.076,louver)
    for x0,x1,y0,y1,z,top in ((138.889,161.423,-804.227,-760.966,109.61,113.818),
                              (177.582,201.058,-806.043,-755.997,112.574,116.283)):
        cx = (x0+x1)/2
        cy = (y0+y1)/2
        roof.box((cx,cy,z),(x1-x0,y1-y0,.189),roofing)
        for j in range(1,ceil((x1-x0)/2.632)):
            roof.box((x0+j*2.632,cy,z+.104),(.031,y1-y0,.031),e.zinc)
        n = 5 if x0<160. else 6
        span = y1-y0-12.43
        hvac.box((cx,cy,(z+top)/2),(7.266,span,top-z),pearl)
        hvac.box((cx,cy,top+.066),(7.487,span+.163,.137),e.alloy)
        for side in (-1,1):
            f = Face(cx+3.639*side,cy,side*pi/2)
            for j in range(n):
                u = (j+.5-n*.5)*span/n
                if j%3:
                    e.grille(f,u,top-1.84,span/n-.377,2.464,24)
                else:
                    for k in range(17):
                        f.put(hvac,u+(k-8)*.269,.052,top-1.733,.037,.11,3.459,e.zinc)
            for j in range(4):
                x = cx+side*(4.046+j*.838)
                h = top+rng.uniform(-.963,.261)
                hvac.stem((x,cy+4.925*side,z),(x,cy+4.925*side,h-.197),.209,.209,e.alloy,12)
                hvac.stem((x,cy+4.925*side,h-.221),(x,cy+4.925*side,h),.238,.274,e.zinc,12)
            hvac.stem((cx+side*7.184,y0+3.871,z+.537),(cx+side*7.184,y1-4.631,z+.537),.228,.228,louver,12)
            for i in range(12):
                y = y0+4.404+i*(y1-y0-9.443)/11
                hvac.box((cx+side*7.184,y,z+.254),(.518,.137,.501),e.alloy)

    # Two walks from East Mall and Health Sciences Mall. Keep the shared
    # service lane clear of projections and preserve the surveyed trees.
    e.pavement(132.497,135.186,-809.491,-754.314,walk)
    e.pavement(135.189,138.833,-796.66,-792.837,walk)
    e.pavement(134.881,165.229,-810.895,-808.299,walk)
    e.pavement(173.953,204.94,-810.938,-808.472,walk)
    e.pavement(189.036,191.887,-808.458,-806.16,walk)
    e.pavement(202.131,206.031,-808.46,-749.974,walk)
    e.pavement(196.702,202.119,-755.935,-753.007,walk)
    e.pavement(177.954,196.579,-752.68,-750.181,walk)
    for i in range(8):
        x,y = 136.986-i*.062,-797.529
        h = e.ground(x,y)
        furniture.box((x,y,h+.452),(.048,1.586,.042),timber)
        furniture.box((x+.092,y,h+.537+i*.041),(.047,1.581,.037),timber)
    for y in (-798.127,-796.969):
        x = 136.784
        h = e.ground(x,y)
        furniture.box((x,y,h+.228),(.119,.083,.445),e.steel)
        furniture.box((x,y,h+.4),(.512,.105,.053),e.steel)
    e.box('West seat',(136.82,-797.529,e.ground(136.82,-797.529)+.367),(.569,1.596,.76))
    def directory(x,y,a,name,number):
        f = Face(x,y,a)
        z = e.ground(x,y)
        f.put(e.signs,.0,.001,z+1.023,2.088,.082,1.084,e.navy)
        for u in (-1.065,1.065):
            f.put(furniture,u,0.,z+.77,.084,.119,1.723,pearl)
        for h in (.528,.867,1.174,1.306):
            f.put(e.signs,0.,.054,z+h,2.062,.027,.018,pearl)
        e.letters(f,name,.063,.067,z+1.439,1.618)
        e.letters(f,number,.0,.065,z+.67,1.04)
        e.box('Directory',f.point(0.,0.,z+.798),(2.207,.111,1.612),f.R)
    directory(129.772,-797.313,-1.781,'Gerald McGavin Building','2386 East Mall')
    for x,y0,y1 in ((136.917,-792.504,-778.509),(136.888,-778.208,-764.497),
                    (139.101,-801.791,-799.42),(163.56,-784.373,-769.071)):
        n = ceil((y1-y0)/.207)
        for i in range(n):
            y = y0+i*(y1-y0)/n
            u = x+rng.uniform(-.401,.348)
            h = e.ground(u,y)
            radius = rng.uniform(.291,.569)
            v = Vector((u,y,h+rng.uniform(.58,.926)))
            hedges.stem((u,y,h-.03),v,.034,.02,damp,6)
            hedges.crown(v,(radius,.437,.466),green,rng,1)
            for j in range(16):
                R = Matrix.Rotation(i+2.399*j,3,'Z')
                p = v+R@Vector((.814*radius,0.,-.302+j*.048))
                a = R@Vector((.154,.015,.111))
                b = R@Vector((0.,.055,.027))
                hedges.add((p,p+a*.5-b,p+a,p+a*.5+b),[(0,1,2),(0,2,3)],
                           tip if j>=12 or j%7==0 else green)
    x,y = 131.581,-796.683
    z = e.ground(x,y)
    furniture.stem((x,y,z-.056),(x,y,z+.622),.122,.114,red,14)
    furniture.stem((x,y,z+.591),(x,y,z+.744),.179,.104,yellow,14)
    furniture.stem((x,y-.247,z+.479),(x,y+.247,z+.479),.077,.077,yellow,12)
    e.box('Hydrant',(x,y,z+.366),(.284,.463,.749))
    return e.finish((
        (VIEWS[0],124.762,-795.436,(138.571,-794.433,100.196),21.85),
        (VIEWS[1],169.479,-747.594,(156.141,-764.911,101.116),22.76),
        (VIEWS[2],213.214,-748.781,(197.279,-755.901,101.516),22.41),
        (VIEWS[3],195.392,-818.743,(186.227,-806.017,101.86),20.298)))

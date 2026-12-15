"""Purdy Pavilion, the west end of the hospital group at 2221 Wesbrook Mall.

The two angled courtyard facades face the lower grade of the planted walk.
The primary entrance and west approach are one level above that garden.
"""
from math import atan2, ceil, pi

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'PurdyMall'
UID = 'VBL10388'
VIEWS = ('PurdyWest','PurdySouth','PurdyNorth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'PPAV | Silver grey concrete': (CAST,[1.472,1.497,1.516]),
    'PPAV | Cast in place': (CAST,[1.287,1.268,1.243]),
    'PPAV | Wash': (CAST,[.915,.872,.798]),
    'PPAV | Joint grime': (CAST,[.547,.512,.479]),
    'PPAV | Broom finish': (CAST,[1.114,1.117,1.093]),
    'PPAV | Roof blanket': (CAST,[.783,.327,.278]),
}
P = [
    (303.4263,-646.9628),(291.7866,-646.9628),(291.7773,-637.1927),(273.1883,-637.1918),
    (273.1887,-636.0184),(272.9247,-635.5054),(272.5961,-635.1925),(272.0991,-634.9238),
    (271.5328,-634.8322),(270.8542,-635.0286),(270.4706,-635.2878),(270.2966,-635.5362),
    (270.0794,-635.9043),(269.9612,-636.3693),(269.9619,-645.4143),(273.2002,-645.4124),
    (273.2008,-649.6281),(245.3391,-649.6460),(245.3348,-657.6923),(235.5614,-657.6921),
    (235.5854,-665.7748),(238.3815,-665.7726),(238.3825,-668.8896),(236.1330,-668.8793),
    (235.7619,-669.1066),(235.3827,-669.4215),(235.1111,-669.8513),(234.9528,-670.2768),
    (234.9790,-670.7468),(235.1589,-671.1966),(235.1572,-677.1197),(234.8112,-677.2166),
    (235.6227,-680.1103),(239.4268,-679.0434),(240.2338,-681.9199),(248.2977,-679.6579),
    (250.4793,-687.4321),(275.3561,-680.4543),(275.7792,-682.4404),(289.0286,-682.4542),
    (289.5253,-680.5891),(314.3672,-687.2730),(318.4597,-672.0321),(328.4725,-672.0298),
    (329.1539,-671.6537),(329.5419,-671.2350),(329.7099,-670.7975),(329.7479,-670.3363),
    (329.6000,-669.8092),(329.3109,-669.4392),(328.6462,-669.0087),(327.7942,-668.8196),
    (326.5547,-668.8167),(326.5399,-657.2290),(303.4658,-657.2257),
]


def build(scene):
    e = Exterior(scene,'Purdy Pavilion',MODULE,UID,'PPAV',
                 'VBL10388, HRDEM 1 m, UBC Archives, Purdy Residence and VCH',SCANS)
    pale,grey,stain,grime,walk,roofing = e.scans
    red = e.paint('Red infill',(.418,.034,.026),.416,.138)
    cherry = e.paint('Weathered red',(.453,.053,.048),.459,.092)
    faded = e.paint('Sheltered infill',(.349,.023,.018),.437,.115)
    frame = e.paint('Dark bronze',(.039,.032,.029),.355,.499)
    dark = e.paint('Shadow joint',(.035,.037,.039),.419,.283)
    blue = e.paint('Pavilion blue',(.022,.065,.18),.451,.167)
    bark = e.paint('Dark bark',(.141,.079,.047),.774,.056)
    leaf = e.paint('Rhododendron',(.018,.056,.018),.782,.025)
    tip = e.paint('Young shoots',(.068,.149,.042),.802,.016)
    straw = e.paint('Sedge',(.211,.222,.063),.841,.023)
    exposed = e.form('Board formed walls and spandrels')
    posts = e.form('Vertical concrete shafts')
    panels = e.form('Red enameled panels')
    rust = e.form('Staining and ties')
    roof = e.form('Roof planes and gutters')
    plant = e.form('Mechanical enclosures')
    canopy = e.form('Covered walk',True)
    site = e.form('Site furniture and curb details')
    foliage = e.form('Entrance planting')
    rng = e.rng
    high = 113.251
    # Main slab and angled courtyard. The two end stair walls and
    # the northern lift core keep the rounded returns from the survey.
    e.prism(P[18:]+[(273.166,-657.388)],89.686,high,grey)
    core = [(291.784,-657.568)]+P[1:17]+[(273.192,-657.592)]
    e.prism(core,93.241,high,pale)
    e.prism([P[16],P[17],P[18],(273.193,-657.619)],93.289,98.869,grey)
    # The GIS strip between the lift and the east wing is the approach
    # canopy. Leave the section underneath open all the way to the lobby.
    e.prism([P[0],P[1],(291.794,-657.273),P[54]],97.842,98.279,grey)
    e.prism([(269.968,-645.405),(273.183,-645.394),
             (273.181,-636.055)]+P[5:14],113.228,115.966,pale)

    def wash(f,x,d,z,w):
        for _ in range(3):
            h = rng.uniform(.113,.741)
            f.put(rust,x+rng.uniform(-w,w),d,z-.5*h,.009+rng.random()*.024,.012,h,
                  grime if rng.random()<.29 else stain)
    def punched(f,a,b,lo,hi,n):
        e.window(f,a,b,lo,hi,n,d=.073,mat=frame)
        for sign,u in ((-1,a),(1,b)):
            f.put(exposed,u+sign*.051,.186,(lo+hi)/2,.106,.369,hi-lo+.37,pale)
            wash(f,u,.373,lo-.14,.037)
        f.put(exposed,(a+b)/2,.123,hi+.147,b-a+.159,.335,.286,pale)
        f.put(exposed,(a+b)/2,.164,lo-.114,b-a+.19,.43,.202,grey)
        f.put(rust,(a+b)/2,.391,lo-.071,b-a+.208,.023,.023,grime)
    def infill(f,a,b,z,n,idx):
        w = (b-a)/n
        colour = rng.choice((red,red,red,cherry,faded))
        f.put(panels,(a+b)/2,.079,z+.672,b-a,.162,1.26,dark)
        for k in range(n):
            u = a+w*(k+.5)
            f.put(panels,u,.145,z+.671,w-.061,.104,1.168,colour)
            f.put(e.flash,u-w/2,.197,z+.673,.052,.093,1.292,frame)
        e.window(f,a,b,z+1.292,z+3.724,n,1,.099,frame)
        if idx%3==1:
            u = a+w*.5
            f.put(panels,u,.175,z+2.49,w-.048,.097,2.324,colour)
        if idx%2:
            f.put(e.flash,b-w*.5,.193,z+1.907,w-.061,.126,.047,frame)
        f.put(e.flash,(a+b)/2,.215,z+1.273,b-a+.066,.189,.069,frame)
        e.stats['infill_groups'] = e.stats.get('infill_groups',0)+1

    def bands(f,L,count,first=0,blocked=(),plain=(),bottom=90.487):
        step = L/count
        for j in range(first,6):
            z = bottom+j*3.786
            for g in (0.,.396):
                f.put(posts,L/2,.012,z+g,L,.068,.029,stain)
            for i in range(count):
                a,b = step*i,step*(i+1)
                if j==first and i in blocked:
                    continue
                if i in plain:
                    punched(f,a+.451,b-.451,z+.998,z+3.421,2)
                else:
                    if count==6:
                        a1,b1 = a+.497,b-.475
                        infill(f,a1,b1,z,2,2)
                        f.put(exposed,a+.042,.072,z+1.872,.921,.279,3.743,pale)
                    else:
                        infill(f,a+.218,b-.216,z,max(2,round(step/1.213)),i+j)
                f.put(exposed,a+.037,.077,z+1.864,.328,.389,3.768,pale if i%4 else grey)
                f.put(rust,a+.036,.268,z+.029,.327,.026,.024,stain)
                if j==5 or j%3==0:
                    wash(f,a+.041,.278,z+3.756,.104)
                for h in (.734,2.926):
                    rust.stem(f.point(a+.046,.261,z+h),f.point(a+.046,.282,z+h),.021,.021,stain,6)
        f.put(posts,L-.092,.119,(high+bottom+first*3.786)/2,.299,.365,high-bottom-first*3.786,pale)
        f.put(exposed,L/2,.117,high-.135,L,.372,.34,pale)
        f.put(e.flash,L/2,.117,high+.062,L+.114,.423,.099,e.zinc)
    # The two splayed residential wings share the low courtyard datum.
    for i,count,blocks in ((36,6,(3,4,5)),(38,3,(1,2)),(40,6,()),(41,4,(3,)),(35,2,())):
        f,L = edge(P,i)
        bands(f,L,count,0,blocks,(0,) if i not in (36,38,40) else ())
    # Public north and east facades. The lower west projection is a
    # separate single-storey structure with the higher windows behind.
    for i,n in ((2,4),(13,2),(19,2),(53,3)):
        f,L = edge(P,i)
        bands(f,L,n,1,(2,) if i==53 else (),tuple(range(n)))
    bands(Face(273.181,-657.422,pi),37.49,5,2,(),(0,1,2,3,4))
    bands(Face(291.795,-657.279,pi/2),19.848,4,1,(),(0,1,3))
    bands(Face(269.953,-645.427,-pi/2),12.103,3,2,(),(0,2))
    bands(Face(326.526,-657.219,pi),34.738,7,1,(5,6),(0,1,4))
    f,L = edge(P,16)
    for k in range(6):
        punched(f,k*L/6+.363,(k+1)*L/6-.351,95.209,97.588,3)
    f.put(exposed,L/2,.087,98.723,L,.321,.372,pale)
    # Stair joints follow the short GIS chords, preserving the curved
    # outline across the west end, east end and northern projection.
    for i in (*range(4,13),*range(23,29),*range(43,51)):
        f,L = edge(P,i)
        h = 116.029 if i<13 else high
        f.put(posts,L*.5,.064,(h+94.09)/2,L+.042,.227,h-94.09,grey)
        for j in range(6):
            f.put(rust,L/2,.173,94.373+j*3.786,L+.023,.025,.028,stain)
        f.put(roof,L/2,.082,h+.045,L+.076,.27,.106,e.zinc)
    # Individual door locations are projected onto the appropriate
    # facade before detailing the threshold and hardware.
    for idx,x,y,a in ((169,269.946,-644.831,-pi/2),(198,281.823,-682.451,0.),
                      (1011,285.625,-682.45,0.),(1021,238.38,-667.4698,-pi/2),
                      (1022,268.745,-649.62,pi),(1024,326.555,-667.785,pi/2),
                      (1025,321.515,-672.058,0.)):
        e.door(idx,x,y,a,1,frame,idx not in (169,1024))
    f,L = edge(P,36)
    for idx,x in ((1012,264.247),(1013,269.142),(1014,273.414)):
        u = (x-P[36][0])*L/(P[37][0]-P[36][0])
        p = f.point(u,.184,0.)
        e.door(idx,p.x,p.y,atan2(f.R[1][0],f.R[0][0]),1,frame)

    # Thin red fascia, charcoal posts, a white nameplate and freestanding
    # blue direction board at the entrance from the parkade.
    f,z = e.door(71,299.714,-657.18,pi,2,frame)
    for s in (-1,1):
        a,b = sorted((s*1.134,s*3.314))
        e.window(f,a,b,z+.104,97.691,2,2,.136,frame,True)
    e.window(f,-1.083,1.097,z+2.564,97.635,2,1,.135,frame,True)
    front = Face(299.716,-646.946,pi)
    front.put(canopy,.0,.077,98.027,5.377,.193,.611,red)
    front.put(e.signs,.0,.18,98.029,3.152,.049,.574,e.white)
    e.letters(front,'Purdy Pavilion - (ECU)',.0,.223,98.132,2.617,frame)
    e.letters(front,'2221 Wesbrook Mall',.0,.221,97.911,1.784,frame)
    for x in (297.347,302.11):
        canopy.box((x,-652.097,97.832),(.125,10.321,.228),frame)
        for y in (-647.389,-654.666):
            h = e.ground(x,y)
            canopy.box((x,y,(97.842+h)/2),(.111,.116,97.912-h),frame)
            canopy.box((x,y,h+.078),(.212,.211,.167),grey)
    for j in range(5):
        site.box((299.771,-648.13-j*1.931,97.762),(.391,.258,.102),e.opal)
    board = Face(296.314,-645.317,pi)
    h = e.ground(296.314,-645.317)
    board.put(e.signs,0.,0.,h+1.146,2.267,.13,1.23,blue)
    for u in (-1.16,1.16):
        board.put(site,u,.0,h+.874,.09,.146,1.806,e.alloy)
    e.letters(board,'UBC Hospital',0.,.091,h+1.543,1.442)
    e.letters(board,'Purdy Pavilion',0.,.091,h+1.294,1.571)
    e.letters(board,'Main Entrance',0.,.091,h+.948,1.341)
    e.letters(board,'2221 Wesbrook Mall',0.,.091,h+.709,1.524)
    e.box('Directory',board.point(0.,.0,h+.866),(2.364,.132,1.806))
    for height in (.82,1.111):
        board.put(e.signs,0.,.081,h+height,2.233,.011,.014,e.white)

    # Exposed backs and cap flashings above the garden openings.
    for i in (20,21,29,32,34,42):
        f,L = edge(P,i)
        for j in range(4):
            h = 95.631+j*3.791
            if L>2.2 and i not in (29,34) and (j or i!=42):
                punched(f,.372,L-.372,h,h+2.254,max(2,round(L/1.436)))
        f.put(e.flash,L/2,.08,high+.036,L+.096,.273,.121,e.zinc)
    # Mechanical enclosures have different roof heights. Preserve the
    # two short towers and the longer western bank on the older block.
    for x0,x1,y0,y1,h in ((251.046,276.424,-671.83,-662.697,117.935),
                          (302.903,311.944,-671.993,-663.263,117.85),
                          (273.031,284.505,-653.831,-638.213,116.11)):
        cx,cy = (x0+x1)/2,(y0+y1)/2
        roof.box((cx,cy,(h+113.21)/2),(x1-x0,y1-y0,h-113.21),pale)
        roof.box((cx,cy,h+.069),(x1-x0+.323,y1-y0+.317,.174),roofing)
        for y,angle in ((y0,0.),(y1,pi)):
            f = Face(cx,y,angle)
            n = ceil((x1-x0)/5.627)
            step = (x1-x0)/n
            for j in range(n):
                u = (j+.5-n*.5)*step
                if j%2 or n<3:
                    e.grille(f,u,h-1.377,step-.644,1.631,18)
                f.put(plant,u-step*.5,.022,h-1.382,.036,.053,2.724,stain)
        for x in (x0,x1):
            plant.box((x,cy,h-.156),(.092,y1-y0,.148),grime)
    roof.box((253.913,-660.433,115.502),(5.781,4.826,4.608),pale)
    roof.box((253.913,-660.433,117.891),(6.054,4.986,.195),roofing)
    for x in (253.047,254.214):
        plant.box((x,-662.854,114.539),(1.104,.093,2.293),frame)
        plant.box((x,-662.904,114.531),(1.021,.079,2.211),e.white)
    for x in (268.186,271.82,275.594,288.11,290.126):
        plant.box((x,-659.483,113.856),(1.189,4.877,.961),e.zinc)
        for i in range(6):
            plant.box((x,-661.704+.902*i,113.86),(1.246,.056,1.008),e.alloy)
    for y in (-648.301,-647.528,-646.681):
        plant.stem((279.118,y,116.04),(279.118,y,120.601),.259,.259,e.alloy,12)
        plant.stem((279.118,y,120.423),(279.118,y,120.828),.294,.358,e.zinc,12)
        plant.stem((279.118,y,120.825),(279.118,y,120.839),.289,.289,e.black,12)
    for x0,x1,y0,y1,zr in ((245.279,318.071,-671.831,-657.814,113.302),
                           (273.307,291.739,-657.726,-637.316,113.311),
                           (245.479,273.014,-657.609,-649.784,98.927)):
        roof.box(((x0+x1)/2,(y0+y1)/2,zr),(x1-x0,y1-y0,.11),roofing)
        for i in range(1,ceil((x1-x0)/2.927)):
            roof.box((x0+i*2.927,(y0+y1)*.5,zr+.07),(.027,y1-y0,.046),e.alloy)
    for i in (36,38,40):
        f,L = edge(P,i)
        f.put(roof,L/2,-3.78,113.297,L-.266,7.317,.101,roofing)
        for j in range(1,ceil(L/3.115)):
            f.put(roof,j*3.115,-3.681,113.358,.035,7.21,.031,e.zinc)

    # Route 5733, the walk through the west garden and the lower court.
    e.pavement(297.438,302.006,-656.976,-638.924,walk)
    e.pavement(298.463,301.188,-638.92,-634.189,walk)
    e.pavement(230.178,232.129,-666.126,-644.812,walk)
    e.pavement(232.145,263.237,-646.348,-644.327,walk)
    e.pavement(230.657,238.306,-668.379,-666.15,walk)
    e.pavement(277.291,290.047,-684.048,-682.517,walk)
    e.pavement(322.541,325.748,-679.111,-672.193,walk)
    # Shrubs to soften the recessed forecourt, with strap leaves at
    # the sign and stones beside the public entrance.
    for x0,x1,y0,y1,count in ((292.25,296.967,-656.707,-639.553,103),
                             (302.596,305.953,-656.294,-645.016,86),
                             (235.921,245.089,-656.619,-648.982,87),
                             (248.015,271.437,-648.972,-646.899,71)):
        for i in range(count):
            x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
            h = e.ground(x,y)
            p = Vector((x,y,h))
            q = p+Vector((.063,.09,rng.uniform(.297,1.088)))
            foliage.stem(p,q,.018,.01,bark,5)
            foliage.crown(q,(.406,.396,.43),leaf,rng,1)
            for j in range(11):
                R = Matrix.Rotation(i+2.399*j,3,'Z')
                base = q+R@Vector((.318,.0,-.112+.034*j))
                v = R@Vector((.198,.09,.119))
                w = R@Vector((.0,.067,.027))
                foliage.add((base,base+v*.48-w,base+v,base+v*.48+w),[(0,1,2),(0,2,3)],
                            tip if j>=8 else leaf)
    for j in range(64):
        x,y = rng.uniform(294.731,297.152),rng.uniform(-645.517,-644.393)
        h = e.ground(x,y)
        p = Vector((x,y,h))
        site.crown(p,(.131,.116,.104),pale if j%2 else grey,rng,1)
        if j%3:
            for k in range(13):
                R = Matrix.Rotation(j+k*2.399,3,'Z')
                a = p+R@Vector((.112,.0,rng.uniform(.148,.271)))
                b = p+R@Vector((.252,.0,.085))
                w = R@Vector((.0,.016,.0))
                foliage.add((p-w,p+w,a+w,a-w,b),[(0,1,2,3),(2,4,3)],straw if j%4 else tip)
    return e.finish((
        (VIEWS[0],230.984,-645.717,(244.327,-657.769,100.129),21.773),
        (VIEWS[1],271.764,-700.437,(282.186,-682.306,98.219),19.855),
        (VIEWS[2],299.832,-636.247,(299.711,-647.162,97.674),25.148)))

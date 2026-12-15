"""Engineering Lane, bicycle shelter and adjoining Civil approaches."""
from math import ceil, pi

from mathutils import Vector

from EastEngineering_Facades import Exterior, Face
from EastEngineering_Streetside import Streetside

MODULE = 'CampusLink'
VIEWS = ('CivilCorner','BridgeLane')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'CIVX | Pale concrete': (CAST,[1.46,1.438,1.366]),
    'CIVX | Court panels': (CAST,[1.176,1.18,1.239]),
    'CIVX | Dark concrete': (CAST,[.753,.739,.687]),
    'CIVX | Galvanized shadow': (CAST,[.431,.468,.498]),
}
BIKE = [(52.2086,-681.5304),(56.0033,-681.5516),
        (55.9996,-668.4494),(52.2298,-668.4282)]


def _mesh(e,f,w,h,z,d,steel,step=.117,slope=2.42):
    # Narrow diamond strips behind the red framing. The aperture is open
    # geometry. A small fold toward the light catches both diagonal runs.
    wire = e.form('Expanded metal')
    for s in (-1.,1.):
        n = ceil((w+h/slope)/step)
        for k in range(n):
            x = -h/slope+(k+.5)*step if s>0 else (k+.5)*step
            j = max(0.,-x*slope if s>0 else (x-w)*slope)
            m = min(h,(w-x)*slope if s>0 else x*slope)
            if m-j<.021:
                continue
            a,b = x+s*j/slope,x+s*m/slope
            r = .0069
            t = d+.002*s
            pts = [f.point(a-r,t,z+j),f.point(a+r,t,z+j),
                   f.point(b+r,t,z+m),f.point(b-r,t,z+m),
                   f.point(a+r,t-.016,z+j),f.point(b+r,t-.016,z+m),
                   f.point(a-r,t-.016,z+j),f.point(b-r,t-.016,z+m)]
            wire.add(pts,[(0,1,2,3),(1,4,5,2),(6,7,5,4),(0,3,7,6)],steel)


def _shelter(e,s):
    cast,walk,dark,shadow = e.scans
    scarlet = e.paint('Engineering red',(.599,.016,.026),.366,.334)
    vermilion = e.paint('Canopy red',(.743,.029,.036),.39,.321)
    burgundy = e.paint('Undercoat',(.226,.013,.021),.436,.237)
    silver = e.paint('Expanded metal',(.36,.419,.459),.437,.631)
    roof = e.form('Red standing seam shelter')
    frame = e.form('Scarlet enclosure frame')
    # GIS hardscape 3524. Base of the back screen is about 550 mm
    # above the grade in the narrow return. Front faces the plaza.
    z = 94.857
    e.prism(BIKE,94.13,z,cast)
    e.box('Bicycle shelter',(54.106,-674.994,96.178),(3.756,13.074,2.666))
    def top(x):
        return 97.466+(.091*(x-52.199))
    for j in range(77):
        y = -681.655+(j+.5)*13.312/77
        a,b = 52.136,56.093
        e.span(roof,(a,y,top(a)),(b,y,top(b)),.174,.104,scarlet if j%7 else vermilion)
        e.span(roof,(a,y-.078,top(a)+.076),(b,y-.078,top(b)+.076),.029,.067,vermilion)
    for x in (52.213,56.):
        roof.box((x,-674.99,top(x)-.132),(.102,13.337,.192),scarlet)
        roof.box((x,-674.99,top(x)+.054),(.137,13.366,.057),vermilion)
        for i in range(5):
            y = -681.461+i*3.223
            frame.box((x,y,(top(x)+z)/2-.054),(.106,.106,top(x)-z-.055),scarlet)
            frame.box((x,y,z+.082),(.174,.172,.186),burgundy)
            if x>55:
                e.span(frame,(52.146,y,top(52.146)-.151),(56.081,y,top(56.081)-.151),
                       .073,.167,scarlet)
        for dz in (.138,1.206,2.381):
            frame.box((x,-674.992,z+dz),(.071,13.081,.076),scarlet)
    # Thin rear enclosure with coloured slats visible through the
    # silver mesh. The angular red portal is at the north end.
    yellow = e.paint('Sunlit stripe',(.859,.491,.023),.518,.043)
    blue = e.paint('Painted blue stripe',(.084,.332,.527),.514,.043)
    for j in range(20):
        col = (burgundy,scarlet,scarlet,vermilion,scarlet,burgundy,yellow,scarlet,
               burgundy,blue,scarlet,vermilion,burgundy,scarlet,scarlet)[j%15]
        frame.box((52.252,-674.993,z+.134+j*.121),(.047,13.015,.092),col)
    for sign in (-1,1):
        y = -674.992+sign*6.519
        face = Face(54.108+sign*1.873,y,pi if sign>0 else 0.)
        _mesh(e,face,3.746,2.443,z+.067,.049,e.steel)
        for j in range(4):
            x = 52.24+j*1.234
            frame.box((x,y,(z+top(x))/2-.045),(.086,.109,top(x)-z-.056),scarlet)
        for level in (.106,1.207,2.433):
            face.put(frame,1.884,.014,z+level,3.793,.108,.076,scarlet)
        e.span(roof,(52.135,y,top(52.135)-.021),(56.128,y,top(56.128)-.021),.133,.261,scarlet)
    f = Face(56.016,-681.488,pi/2)
    _mesh(e,f,11.398,2.964,z+.041,.069,silver)
    _mesh(e,Face(56.011,-668.797,pi/2),.296,2.932,z+.041,.069,silver)
    for i in range(12):
        f.put(frame,i*1.036,.102,z+1.536,.026,.051,2.989,silver)
    f.put(frame,5.718,.098,z+2.997,11.479,.082,.074,silver)
    f.put(frame,5.718,.098,z+.059,11.479,.075,.065,silver)
    door = Face(56.137,-669.431,pi/2)
    door.put(e.doors,0.,0.,z+1.158,1.217,.099,2.308,scarlet)
    door.put(e.flash,0.,.061,z+.104,1.116,.037,.192,s.pewter)
    for side in (-1,1):
        door.put(e.doors,side*.638,.405,z+1.183,.064,.957,2.366,scarlet)
        door.put(e.frames,side*.639,.871,z+1.181,.081,.051,2.402,vermilion)
    door.put(e.doors,0.,.392,z+2.343,1.339,.989,.091,scarlet)
    door.put(e.flash,0.,.431,z+2.289,.711,.186,.023,e.opal)
    door.put(e.flash,-.504,.173,z+1.104,.039,.091,.683,e.alum)
    for dz in (.807,1.389):
        door.put(e.flash,-.504,.108,z+dz,.036,.143,.036,e.alloy)
    # Simple white user and parking mark, redrawn as raised geometry.
    normal = lambda u,t: door.point(u,.068,z+t)
    frame.stem(normal(-.113,1.877),door.point(-.113,.091,z+1.877),.119,.119,e.white,20)
    for u,v,j,k in ((-.141,1.681,-.319,1.315),(-.12,1.671,.084,1.439),(.063,1.439,.345,1.439),
                    (-.293,1.311,-.091,1.078),(-.087,1.102,-.083,.834)):
        e.span(frame,normal(u,v),normal(j,k),.043,.089,e.white)
    frame.stem(normal(.22,.959),door.point(.22,.093,z+.959),.281,.281,e.white,28)
    e.letters(door,'P',.221,.098,z+.958,.197,scarlet)
    e.stats['shelter_gis_object'] = 3524
    e.stats['shelter_entry'] = [56.137,-669.431,z]
    e.pavement(56.054,62.012,-681.487,-667.979,walk,1.72)
    e.pavement(50.797,52.18,-681.474,-668.429,dark,1.155)
    s.channel((57.436,-680.79),(57.436,-668.707))



def _civil(e,s):
    light,walk,dark,shadow = e.scans
    # Existing door 1152 is on the lower west landing. Bridge Lane
    # crosses above the southern guard and turns into the upper wall.
    a,b = 50.812,53.278
    y = -683.853
    w = 1.762
    lo,hi = 94.196,94.849
    bottom = 93.978
    top = [(a,y-w*.5,lo),(b,y-w*.5,hi),(b,y+w*.5,hi),(a,y+w*.5,lo)]
    s.pad.add(top,[(0,1,2,3)],walk)
    for j in range(5):
        level = lo+(j+1)*(hi-lo)/5
        x = a+(j+.5)*(b-a)/5
        s.edges.box((x,y,(bottom+level)*.5),((b-a)/5+.002,w,level-bottom),light)
        for v in (.029,.061):
            s.edges.box((x-(b-a)/10+v,y,level+.006),(.018,w-.087,.014),shadow)
    # Taper off the upper apron to the existing walkway.
    s.pad.box(((b+56.996)*.5,y,(hi+bottom)/2),(56.996-b,w,hi-bottom),walk)
    end = 58.292
    top = [(56.993,y-w*.5,hi),(end,y-w*.5,e.ground(end,y-w*.5)+.022),
           (end,y+w*.5,e.ground(end,y+w*.5)+.022),(56.993,y+w*.5,hi)]
    s.pad.add(top,[(0,1,2),(0,2,3)],walk)
    e.pavement(48.883,a,-684.728,-682.984,walk,.851)
    for side in (-1,1):
        yy = y+side*(w/2-.029)
        s.rail((a,yy,lo),(b,yy,hi),.918,0,e.zinc)
        for j in range(13):
            t = j/12
            x,z = a+(b-a)*t,lo+(hi-lo)*t
            s.metal.stem((x,yy,z-.058),(x,yy,z+.916),.011,.011,e.zinc,7)
        for k in (0.,.312,.638,.889):
            s.metal.stem((a,yy,lo+k),(b,yy,hi+k),.012,.012,e.zinc,7)
        s.rail((b,yy,hi),(56.897,yy,hi),.972,2,e.zinc)
        g = Face(b if side<0 else 56.897,yy,0 if side<0 else pi)
        _mesh(e,g,56.897-b,.912,hi+.056,.017,e.steel,.128,1.095)
        e.body.box(((56.891+b)/2,yy,(hi+bottom)/2),(56.891-b,.113,hi-bottom),dark)
    # Wrap the curb to the lower end of the cycle enclosure.
    s.rail((56.864,-682.997,hi),(56.864,-681.649,94.834),.971,2,e.zinc)
    s.pad.box((55.085,-682.222,94.526),(3.621,1.341,.639),walk)
    e.pavement(58.311,62.018,-690.114,-681.52,walk,1.249)
    e.pavement(48.647,58.299,-690.114,-689.016,walk,1.086)
    # The dark-framed threshold lies below a tall recessed sidelight.
    f = Face(48.691,-683.811,pi/2)
    e.window(f,-.917,.846,96.62,97.987,2,1,.126,e.steel)
    for u in (-1.128,.918):
        f.put(s.edges,u,.109,96.07,.093,.258,3.892,light)
    # Retaining edge at the south landing. Provide a physical closed
    # face between the inclined walkway and the planting beneath the link.
    for x in (53.605,54.815,56.035):
        s.edges.box((x,-684.756,94.571),(1.202,.116,.607),light)
    e.stats['civil_stair_rise_m'] = round(hi-lo,3)


def _link(e,s):
    light,walk,dark,shadow = e.scans
    steel = e.form('Bridge framing and shoes')
    # Drain clamps and cast footings supplement the four old columns.
    for y in (-701.258,-693.736):
        for x in (52.213,54.787):
            h = e.ground(x,y)
            e.body.box((x,y,h+.037),(.587,.754,.394),dark)
            steel.box((x,y,h+.24),(.619,.78,.081),light)
            for dz in (95.767,97.012,98.339,99.659):
                steel.stem((x+.282,y,dz),(x+.282,y,dz+.054),.067,.067,e.zinc,12)
                steel.box((x+.217,y,dz+.023),(.141,.076,.039),s.brown)
            steel.box((x,y,99.894),(.578,.769,.079),shadow)
            for sign in (-1.,1.):
                steel.box((x+sign*.226,y,100.056),(.049,.672,.243),s.pewter)
    for x in (52.085,54.949):
        for z in (99.955,100.041):
            steel.box((x,-697.193,z),(.171,18.847,.024),light)
        steel.box((x,-697.193,100.01),(.048,18.831,.09),s.pewter)
        for j in range(21):
            steel.box((x,-706.009+j*.889,99.927),(.149,.094,.033),e.zinc)
    for i in range(5):
        y = -705.386+4.033*i
        steel.box((53.482,y,100.053),(.387,.236,.093),s.pewter)
        steel.box((53.482,y,99.999),(.317,.202,.047),e.opal)
    # Close the bare joint between the existing podium and east paving.
    for area in ((51.581,54.877,-701.881,-700.772),(51.936,55.117,-706.597,-701.912),
                 (41.337,51.897,-704.942,-702.128),(62.164,93.534,-735.597,-733.219),
                 (90.489,93.589,-747.408,-735.609),(62.194,65.998,-752.411,-735.609),
                 (52.573,65.997,-753.532,-752.417)):
        e.pavement(*area,walk,1.313)
    s.channel((62.762,-734.676),(74.879,-734.676))
    # Kerb joints at the bridge toe. Keep the surveyed point at
    # X 53.98 clear through the gap in the hedge and all four posts.
    for y in (-700.735,-695.104):
        for x0,x1 in ((43.991,51.476),(55.117,56.911)):
            n = ceil((x1-x0)/1.386)
            for j in range(n):
                x = x0+(j+.5)*(x1-x0)/n
                h = e.ground(x,y)
                e.body.box((x,y,h-.018),((x1-x0)/n-.012,.147,.218),light)
    # Blinds at selected AMPEL upper glass panels read
    # as irregular warm strips at street level. Keep the mullions visible.
    cloth = e.paint('Blind slats',(.524,.559,.548),.694,.024)
    f = Face(92.1368,-704.8411,pi+.000235)
    pitch = 36.969/6
    for bay,storey,count in ((0,2,6),(2,3,12),(4,2,8),(5,1,5),(3,1,6)):
        z = 95.449+storey*4.033+2.431
        a = bay*pitch+.817
        for j in range(count):
            f.put(e.flash,a+.121*j,.119,z,.094,.012,1.27-.009*j,cloth)
    e.stats['link_piers'] = 4


def build(scene):
    e = Exterior(scene,'Engineering Lane and EDC cycle shelter',MODULE,'VBL10329','CIVX',
                 'VBL10329 VBL10066 VBL10064. UBCV 3524, February 2020 DP13028 record, UBC 2019 opening and Urban Racks exterior photos.',SCANS)
    e.stats['other_uids'] = ['VBL10066','VBL10064']
    s = Streetside(e)
    _shelter(e,s)
    _civil(e,s)
    _link(e,s)
    return e.finish(((VIEWS[0],60.967,-685.707,(55.883,-676.385,96.515),22.),
                     (VIEWS[1],47.847,-698.264,(53.712,-701.966,100.164),22.)))

"""Pharmacy. Plaza lights, grass-to-granite transition and the service court."""
from math import atan2, ceil, cos, pi, sin, tau

from mathutils import Vector
from EastEngineering_Facades import Exterior, Face
from EastEngineering_Streetside import Streetside


MODULE = 'ApothecaryMall'
VIEWS = ('PharmacyPlaza','PharmacyCourt')
UID = 'VBL10110'
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'RXPL | Pressed slabs': (CAST,[1.238,1.252,1.277]),
    'RXPL | Mottled slab': (CAST,[1.097,1.089,1.108]),
    'RXPL | Dark granite': (CAST,[.467,.48,.505]),
    'RXPL | Broomed apron': (CAST,[1.067,1.061,.957]),
    'RXPL | Timber rail': ('Architecture/fine_grained_wood_base.jpg',[2.027,1.321,.728]),
}


def build(scene):
    e = Exterior(scene,'Pharmacy plaza and Agronomy edge',MODULE,UID,'RXPL',
                 'PHRM, hardscape 554, driveway 120, P+A Landscape Details sheet 18',SCANS)
    paving,cloud,granite,apron,wood = e.scans
    s = Streetside(e)
    lamps = e.form('Circular pavement lights and bollards')
    trims = e.form('Granite bands and infill')
    fittings = e.form('Seat fixings and bicycle rack details')
    dock = e.form('Service ramp return',True)
    panels = e.form('Blue carts and slatted enclosure')
    nickel = e.paint('Satin steel',(.608,.622,.644),.367,.499)
    green = e.paint('Recessed turf',(.119,.177,.038),.828,.021)
    shade = e.paint('Shadowed grass',(.058,.105,.037),.862,.014)
    enamel = e.paint('Off-white screen',(.761,.763,.715),.507,.198)
    rng = e.rng
    # Cut slabs to the hardscape edge and retain the previously placed
    # pavers at the two main doors. Pitch stays commensurate with those.
    for x0,x1,y0,y1 in ((330.021,349.674,-834.098,-829.438),
                         (330.004,344.381,-829.423,-826.144),
                         (344.654,349.67,-829.423,-825.65),
                         (349.687,356.46,-834.09,-831.588),
                         (350.401,372.739,-831.479,-829.693),
                         (372.742,391.287,-831.488,-829.887),
                         (391.292,408.027,-831.48,-830.371),
                         (408.248,417.976,-882.988,-869.967),
                         (418.374,439.114,-883.121,-881.738),
                         (439.469,454.051,-884.588,-881.744),
                         (436.554,447.626,-871.26,-870.067),
                         (447.942,454.118,-871.276,-851.084)):
        e.pavement(x0,x1,y0,y1,paving,1.213)
    def flush(x,y,r=.142):
        h = e.ground(x,y)
        lamps.stem((x,y,h+.006),(x,y,h+.042),r,r,nickel,18)
        lamps.stem((x,y,h+.04),(x,y,h+.047),r*.856,r*.856,e.black,18)
        lamps.stem((x,y,h+.046),(x,y,h+.051),r*.744,r*.744,e.opal,16)
        for j in range(8):
            t = tau*j/8
            a,b = x+r*.915*cos(t),y+r*.915*sin(t)
            lamps.stem((a,b,h+.04),(a,b,h+.048),.006,.006,e.steel,5)
    def bollard(x,y):
        z = e.ground(x,y)
        lamps.stem((x,y,z-.061),(x,y,z+.664),.093,.089,s.pewter,14)
        lamps.stem((x,y,z+.64),(x,y,z+.84),.079,.079,e.opal,14)
        for r,h in ((.125,.035),(.092,.654),(.091,.841)):
            lamps.stem((x,y,z+h-.034),(x,y,z+h+.032),r,r,e.steel,14)
        for h in (.686,.732,.778):
            lamps.stem((x,y,z+h),(x,y,z+h+.007),.087,.087,nickel,14)
        e.box('Light bollard',(x,y,z+.432),(.187,.187,.871))
    for y in (-838.326,-847.096):
        for j in range(6):
            flush(331.197+4.283*j,y)
    for x in (448.793,452.962):
        for y in (-837.327,-844.767,-849.559):
            flush(x,y,.113)
    for x,y in ((331.132,-851.236),(337.987,-851.194),(342.242,-855.95),
                (349.481,-827.163),(411.14,-881.528),(416.92,-881.547)):
        bollard(x,y)
    # Flush insets and cantilevered slats on the previous three seats.
    for x in (334.46,335.822,337.187):
        y = -850.411
        h = e.ground(x,y)
        for side in (-1,1):
            fittings.box((x+side*.507,y,h+.383),(.068,.554,.19),s.pewter)
            for j in range(6):
                v = y-.239+j*.098
                if side==1:
                    fittings.box((x,v,h+.502),(1.329,.083,.025),wood)
                fittings.stem((x+side*.507,v,h+.51),(x+side*.507,v,h+.519),.011,.011,e.steel,7)
    for x,y,n,dx,dy in ((333.141,-828.88,16,.851,.004),(449.86,-865.649,9,0.,.897)):
        for i in range(n):
            xx,yy = x+i*dx,y+i*dy
            for sign in (-1,1):
                a = xx+(.362*sign if dy>.1 else 0.)
                b = yy+(.362*sign if dx>.1 else 0.)
                z = e.ground(a,b)
                fittings.stem((a,b,z-.014),(a,b,z+.067),.088,.077,nickel,12)
                for j in range(3):
                    u,v = a+.056*cos(tau*j/3),b+.056*sin(tau*j/3)
                    fittings.stem((u,v,z+.061),(u,v,z+.081),.012,.012,e.steel,6)

    # The short ramp to the vehicle court lies below the east path.
    # Its low walls climb with the topography and dissolve beside the
    # driveway mouth. The turn remains open at each end.
    for x in (418.339,436.369):
        n = 10
        last = None
        for j in range(n+1):
            y = -869.951-j*.986
            h = e.ground(x,y)
            height = .781*(1.-j/n)+.062
            q = Vector((x,y,h+height))
            if last is not None:
                p,l = last
                lower = h-.159
                w = Vector((.101,0.,0.))
                a,b = Vector((x,p.y,l)),Vector((x,y,lower))
                dock.add((a-w,b-w,b+w,a+w,p-w,q-w,q+w,p+w),
                         [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],cloud)
                e.span(panels,p,q,.251,.066,paving)
                e.span(panels,p-Vector((0.,0.,.137)),q-Vector((0.,0.,.137)),.21,.024,granite)
            last = (q,h-.159)
    e.pavement(418.548,436.202,-881.538,-869.973,apron,2.41)
    e.pavement(436.617,453.709,-881.526,-873.695,apron,2.421)
    e.pavement(418.151,434.342,-869.875,-866.178,apron,1.831)
    s.channel((419.026,-870.712),(435.615,-870.712),.232)
    s.channel((447.916,-851.685),(453.867,-851.685),.139)
    for x in (418.62,420.05,432.939):
        y = -865.046
        z = e.ground(x,y)
        for sign in (-1,1):
            for side in (-1,1):
                u,v = x+.541*sign,y+.511*side
                panels.stem((u-.041,v,z+.118),(u+.041,v,z+.118),.117,.117,e.black,9)
                panels.box((u,v,z+.216),(.109,.095,.216),nickel)
            for i in range(3):
                panels.box((x+sign*.658,y+(i-1)*.517,z+.631),(.068,.052,.913),s.blue)
            panels.box((x+sign*.482,y-.666,z+1.338),(.289,.171,.069),s.pewter)
        panels.box((x,y-.692,z+.864),(.461,.036,.27),enamel)
    # The short pale slatted panel is on the western edge of the recess.
    f = Face(417.236,-867.224,-pi/2)
    h = e.ground(417.236,-867.224)
    for i in range(21):
        f.put(panels,(i-10)*.129,0.,h+.918,.085,.114,1.831,enamel)
    for k in range(2):
        f.put(panels,0.,-.083,h+.172+k*1.448,2.784,.079,.095,s.pewter)
    e.box('Slatted screen',(417.236,-867.224,h+.914),(.225,2.78,1.828))

    # Survey lawn 1865 meets the west plaza on a long oblique. Rows
    # of short slabs dissolve into planted joints as on the detail.
    ax,ay = 330.752,-869.637
    bx,by = 338.998,-857.542
    length = ((bx-ax)**2+(by-ay)**2)**.5
    f = Face(ax,ay,atan2(by-ay,bx-ax))
    def slab(x0,x1,d0,d1,material,height):
        pts = []
        for x,d in ((x0,d1),(x1,d1),(x1,d0),(x0,d0)):
            p = f.point(x,d,0.)
            p.z = e.ground(p.x,p.y)+height
            pts.append(p)
        trims.add(pts,[(0,1,2),(0,2,3)],material)
    for i in range(48):
        u = i*length/48
        for j in range(7):
            a,b = u+.004,u+length/48-.004
            d = (j-3)*.301
            grass = rng.random()<(0.,.009,.168,.429,.636,.871,.983)[j]
            mat = (green if i%3 else shade) if grass else rng.choice((paving,paving,cloud))
            slab(a,b,d-.146,d+.145,mat,.018 if grass else .029)
            if grass:
                for k in range(6):
                    p = f.point(rng.uniform(a,b),d+rng.uniform(-.119,.119),.0)
                    p.z = e.ground(p.x,p.y)+.017
                    trims.add([p,p+Vector((.019,.017,.0)),p+Vector((.022,.0,rng.uniform(.043,.133)))],
                              [(0,1,2)],green if k%3 else shade)
        slab(u+.003,u+length/48-.004,-1.201,-1.06,granite,.033)
    # The low grass triangle and pavement have separate tie lines.
    for x in (329.76,346.487):
        for j in range(6):
            y = -834.093+j*.754
            e.span(trims,(x,y,e.ground(x,y)+.028),(x,y+.745,e.ground(x,y+.745)+.028),.092,.013,granite)
    return e.finish((
        (VIEWS[0],330.977,-856.277,(346.981,-849.138,100.129),19.726),
        (VIEWS[1],442.197,-877.819,(431.762,-865.398,97.484),23.271)))

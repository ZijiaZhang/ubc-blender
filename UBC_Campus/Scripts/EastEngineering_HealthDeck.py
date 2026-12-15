"""PARH Health Sciences Parkade upper deck and the two driveway mouths.
The existing surface and collision are owned by HealthParkade, not rebuilt."""
from math import atan2, cos, hypot, pi, sin, tau

from mathutils import Matrix, Vector

from Campus_Access import camera
from EastEngineering_Facades import Exterior, Face
from EastEngineering_Streetside import Streetside


MODULE = 'HealthDeck'
UID = 'VBL10357'
VIEWS = ('HealthGarageRoof','HealthGarageStreet')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'PARX | Precast': (CAST,[1.268,1.257,1.214]),
    'PARX | Traffic buff': (CAST,[.726,.733,.709]),
    'PARX | Worn cement': (CAST,[.636,.648,.654]),
    'PARX | Repair': (CAST,[.833,.839,.807]),
    'PARX | Dark lintel': (CAST,[.469,.476,.489]),
}
Y0,Y1 = -617.772,-554.946
# Aisles between the existing pairs of longitudinal parking runs.
AISLES = (
    (140.3295,105.242,102.335,-1),
    (157.1725,102.338,105.242,1),
    (174.0735,102.338,105.242,1),
    (190.7925,105.243,102.337,-1),
)


def level(y,lo,hi):
    return lo+(hi-lo)*(y-Y0)/(Y1-Y0)


def build(scene):
    e = Exterior(scene,'Health Sciences upper deck',MODULE,UID,'PARX',
                 'UBC VBL10357, 800 and 1042, FBIC site plan, exterior 2023 and 2024, Google oblique',SCANS)
    s = Streetside(e)
    cast,tyre,damp,patch,soot = e.scans
    ink = e.paint('Enamel black',(.016,.018,.021),.419,.238)
    white = e.paint('Aged road paint',(.718,.708,.654),.724,.034)
    red = e.paint('Signal red',(.429,.026,.019),.419,.221)
    yellow = e.paint('Painted sill',(.723,.473,.043),.588,.096)
    rubber = e.paint('Joint sealant',(.121,.122,.114),.769,.024)
    paving = e.form('Repairs and moving joints')
    poles = e.form('Wheel island curbs',True)
    direction = e.form('Lane arrows and end markers')
    heads = e.form('Portal throat and hanging signs')
    drain = e.form('Slotted deck drains')
    rng = e.rng
    # Original sloped concrete and wheel stops remain. All paint and
    # repairs fit the four local slopes, including the arrow vertices.
    for index,(x,lo,hi,sign) in enumerate(AISLES):
        def on(u,y,h):
            return Vector((x+u,y,level(y,lo,hi)+h))
        R = Matrix.Rotation(atan2(hi-lo,Y1-Y0),3,'X')
        for i in range(4):
            y = Y0+7.973+i*15.591
            ring = ((-.139,-1.673),(.139,-1.673),(.139,.372),(.7,.369),
                    (.0,1.671),(-.7,.369),(-.139,.372))
            direction.add([on(u*sign,y+v*sign,.021) for u,v in ring],[(0,1,2,6),(2,3,4,5,6)],white)
            for j in range(11):
                a = rng.uniform(-.106,.106)
                b = rng.uniform(-1.548,1.046)
                direction.box(on(a,y+sign*b,.024),(rng.uniform(.009,.042),.031,.008),tyre,R)
        for side in (-1,1):
            for k in range(44):
                y = Y0+.966+1.385*k
                v = side*(.743+.094*sin(k*.364+index))
                w = rng.uniform(.159,.276)
                v1 = v+rng.uniform(-.045,.045)
                paving.add([on(v-w/2,y,.006),on(v+w/2,y,.006),
                            on(v1+w/2,y+1.352,.006),on(v1-w/2,y+1.352,.006)],
                           [(0,1,2,3)],tyre if rng.random()<.771 else damp)
        for k in range(8):
            y = Y0+3.901+7.697*k
            paving.box(on(0.,y,.009),(6.05,.026,.016),rubber,R)
            for side in (-1,1):
                paving.box(on(0.,y+side*.029,.008),(6.087,.027,.012),patch,R)
            if k%2==1:
                continue
            u = (-1 if k in (0,4) else 1)*2.684
            drain.box(on(u,y+.264,.019),(.439,.407,.021),e.steel,R)
            for j in range(10):
                drain.box(on(u-.2+.044*j,y+.264,.036),(.017,.36,.022),s.pewter,R)
            for side in (-1,1):
                drain.box(on(u,y+.264+.186*side,.039),(.439,.03,.022),e.alloy,R)
        for k in range(9):
            y = Y0+2.183+6.818*k
            u = (1 if k%3==0 else -1)*rng.uniform(1.619,2.091)
            a = rng.uniform(.218,.509)
            b = rng.uniform(.418,1.083)
            paving.box(on(u,y,.007),(a,b,.011),patch,R)
            for signum in (-1,1):
                paving.box(on(u+signum*a/2,y,.013),(.016,b,.012),rubber,R)
        # The ramp bound on an exposed edge gets thin metal collars
        # where the visible raised divider reaches its end.
    for x in (148.724,182.523):
        for y in (Y0,Y1):
            for h in (105.367,106.169):
                s.metal.box((x,y,h),(.369,.371,.054),s.pewter)
            for sign in (-1,1):
                facing = Face(x+sign*.176,y,sign*pi/2)
                facing.put(direction,0.,.016,105.783,.205,.021,.409,ink)
                for j in range(3):
                    e.span(direction,facing.point(-.082,.043,105.627+.122*j),
                           facing.point(.082,.043,105.723+.122*j),.017,.063,yellow)
    # Horizontal transverse aisle between wheel stops and changing
    # grades. Only the upper deck gets the pale route markings.
    for y,z in ((-545.652,105.264),(-626.263,105.284)):
        for i in range(8):
            x = 136.654+i*8.263
            paving.box((x,y,z+.009),(.037,7.793,.017),rubber)
        for x,sign in ((149.526,1),(180.786,-1)):
            direction.box((x,y,z+.018),(2.782,.207,.016),white)
            tip = x+sign*2.047
            direction.add([(tip,y,z+.027),(x+.961*sign,y+.53*sign,z+.027),
                           (x+.961*sign,y-.53*sign,z+.027)],[(0,1,2)],white)
    # Three distinct lanes on each side of the central core. Set the
    # six panels inside the previous clearances, below the major fascia.
    for left,right,enter in ((145.667,160.094,False),(171.846,184.943,True)):
        width = (right-left)/3
        y = -637.687 if enter else -637.752
        for k in range(3):
            x = left+(k+.5)*width
            f = Face(x,y,0.)
            z = e.ground(x,y)
            mat = ink if enter else red
            f.put(heads,0.,-.021,98.101,2.782,.111,.486,mat)
            for side in (-1,1):
                f.put(heads,side*1.266,-.053,98.427,.044,.046,.251,s.pewter)
                f.put(heads,side*1.386,.009,98.099,.024,.066,.479,e.zinc)
            if enter:
                e.letters(f,'Enter',-.181,.057,98.107,.792,e.white)
                f.put(direction,.589,.077,98.15,.067,.037,.227,e.white)
                for side in (-1,1):
                    e.span(direction,f.point(.589,.075,97.951),
                           f.point(.589+.141*side,.075,98.102),.041,.057,e.white)
            else:
                e.letters(f,'Do Not Enter',.129,.057,98.106,1.519,e.white)
                heads.stem(f.point(-.952,.053,98.097),f.point(-.952,.083,98.097),.171,.171,e.white,18)
                heads.stem(f.point(-.952,.084,98.097),f.point(-.952,.09,98.097),.146,.146,red,18)
                f.put(direction,-.952,.102,98.095,.226,.016,.057,e.white)
            f.put(heads,0.,-.639,98.274,width-.041,1.043,.099,soot)
            for side in (-1,1):
                f.put(heads,side*.807,-.581,98.189,.327,.304,.052,e.opal)
            for j in range(6):
                v = y-.297-j*.681
                e.span(direction,(x-width*.389,v,e.ground(x-width*.389,v)+.033),
                       (x-width*.389,v-.653,e.ground(x-width*.389,v-.653)+.033),.081,.013,white)
        for k in (1,2):
            x = left+k*width
            z = e.ground(x,y-.372)
            poles.box((x,y-.294,z+.061),(.627,2.148,.191),yellow)
            poles.stem((x,y-1.345,z-.026),(x,y-1.345,z+.16),.319,.319,yellow,12)
            for v in (y-.173,y-1.137):
                heads.stem((x,v,z+.123),(x,v,z+1.185),.078,.078,yellow,12)
                heads.stem((x,v,z+1.013),(x,v,z+1.106),.081,.081,e.white,12)
                heads.stem((x,v,z+1.177),(x,v,z+1.211),.086,.082,ink,10)
                e.box('Lane separator',(x,v,z+.62),(.157,.157,1.209))
    for a,b in ((145.99,159.762),(172.109,184.64)):
        s.channel((a,-641.083),(b,-641.083),.217)
    # This view begins on the existing roof deck. No parking level or
    # vehicle simulation connects it to the street-level view.
    x,lo,hi,_ = AISLES[1]
    y = -561.326
    h = level(y,lo,hi)
    camera(e.col,VIEWS[0],(x,y,h+1.64),(163.808,-582.409,104.01),24.738).parent = e.frame
    e.stats.update(roof_support_m=h,longitudinal_arrows=16,portal_lanes=6)
    e.stats['cameras'].append(VIEWS[0])
    return e.finish(((VIEWS[1],164.379,-651.243,(171.261,-637.71,98.68),19.343),))

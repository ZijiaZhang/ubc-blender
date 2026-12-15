"""Hospital entrance walks and detailing beneath the Purdy canopy."""
from math import atan2, ceil, cos, pi, sin, tau

from mathutils import Vector

from EastEngineering_Facades import Exterior, Face
from EastEngineering_Streetside import Streetside


MODULE = 'HospitalWalk'
VIEWS = ('PurdyReturn','DetwillerPath')
UID = 'VBL10388'
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'HPWK | Grey paving': (CAST,[1.118,1.151,1.174]),
    'HPWK | Light coping': (CAST,[1.361,1.352,1.322]),
    'HPWK | Damp patch': (CAST,[.877,.848,.813]),
    'HPWK | Rail': ('Architecture/fine_grained_wood_base.jpg',[2.132,1.592,.882]),
    'HPWK | Red paver': (CAST,[.945,.594,.443]),
    'HPWK | Brown paver': (CAST,[.711,.397,.264]),
}


def build(scene):
    e = Exterior(scene,'Hospital approach walks',MODULE,UID,'HPWK',
                 'UBC hospital walk 602, PPAV and DPAV, VCH, Purdy residence and UBC DCN photographs',SCANS)
    e.stats['other_uids'] = ['VBL10334']
    paving,cast,damp,wood,redbrick,burnt = e.scans
    s = Streetside(e)
    ink = e.paint('Painted bronze',(.054,.043,.032),.438,.408)
    red = e.paint('Cardinal fascia',(.411,.049,.042),.429,.193)
    bark = e.paint('Ornamental bark',(.126,.109,.064),.673,.025)
    forest = e.paint('Rhododendron',(.024,.071,.023),.757,.018)
    shoot = e.paint('Maple tips',(.147,.269,.059),.711,.016)
    ivy = e.paint('Ivy',(.041,.144,.052),.785,.017)
    plants = e.form('Maple and ivy at sheltered returns')
    seams = e.form('Overhead panels and lighting')
    pavers = e.form('Brick border')
    rng = e.rng
    def tree(x,y,h,r):
        p = Vector((x,y,e.ground(x,y)))
        q = p+Vector((.085,-.124,h*.512))
        plants.stem(p,q,r,.033,bark,8)
        e.box('Maple stem',p+Vector((.042,-.062,.253*h)),(1.87*r,1.87*r,.512*h))
        for j in range(13):
            t = 2.39996*j
            u = p.lerp(q,.551+.034*j)
            d = rng.uniform(.171,.349)*h
            v = q+Vector((cos(t)*d,sin(t)*d,h*(.161+.027*j)))
            w = u.lerp(v,.47)+Vector((.069,.089,h*.093))
            plants.stem(u,w,.03,.019,bark,6)
            plants.stem(w,v,.019,.008,bark,5)
            plants.crown(v,(.449,.517,.376),shoot if j>5 else ivy,rng,1)
            for k in range(10):
                a = 2.39996*k+t
                d = .313+.019*k
                tip = v+Vector((d*cos(a),d*sin(a),rng.uniform(-.081,.311)))
                plants.crown(tip,(.222,.217,.152),shoot if k%3 else forest,rng,0)
                r0 = Vector((.147*cos(a),.147*sin(a),.051))
                w0 = Vector((-.064*sin(a),.064*cos(a),.014))
                plants.add((tip,tip+r0*.55+w0,tip+r0,tip+r0*.55-w0),[(0,2,1),(0,3,2)],shoot)
    # Closing the gaps between route 5733 and the east and west
    # transverse paths. Leave the earlier 4.57 m entry mat visible.
    for xa,xb,ya,yb in ((302.023,303.387,-644.298,-638.967),
                         (303.399,321.97,-644.265,-641.334),
                         (303.399,313.687,-641.313,-638.367),
                         (301.207,307.99,-638.891,-637.061),
                         (263.251,269.803,-647.075,-644.462),
                         (261.252,264.194,-644.302,-636.071),
                         (251.107,261.119,-647.062,-646.364)):
        e.pavement(min(xa,xb),max(xa,xb),ya,yb,paving,1.127)
    # Original PurdyMall projection and canopy beams stay intact.
    # Three-sided red rim and thin soffit panels meet its front plate.
    for x in (297.11,302.319):
        seams.box((x,-652.143,98.019),(.096,10.139,.533),red)
        seams.box((x,-652.143,98.299),(.172,10.176,.077),ink)
        seams.box((x,-652.134,97.765),(.097,10.13,.012),ink)
        for y in (-647.648,-652.025,-656.288):
            seams.box((x,y,98.049),(.11,.019,.51),s.brown)
    for j in range(17):
        y = -647.294-j*.596
        seams.box((299.719,y,97.811),(5.048,.588,.052),ink)
    for y in (-647.389,-654.666):
        for x in (297.347,302.11):
            seams.box((x,y,97.609),(.183,.199,.243),ink)
            h = e.ground(x,y)
            for sign in (-1,1):
                s.metal.stem((x+sign*.078,y,h+.149),(x+sign*.078,y,h+.184),.014,.014,
                             s.pewter,7)
    ebox = Face(296.314,-645.317,pi)
    z = e.ground(296.314,-645.317)
    for side in (-1,1):
        ebox.put(s.small,side*1.16,.022,z+.901,.163,.173,1.812,e.alloy)
    for side in (-1,1):
        e.span(e.signs,ebox.point(-.934,.111,z+.943),
               ebox.point(-.851,.111,z+.939+side*.061),.024,.026,e.white)
    ebox.put(e.signs,-.827,.108,z+.943,.217,.029,.021,e.white)
    tree(295.299,-651.207,4.213,.073)
    for y in (-654.981,-647.079):
        s.channel((297.594,y),(301.892,y),.105)
    # Upper plate and staggered joints on the four stair returns at
    # Detwiller's west door. Stay outside the existing slope support.
    e.pavement(344.393,350.827,-709.997,-697.18,paving,1.331)
    e.pavement(344.393,350.89,-697.16,-694.961,paving,1.181)
    e.pavement(341.103,341.626,-695.278,-683.62,paving,.528)
    e.pavement(341.637,350.571,-692.556,-683.618,paving,1.259)
    e.pavement(341.119,349.447,-683.484,-672.322,paving,1.348)
    e.pavement(350.637,352.901,-650.392,-644.817,paving,.864)
    e.pavement(381.543,396.878,-644.548,-641.877,paving,1.112)
    e.pavement(378.996,380.674,-650.999,-644.792,paving,.857)
    s.channel((347.792,-701.51),(347.792,-699.259),.097)
    x,y = 350.22,-700.381
    z = e.ground(x,y)+.639
    for yy in (y-1.029,y+1.029):
        s.rail((348.765,yy,z-.641),(349.741,yy,z),.883,1,s.pewter)
        s.rail((349.741,yy,z),(350.111,yy,z),.883,1,s.pewter,False)
    for k in range(4):
        seams.box((348.812+k*.333,y,z-.511+.158*k),(.041,1.947,.015),damp)
    s.wall_light(Face(x,y,-pi/2),-.852,.221,z+2.218)
    # Red brick soldier courses set off the previously cast chess court.
    for xa,xb,y in ((349.586,381.474,-682.167),(349.608,381.423,-670.647)):
        n = ceil((xb-xa)/.116)
        for k in range(n):
            x = xa+(k+.5)*(xb-xa)/n
            pavers.box((x,y,e.ground(x,y)+.032),((xb-xa)/n-.007,.206,.022),
                       redbrick if k%4 else burnt)
    # Wooden return railing and a planted wall on the sheltered walk.
    tree(378.574,-647.495,3.447,.066)
    for x in (380.23,383.558):
        for i in range(6):
            ya = -644.862-i*.978
            yb = ya-.978
            e.span(s.edges,(x,ya,e.ground(x,ya)+.35),(x,yb,e.ground(x,yb)+.35),.087,.119,wood)
            for y in (ya,yb):
                s.metal.stem((x-.066,y,e.ground(x,y)+.35),(x+.066,y,e.ground(x,y)+.35),
                             .018,.018,e.alloy,8)
        e.box('Rail posts',(x,-647.783,e.ground(x,-647.783)+.461),(.104,5.995,.908))
    for j in range(19):
        p = Vector((383.571+rng.uniform(-.115,1.566),-651.096,e.ground(383.665,-651.093)))
        for k in range(17):
            q = p+Vector((rng.uniform(-.079,.074),rng.uniform(-.068,.076),.152))
            plants.stem(p,q,.008,.007,bark,5)
            plants.crown(q,(.137,.169,.138),ivy if k%3 else forest,rng,0)
            p = q
    for y in (-662.212,-657.889):
        s.rail((409.437,y,e.ground(409.437,y)),(417.322,y,e.ground(417.322,y)),.891,1,wood)
    return e.finish((
        (VIEWS[0],302.727,-640.373,(299.532,-650.012,96.427),24.314),
        (VIEWS[1],382.319,-641.961,(381.716,-651.091,95.412),24.511)))

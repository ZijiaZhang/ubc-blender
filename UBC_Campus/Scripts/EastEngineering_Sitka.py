"""Sitka, 5868 Agronomy Road. Street-facing tower at Wesbrook Mall.

The penthouse screen is separate from the residential window levels.
The corner wall, green edge and the entrance court use the planted
boundary and access line in the campus survey.
"""
from math import ceil, cos, pi, sin, tau

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'SitkaMall'
UID = 'VBL10112'
VIEWS = ('SitkaWest','SitkaNorth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'SITK | Pale balcony': (CAST,[1.782,1.792,1.764]),
    'SITK | Chalk paint': (CAST,[1.916,1.931,1.952]),
    'SITK | Basalt': (CAST,[.619,.613,.592]),
    'SITK | Basalt alternate': (CAST,[.483,.487,.519]),
    'SITK | Pavers': (CAST,[1.024,1.028,1.036]),
    'SITK | Roof': (CAST,[.603,.628,.676]),
    'SITK | Canopy': ('Architecture/fine_grained_wood_base.jpg',[2.346,1.389,.628]),
}
P = [
    (532.6665,-836.9289),(532.8175,-829.9907),(529.5046,-829.9824),(513.8030,-830.0691),
    (513.8013,-831.0626),(513.6187,-831.0844),(513.4909,-831.9169),(506.2454,-831.9412),
    (506.2424,-831.0289),(504.4201,-831.0352),(504.4314,-834.2474),(504.4386,-836.3171),
    (500.2018,-836.3317),(500.2298,-844.3030),(503.0573,-844.2933),(503.0799,-850.8028),
    (504.3644,-850.7983),(504.3694,-852.2031),(506.4360,-852.1954),(506.4335,-851.4545),
    (514.0356,-851.4284),(520.4253,-851.4055),(520.4338,-853.9051),(521.3187,-853.9022),
    (521.3210,-854.7563),(523.3370,-854.7500),(523.3349,-854.0637),(531.0359,-854.0369),
    (531.0310,-852.6956),(531.3455,-852.6941),(531.3274,-847.4010),(534.9065,-847.3878),
    (534.8807,-839.8108),(534.8998,-839.5298),(534.8699,-836.9215),
]


def build(scene):
    e = Exterior(scene,'Sitka',MODULE,UID,'SITK',
                 'UBC VBL10112, NRCan HRDEM, Hapa East Campus Lot 1, REW, Sitka NW photography',SCANS)
    pale,chalk,stone,basalt,paving,roof,wood = e.scans
    frameless = e.use('Arrival | Laminated glass')
    cap = e.paint('Prepainted fascia',(.536,.567,.577),.34,.487)
    graphite = e.paint('Graphite',(.051,.063,.076),.376,.397)
    charcoal = e.paint('Backpainted glass',(.081,.104,.127),.224,.362)
    slate = e.paint('Bronze rail',(.171,.18,.19),.389,.412)
    grout = e.paint('Masonry joint',(.144,.141,.137),.647,.088)
    cream = e.paint('Ivory roller blind',(.637,.607,.542),.62,.041)
    grey = e.paint('Grey roller blind',(.327,.361,.373),.551,.081)
    spruce = e.paint('Hedge',(.053,.089,.047),.754,.022)
    leaf = e.paint('Boxwood tips',(.102,.141,.068),.721,.028)
    sedge = e.paint('Grass blades',(.364,.309,.131),.841,.032)
    water = e.paint('Pool',(.021,.067,.074),.15,.334)
    floor = e.form('Balconies and fins')
    rails = e.form('Glass guards and handrails')
    panels = e.form('Metal panel cladding')
    courses = e.form('Split face stone')
    drape = e.form('Blinds')
    plant = e.form('Upper roof and penthouse')
    walls = e.form('Sign and court walls',True)
    cover = e.form('Lobby canopy',True)
    hedges = e.form('Low clipped hedge')
    planting = e.form('Ornamental grasses')
    furniture = e.form('Railings and furniture')
    rng = e.rng
    top = 136.241
    base = 95.913
    step = (top-base)/14
    e.prism(P,95.045,top,graphite)

    def ledgestone(f,a,b,z,h,d):
        n = ceil(h/.121)
        for i in range(n):
            c = z+(i+.5)*h/n
            f.put(courses,(a+b)/2,d,c,b-a,.109,h/n-.008,rng.choice((stone,stone,basalt)))
            if h<4.:
                for j in range(ceil((b-a)/.803)):
                    u = a+(j+rng.uniform(.15,.799))*(b-a)/ceil((b-a)/.803)
                    f.put(courses,u,d+.056,c,.011,.009,h/n-.007,grout)
    def guard(f,a,b,z,d):
        # Scaled transparent panes between the square aluminium uprights.
        n = ceil((b-a)/1.557)
        for i in range(n):
            u = a+(b-a)*(i+.5)/n
            f.put(rails,u,d,z+.563,(b-a)/n-.046,.021,.959,frameless)
        for i in range(n+1):
            f.put(rails,a+i*(b-a)/n,d,z+.548,.041,.043,1.081,slate)
        f.put(rails,(a+b)/2,d,z+1.093,b-a+.056,.053,.044,slate)
    def balcony(f,a,b,d,z,wide=False):
        thick = .288 if wide else .172
        f.put(floor,(a+b)/2,d/2,z-thick/2,b-a,d+.166,thick,pale)
        f.put(floor,(a+b)/2,d+.069,z-.037,b-a+.021,.052,.081,chalk)
        guard(f,a+.079,b-.079,z,d-.016)
        for u in (a+.082,b-.082):
            f.put(rails,u,d/2,z+.552,.021,d-.193,.964,frameless)
            f.put(rails,u,d/2,z+1.09,.048,d-.054,.051,slate)
        if rng.random()<.162:
            u = a+.527
            floor.stem(f.point(u,.709,z),f.point(u,.709,z+.414),.143,.227,graphite,10)
            floor.crown(f.point(u,.71,z+.613),(.341,.287,.344),spruce,rng,1)
    def wall(f,L,count,finish,loggias=(),hold=()):
        pitch = L/count
        for j in range(14):
            z = base+step*j
            if j<3:
                ledgestone(f,.0,L,z,step,.056)
            else:
                f.put(panels,L/2,.021,z+step/2,L,.133,step-.012,finish)
            for i in range(count):
                if (i,j) in hold:
                    continue
                x = i*pitch
                inset = .453 if finish==chalk and j>=3 else .174
                a,b = x+inset,x+pitch-inset
                isdoor = any(a<right and b>left for left,right,depth in loggias)
                lo,hi = z+(.097 if isdoor else .52),z+step-.16
                n = max(2,round((b-a)/1.114))
                e.window(f,a,b,lo,hi,n,1,.152,graphite)
                if (i+j)%3==1:
                    f.put(e.frames,a+.5*(b-a)/n,.203,hi-.471,(b-a)/n,.067,.053,graphite)
                if j>=3:
                    f.put(panels,x,.138,z+.5*step,.154,.142,step-.018,finish)
                    if finish!=chalk:
                        f.put(panels,x+.5*pitch,.147,z+.201,pitch-.032,.069,.396,charcoal)
                for k in range(n):
                    if rng.random()<.258:
                        l = rng.uniform(.209,1.637)
                        u = a+(k+.5)*(b-a)/n
                        f.put(drape,u,.173,hi-.041-l*.5,(b-a)/n-.067,.019,l,
                              cream if rng.random()<.434 else grey)
                        f.put(drape,u,.188,hi-l-.053,(b-a)/n-.069,.024,.024,e.alloy)
            if j:
                for a,b,d in loggias:
                    balcony(f,a,b,d,z+.023,finish==chalk)
        f.put(plant,L*.5,.31,top-.057,L+.177,.938,.223,pale)
        f.put(plant,L*.5,.402,top+.095,L+.249,1.077,.114,cap)
        for a,b,d in loggias:
            f.put(plant,(a+b)/2,d/2,top-.152,b-a+.152,d+.346,.211,wood)
            f.put(plant,(a+b)/2,d+.167,top,b-a+.263,.089,.277,graphite)
    # Dark western glass returns flank a chalk-white vertical frame.
    # A central operable pane breaks up the full-height corner glass.
    for i,n,mat,balconies in (
            (0,2,graphite,((1.163,5.273,1.756),)),
            (2,5,chalk,((.04,3.359,1.823),(12.533,15.587,1.784))),
            (6,2,graphite,()),
            (9,1,graphite,((.0,3.194,1.963),)),
            (11,1,graphite,((.122,4.126,1.984),)),
            (12,2,graphite,()),(14,2,chalk,((1.224,5.668,2.228),)),
            (19,2,chalk,((.138,3.651,2.292),)),(20,2,chalk,()),
            (26,2,graphite,((3.694,7.588,1.758),)),(29,1,graphite,()),
            (31,2,graphite,((.22,4.212,1.716),)),(33,1,graphite,())):
        f,L = edge(P,i)
        hold = ((0,0),(1,0),(0,1),(1,1)) if i==2 else ()
        wall(f,L,n,mat,balconies,hold)
    for i in (1,3,5,7,8,10,13,15,16,17,18,21,22,23,24,25,27,28,30,32,34):
        f,L = edge(P,i)
        ledgestone(f,0.,L,base,step*3,.061)
        f.put(panels,L/2,.072,(base+step*3+top)/2,L,.151,top-base-step*3,chalk if i%4 else graphite)
        for j in range(3,14):
            f.put(e.flash,L/2,.144,base+j*step,L,.042,.039,cap)
    for i in (13,24,30):
        f,L = edge(P,i)
        f.put(floor,.173,.226,(top+base)*.5+.665,.216,.69,top-base+1.341,chalk)
        f.put(plant,L/2,.546,top+1.207,L+1.604,1.678,.207,pale)
    # Mechanical cap and double layer of grey ventilation screens.
    plant.box((519.944,-841.307,137.847),(10.822,13.329,3.251),pale)
    plant.box((519.977,-841.872,140.788),(8.864,8.31,2.707),cap)
    plant.box((519.977,-841.872,142.199),(9.049,8.584,.121),roof)
    for a,x,y,L in ((0.,519.969,-846.062,8.838),(pi,519.969,-837.657,8.838),
                     (pi/2,524.431,-841.863,8.153),(-pi/2,515.506,-841.876,8.153)):
        f = Face(x,y,a)
        for i in (-1,0,1):
            e.grille(f,i*L/3,140.712,L/3-.197,2.243,26)
    for x,y,w,l in ((517.899,-841.289,26.363,18.276),(531.471,-842.137,6.38,9.973),
                     (503.823,-840.368,7.289,7.449)):
        plant.box((x,y,top+.018),(w,l,.088),roof)

    # North entry, a shallow glazed vestibule and covered walk. Main
    # GIS point is at the outer face of the projecting vestibule.
    front = Face(526.234,-828.744,pi)
    h = e.ground(526.234,-828.65)+.023
    front.put(e.body,0.,-.611,h+2.864,5.793,1.288,5.743,graphite)
    e.door(420,526.234,-828.709,pi,1,slate,True,1.193,h)
    for sign in (-1,1):
        a,b = sorted((sign*.648,sign*2.827))
        e.window(front,a,b,h+.076,h+2.485,2,1,.086,graphite,True)
        front.put(cover,sign*3.013,.134,h+2.916,.363,.635,5.941,chalk)
        front.put(e.flash,sign*2.723,.36,h+1.948,.114,.139,.496,e.opal)
    e.window(front,-2.831,2.826,h+2.524,h+5.507,5,1,.11,graphite,True)
    front.put(cover,0.,.761,h+3.244,7.112,3.715,.179,graphite)
    for i in range(38):
        front.put(floor,(i-18.5)*.182,.778,h+3.111,.173,3.617,.097,wood)
    front.put(e.signs,0.,2.624,h+3.211,2.844,.181,.452,graphite)
    e.letters(front,'5868',0.,2.737,h+3.221,1.137)
    # Slate corner marker, inset metal perimeter, slender overhead beam,
    # raised individual letters and partial round leaf emblem.
    mark = Face(498.478,-829.876,pi)
    h = e.ground(498.478,-829.876)
    mark.put(walls,0.,-.023,h+1.057,5.649,.444,2.221,basalt)
    ledgestone(mark,-2.819,2.82,h+.037,2.172,.217)
    mark.put(walls,0.,0.,h+2.245,5.791,.659,.126,pale)
    for s in (-1,1):
        mark.put(walls,s*3.087,-.081,h+1.708,.139,.204,3.547,graphite)
        mark.put(walls,s*2.859,-.084,h+1.422,.121,.184,2.912,slate)
        mark.put(furniture,s*2.491,.059,h+2.368,.108,.182,.357,slate)
    mark.put(furniture,0.,.0,h+2.51,6.572,.293,.148,slate)
    e.letters(mark,'SITKA',.599,.31,h+1.211,2.551,cap)
    for i in range(31):
        a = i*tau/31
        x,z = -1.433+.472*cos(a),h+1.234+.445*sin(a)
        p = mark.point(x,.312,z)
        e.span(e.signs,p,mark.point(x+.127*cos(a+.74),.314,z+.127*sin(a+.74)),.044,.041,cap)
    side = Face(495.501,-830.126,-pi/2)
    side.put(walls,4.984,.0,h+.491,10.017,.341,1.195,basalt)
    ledgestone(side,.0,9.985,h-.042,1.13,.171)
    side.put(walls,4.984,.0,h+1.147,10.14,.427,.119,pale)
    # Hapa's entrance water feature and pocket courtyard. The bridge
    # deck is represented by TIN-following pavers along UBC route 4087.
    e.pavement(525.558,529.198,-828.662,-825.571,paving,.496)
    e.pavement(529.188,540.86,-827.728,-826.903,paving,.541)
    e.pavement(534.897,545.641,-836.15,-834.726,paving,.472)
    e.pavement(546.626,548.138,-850.288,-828.191,paving,.596)
    for x,y,w,l in ((532.716,-828.977,6.741,1.949),(541.207,-832.079,9.767,5.183)):
        z = e.ground(x,y)+.151
        walls.box((x,y,z-.109),(w,l,.221),water)
        for s in (-1,1):
            walls.box((x+s*w/2,y,z+.039),(.133,l+.161,.159),pale)
            walls.box((x,y+s*l/2,z+.038),(w,.128,.157),pale)
    for x,y,a in ((540.386,-836.447,.0),(548.609,-844.23,pi/2),(551.438,-847.773,pi)):
        f = Face(x,y,a)
        h = e.ground(x,y)
        for s in (-1,1):
            f.put(furniture,.951*s,0.,h+.203,.165,.491,.414,slate)
        for j in range(6):
            f.put(furniture,.0,(j-2.5)*.083,h+.432,2.491,.076,.072,wood)
        e.box('Timber bench',(x,y,h+.239),(2.49,.504,.467),f.R)
    # Rows of low hedging interspersed with tawny sedges below the sign.
    def hedge(x0,y0,dx,dy,count,h):
        for j in range(count):
            x,y = x0+j*dx,y0+j*dy
            z = e.ground(x,y)
            hedges.box((x,y,z+h*.47),(.586,.549,h*.918),spruce)
            for k in range(6):
                p = (x+.244*cos(k),y+.216*sin(k),z+h-.096+rng.uniform(-.027,.018))
                hedges.crown(p,(.209,.208,.158),spruce if k%3 else leaf,rng,1)
    hedge(494.784,-828.251,.0,-.463,48,.671)
    hedge(496.494,-828.257,.458,.0,10,.559)
    hedge(502.418,-828.386,.462,.0,45,.873)
    hedge(535.668,-836.875,.0,-.482,21,.762)
    hedge(549.683,-829.164,.494,.0,21,1.076)
    hedge(558.944,-830.127,.0,-.473,37,1.113)
    for j in range(127):
        x,y = rng.uniform(495.324,503.312),rng.uniform(-829.186,-827.494)
        p = Vector((x,y,e.ground(x,y)))
        for k in range(18):
            R = Matrix.Rotation(k*2.399+j,3,'Z')
            w = R@Vector((.0,.011,.0))
            a = p+R@Vector((.144,.043,rng.uniform(.217,.431)))
            b = p+R@Vector((.318,.066,rng.uniform(.063,.297)))
            planting.add((p-w,p+w,a+w,a-w,b),[(0,1,2,3),(2,4,3)],sedge if k%5 else leaf)
    return e.finish((
        (VIEWS[0],491.263,-823.712,(508.403,-834.377,105.148),16.068),
        (VIEWS[1],526.852,-822.499,(526.267,-829.035,98.542),18.149)))

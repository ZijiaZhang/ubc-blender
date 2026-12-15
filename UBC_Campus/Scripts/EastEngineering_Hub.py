"""Thunderbird Boulevard pavilion in the Smart Hydrogen Energy District.

The site's two detached survey strips are stored as parts of PART. Do
not retire the parkade again. This separately assembled street module
uses the 2021 DIALOG permit and the subsequent UBC opening photographs.
"""
from math import atan2, ceil, cos, pi, sin, tau

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'HydrogenPlaza'
UID = 'DPA21002'
VIEWS = ('HubCanopy','HubWest')
CAST = 'Architecture/concrete_wall_007_base.jpg'
WOOD = 'Architecture/fine_grained_wood_base.jpg'
SCANS = {
    'SHED | Apron': (CAST,[1.318,1.37,1.364]),
    'SHED | Slip finish': (CAST,[1.047,1.078,1.098]),
    'SHED | Coping': (CAST,[1.519,1.489,1.441]),
    'SHED | Basalt chips': (CAST,[.577,.544,.477]),
    'SHED | Glulam clear': (WOOD,[2.96,1.708,.827]),
    'SHED | Glulam amber': (WOOD,[2.811,1.418,.632]),
}
STRIPS = (
    [(300.5075,-952.5364),(298.681,-949.8258),(291.1259,-954.746),(292.9725,-957.4828)],
    [(280.9877,-951.2711),(279.3213,-948.6774),(269.3622,-955.3045),(271.1269,-957.77)],
)


def build(scene):
    e = Exterior(scene,'Smart Hydrogen Energy District',MODULE,UID,'SHED',
                 'DIALOG permit DP21002, VBL10113 supplementary polygons, UBC 2024 site photographs',SCANS)
    apron,pave,cast,stone,wood,amber = e.scans
    glass = e.use('Arrival | Laminated glass')
    pearl = e.paint('Ice white',(.748,.779,.807),.34,.481)
    zinc = e.paint('Stainless',(.416,.454,.474),.271,.681)
    steel = e.paint('Dark edge',(.088,.104,.122),.349,.443)
    black = e.paint('Recess',(.013,.021,.025),.398,.373)
    blue = e.paint('Deep blue graphics',(.008,.041,.114),.412,.114)
    lime = e.paint('Citron',(.498,.686,.027),.441,.138)
    green = e.paint('Emerald',(.011,.334,.086),.436,.116)
    sage = e.paint('Sedge',(.211,.229,.067),.821,.012)
    grass = e.paint('Low hedge',(.031,.098,.031),.798,.017)
    mint = e.paint('Bike green',(.098,.509,.102),.718,.013)
    canopy = e.form('White canopy steel',True)
    lattice = e.form('Triangular timber gridshell')
    glazing = e.form('Roof glass')
    bolts = e.form('Connections and edge channels')
    curb = e.form('Curbs and forecourt furniture',True)
    graphics = e.form('Circular graphics')
    plant = e.form('Rain garden')
    fit = e.form('Paving insets and railings')
    rng = e.rng
    # Base follows Thunderbird. The branching roof drops towards its
    # rear point, and the valley folds across the two glazed halves.
    theta = -.0374
    R = Matrix.Rotation(theta,3,'Z')
    origin = Vector((263.66,-969.98,0.))
    A,B,C,D = ((0.,0.,102.653),(17.17,0.,101.996),(34.,0.,102.584),(23.477,15.331,100.831))
    def q(p):
        return origin+R@Vector(p)
    def site(x,y,z=.0):
        p = q((x,y,.0))
        p.z = e.ground(p.x,p.y)+z
        return p
    def timber(a,b):
        if (b-a).length<.071:
            return
        e.span(lattice,a,b,.148,.427,rng.choice((wood,wood,amber)))
        e.span(lattice,a-Vector((0,0,.176)),b-Vector((0,0,.176)),.152,.014,amber)
    # Clip equilateral grid lines against the two projected triangles.
    # Shared edge lines are carried by the central steel gutter.
    for side,xyz in enumerate(((A,B,D),(B,C,D))):
        s,t,u = map(Vector,xyz)
        half = (s,t,u)
        normal = (t-s).cross(u-s).normalized()
        def roofpoint(x,y):
            z = s.z-(normal.x*(x-s.x)+normal.y*(y-s.y))/normal.z
            return q((x,y,z))
        for a,b in zip(half,half[1:]+half[:1]):
            x,y = q(a),q(b)
            if not (side and a==u and b==s):
                e.span(canopy,x,y,.312,.481,pearl)
                for sign in (-1,1):
                    o = Vector((0.,0.,sign*.245))
                    e.span(bolts,x+o,y+o,.393,.039,zinc)
        dz = Vector((.0,.0,.358))
        glazing.add([q(v)+dz for v in half],[(0,1,2)],glass)
        e.stats.setdefault('timber_segments',0)
        for k in range(3):
            angle = k*pi/3
            axis = Vector((-sin(angle),cos(angle)))
            for j in range(-15,16):
                offset = j*2.584+.022
                hits = []
                for a,b in zip(half,half[1:]+half[:1]):
                    h0,h1 = axis.dot(a.xy)-offset,axis.dot(b.xy)-offset
                    if h0*h1>0 or abs(h0-h1)<1e-6:
                        continue
                    p = a.lerp(b,h0/(h0-h1))
                    hits.append(q(p))
                if len(hits)!=2 or (hits[0]-hits[1]).length<.24:
                    continue
                a,b = hits
                timber(a,b)
                e.span(bolts,a+dz,b+dz,.029,.023,steel)
                for i in range(ceil((b-a).length/2.951)):
                    p = a.lerp(b,(i+.5)/ceil((b-a).length/2.951))
                    bolts.stem(p+Vector((0,0,.211)),p+dz,.044,.044,zinc,8)
                    bolts.stem(p+dz,p+dz+Vector((0,0,.018)),.069,.069,steel,8)
                e.stats['timber_segments'] += 1
    e.span(bolts,q(B)+Vector((0,0,.201)),q(D)+Vector((0,0,.201)),.572,.222,pearl)
    # White branching columns beneath the perimeter beams. Keep the
    # longitudinal public walk open between them and the graphics.
    for a,b,distances in ((A,D,(.232,.543,.817)),(C,D,(.271,.754)),(B,D,(.089,))):
        s,t = Vector(a),Vector(b)
        for fraction in distances:
            p = s.lerp(t,fraction)
            v = q(p)
            z = e.ground(v.x,v.y)
            leg = Vector((v.x,v.y,z-.04))
            joint = v-Vector((0,0,1.663))
            e.span(canopy,leg,joint,.269,.282,pearl)
            canopy.box(leg+Vector((0,0,.132)),(.519,.483,.271),cast,R)
            bolts.box(leg+Vector((0,0,.29)),(.424,.446,.046),zinc,R)
            for dx,dy in ((.147,.153),(.147,-.153),(-.147,.153),(-.147,-.153)):
                w = leg+R@Vector((dx,dy,.31))
                bolts.stem(w,w+Vector((0,0,.061)),.026,.026,zinc,6)
            for sign in (-1,1):
                end = q(s.lerp(t,fraction+sign*1.361/(t-s).length))
                e.span(canopy,joint-Vector((0,0,.091)),end,.218,.242,pearl)
                e.span(bolts,end-Vector((0,0,.213)),end,.284,.257,zinc)
    for x,y in ((5.37,2.584),(10.411,5.168),(17.996,2.584),(23.981,5.168),(23.61,10.336)):
        z = 102.478-.097*y
        p = q((x,y,z-.326))
        bolts.stem(p-Vector((0,0,.048)),p+Vector((0,0,.061)),.122,.122,e.opal,10)

    # The smaller lime and green wrapped pavilions occupy the two
    # isolated survey polygons. Draw an abstract constellation of rings
    # on the end panels. The programme behind each skin stays closed.
    def circle(f,x,d,z,r,width):
        pts = [f.point(x+rr*cos(k*tau/22),d,z+rr*sin(k*tau/22)) for rr in (r,r-width) for k in range(22)]
        graphics.add(pts,[(k,(k+1)%22,(k+1)%22+22,k+22) for k in range(22)],e.white)
    for idx,ring in enumerate(STRIPS):
        tint = green if idx==0 else lime
        h = 96.701 if not idx else 96.53
        e.prism(ring,h-.228,h+3.272,pearl)
        for j in range(4):
            f,L = edge(ring,j)
            f.put(fit,L/2,.097,h+3.251,L+.067,.183,.164,e.alloy)
            f.put(fit,L/2,.062,h+.179,L,.139,.333,cast)
            if not j%2:
                f.put(graphics,L/2,.098,h+1.691,L-.047,.176,2.741,tint)
                for k in range(9):
                    a,b = k%3-1,k//3-1
                    radius = .339 if not idx else .137+.104*rng.random()
                    circle(f,L/2+a*.764,.197,h+1.722+b*.723,radius,.024)
            else:
                for i in range(ceil(L/.179)):
                    f.put(fit,(i+.5)*L/ceil(L/.179),.067,h+1.757,.068,.127,2.762,pearl)
                if j==3:
                    f.put(graphics,L*.778,.163,h+1.703,1.527,.094,2.736,tint)
                    for i in range(5):
                        circle(f,L*.772+.327*cos(i*2.522),.219,h+.737+i*.478,.125+.051*(i%3),.024)
    # Low island under the canopy. These are fixed exterior shapes.
    p = site(16.412,3.668,.093)
    curb.box(p,(5.384,1.419,.239),cast,R)
    for sign in (-1,1):
        q1 = p+R@Vector((sign*2.642,.0,-.117))
        curb.stem(q1,q1+Vector((0,0,.241)),.692,.692,cast,16)
        for d in (-.39,.39):
            q2 = q1+R@Vector((.019,d,.132))
            curb.stem(q2,q2+Vector((0,0,1.032)),.061,.061,zinc,10)
    p = p+R@Vector((-.117,.0,.133))
    curb.box(p+Vector((0,0,1.181)),(1.236,.764,2.386),blue,R)
    for side in (-1,1):
        f = Face(p.x,p.y,theta+(pi if side==1 else 0.))
        f.put(fit,.0,.397,p.z+1.418,.671,.091,.519,black)
        f.put(fit,.0,.448,p.z+1.423,.536,.023,.39,e.glass[3])
        for k in range(5):
            circle(f,-.339+.164*k,.393,p.z+.475+.165*sin(k*2.09),.114,.014)
        e.letters(f,'UBC',.0,.421,p.z+2.145,.471)
    # Skew the stone path with the local curb rather than the street
    # grid. Split each tile to follow the measured variation in grade.
    for i in range(27):
        for j in range(5):
            x,y = 5.331+i*.913,7.915+j*.813
            if x<y*1.446-.481 or x>32.998-y*.672:
                continue
            fit.add([site(x+a,y+b,.021) for a,b in ((0.,0.),(.901,0.),(.901,.801),(0.,.801))],
                    [(0,1,2),(0,2,3)],pave if (i+j)%5 else apron)
    for x0,y0,x1,y1 in ((265.822,-957.618,276.773,-950.219),
                         (291.106,-961.297,304.606,-952.811)):
        a,b = Vector((x0,y0,0)),Vector((x1,y1,0))
        n = ceil((a-b).length/1.674)
        for i in range(n+1):
            p = a.lerp(b,i/n)
            p.z = e.ground(p.x,p.y)
            curb.stem(p,p+Vector((0,0,.967)),.037,.037,zinc,8)
            if i:
                for h in (.144,.957):
                    q1,q2 = prev+Vector((0.,0.,h)),p+Vector((0.,0.,h))
                    fit.stem(q1,q2,.034,.034,zinc,8)
            prev = p
    # Cycle crossing follows the boulevard edge. Leave the islands
    # and driveway gaps clear.
    for start,length in ((.0,8.134),(21.873,13.798)):
        n = ceil(length/.591)
        for i in range(n):
            x = start+length*i/n
            fit.add([site(x+a,y,.036) for a,y in ((0.,-2.91),(length/n,-2.91),
                    (length/n,-1.161),(0.,-1.161))],[(0,1,2),(0,2,3)],mint)
        x = start+length*.524
        e.span(fit,site(x-.966,-2.04,.055),site(x+.851,-2.04,.055),.127,.019,e.white)
        for s in (-1,1):
            e.span(fit,site(x+.382,-2.04+s*.341,.059),site(x+.868,-2.04,.059),.128,.019,e.white)
    for a,b,n in (((267.01,-954.218),(278.682,-946.817),68),
                  ((290.866,-955.275),(298.647,-949.884),56),
                  ((295.283,-963.105),(303.857,-957.924),74)):
        for k in range(n):
            x,y = Vector(a).lerp(Vector(b),rng.random())
            x,y = x+rng.uniform(-.279,.376),y+rng.uniform(-.427,.413)
            p = Vector((x,y,e.ground(x,y)))
            if k%3:
                plant.crown(p,(.134,.138,.082),stone,rng,1)
            for j in range(19):
                T = Matrix.Rotation(k+j*2.399,3,'Z')
                top = p+T@Vector((.134,.0,rng.uniform(.193,.518)))
                end = p+T@Vector((.251,.0,rng.uniform(.136,.411)))
                w = T@Vector((.0,.013,.0))
                plant.add((p-w,p+w,top+w,top-w,end),[(0,1,2,3),(2,4,3)],grass if j%5 else sage)
    return e.finish((
        (VIEWS[0],283.412,-959.887,(279.716,-966.372,100.524),18.475),
        (VIEWS[1],264.864,-962.641,(282.799,-965.362,99.402),23.163)))

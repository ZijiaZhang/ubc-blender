"""The Knoll and Roots on the Roof. Build after UniversityStudies_Nest.

Garden-frame dimensions in metres. The campus TIN supplies the walkable
lawn and the original Nest mass supplies the load-bearing roof. The crop
and bed layout is an estimate for summer. Pending user testing.
"""
from math import cos, pi, sin, tau
import bpy
import numpy as np
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_SouthernRoots import SCANS as EARTH
from Mall_North import _mesh
from Maquette import Form
from UniversityStudies_Nest import SCANS as NEST


MODULE = "KnollGarden"
VIEWS = ("RoofPlots","KnollTerrace")
SCANS = {**NEST,**EARTH}
ROOF = 103.
UP = Vector((0.,0.,1.))
FIR = "Nest | Fir"
CEDAR = "Garden | Cedar"
SOIL = "Garden | Earth"
CAST = "Nest | Precast"
TOE = "Nest | Weathered"
ZINC = "Garden | Pewter"
STEEL = "Garden | Aluminium"
PIPE = "Nest | Neoprene"
SALAD = ((.054,.125,.039),(.11,.176,.054),(.165,.231,.068),(.12,.049,.034))
BRASSICA = ((.063,.134,.079),(.092,.167,.117),(.088,.165,.11),(.058,.09,.07))
SQUASH = ((.038,.117,.026),(.071,.162,.053),(.054,.122,.052),(.107,.155,.047))
HERBS = ((.084,.143,.031),(.058,.091,.043),(.12,.176,.083),(.073,.117,.062))
BEANS = ((.068,.168,.059),(.08,.145,.033),(.093,.197,.055))


def radial(a):
    return Vector((cos(a),sin(a),0.))


def stalk(g,a,b,diameter,colour):
    d = b-a
    r = d.to_track_quat('Z','Y').to_matrix()
    g.part([q+r@radial(tau*i/3)*h for q,h in ((a,.55*diameter),(b,.36*diameter))
            for i in range(3)],[(0,1,3),(1,4,3),(1,2,4),(2,5,4),(2,0,5),(0,3,5)],
           colour,[.42,.62,.45,.91,1.03,.73])


def leaf(g,p,d,rise,length,width,colour):
    """A lifted, curled leaf with a narrow midrib and rolled edges."""
    rng = g.rng
    across = UP.cross(d)+UP*rng.uniform(-.37,.37)
    base = p+d*(.28*length)+UP*rise*.63
    mid = p+d*(.64*length)+UP*(rise*.93+.17*length)
    tip = p+d*length+UP*rise+across*rng.uniform(-.19,.19)*width
    w = width*.5
    lower = base+UP*(.27*w)
    upper = mid+UP*(.235*w)
    points = [p,lower-across*(w*.64),base,lower+across*(w*.73),
              upper-across*w,mid,upper+across*w,tip]
    f = [(0,1,2),(0,2,3),(1,4,2),(2,4,5),(2,5,3),(3,5,6),(4,7,5),(5,7,6)]
    light = rng.uniform(.73,1.24)
    g.part(points,f,colour,[light*k for k in (.42,.75,.61,.86,.98,.85,1.12,1.08)])
    g.leaves += 1


def rosette(g,p,kind):
    rng = g.rng
    span,ht,palette,count = ((.167,.157,SALAD,9),(.209,.294,BRASSICA,11),
                             (.313,.289,SQUASH,8))[kind]
    h = rng.uniform(.78,1.19)
    angle = rng.uniform(0,tau)
    colour = rng.choice(palette)
    for j in range(count):
        angle += 2.4+rng.uniform(-.28,.28)
        d = radial(angle)
        relative = j/count
        radius = h*span*(1.2-.68*relative)*rng.uniform(.88,1.15)
        rise = h*ht*(.35+.65*relative)*rng.uniform(.91,1.09)
        shoot = p+d*.22*radius+UP*.51*rise
        stalk(g,p,shoot,.009,(.186,.237,.088))
        leaf(g,shoot,d,rise*.49,radius*.78,radius*rng.uniform(.47,.80),
             colour if j<.81*count else rng.choice(palette[:3]))
    g.shoots += 1


def nasturtium(g,p):
    """Small radial shields and warm flowers over a trailing shoot."""
    r = g.rng
    angle = r.uniform(0,tau)
    for j in range(6):
        angle += 2.4+r.uniform(-.18,.18)
        direction = radial(angle)
        centre = p+direction*r.uniform(.069,.179)+UP*r.uniform(.154,.294)
        stalk(g,p,centre,.004,(.163,.18,.036))
        if j<4:
            width = r.uniform(.033,.068)
            rim = [centre+(radial(tau*i/9)+UP*(.29*cos(tau*i/9-angle)+r.uniform(.08,.29)))*width
                   for i in range(9)]
            g.part([centre]+rim,[(0,i+1,1+(i+1)%9) for i in range(9)],
                   r.choice(HERBS),[.6]+[r.uniform(.74,1.14) for i in range(9)])
            g.leaves += 1
        else:
            hue = r.choice(((.67,.113,.009),(.82,.318,.012),(.58,.043,.008)))
            for i in range(5):
                d = radial(angle+tau*i/5)
                side = UP.cross(d)*.014
                mid = centre+d*.016+UP*.018
                g.part([centre,mid-side,mid+d*.013,mid+side],[(0,1,2),(0,2,3)],hue,
                       [.38,.93,1.12,.87])
    g.shoots += 1


def beds():
    # x, y, long side, 90-degree turn, crop. Breaks in both rows keep the
    # rooflight and service doors accessible along the central path.
    yield 182.725,-220.59,3.05,0,2
    yield 190.55,-220.59,3.81,0,3
    yield 195.48,-220.59,3.70,0,4
    yield 179.66,-222.88,3.12,0,0
    yield 183.36,-222.88,2.11,0,1
    for row,x in enumerate((178.67,181.31,193.10,195.72)):
        for j in range(3):
            y = -226.76-5.22*j if row<2 else -224.79-5.18*j
            crop = ((4,0,1),(2,3,4),(1,4,0),(3,2,1))[row][j]
            yield x,y,4.08,1,crop
    for row,y in enumerate((-241.62,-244.48)):
        for j in range(3):
            yield 182.39+5.04*j,y,3.86,0,((3,2,1),(0,4,2))[row][j]


def planter(key,x,y,length,turn,crop,wood,hardware,g,box):
    r = g.rng
    rotation = Matrix.Rotation(turn*pi/2,3,'Z')
    c = Vector((x,y,ROOF))
    p = lambda u,v,z:c+rotation@Vector((u,v,z))
    def plank(form,u,v,z,a,b,h,tag):
        form.box(p(u,v,z),(a,b,h),tag,rotation)
    width = 1.28
    a,b = length*.5,width*.5
    n = 4 if crop in (1,4) else 3
    height = n*.133+.054
    soil = height-.048
    box('Plot %02d'%key,p(0,0,height*.50),(length+.043,width+.043,height),rotation)
    plank(wood,0.,0.,.04,length-.041,width-.041,.068,PIPE)
    plank(wood,0.,0.,.5*soil+.028,length-.071,width-.071,soil-.056,SOIL)
    for j in range(n):
        z = .048+(j+.5)*.133
        for sign in (-1,1):
            plank(wood,0,sign*(b-.021),z,length,.042,.129,r.choice((CEDAR,CEDAR,FIR)))
            plank(wood,sign*(a-.021),0,z,.042,width-.085,.129,r.choice((CEDAR,FIR)))
    for sign in (-1,1):
        plank(wood,0,sign*(b-.021),height+.008,length+.029,.074,.026,CEDAR)
        plank(wood,sign*(a-.021),0,height+.008,.074,width-.118,.026,CEDAR)
        positions = (-a+.063,0.,a-.063) if length<3.3 else (-a+.063,-a*.33,a*.33,a-.063)
        for u in positions:
            plank(hardware,u,sign*(b+.007),.5*height,.064,.014,height-.016,ZINC)
            for z in (.093,height-.072):
                hardware.stem(p(u,sign*(b+.013),z),p(u,sign*(b+.024),z),
                              .009,.009,STEEL,6)
        # Drip laterals sit on the compost, looped back at the head.
        hardware.stem(p(-a+.113,sign*.22,soil+.007),p(a-.112,sign*.22,soil+.007),
                      .008,.008,PIPE,6)
    hardware.stem(p(-a+.113,-.27,soil+.007),p(-a+.113,.27,soil+.007),.011,.011,PIPE,7)
    # Short timber stakes and a faded, pale marker at the row end.
    plank(wood,-a+.18,b-.153,soil+.061,.024,.021,.28,FIR)
    plank(hardware,-a+.18,b-.139,soil+.178,.167,.013,.074,"Nest | Satin concrete")
    n = round((length-.25)/(.51 if crop==2 else .36))
    for k in range(n):
        for sign in (-1,1):
            u = (length-.28)*((k+.5+r.uniform(-.17,.17))/n-.5)
            v = sign*r.uniform(.198,.356)
            foot = p(u,v,soil-.009)
            if (crop==4 and sign==-1) or (k==n-1 and sign==1):
                nasturtium(g,foot)
            elif crop<=2:
                rosette(g,foot,crop)
            else:
                for _ in range(r.randint(3,6)):
                    g.shoot(foot,r.uniform(.191,.374),.127,r.choice(HERBS))
    if crop!=4:
        return
    # Uprights on the long edge carry the cane lattice and twining beans.
    for u in (-a+.173,.0,a-.173):
        plank(wood,u,.42,soil+.765,.037,.039,1.61,FIR)
    for z in (.36,.76,1.16,1.53):
        plank(wood,0,.398,soil+z,length-.241,.017,.026,CEDAR)
    for k in range(n):
        u = (length-.43)*((k+.5)/n-.5)
        hardware.stem(p(u,.392,soil),p(u,.392,soil+1.54),.003,.003,ZINC,4)
        start = p(u,.392,soil-.007)
        colour = r.choice(BEANS)
        h = r.uniform(.86,1.60)
        for j in range(12):
            angle = j*1.91+.47*k
            end = p(u+.035*cos(angle),.392+.035*sin(angle),soil+h*(j+1)/12)
            stalk(g,start,end,.005,colour)
            for i in range(2):
                d = radial(angle+i*2.81)
                leaf(g,end,d,r.uniform(-.079,.081),r.uniform(.111,.179),
                     r.uniform(.08,.133),colour)
            start=end
        g.shoots += 1


def arcs(hit,ledge,face):
    """Cast concrete inside the southern return, above the original hill.

    The slab follows the downslope, with a slight fall across the coping.
    Discrete units have open joints and a narrow cast chamfer to catch light.
    """
    count = 0
    for row,(start,end) in enumerate(((166.34,181.38),(167.17,180.41),(168.36,179.28))):
        units = round((end-start)/1.34)
        def section(x):
            y = -220.161+.0151*(x-163.7)**2+.592+row*1.51
            d = Vector((1.,.0302*(x-163.7),0.)).normalized()
            inward = UP.cross(d)
            centre = Vector((x,y,0.))
            front,back = centre-inward*.237,centre+inward*.237
            f = hit(front.x,front.y)[0]
            b = hit(back.x,back.y)[0]
            h = max(f+.244,b+.057)
            base = min(f,b)-.153
            def q(t,z):return centre+inward*t+UP*z
            return ([q(-.223,base),q(.223,base),q(.223,h-.078),q(-.223,h-.078)],
                    [q(-.237,h-.078),q(.237,h-.078),q(.237,h-.009),
                     q(.222,h+.007),q(-.222,h),q(-.237,h-.015)])
        for i in range(units):
            prev = None
            for j in range(5):
                x = start+(end-start)*(i+j/4)/units+(.006 if j==0 else -.006 if j==4 else 0.)
                current = section(x)
                for k,(form,tag) in enumerate(((face,TOE),(ledge,CAST))):
                    ring = current[k]
                    n = len(ring)
                    if j==0:
                        form.add(ring,[tuple(reversed(range(n)))],tag)
                    if prev:
                        # CCW in the y,z plane. Lateral faces point outward.
                        form.add(prev[k]+ring,[(a,(a+1)%n,n+(a+1)%n,n+a) for a in range(n)],tag)
                    if j==4:
                        form.add(ring,[tuple(range(n))],tag)
                prev=current
            count += 1
    return count


def hill(hit,g):
    """Short dry awns on the high side of the lawn and its mown margins."""
    rng = g.rng
    edge = ((166.,-219.97),(161.772,-220.112),(155.759,-218.782),(150.246,-216.042),
            (148.269,-215.344),(146.712,-212.394),(145.928,-209.152),(145.86,-206.926),
            (146.723,-201.467),(147.809,-197.403),(149.23,-193.511),(152.016,-189.116),
            (155.011,-186.118),(158.206,-183.882),(160.686,-182.50),(164.666,-181.089),
            (167.763,-180.459),(172.31,-180.395))
    for start,end in zip(edge,edge[1:]):
        a,b = Vector((*start,0)),Vector((*end,0))
        side = (b-a).normalized().cross(UP)
        for j in range(round((b-a).length*6.3)):
            p = a.lerp(b,rng.random())+side*rng.uniform(.117,.531)
            z,mat,nz = hit(p.x,p.y)
            if mat==5 and nz>.7:
                p.z=z-.009
                g.sedge(p,rng.uniform(.062,.129),rng.uniform(.12,.47))
    # Soft, broken clover stands on the drier crown. Keep the three ledges
    # and the perimeter paving clear of every tuft.
    for j in range(52):
        x,y = rng.uniform(152.,179.37),rng.uniform(-213.,-185.65)
        for _ in range(rng.randint(7,18)):
            p = Vector((x+rng.gauss(0,.43),y+rng.gauss(0,.32),0.))
            if p.y< -214.2 or p.x>180.:
                continue
            z,mat,nz = hit(p.x,p.y)
            if mat!=5 or nz<.74:
                continue
            p.z=z-.006
            g.sedge(p,rng.uniform(.066,.119),rng.uniform(.057,.27))
            for k in range(3):
                clover = p+UP*rng.uniform(.047,.077)+radial(k*tau/3)*.029
                stalk(g,p,clover,.002,(.085,.122,.029))
                for i in range(3):
                    direction = radial(i*tau/3+k*.86)
                    side = UP.cross(direction)*.013
                    mid = clover+direction*.016+UP*.007
                    g.part([clover,mid-side,mid+direction*.015,mid+side],
                           [(0,1,2),(0,2,3)],(.105,.166,.048),[.41,.93,1.17,.77])
                    g.leaves += 1
                if rng.random()<.15:
                    top = clover+UP*.037
                    stalk(g,p,top,.0023,(.09,.14,.039))
                    rim = [top+radial(i*tau/6)*.012 for i in range(6)]
                    g.part([top+UP*.012]+rim,[(0,i+1,(i+1)%6+1) for i in range(6)],
                           (.61,.567,.446),[1.19,.91,.88,.71,.94,.86,.78])


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    site = Grade(scene)
    def hit(x,y):
        return site.hit(*(world@Vector((x,y,0))).xy)
    col = group(scene,"138 | University Commons · Roots on the Roof and the Knoll",MODULE)
    col["source"] = "UBCV landscape_soft 3582, 2729. NEST 103 m roof. UCOM08. Roots on the Roof."
    stats = dict(cameras=list(VIEWS),roof_m=ROOF,plots=0,trellises=0,planting={})
    for tag in (FIR,CEDAR,SOIL,CAST,TOE,ZINC,STEEL,PIPE,"Nest | Satin concrete"):
        gm.materials[tag]=bpy.data.materials[tag]
        gm.meters[tag]=1.34 if tag in (FIR,CEDAR) else 2.418
    def box(name,p,dims,rot=None):
        ob = bpy.data.objects.new('Knoll | '+name,None)
        col.objects.link(ob)
        ob.parent=frame
        ob.location=p
        if rot is not None:
            ob.rotation_euler=rot.to_euler()
        ob.empty_display_size=.034
        ob["collider"]="box"
        ob["size_m"]=list(dims)
    def put(name,f,solid=False):
        ob=gm.asset(col,"Knoll | "+name,f,0.,np.mean(f.v,axis=0))
        ob.parent=frame
        if solid:
            ob["collider"]="mesh"
    def planting(name,g,oid):
        if not g.faces:
            return
        ob=_mesh(col,frame,"Knoll",np.asarray(g.points),np.asarray(g.faces,"i"),
                 "Wells | Summer foliage",{"Patina":np.asarray(g.color)})
        ob.name=ob.data.name="Knoll | "+name
        ob["ground_source"]="UBCV landscape_soft "+str(oid)
        stats["planting"][name]=dict(shoots=g.shoots,leaves=g.leaves,blades=g.blades,
                                     triangles=len(g.faces))
    # The visible parapets and long rooflight are in NestMall.
    box("Rooflight",(186.46,-229.604,103.46),(1.85,16.229,.92))
    box("Parapet west",(176.306,-232.632,103.511),(.265,28.566,1.022))
    box("Parapet south",(187.142,-246.827,103.511),(21.667,.248,1.022))
    box("Parapet return",(179.585,-218.739,103.511),(6.255,.216,1.022))
    wood,hardware = Form(),Form()
    groups = [Understory(358200+i) for i in range(4)]
    for i,(x,y,length,turn,crop) in enumerate(beds(),1):
        index=0 if i<=5 else 1 if i<=11 else 2 if i<=17 else 3
        planter(i,x,y,length,turn,crop,wood,hardware,groups[index],box)
        stats["plots"] += 1
        stats["trellises"] += int(crop==4)
    put("Weathered cedar plots",wood)
    put("Drip irrigation and galvanized straps",hardware)
    for label,g in zip(("North","West","East","South"),groups):
        planting(label+" kitchen garden",g,3582)
    ledge,face = Form(),Form()
    stats["concrete_units"] = arcs(hit,ledge,face)
    put("Knoll coping",ledge,True)
    put("South retaining risers",face,True)
    g=Understory(2729)
    hill(hit,g)
    planting("Windblown clover and grass",g,2729)
    camera(col,VIEWS[0],(184.14,-239.08,ROOF+1.648),(180.68,-233.7,103.82),21.3).parent=frame
    camera(col,VIEWS[1],(166.89,-223.98,hit(166.89,-223.98)[0]+1.647),
           (172.64,-216.78,hit(172.64,-216.78)[0]+.84),22.61).parent=frame
    stats["colliders"]=sum("collider" in o for o in col.objects)
    bpy.context.view_layer.update()
    return stats

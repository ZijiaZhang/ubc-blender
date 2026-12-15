"""University Commons from the Alumni Centre to the north end of the Knoll.

Coordinates are Garden metres. Sources and assumptions are in
Documentation/Research/StreetStudies_Knoll.md.
"""
from functools import lru_cache
from math import atan2, cos, pi, sin, tau
from random import Random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import Garden_Materials as gm
from Campus_Access import Grade, camera, group
from Maquette import Form
from StreetStudies_Commons import SCANS as SOUTH

MODULE = 'CommonsNorth'
VIEWS = ['KnollWalk', 'CommonsCourt', 'CommonsAbove']
PIVOT = (134., -198., 86.)
SHADES = ((.425, .411, .389), (.255, .241, .228), (.122, .12, .121))
SCANS = dict(SOUTH)
for i, tint in enumerate(SHADES):
    SCANS['Knoll | Fir grey '+str(i)] = ('Architecture/gravel_concrete_02_base.jpg', list(tint))


def douglas_fir():
    """Local paving tone selector for a 100 m projected fir.

    Branches are drawn geometrically in Garden metres. Each distance query
    selects an individual cast stone. No texture or external image is used.
    """
    rng = Random(20180613)
    grid = .0625
    west, south = 119., -250.
    density = np.zeros((1640, 480), dtype='f')

    def stroke(a, b, r0, r1, dark):
        x, y = a
        u, v = b
        R = max(r0, r1) + grid
        i = max(0, int((min(x, u)-R-west)/grid))
        j = max(0, int((min(y, v)-R-south)/grid))
        I = min(density.shape[1], int((max(x, u)+R-west)/grid)+1)
        J = min(density.shape[0], int((max(y, v)+R-south)/grid)+1)
        if I <= i or J <= j:
            return
        X = (np.arange(i, I)*grid + west - x)[None, :]
        Y = (np.arange(j, J)*grid + south - y)[:, None]
        dx, dy = u-x, v-y
        t = np.clip((X*dx + Y*dy) / max(.0001, dx*dx + dy*dy), 0., 1.)
        d = np.hypot(X-t*dx, Y-t*dy) / (r0 + (r1-r0)*t)
        values = density[j:J, i:I]
        np.maximum(values, np.where(d<1., dark*(1.-.48*d*d), 0.), out=values)

    def centre(s):
        return 132.62+.0325*s+.127*sin(s*.197)+.101*cos(.413*s), -249.+s

    def width(s):
        return 1.287*(1.-s/100.)**.68+.086+.526*max(0., 1.-s/6.)

    for i in range(100):
        stroke(centre(i), centre(i+1), width(i), width(i+1), 1.24)
    for side in (-1, 1):
        # Preserve the open bole and a few short broken low branches.
        for s in (4.19, 10.68, 14.91, 21.02):
            x, y = centre(s+rng.uniform(-1.4, .84))
            stroke((x, y), (x+side*(width(s)+rng.uniform(.32, 1.085)), y+.472), .35, .13, .95)
        s = 22.+rng.uniform(0., 2.5)
        while s < 99.:
            x, y = centre(s)
            radial = min(1., .37+(s-22.)*.087, ((100.-s)/49.)**.74)
            span = 11.73*radial*rng.uniform(.47, 1.024)
            rise = span*rng.uniform(-.26, .309)+.29
            sag = rng.uniform(-.973, .196)*radial
            def limb(t):
                return x+side*span*t, y+rise*t+sag*sin(t*pi)
            last = (x, y)
            for j in range(1, 9):
                t = j/8.
                u, v = limb(t)
                p = (u, v+rng.uniform(-.166, .137))
                stroke(last, p, .314-.173*t, .286-.176*t, 1.013)
                last = p
                if j < 3 or rng.random()<.19:
                    continue
                for direction in (-1, 1):
                    if rng.random()<.198:
                        continue
                    w = .36+1.477*radial
                    length = rng.uniform(.273, .974)*w
                    dx = side*length*(1.23-t)
                    dy = direction*length*rng.uniform(.48, 1.049)
                    tone = rng.uniform(.584, .966)
                    stroke(p, (u+dx, v+dy), .242, .121, tone)
                    for k in range(2, 6):
                        f = k/5.
                        q = (u+f*dx, v+f*dy)
                        tip = (q[0]+rng.uniform(.21, .612)*side, q[1]+rng.uniform(-.246, .482))
                        stroke(q, tip, rng.uniform(.152, .34), .089, tone*rng.uniform(.622, 1.132))
            s += rng.uniform(.936, 2.972)*(1.17-.412*s/100.)

    def paving(x, y, grain):
        ix, iy = round((x-west)/grid), round((y-south)/grid)
        if ix<0 or iy<0 or ix>=density.shape[1] or iy>=density.shape[0]:
            return -1
        d = float(density[iy, ix])
        if d<=0.:
            return -1
        d += .413*(grain-.5)
        return -1 if d<.193 else 0 if d<.543 else 1 if d<.817 else 2
    return paving


def build(scene):
    col = group(scene, '138 | University Commons · The Knoll', MODULE)
    col['reference'] = 'UBCV 692, 850, 2657, 2659, 2679, 2726, 2729, 2735. L03.00, UCOM08.'
    frame = scene.objects['EPSG 32610 · Garden frame']
    matrix = frame.matrix_world.copy()
    tin = Grade(scene)
    rng = Random(2729)
    stats = dict(cameras=VIEWS, units=0, area_m2=0., shades=[0,0,0], drain_m=0.,
                 arc_blocks=0, timber_boards=0, tables=0, chairs=0, masts=[])

    @lru_cache(maxsize=32000)
    def hit(x,y):
        return tin.hit(*(matrix@Vector((x,y,0))).xy)

    def z(x,y):
        return hit(x,y)[0]

    def use(k,w=1.):
        gm.materials[k] = bpy.data.materials[k]
        gm.meters[k] = w
        return k

    def paint(name,rgb,rough=.42,metal=.138):
        k = 'Knoll | '+name
        gm.basic(k,rgb,rough,metal,k)
        return k

    def asset(name,form,edge=0.):
        ob = gm.asset(col,'Knoll | '+name,form,edge,PIVOT)
        ob.parent = frame
        if edge:
            ob.modifiers[0].segments = 1
        return ob

    def block(name,centre,size,theta=0.):
        ob = bpy.data.objects.new('Knoll | '+name,None)
        ob.parent = frame
        col.objects.link(ob)
        ob.location = centre
        ob.rotation_euler.z = theta
        ob.empty_display_size = .044
        ob['collider'] = 'box'
        ob['size_m'] = size

    buff = [use('Commons | Buff '+str(i),1.81+i*.082) for i in range(4)]
    grey = [use('Southern | Aggregate '+str(i),1.63+.043*i) for i in range(5)]
    shadow = []
    for i,tint in enumerate(SHADES):
        mat = bpy.data.materials['Garden | Grit'].copy()
        mat.name = 'Knoll | Fir grey '+str(i)
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and
                    n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*tint,1.)
        shadow.append(use(mat.name,1.822+i*.091))
    zinc = use('Science | Galvanized tube')
    graphite = use('Street | Graphite')
    iron = use('Science | Iron')
    joint = use('Garden | Joint')
    alloy = use('Garden | Aluminium')
    slab = use('Garden | Coping',1.82)
    pale = use('Science | Pale aggregate',1.787)
    silver = use('Science | Silvered slat',2.35)
    wood = use('Science | Aged seat',1.98)
    cedar = use('Piper | Bleached cedar',2.35)
    opal = use('Southern | Opal globe')
    black = use('Garden | Carbon')
    amber = paint('Sun yellow',(.947,.594,.036))
    ochre = paint('Faded yellow',(.884,.559,.047),.49)
    edge_yellow = paint('Folded edge',(.616,.342,.019),.39)

    # Extend the v021 paving, preserving every soft landscape island, the
    # driveway and the dedicated markings and surface of basketball court 850.
    shadow_index = douglas_fir()
    south,north = -251.5,-142.8
    slots = (121.583,139.91,157.88)
    edges = [(101.5,105.462),(105.462,slots[0]-.087),
             (slots[0]+.087,slots[1]-.087),(slots[1]+.087,slots[2]-.087),
             (slots[2]+.087,166.)]
    for lane,(x0,x1) in enumerate(edges):
        surface = Form()
        pitch = .253 if lane==0 else .163 if lane in (1,4) else .132
        rows = round((north-south)/pitch)
        for i in range(rows):
            y = south+(north-south)*i/rows
            v = south+(north-south)*(i+1)/rows
            cy = .5*(y+v)
            x = x0
            while x < x1-.001:
                spacing = (.493 if lane in (1,4) else .329) if lane else rng.choice((.333,.409,.604,.607,.753))
                if i%2 and x==x0:
                    spacing *= .507
                b = min(x+spacing,x1)
                if x1-b<.131:
                    b = x1
                cx = .5*(x+b)
                c,kind,nz = hit(cx,cy)
                if kind==17 and nz>.945:
                    face = ((x+.0023,y+.0023),(b-.0023,y+.0023),
                            (b-.0023,v-.0023),(x+.0023,v-.0023))
                    levels = [hit(u,w) for u,w in face]
                    if (all(k==17 and g>.945 for _,k,g in levels) and
                            abs(.25*sum(h for h,_,_ in levels)-c)<.0075):
                        grain = rng.random()
                        tone = grain+.069*cos(3.22*cy+.642*cx)+.052*sin(1.011*cx-.718*cy)
                        shade = shadow_index(cx,cy,grain)
                        if shade>=0:
                            key = shadow[shade]
                            stats['shades'][shade] += 1
                        elif lane==0:
                            key = grey[0 if tone<.25 else 1 if tone<.687 else 2 if tone<.932 else 3 if tone<1.013 else 4]
                        elif cx<116.81 and (cy< -215.8 or cy> -155.):
                            key = grey[0 if tone<.57 else 1 if tone<.94 else 2]
                        else:
                            key = buff[0 if tone<.385 else 1 if tone<.869 else 2 if tone<1.006 else 3]
                        level = rng.uniform(.0107,.0127)
                        top = [(u,w,h[0]+level) for (u,w),h in zip(face,levels)]
                        surface.add(top,[(0,1,2,3)],key)
                        stats['units'] += 1
                        stats['area_m2'] += (b-x)*(v-y)
                x = b
        asset('Walk and fir paving '+str(lane+1),surface)
    stats['area_m2'] = round(stats['area_m2'],3)

    # Dark recessed trench with precast shoulders, galvanized lips and bars.
    # Leave the third run open at the return of the raised lawn.
    drain = Form()
    for slot in slots:
        n = round((north-south)/.936)
        for j in range(n):
            a,b = south+(north-south)*j/n, south+(north-south)*(j+1)/n
            if any(hit(x,y)[1]!=17 for x in (slot-.087,slot+.087)
                   for y in (a,(a+b)*.5,b)):
                continue
            for l,r,t,k in ((-.083,-.039,.015,slab),(.039,.083,.015,slab),
                            (-.039,.039,.007,black),(-.038,-.031,.016,zinc),(.031,.038,.016,zinc)):
                drain.add([(x,y,z(x,y)+t) for x,y in
                           ((slot+l,a+.002),(slot+r,a+.002),(slot+r,b-.002),(slot+l,b-.002))],
                          [(0,1,2,3)],k)
            for i in range(18):
                y = a+(i+.5)*(b-a)/18
                h = z(slot,y)+.014
                drain.add([(slot+u,y+v,h) for u,v in ((-.03,-.005),(.03,-.005),(.03,.005),(-.03,.005))],
                          [(0,1,2,3)],iron)
            stats['drain_m'] += b-a
    asset('Grated drains',drain)
    stats['drain_m'] = round(stats['drain_m'],3)

    # The two seating runs use the actual vertices of landscape_soft 2729.
    # Offsets point away from the grass. Each precast unit has a back-cut
    # underside. Vary the height along the surveyed arc to follow the TIN.
    nw = [(164.666,-181.089),(162.558,-181.806),(160.686,-182.5),(160.057,-182.878),
          (158.206,-183.882),(156.612,-184.904),(155.011,-186.118),(152.016,-189.116),
          (149.23,-193.511),(147.809,-197.403),(146.723,-201.467)]
    sw = [(150.246,-216.042),(152.007,-217.104),(153.849,-218.019),(155.759,-218.782),
          (157.725,-219.387),(159.733,-219.831),(161.772,-220.112),(163.826,-220.226),
          (165.883,-220.173)]
    stone,slats,fixings = Form(),Form(),Form()
    for line,timber in ((nw,False),(sw,True)):
        path = [Vector(p) for p in line]
        offsets = []
        for i,p in enumerate(path):
            a = (path[max(0,i-1)]-path[min(len(path)-1,i+1)]).normalized()
            offsets.append(Vector((-a.y,a.x)))
        for i,(a,b) in enumerate(zip(path,path[1:])):
            n = max(1,round((a-b).length/1.421))
            for j in range(n):
                t0,t1 = j/n,(j+1)/n
                A,B = a.lerp(b,t0),a.lerp(b,t1)
                u = offsets[i].lerp(offsets[i+1],t0)
                v = offsets[i].lerp(offsets[i+1],t1)
                axis = (B-A).normalized()
                angle = atan2(axis.y,axis.x)
                width = .72 if timber else 1.06
                A += axis*.005
                B -= axis*.005
                heights = [z(*(p+q*width))+.455 for p,q in ((A,u),(B,v))]
                def wedge(lo,hi,z0,z1,k):
                    # Winding follows the right side of the directed line.
                    points = [(*tuple(p+q*r),h+w) for w in (z0,z1)
                              for p,q,r,h in ((A,u,lo,heights[0]),(A,u,hi,heights[0]),
                                              (B,v,hi,heights[1]),(B,v,lo,heights[1]))]
                    stone.add(points,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                                      (2,3,7,6),(3,0,4,7)],k)
                top = -.076 if timber else 0.
                wedge(.047,width-.077,-.707,top-.159,pale)
                wedge(.058,width-.091,top-.159,top-.129,joint)
                wedge(.029,width,top-.129,top,slab if rng.random()<.777 else pale)
                mid = (A+B)*.5 + (u+v)*(.25*width)
                block('Knoll seating',(*mid,sum(heights)*.5-.281),
                      ((B-A).length+.008,width,.562),angle)
                stats['arc_blocks'] += 1
                if timber:
                    count = max(4,round((B-A).length/.098))
                    for k in range(count):
                        f = (k+.5)/count
                        pt = A.lerp(B,f)
                        normal = u.lerp(v,f)
                        h = heights[0]*(1.-f)+heights[1]*f
                        rot = Matrix.Rotation(angle,3,'Z')
                        seat = pt+.376*normal
                        key = rng.choice((wood,wood,wood,cedar,silver))
                        slats.box((*seat,h-.034),((B-A).length/count-.008,.668,.068),key,rot)
                        stats['timber_boards'] += 1
                        for d in (.109,.637):
                            xy = pt+normal*d
                            fixings.stem((*xy,h-.003),(*xy,h+.002),.0045,.0045,zinc,6)
                else:
                    for d in (.079,.918):
                        pt = A.lerp(B,d)+u.lerp(v,d)*(width-.08)
                        h = heights[0]*(1.-d)+heights[1]*d
                        fixings.box((*pt,h+.005),(.019,.143,.009),zinc,Matrix.Rotation(angle,3,'Z'))
    asset('Segmented precast arc',stone,.0037)
    asset('Curved south seat',slats,.0029)
    asset('Recessed pins and clips',fixings)

    # Movable yellow cafe furniture. Keep the stair approach, drain and
    # principal east-west routes clear. Each folding chair has two scissor
    # frames, independent feet and curved, separated back slats.
    legs,seats,tops = Form(),Form(),Form()
    for x,y,angles in ((161.32,-174.115,(.51,3.16,4.97)),(163.467,-172.029,(.06,2.531)),
                       (161.284,-168.726,(.831,2.612,4.51)),(162.934,-165.508,(.268,2.853,4.802)),
                       (160.31,-163.511,(1.662,4.331)),(161.128,-158.411,(1.2,3.473,5.406)),
                       (163.325,-150.876,(.596,2.421,5.284))):
        h = z(x,y)+.012
        amber_key = amber if rng.random()<.68 else ochre
        for a,b,r1,r2,key in ((.001,.028,.282,.271,edge_yellow),(.028,.051,.257,.061,amber_key),
                              (.051,.68,.044,.044,amber_key),(.68,.707,.087,.224,edge_yellow),
                              (.707,.731,.366,.366,edge_yellow),(.731,.738,.366,.361,amber_key)):
            tops.stem((x,y,h+a),(x,y,h+b),r1,r2,key,32 if r2>.2 else 16)
        block('Cafe table',(x,y,h+.369),(.62,.62,.738))
        stats['tables'] += 1
        for a in angles:
            radius = rng.uniform(.721,.913)
            u,v = x+radius*cos(a),y+radius*sin(a)
            H = z(u,v)+.012
            alpha = a-pi*.5+rng.uniform(-.158,.187)
            rot = Matrix.Rotation(alpha,3,'Z')
            def p(l,m,w):
                return Vector((u,v,H))+rot@Vector((l,m,w))
            key = amber if rng.random()<.75 else ochre
            for s in (-1,1):
                for m in (-.18,.18):
                    foot = p(s*.188,m,0.)
                    foot.z = z(foot.x,foot.y)+.012
                    legs.stem(foot,foot+Vector((0,0,.021)),.017,.015,graphite,7)
                    end = p(s*(.201 if m>0 else .178),-m,.437)
                    legs.stem(foot+Vector((0,0,.018)),end,.012,.012,key,7)
                legs.stem(p(s*.178,.18,.437),p(s*.178,.258,.854),.012,.012,key,8)
                legs.stem(p(s*.18,0.,.226),p(s*.206,0.,.226),.017,.017,zinc,8)
            for j in range(5):
                seats.box(p(0.,(j-2)*.081,.454),(.423,.071,.024),key,rot)
            for j in range(3):
                a0 = .677+j*.072
                for k in range(-2,3):
                    seats.box(p(k*.084,.222+.014*j-.0053*k*k,a0),(.0844,.022,.061),
                              key,rot@Matrix.Rotation(-.122*k,3,'Z')@Matrix.Rotation(-.172,3,'X'))
            block('Cafe chair',(u,v,H+.409),(.427,.453,.818),alpha)
            stats['chairs'] += 1
    asset('Cafe tables',tops)
    asset('Scissor frames and feet',legs)
    asset('Bent steel seats',seats,.0022)

    # High masts at the eastern edges of the two lawns framing the court.
    poles,lights = Form(),Form()
    for x,y,phase in ((115.5,-212.03,.612),(115.44,-155.094,2.94)):
        h = z(x,y)
        stats['masts'].append([x,y])
        for a,b,r,R,k in ((-.257,.089,.357,.357,slab),(.089,.147,.281,.281,iron),
                          (.147,.733,.218,.211,graphite),(.733,15.618,.211,.113,graphite),
                          (15.618,15.668,.119,.083,iron)):
            poles.stem((x,y,h+a),(x,y,h+b),r,R,k,20)
        for j in range(8):
            a = j*tau/8.
            u,v = x+.25*cos(a),y+.25*sin(a)
            poles.stem((u,v,h+.138),(u,v,h+.173),.017,.017,alloy,6)
        block('Court illumination',(x,y,h+7.81),(.413,.413,15.62))
        for j in range(6):
            a = phase+2.39996*j
            u,v = cos(a),sin(a)
            H = h+15.142-.635*j
            lights.stem((x,y,H),(x+u*.586,y+v*.586,H+.082),.057,.047,graphite,10)
            lights.stem((x,y,H-.132),(x,y,H+.132),.145,.145,iron,14)
            rot = Matrix.Rotation(a,3,'Z')@Matrix.Rotation(-.855+.045*j,3,'Y')
            p = Vector((x+u*.59,y+v*.59,H))
            lights.box(p,(.57,.495,.176),zinc,rot)
            lights.box(p+rot@Vector((0,0,-.088)),(.528,.461,.037),iron,rot)
            lights.box(p+rot@Vector((0,0,-.107)),(.465,.419,.007),opal,rot)
            for k in range(5):
                lights.box(p+rot@Vector((k*.091-.182,0,.099)),(.019,.448,.029),graphite,rot)
    asset('Court light masts',poles)
    asset('Projector banks',lights,.002)

    eye = (149.17,-178.11)
    target = (155.93,-184.916)
    camera(col,'KnollWalk',(*eye,z(*eye)+1.64),(*target,z(*target)+.338),24.1).parent = frame
    eye = (125.276,-203.443)
    target = (115.5,-212.03)
    camera(col,'CommonsCourt',(*eye,z(*eye)+1.64),(*target,z(*target)+2.257),23.4).parent = frame
    camera(col,'CommonsAbove',(70.92,-207.53,155.7),(132.85,-199.,85.757),24.3).parent = frame
    bpy.context.view_layer.update()
    stats['meshes'] = sum(ob.type=='MESH' for ob in col.objects)
    stats['colliders'] = sum('collider' in ob for ob in col.objects)
    return stats

"""Stadium Road, the south Greenway pergola and shared street fixtures."""
from functools import lru_cache
from math import atan2, ceil, cos, pi, sin
from random import Random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
from Maquette import Form
import Garden_Materials as gm
from StreetStudies_Lower import SCANS as LOWER

MODULE = 'StadiumDriveway'
VIEWS = ['StadiumGate','StadiumDrive']
PIVOT = (-68.,-1422.,87.)
SCANS = dict(LOWER)


class RoadDetail:
    """Small terrain-following assemblies shared with the next road studies."""
    def __init__(self,scene,col,pivot,prefix,seed):
        self.col,self.pivot,self.prefix = col,pivot,prefix
        self.frame = scene.objects['EPSG 32610 · Garden frame']
        self.rng = Random(seed)
        self.tin = Grade(scene)
        self.world = self.frame.matrix_world.copy()
        self.words = Form()
        self.letters_cache = {}
        self.lamps = []

    @lru_cache(maxsize=25000)
    def hit(self,x,y):
        return self.tin.hit(*(self.world@Vector((x,y,0))).xy)

    def z(self,x,y):
        return self.hit(x,y)[0]

    @staticmethod
    def use(k,w=1.):
        gm.materials[k] = bpy.data.materials[k]
        gm.meters[k] = w
        return k

    def put(self,name,f,edge=0.):
        ob = gm.asset(self.col,self.prefix+name,f,edge,self.pivot)
        ob.parent = self.frame
        if edge:
            ob.modifiers[0].segments = 1
        return ob

    def block(self,name,centre,size,angle=0.):
        ob = bpy.data.objects.new(self.prefix+name,None)
        self.col.objects.link(ob)
        ob.parent = self.frame
        ob.location = centre
        ob.empty_display_size = .043
        ob.rotation_euler.z = angle
        ob['collider'] = 'box'
        ob['size_m'] = size


    def letters(self,text,p,w,angle,k):
        if text not in self.letters_cache:
            font = bpy.data.curves.new('Sign type','FONT')
            font.body = text
            font.align_x = font.align_y = 'CENTER'
            font.extrude = .011
            font.resolution_u = 3
            ob = bpy.data.objects.new('Street type source',font)
            self.col.objects.link(ob)
            try:
                dg = bpy.context.evaluated_depsgraph_get()
                mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
                mesh.calc_loop_triangles()
                scale = 1./(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
                self.letters_cache[text] = ([v.co*scale for v in mesh.vertices],
                                            [tuple(f.vertices) for f in mesh.loop_triangles if f.area>1.e-8])
                bpy.data.meshes.remove(mesh)
            finally:
                bpy.data.objects.remove(ob,do_unlink=True)
                bpy.data.curves.remove(font)
        vs,faces = self.letters_cache[text]
        R = Matrix.Rotation(angle,3,'Z')@Matrix.Rotation(pi*.5,3,'X')
        self.words.add([Vector(p)+R@(v*w) for v in vs],faces,k)

    def globe(self,poles,globes,x,y):
        graphite = self.use('Street | Graphite')
        opal = self.use('Southern | Opal globe')
        h = self.z(x,y)
        self.lamps.append([x,y])
        for a,b,r,R in ((-.087,.057,.179,.169),(.057,.113,.15,.109),(.113,.708,.112,.084),
                        (.708,.746,.104,.098),(.746,3.689,.067,.045),(3.689,3.788,.071,.119)):
            poles.stem((x,y,h+a),(x,y,h+b),r,R,graphite,17)
        for j in range(11):
            a,b = -1.441+j*.262,-1.441+(j+1)*.262
            globes.stem((x,y,h+3.934+.184*sin(a)),(x,y,h+3.934+.184*sin(b)),
                         .184*cos(a),.184*cos(b),opal,17)
        poles.stem((x,y,h+3.922),(x,y,h+3.948),.197,.197,graphite,18)
        self.block('Walk lamp',(x,y,h+1.963),(.182,.182,3.926))

    def spans(self,points,pitch):
        for u,v in zip(points,points[1:]):
            a,b = Vector(u),Vector(v)
            n = max(1,ceil((b-a).length/pitch))
            for j in range(n):
                yield a.lerp(b,j/n),a.lerp(b,(j+1)/n)

    def strip(self,f,a,b,left,right,k,rise=.005,drop=0.,gap=0.):
        a,b = Vector(a),Vector(b)
        d = (b-a).normalized()
        n = Vector((-d.y,d.x))
        a,b = a+d*gap*.5,b-d*gap*.5
        xy = (a+n*right,b+n*right,b+n*left,a+n*left)
        pts = [(*p,self.z(*p)+rise) for p in xy]
        if drop:
            f.add([(x,y,z-drop) for x,y,z in pts]+pts,
                  [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
        else:
            f.add(pts,[(0,1,2,3)],k)

    def finish(self,views):
        if self.words.f:
            self.put('Street lettering',self.words)
        for name,eye,target,off,lens in views:
            camera(self.col,name,(*eye,self.z(*eye)+1.64),(*target,self.z(*target)+off),lens).parent=self.frame
        bpy.context.view_layer.update()
        return dict(cameras=[v[0] for v in views],lamps=self.lamps,
                    meshes=sum(ob.type=='MESH' for ob in self.col.objects),
                    colliders=sum('collider' in ob for ob in self.col.objects))


def build(scene):
    col = group(scene,'188 | Stadium Road · Greenway',MODULE)
    col['reference'] = 'UBCV hardscape 43,197,358,458. Routes 2954,2886,4756,5065,5422,5423,1384.'
    site = RoadDetail(scene,col,PIVOT,'Stadium Road | ',5422)
    use,z,rng,put,block = site.use,site.z,site.rng,site.put,site.block
    metal = use('Science | Galvanized tube')
    patch = use('Science | Patched concrete',1.56)
    iron = use('Science | Iron')
    graphite = use('Street | Graphite')
    tar = use('Thunderbird | Bitumen')
    tile = [use('Southern | Aggregate '+str(i),1.76+.037*i) for i in range(5)]
    red = use('Agricultural | Utility red')
    yellow = use('Agricultural | Ochre cap')
    amber = use('Bosque | Faded road stripe')
    white = use('Southern | Ivory enamel')
    worn = use('West crossing | Worn lines')
    navy = use('Southern | Porcelain blue')
    blue = use('Agricultural | Tower blue')
    bronze = use('Agricultural | Oxidised drain')

    # Reuse the central survey object and add the other three described
    # at this location by the bollard inventory.
    post = next((o for o in scene.objects if o.get('access_ref')==155),None)
    if post and not any(c.get('godot_module') for c in post.users_collection):
        col.objects.link(post)
    gate,stone,fix,growth = [Form() for _ in range(4)]
    wood = use('Garden | Cedar',2.18)
    silver = use('Science | Silvered slat')
    mat = use('Garden | Coping',1.44)
    moss = use('Thunderbird | Vine shadow')
    olive = use('Thunderbird | Vine sunlight')
    centres = (-70.906,-65.298)
    mid = sum(centres)*.5
    y = -1410.901
    lintel = z(mid,y)+2.751
    for x in centres:
        base = z(x,y)-.146
        rise = (lintel-base-.14)/14
        gate.box((x,y,(base+lintel)*.5),(.645,.645,lintel-base),tile[4])
        for i in range(14):
            h = base+(i+.5)*rise
            for s in (-1,1):
                for side in (0,1):
                    inset = .074 if (side+i)%2 else .0
                    width = .70-inset
                    split = rng.uniform(.31,.69)*width if inset else width
                    for start,end in ((0.,split),(split,width)):
                        if end<=start:
                            continue
                        u = (start+end-width)*.5
                        thickness = rng.uniform(.036,.041)
                        v = s*(.35-thickness*.5)
                        span = end-start-.009
                        pos = (x+v,y+u,h) if side else (x+u,y+v,h)
                        size = (thickness,span) if side else (span,thickness)
                        stone.box(pos,(*size,rise-.008),rng.choice([mat,mat,tile[1],tile[0],patch]))
        gate.box((x,y,lintel-.086),(.785,.785,.097),mat)
        gate.box((x,y,lintel-.023),(.727,.727,.044),tile[0])
        block('Ashlar pier',(x,y,(base+lintel)*.5),[.702,.702,lintel-base])
        for s in (-1,1):
            for q in (-1,1):
                fix.box((x+s*.141,y+q*.147,lintel+.143),(.042,.057,.29),iron)
                for h in (.074,.211):
                    fix.stem((x+s*.141,y+q*.17,lintel+h),
                             (x+s*.141,y+q*.194,lintel+h),.019,.019,metal,6)
    for side in (-1,1):
        gate.box((mid,y+side*.222,lintel+.152),(7.117,.153,.301),silver)
        gate.box((mid,y+side*.207,lintel+.554),(7.236,.079,.115),wood)
    for i in range(13):
        x = mid+(i-6)*.538
        gate.box((x,y,lintel+.393),(.127,1.632,.186),silver)
        for side in (-1,1):
            fix.box((x,y+side*.816,lintel+.392),(.114,.006,.175),wood)
        if 3<i<11:
            continue
        for _ in range(rng.randrange(4,9)):
            a = Vector((x+rng.uniform(-.194,.194),y+rng.uniform(-.69,.69),lintel+.592))
            b = a+Vector((rng.uniform(-.211,.211),rng.uniform(-.39,.39),rng.uniform(-.481,.1)))
            growth.stem(a,b,.006,.003,wood,5)
            for j in range(10):
                p = a.lerp(b,j/10)
                d = Vector((rng.uniform(-.063,.063),rng.uniform(-.081,.081),rng.uniform(-.035,.025)))
                w = Vector((-d.y,d.x,.025))*.54
                growth.add([p,p+d*.42+w,p+d,p+d*.43-w,p+d*.44+Vector((0,0,.011))],
                           [(4,1,0),(4,2,1),(4,3,2),(4,0,3)],rng.choice([moss,olive]))
    put('Park trellis and caps',gate,.005)
    put('Ashlar running bond',stone,.002)
    put('Climbing vines',growth)
    for x in (-69.942,-66.786,-63.482):
        y = -1411.347
        H = z(x,y)
        for low,high,r,R,k in ((-.062,.047,.101,.103,graphite),(.047,.711,.065,.065,metal),
                               (.711,.747,.068,.068,iron),(.747,.782,.068,.048,metal)):
            fix.stem((x,y,H+low),(x,y,H+high),r,R,k,16)
        block('Gate bollard',(x,y,H+.37),[.132,.132,.83])
    put('Gate straps and side posts',fix)

    # Low returns along the south edges of planting beds 14240 and 8679.
    fence,plant = Form(),Form()
    for side,x in ((-1,-70.906),(1,-65.298)):
        top = z(x,y)+.479
        for j in range(5):
            w = .672
            X = x+side*(.362+w*(j+.5))
            for n in range(4):
                p = (X,-1410.955,top-.15*n-.082)
                fence.box(p,(w-.007,.384,.144),rng.choice((mat,tile[1],patch)))
            fence.box((X,-1410.955,top+.037),(w-.005,.477,.074),mat)
            for _ in range(27):
                r,t = X+rng.uniform(-.316,.316),rng.uniform(-1410.721,-1410.226)
                h = rng.uniform(.069,.291)
                plant.stem((r,t,top-.031),(r+.057,t-.072,top+h),.004,.002,moss,4)
                for n in range(4):
                    u = Vector((r+n*.012,t-n*.016,top+h*.245*n))
                    v = Vector((rng.uniform(-.113,.119),rng.uniform(-.078,.037),.057))
                    q = Vector((-v.y,v.x,.023))*.331
                    plant.add([u,u+v*.5+q,u+v,u+v*.5-q],[(0,2,1),(0,3,2)],rng.choice((moss,olive)))
                if rng.random()<.287:
                    plant.crown((r+.057,t-.072,top+h),(.042,.039,.034),rng.choice((red,white)),rng,1)
        block('Planter wall',(x+side*2.042,-1410.955,top-.211),(3.362,.39,.56))
    put('Masonry wing walls',fence,.003)
    put('Greenway planting',plant)

    # The centre stripe follows the surveyed local road. Its colour fades
    # intermittently, with a clean break at the zebra crossing.
    road,curb,seals,walls = Form(),Form(),Form(),Form()
    alignment = ((-191.65,-1422.22),(-84.8,-1421.87),(-69.57,-1421.94))
    bend = ((-66.5,-1422.04),(-53.141,-1422.799),(-49.689,-1423.136),(-45.968,-1423.742),
            (-42.277,-1424.711),(-23.671,-1432.664),(-19.135,-1434.212),(-14.248,-1435.569),
            (-9.623,-1436.029),(-4.271,-1436.357),(29.503,-1435.544),(36.369,-1434.512),
            (41.33,-1433.361),(45.894,-1431.297),(57.721,-1425.265),(61.035,-1424.167),
            (66.016,-1423.082),(70.461,-1422.367),(78.438,-1421.97),(97.,-1421.48))
    for path in (alignment,bend):
        for a,b in site.spans(path,.277):
            if rng.random()<.009:
                continue
            site.strip(road,a,b,rng.uniform(.022,.047),-.044,amber if rng.random()<.895 else yellow,.008)
    for i in range(6):
        Y = -1424.959+i*1.192
        for a,b in site.spans(((-69.298,Y),(-66.726,Y)),.158):
            site.strip(road,a,b,rng.uniform(.222,.271),-.257,rng.choice((worn,worn,white)),.009)
    for a,b in site.spans(((-76.828,-1428.68),(-70.826,-1428.68)),.347):
        site.strip(road,a,b,.203,-.201,worn,.009)
    for x,d in ((-75.348,-1),(-72.44,1)):
        pts = [(x,-1436.33),(x,-1433.9),(x+.104*d,-1433.676),(x+.691*d,-1433.676)]
        for a,b in site.spans(pts,.352):
            site.strip(road,a,b,.137,-.133,worn,.008)
        p = [(x+.628*d,-1434.255),(x+1.25*d,-1433.678),(x+.628*d,-1433.113)]
        road.add([(*q,z(*q)+.011) for q in p],[(0,1,2) if d>0 else (2,1,0)],worn)
    for X,Y,W in ((-181,-1421.95,3.7),(-133,-1421.88,3.6),(-79.016,-1422.,3.72),
                  (-71.81,-1422.,3.778),(-63.44,-1422.06,3.617),(-38.417,-1425.971,2.78),
                  (6.199,-1435.549,2.505),(37.7,-1433.633,2.6),(87.1,-1421.72,3.348)):
        p = Vector((X,Y-W))
        for j in range(36):
            q = Vector((p.x+rng.uniform(-.135,.132),Y-W+W*(j+1)/18))
            site.strip(seals,p,q,rng.uniform(.012,.028),-.021,tar,.005)
            if rng.random()<.12:
                r = q+Vector((rng.uniform(-.533,.479),.179))
                site.strip(seals,q,r,.011,-.012,tar,.004)
            p = q
    west = ((-194.15,-1425.873),(-85.056,-1425.938))
    east = ((-66.17,-1425.837),(-57.475,-1425.768),(-49.019,-1426.297),(-45.04,-1426.953),
            (-41.308,-1427.907),(-37.603,-1429.23),(-33.585,-1431.082),(-27.534,-1434.362),
            (-24.672,-1435.415),(-18.067,-1437.337),(-14.639,-1437.872),(-11.354,-1438.182),
            (-7.706,-1438.298),(26.211,-1438.16),(33.369,-1437.826),(38.564,-1436.639),
            (43.863,-1435.202),(47.516,-1433.657),(52.88,-1430.714),(60.408,-1427.411),
            (66.18,-1425.923),(71.107,-1425.195),(79.045,-1424.798),(84.97,-1425.311),(97.,-1425.66))
    for path in (west,east):
        for a,b in site.spans(path,1.624):
            site.strip(curb,a,b,.03,-.143,patch,.063,.128,.007)
            n = Vector((b.y-a.y,a.x-b.x)).normalized()
            site.strip(curb,a+n*.158,a+n*1.877,.004,-.004,tile[4],.004)
    # South planter follows the inside curve of the driveway. A separate
    # retaining wall rises behind the sidewalk through the low eastern bend.
    edge = ((-67.534,-1434.265),(-67.977,-1433.653),(-68.222,-1432.496),(-68.261,-1431.759),
            (-67.847,-1430.561),(-67.49,-1430.009),(-66.939,-1429.312),(-66.193,-1428.641),
            (-64.517,-1427.969),(-63.772,-1427.8),(-57.079,-1427.803))
    south = ((-45.453,-1428.934),(-38.978,-1430.574),(-34.336,-1432.754),(-26.678,-1436.613),
             (-23.073,-1437.933),(-19.785,-1438.765),(-15.483,-1439.546),(-11.136,-1439.998),
             (-7.036,-1440.118),(26.815,-1440.06),(29.041,-1439.996),(32.071,-1439.756),
             (34.621,-1439.417),(37.381,-1438.906),(42.576,-1437.521),(47.081,-1435.839))
    for path in (edge,south):
        for a,b in site.spans(path,.684):
            h = .43 if path is edge else .287+min(.206,(a.x+46)*.014,(48-a.x)*.014)
            for j in range(4):
                site.strip(walls,a,b,-.034,-.335,rng.choice((tile[4],mat) if path is edge else (tile[4],tar)),
                           h-.143*j,.138,.007)
            site.strip(walls,a,b,-.012,-.357,mat if path is edge else tile[4],h+.072,.071,.005)
        for a,b in site.spans(path,4.5):
            c = (a+b)*.5+Vector((b.y-a.y,a.x-b.x)).normalized()*.185
            block('Wall',(c.x,c.y,z(*c)+.196),((b-a).length,.323,.465),atan2(b.y-a.y,b.x-a.x))
    put('Back of sidewalk and corner planter',walls)
    put('Perimeter joint and curb',curb)
    put('Drive arrows, crossing, centre stripe',road)
    put('Bitumen seal',seals)

    metalwork,standards,globes,signs = Form(),Form(),Form(),Form()
    for x,y in ((-67.916,-1426.143),(-70.295,-1427.946)):
        for i in range(15):
            for j in range(6):
                u,v = x+(i-7)*.056,y+(j-2.5)*.056
                u,v = (u,v) if x>-70 else (x+v-y,y+u-x)
                h = z(u,v)
                metalwork.stem((u,v,h-.006),(u,v,h+.014),.017,.011,white,8)
    for x,y in ((-66.075,-1425.576),(77.95,-1424.551),(-89.322,-1425.681)):
        h = z(x,y)
        metalwork.box((x,y,h+.005),(.601,.373,.014),iron)
        for j in range(14):
            a = x+j*.041-.266
            metalwork.box((a,y,h+.016),(.019,.377,.012),bronze)
    for x,y in ((-164.17,-1428.32),(-137.46,-1428.38),(-110.8,-1428.3),(-83.137,-1417.398),
                (-73.9,-1417.36),(-62.37,-1417.458),(-43.79,-1429.846),(-18.3,-1439.797),
                (11.938,-1441.046),(39.16,-1439.221),(64.184,-1429.202),(87.106,-1428.089)):
        site.globe(standards,globes,x,y)
    for x,y in ((-81.218,-1417.133),(45.16,-1438.104)):
        h = z(x,y)
        for a,b,r,R,k in ((-.068,.215,.097,.094,iron),(.215,.719,.11,.112,red),
                          (.719,.768,.142,.141,red),(.768,.872,.135,.059,yellow),(.872,.916,.04,.04,yellow)):
            metalwork.stem((x,y,h+a),(x,y,h+b),r,R,k,17)
        for s in (-1,1):
            metalwork.stem((x+s*.077,y,h+.614),(x+s*.206,y,h+.614),.061,.067,red,12)
        block('Hydrant',(x,y,h+.459),(.414,.284,.918))
    x,y = -62.254,-1413.669
    h = z(x,y)
    signs.box((x,y,h+1.175),(.819,.166,2.35),navy)
    signs.box((x,y,h+.097),(.826,.177,.194),metal)
    signs.box((x,y,h+2.32),(.827,.179,.091),blue)
    signs.box((x,y-.082,h+1.001),(.721,.014,.837),patch)
    site.letters('STADIUM ROAD',(x,y-.087,h+2.016),.631,0.,white)
    def panel(X,Y,d=.092):
        return x+.00192*(X+60.),y-d,h+1.001+.00192*(Y+1430.)
    for ring in (((-193,-1316),(-211,-1313),(-232,-1325),(-226,-1337),(-189,-1340)),
                 ((-209,-1445),(-209,-1438),(-223,-1436),(-224,-1452)),
                 ((-102,-1381),(-102,-1363),(-113,-1363),(-113,-1381)),
                 ((96,-1241),(72,-1227),(66,-1241),(66,-1275),(96,-1275)),
                 ((71,-1405),(71,-1294),(4,-1297),(2,-1353),(-11,-1353),(-11,-1363),(4,-1363),(4,-1394),(-9,-1391),(-9,-1403)),
                 ((-60,-1551),(-69,-1495),(-101,-1508),(-94,-1544),(-101,-1583),(-69,-1595)),
                 ((-73,-1490),(-81,-1472),(-91,-1476),(-83,-1494))):
        signs.add([panel(*q) for q in ring],[tuple(range(len(ring)))],navy)
    for path in (alignment,bend,((-68,-1220),(-68,-1417)),((106,-1220),(106,-1620))):
        for a,b in zip(path,path[1:]):
            signs.stem(panel(*a,.099),panel(*b,.099),.005,.005,white,7)
    signs.stem(panel(x,y,.102),panel(x,y,.109),.015,.015,red,12)
    block('Directory',(x,y,h+1.175),(.82,.181,2.35))
    for x,y in ((-83.946,-1430.491),(-67.554,-1433.122)):
        h = z(x,y)
        signs.stem((x,y,h-.1),(x,y,h+2.1),.036,.034,metal,10)
        signs.box((x,y,h+1.817),(.581,.064,.711),navy)
        site.letters('P',(x,y+.035,h+1.86),.224,pi,white)
        block('Parking sign',(x,y,h+1.05),(.117,.117,2.1))
    x,y = 86.602,-1417.121
    h = z(x,y)
    signs.stem((x,y,h-.069),(x,y,h+2.36),.033,.029,metal,10)
    signs.box((x+.04,y,h+2.068),(.043,.474,.617),white)
    for word,w,a in (('MAXIMUM',.391,.226),('30',.347,-.015),('km/h',.181,-.245)):
        site.letters(word,(x+.064,y,h+2.068+a),w,pi*.5,tar)
    block('Speed sign',(x,y,h+1.15),(.09,.09,2.3))
    put('Warning pads, inlets and hydrants',metalwork)
    put('Lamp bases',standards)
    put('Lamp globes',globes)
    put('Greenway wall map and road signs',signs)
    return site.finish([
        ('StadiumGate',(-70.638,-1426.981),(-68.11,-1411.349),1.55,29.),
        ('StadiumDrive',(6.126,-1439.147),(42.159,-1434.559),1.17,24.)])

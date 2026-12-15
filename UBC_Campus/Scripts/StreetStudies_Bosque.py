"""East Mall at Agricultural Road and the north Nest terrace, in Garden metres."""
from functools import lru_cache
from math import atan2, cos, hypot, pi, sin, tau
from random import Random

import bpy
from mathutils import Matrix, Vector

import Garden_Materials as gm
from Campus_Access import camera, Grade, group
from Maquette import Form
from StreetStudies_Commons import SCANS as SOUTH

MODULE = 'BosqueWalk'
VIEWS = ['BosqueGate', 'BosqueLawn', 'BosquePath', 'PrideTerrace']
PIVOT = (142., -113., 86.)
SCANS = dict(SOUTH)

# West and north painted faces. Top down, as visible from University Commons.
PRIDE = (
    (.013,.009,.019), (.106,.047,.028), (.612,.019,.035),
    (.827,.181,.019), (.871,.548,.055), (.017,.256,.083),
    (.021,.092,.379), (.218,.026,.229), (.291,.588,.778),
    (.799,.465,.559), (.881,.858,.847), (.799,.465,.559), (.291,.588,.778))


def build(scene):
    col = group(scene,'148 | East Mall · Bosque and Pride terrace',MODULE)
    col['reference'] = 'UBCV 170, 692, 2737, 2761, 2766, 2798, 2804. UBC Studios and UBC News.'
    frame = scene.objects['EPSG 32610 · Garden frame']
    matrix = frame.matrix_world.copy()
    tin = Grade(scene)
    rng = Random(2761)
    stats = dict(cameras=VIEWS, paving=0, drain_m=0., benches_m=0., lamps=[],
                 picnic_tables=0, treads=0, painted_bands=len(PRIDE))

    @lru_cache(maxsize=26000)
    def hit(x,y):
        return tin.hit(*(matrix@Vector((x,y,0))).xy)

    def z(x,y):
        return hit(x,y)[0]

    def use(k,w=1.):
        gm.materials[k] = bpy.data.materials[k]
        gm.meters[k] = w
        return k

    def paint(name,rgb,rough=.448,metal=.091):
        k = 'Bosque | '+name
        gm.basic(k,rgb,rough,metal,k)
        return k

    def put(name,form,edge=0.):
        ob = gm.asset(col,'Bosque | '+name,form,edge,PIVOT)
        ob.parent = frame
        if edge:
            ob.modifiers[0].segments = 1
        return ob

    def solid(name,centre,size,rot=None):
        ob = bpy.data.objects.new('Bosque | '+name,None)
        ob.parent = frame
        col.objects.link(ob)
        ob.location = centre
        if rot is not None:
            ob.rotation_euler = rot.to_euler()
        ob.empty_display_size = .037
        ob['collider'] = 'box'
        ob['size_m'] = list(size)

    def platform(form,name,x0,x1,y0,y1,height,depth,key):
        centre = ((x0+x1)*.5,(y0+y1)*.5,height-depth*.5)
        size = (x1-x0,y1-y0,depth)
        form.box(centre,size,key)
        solid(name,centre,size)

    zinc = use('Science | Galvanized tube')
    iron = use('Science | Iron')
    graphite = use('Street | Graphite')
    alloy = use('Garden | Aluminium')
    black = use('Garden | Carbon')
    joint = use('Garden | Joint')
    slab = use('Garden | Coping',1.82)
    pale = use('Science | Pale aggregate',1.787)
    wood = use('Science | Aged seat',1.98)
    silver = use('Science | Silvered slat',2.35)
    cedar = use('Piper | Bleached cedar',2.35)
    navy = use('Southern | Porcelain blue')
    white = use('Southern | Ivory enamel')
    opal = use('Southern | Opal globe')
    buff = [use('Commons | Buff '+str(i),1.81+.082*i) for i in range(4)]
    grey = [use('Southern | Aggregate '+str(i),1.63+.043*i) for i in range(5)]
    yellow = paint('Golden road sign',(.893,.422,.009))
    red = paint('Red enamel',(.717,.013,.031))
    green = paint('Route green',(.064,.419,.098))
    dune = paint('Faded road stripe',(.506,.302,.049),.74,0.)
    bronze = paint('Drained iron',(.104,.066,.049),.611,.482)
    oxide = paint('Green chair coating',(.03,.086,.063),.482,.163)
    dull = paint('Smoked rail edge',(.117,.197,.206),.207,.442)

    # Three contemporary surface transitions replace the historic continuous
    # road shown in the old Google drive-through. Keep the five access posts
    # in their original survey layer. No hard surface crosses the tree islands.
    path,ashlar,drain,road = Form(),Form(),Form(),Form()
    def surface(f,x0,x1,y0,y1,key,kinds=(17,),gap=.0027):
        centre,kind,nz = hit((x0+x1)*.5,(y0+y1)*.5)
        if kind not in kinds or nz<.942:
            return
        corners = [(x0+gap,y0+gap),(x1-gap,y0+gap),(x1-gap,y1-gap),(x0+gap,y1-gap)]
        contact = [hit(*p) for p in corners]
        if any(k not in kinds or n<.942 for _,k,n in contact):
            return
        if abs(sum(q[0] for q in contact)*.25-centre)>.007:
            return
        offset = rng.uniform(.011,.013)
        f.add([(*p,q[0]+offset) for p,q in zip(corners,contact)],[(0,1,2,3)],key)
        stats['paving'] += 1

    for x0,x1,y0,y1,drive in ((105.38,116.677,-142.8,-104.45,False),
                               (116.677,122.823,-142.8,-95.752,True),
                               (109.53,116.677,-104.45,-95.752,True),
                               (171.948,179.466,-142.8,-118.1,False)):
        rows = round((y1-y0)/.127)
        for i in range(rows):
            a = y0+(y1-y0)*i/rows
            b = y0+(y1-y0)*(i+1)/rows
            x = x0
            while x<x1-.001:
                u = min(x+(.169 if i%2 and x==x0 else .337),x1)
                if x1-u<.133:
                    u = x1
                shade = rng.random()+.043*sin(.832*x-.42*a)
                key = (buff[0] if shade<.34 else buff[1] if shade<.75 else
                       buff[2] if shade<.901 else grey[3] if shade<.981 else grey[4])
                surface(path,x,u,a,b,key,(14,17) if drive else (17,))
                x = u
    # Diagonal concrete walk across the two grass islands. Each slab is
    # divided along its length to conform to the triangulated surface.
    low,high = 123.185,136.26
    line = lambda x: -135.914-(x-123.168)*.78015
    for i in range(11):
        a,b = low+(high-low)*i/11+.003,low+(high-low)*(i+1)/11-.003
        k = rng.choice((pale,pale,pale,slab))
        for j in range(12):
            def pt(x,t):
                y = max(-142.792,line(x)+.042)
                v = min(-130.58-(x-123.138)*.7872,-130.55)
                return x,y+(v-y)*t
            corners = (pt(a,j/12),pt(b,j/12),pt(b,(j+1)/12),pt(a,(j+1)/12))
            if all(hit(*p)[1]==17 for p in corners):
                ashlar.add([(*p,z(*p)+.009) for p in corners],[(0,1,2,3)],k)
    # Dark soldier course edged in pale concrete alongside the old north walk.
    for i in range(153):
        a,b = -93.36+i*.218,-93.36+(i+1)*.218
        for x0,x1,k in ((125.252,125.326,slab),(125.326,125.598,grey[3]),(125.598,125.669,slab)):
            surface(ashlar,x0,x1,a,b,k,gap=.0018)
    put('East Mall running bond',path)
    put('Concrete connection and path margins',ashlar)
    for i in range(51):
        a = -142.8+i*.913
        b = a+.913
        for x0,x1,w,k in ((122.825,122.859,.015,slab),(122.859,122.938,.008,black),
                          (122.938,122.971,.015,slab)):
            drain.add([(x,y,z(x,y)+w) for x,y in ((x0,a),(x1,a),(x1,b),(x0,b))],
                      [(0,1,2,3)],k)
        for j in range(5):
            x = 122.864+.017*j
            drain.add([(u,v,z(u,v)+.014) for u,v in ((x,a+.003),(x+.006,a+.003),
                       (x+.006,b-.003),(x,b-.003))],[(0,1,2,3)],zinc)
        stats['drain_m'] += .913
    put('Lawn channel',drain)
    # Approach to the concrete junction. Retain the original road where
    # the permeable brick field stops.
    for i in range(79):
        a = -80.261+i*.253
        b = a+.253
        x = 119.463-.004*(a+80.)
        r = .041+rng.uniform(-.007,.007)
        if rng.random()<.048:
            continue
        road.add([(u,v,z(u,v)+.006) for u,v in ((x-r,a),(x+r,a),(x+r,b),(x-r,b))],
                 [(0,1,2,3)],dune)
    for x in (115.98,122.929):
        for j in range(17):
            y = -81.173+(j+.5)*1.229
            h = z(x,y)
            road.box((x,y,h-.009),(.152,1.224,.172),slab if j%5 else pale)
    put('North curbs and worn line',road)

    # Lawn seat walls, including the L-shaped eastern return and the low
    # bench behind the connection cabinet. Clip widths follow the GIS lawn.
    cast,clips,cabinet = Form(),Form(),Form()
    for p,q,w in (((125.251,-142.446),(131.756,-142.446),.592),
                  ((138.139,-142.539),(171.963,-142.539),.534),
                  ((171.696,-142.272),(171.696,-127.711),.534)):
        a,b = Vector(p),Vector(q)
        v = b-a
        rot = Matrix.Rotation(atan2(v.y,v.x),3,'Z')
        count = round(v.length/2.24)
        for j in range(count):
            m = a+v*((j+.5)/count)
            h = z(*m)+.426
            size = (v.length/count-.005,w,.723)
            cast.box((*m,h-.3615),size,pale if j%4 else slab,rot)
            solid('Lawn wall',(*m,h-.289),(size[0],w,.578),rot)
            for s in (-.34,0.,.34):
                r = Vector((*m,h+.004))+rot@Vector((s*size[0],-.191,0))
                clips.box(r,(.015,.127,.009),zinc,rot)
            stats['benches_m'] += size[0]
    x,y = 124.195,-142.364
    h = z(x,y)+1.142
    platform(cast,'Service enclosure',123.137,125.251,-142.774,-141.954,h,1.284,pale)
    cabinet.box((x,y,h+.021),(2.136,.841,.043),slab)
    for dx,w in ((-.754,.438),(-.135,.731),(.634,.745)):
        cabinet.box((x+dx,y+.423,h-.544),(w,.035,.876),iron)
        cabinet.box((x+dx,y+.445,h-.544),(w-.045,.012,.826),graphite)
        cabinet.box((x+dx,y+.454,h-.206),(.098,.011,.034),alloy)
        cabinet.box((x+dx+.33*w,y+.46,h-.536),(.031,.021,.071),zinc)
    for dx in (-.632,.632):
        for j in range(10):
            def ring(t):
                return x+dx+.037*cos(t),y,h+.061+.037*sin(t)
            cabinet.stem(ring(j*tau/10),ring((j+1)*tau/10),.006,.006,iron,6)
    put('Jointed retaining seat',cast,.005)
    put('Seat clips',clips)
    put('Power enclosure doors',cabinet,.0018)

    # Portable picnic tables and the four-stream sorting station at the
    # southern end. Placements can change with University Commons events.
    tables,bins = Form(),Form()
    for x,y,theta in ((140.51,-145.187,.06),(144.22,-145.619,-.131),(148.217,-145.052,.056)):
        h = z(x,y)+.012
        R = Matrix.Rotation(theta,3,'Z')
        def pos(u,v,w):
            return Vector((x,y,h))+R@Vector((u,v,w))
        for j in range(-2,3):
            tables.box(pos(0,j*.152,.761),(2.047,.146,.055),wood if j%2 else cedar,R)
        for s in (-1,1):
            for j in range(2):
                tables.box(pos(0,s*(.641+j*.144),.443),(2.047,.137,.052),wood if j else silver,R)
            tables.box(pos(s*.667,0,.379),(.079,1.701,.089),iron,R)
            for d in (-1,1):
                foot = pos(s*.667,d*.631,0.)
                foot.z = z(foot.x,foot.y)+.013
                tables.stem(foot,pos(s*.667,d*.17,.747),.032,.032,zinc,10)
                tables.stem(pos(s*.667,d*.189,.701),pos(s*.667,d*.358,.701),.032,.032,zinc,9)
        solid('Picnic table',pos(0,0,.391),(2.047,1.681,.782),R)
        stats['picnic_tables'] += 1
    for i,key in enumerate((green,navy,navy,graphite)):
        x,y = 152.024+i*.601,-143.315
        h = z(x,y)+.013
        bins.box((x,y,h+.057),(.492,.472,.113),black)
        bins.box((x,y,h+.484),(.579,.549,.857),iron)
        bins.box((x,y,h+.873),(.588,.568,.141),key)
        bins.box((x,y-.29,h+.864),(.373,.016,.079),black)
        bins.box((x,y-.277,h+.633),(.231,.007,.153),key)
        bins.box((x,y-.281,h+.689),(.166,.004,.012),white)
        solid('Sort station',(x,y,h+.468),(.579,.559,.936))
    put('Picnic tables',tables,.0023)
    put('Sorting station',bins)

    # Campus lanterns and cycle restrictions photographed from East Mall.
    poles,plates,words = Form(),Form(),Form()
    for x,y,globe in ((123.752,-137.094,False),(123.73,-114.12,False),
                      (151.57,-111.607,True),(124.04,-95.017,False),
                      (124.332,-83.153,True),(141.448,-80.809,True)):
        H = z(x,y)
        stats['lamps'].append([x,y])
        for a,b,u,v,k in ((-.089,.017,.126,.124,zinc),(.017,.167,.091,.064,graphite),
                          (.167,3.92,.063,.045,graphite),(3.92,4.031,.068,.104,iron)):
            poles.stem((x,y,H+a),(x,y,H+b),u,v,k,16)
        if globe:
            for j in range(9):
                a,b = -1.495+2.99*j/9,-1.495+2.99*(j+1)/9
                poles.stem((x,y,H+4.17+.18*sin(a)),(x,y,H+4.17+.18*sin(b)),
                           .18*cos(a),.18*cos(b),opal,16)
            poles.stem((x,y,H+4.19),(x,y,H+4.206),.188,.188,graphite,16)
        else:
            for a,b,u,v,k in ((4.031,4.128,.102,.053,opal),(4.302,4.323,.324,.326,alloy),
                              (4.323,4.367,.326,.121,graphite),(4.367,4.409,.114,.086,iron)):
                poles.stem((x,y,H+a),(x,y,H+b),u,v,k,20)
            for j in range(3):
                u,v = x+.117*cos(j*tau/3),y+.117*sin(j*tau/3)
                poles.stem((u,v,H+3.986),(u,v,H+4.316),.009,.009,graphite,7)
        solid('Walk lamp',(x,y,H+1.974),(.126,.126,3.948))

    def label(text,centre,width,key):
        font = bpy.data.curves.new('Bosque letterforms','FONT')
        font.body = text
        font.align_x = font.align_y = 'CENTER'
        font.resolution_u = 3
        font.extrude = .011
        ob = bpy.data.objects.new('Letterform source',font)
        col.objects.link(ob)
        try:
            mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            scale = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
            R = Matrix.Rotation(pi,3,'Z')@Matrix.Rotation(pi*.5,3,'X')
            words.add([Vector(centre)+R@(v.co*scale) for v in mesh.vertices],
                      [tuple(f.vertices) for f in mesh.loop_triangles if f.area>1.e-8],key)
            bpy.data.meshes.remove(mesh)
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(font)
    for x,y in ((116.035,-105.152),(123.747,-105.893)):
        h = z(x,y)
        poles.stem((x,y,h-.174),(x,y,h+3.39),.027,.027,zinc,10)
        solid('Cycle restrictions',(x,y,h+1.682),(.073,.073,3.364))
        rot = Matrix.Rotation(pi*.25,3,'Y')
        plates.box((x,y+.041,h+2.02),(.443,.023,.443),yellow,rot)
        label('SLOW',(x,y+.056,h+2.078),.242,black)
        plates.box((x,y+.041,h+2.66),(.429,.023,.615),white)
        plates.stem((x,y+.052,h+2.774),(x,y+.057,h+2.774),.145,.145,red,28)
        plates.box((x,y+.059,h+2.774),(.248,.005,.044),white)
        for i,line in enumerate(('EMERGENCY','AND SERVICE','VEHICLES ONLY')):
            label(line,(x,y+.056,h+2.562-.061*i),.218+i*.041,black)
        if x<120.:
            plates.box((x,y+.042,h+3.256),(.858,.024,.528),navy)
            plates.box((x,y+.057,h+3.452),(.858,.012,.135),green)
            for i,line in enumerate(('UBC Bus Exchange','Orchard Commons','Wesbrook Village')):
                H = h+3.306-.116*i
                label(line,(x-.013,y+.057,H),.526,white)
                plates.box((x+.338,y+.059,H),(.009,.006,.069),white)
                for d in (-1,1):
                    plates.stem((x+.338,y+.06,H+.037),(x+.338+d*.023,y+.06,H+.011),.006,.006,white,6)
        else:
            plates.box((x,y-.042,h+3.256),(.858,.024,.451),alloy)
    put('Campus lighting and signposts',poles)
    put('Cycle directions',plates)
    put('Legible sign lettering',words)

    # The short asphalt walk through the pin oaks carries a dark inspection
    # lid and pale shoulder wear. Preserve its uninterrupted original skin.
    details = Form()
    x,y = 142.832,-113.185
    h = z(x,y)
    for a,b,r,k in ((-.021,.008,.39,iron),(.008,.012,.355,black),(.012,.016,.336,bronze)):
        details.stem((x,y,h+a),(x,y,h+b),r,r,k,36)
    for j in range(-5,6):
        length = 2*(.308**2-(j*.052)**2)**.5
        details.box((x,y+j*.052,h+.018),(length,.018,.005),iron)
    for x,y,r in ((124.167,-109.201,.49),(126.102,-109.51,.336),
                  (127.795,-109.73,.469),(129.334,-109.908,.373)):
        details.crown((x,y,z(x,y)+.036),(r,.769*r,.585*r),slab,rng)
        solid('Lawn stone',(x,y,z(x,y)+r*.148),(1.61*r,1.218*r,r*.433))
    put('Path lid and lawn stones',details)

    # The Pride installation wraps the west and north walls of the raised
    # patio. The south landing shares its datum with the Nest forecourt.
    terrace,steps,handrails,mural,glass,cafe = [Form() for _ in range(6)]
    top = 87.548
    west,east,north,south = 166.053,173.778,-145.339,-149.511
    platform(terrace,'Patio',west,east,south,north,top,2.288,pale)
    platform(terrace,'Nest link',172.13,179.46,-153.413,south,top,.708,pale)
    platform(terrace,'Low landing',168.328,169.815,-153.413,south,86.848,.815,slab)
    face_colours = [paint('Pride band '+str(i+1),rgb,.68,0.) for i,rgb in enumerate(PRIDE)]
    for side in ('West','North'):
        length = north-south if side=='West' else east-west
        n = round(length/.44)
        def point(t,d,H):
            return (west-d,south+length*t,H) if side=='West' else (west+length*t,north+d,H)
        for j in range(n):
            t0,t1 = j/n,(j+1)/n
            left = point(t0,.015,0.)
            right = point(t1,.015,0.)
            h0,h1 = z(*left[:2])+.044,z(*right[:2])+.044
            for i,k in enumerate(face_colours):
                def band(t,h,b):
                    return point(t,.006,top-.026-(top-.026-h)*b/13)
                mural.add([band(t0,h0,i+1),band(t0,h0,i),band(t1,h1,i),band(t1,h1,i+1)],
                          [(0,1,2,3)],k)
    # Cast tread edges and handrail posts. The smooth collision proxies
    # are inclined in the travel direction, with matching landing boxes.
    def flight(a,b,width,n,offsets):
        A,B = Vector(a),Vector(b)
        v = B-A
        run = hypot(v.x,v.y)
        axis = Matrix.Rotation(atan2(v.y,v.x),3,'Z')
        rot = axis@Matrix.Rotation(-atan2(v.z,run),3,'Y')
        solid('Stair ramp',(A+B)*.5+rot@Vector((0.,0.,-.146)),(v.length,width,.292),rot)
        for j in range(n):
            p = A+v*((j+.5)/n)
            p.z += v.z/(2*n)
            steps.box(p+Vector((0,0,-.314)),(run/n,width,.628),slab if j%4==0 else pale,axis)
            steps.box(p+axis@Vector((.048-.5*run/n,0,.002)),(.036,width-.016,.004),grey[2],axis)
            if j%3==0:
                steps.box(p+axis@Vector((-.5*run/n-.004,width*.28,-.063)),(.009,.282,.046),iron,axis)
            stats['treads'] += 1
        for d in offsets:
            offset = axis@Vector((0,d,0))
            rise = Vector((0,0,.954))
            handrails.stem(A+offset+rise,B+offset+rise,.022,.022,alloy,12)
            for j in range(3):
                base = A+v*(j*.5)+offset
                handrails.stem(base-Vector((0,0,.022)),base+rise,.019,.019,zinc,10)
                handrails.stem(base-Vector((0,0,.018)),base+Vector((0,0,.029)),.041,.041,alloy,10)
            for p,direction in ((A,-1),(B,1)):
                q = p+offset+rise
                r = q+axis@Vector((.258*direction,0,0))
                handrails.stem(q,r,.023,.023,alloy,10)
                handrails.stem(r,r-Vector((0,0,.119)),.022,.022,alloy,10)
    cy = (-153.413+south)*.5
    flight((west,cy,86.081),(168.328,cy,86.848),3.902,5,(.727,1.837))
    flight((169.815,cy,86.848),(172.13,cy,top),3.902,5,(.727,1.837))
    cx = (east+179.46)*.5
    flight((cx,north,85.94),(cx,south,top),179.46-east,12,(-2.709,1.273,2.714))

    # The Godot packer recognizes this material name for alpha and Fresnel.
    clear = paint('Patio guard glass',(.349,.561,.578),.112,0.)
    bs = next(n for n in gm.materials[clear].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Alpha'].default_value = .156
    gm.materials[clear].diffuse_color = (.349,.561,.578,.156)
    for a,b in (((west+.063,south+.042),(west+.063,north-.063)),
                ((west+.063,north-.063),(east-.063,north-.063)),
                ((east-.063,north-.063),(east-.063,south+.753)),
                ((west+.063,south+.042),(171.53,south+.042))):
        A,B = Vector((*a,top)),Vector((*b,top))
        v = B-A
        R = Matrix.Rotation(atan2(v.y,v.x),3,'Z')
        solid('Glass guard',(A+B)*.5+Vector((0,0,.531)),(v.length,.076,1.062),R)
        n = round(v.length/1.284)
        for j in range(n):
            p = A+v*((j+.5)/n)
            glass.box(p+Vector((0,0,.574)),(v.length/n-.012,.018,1.032),clear,R)
            handrails.box(p+Vector((0,0,1.092)),(v.length/n-.006,.021,.008),dull,R)
            handrails.box(p+Vector((0,0,.043)),(v.length/n-.006,.048,.054),iron,R)
        for j in range(n+1):
            p = A+v*(j/n)
            handrails.box(p+Vector((0,0,.37)),(.036,.061,.749),zinc,R)
            for level in (.238,.694):
                handrails.box(p+Vector((0,0,level)),(.124,.049,.054),alloy,R)
    for x,y,angle in ((167.431,-147.401,.273),(169.462,-147.206,-.384),(171.748,-147.504,.161)):
        cafe.stem((x,y,top),(x,y,top+.036),.249,.238,iron,20)
        cafe.stem((x,y,top+.036),(x,y,top+.732),.039,.039,graphite,12)
        cafe.stem((x,y,top+.726),(x,y,top+.764),.384,.384,iron,28)
        solid('Patio table',(x,y,top+.38),(.725,.725,.76))
        for s in (-1,1):
            R = Matrix.Rotation(angle+(pi if s<0 else 0),3,'Z')
            def q(u,v,h):
                return Vector((x,y,top))+R@Vector((u,.782+v,h))
            for i in (-1,1):
                for j in (-1,1):
                    cafe.stem(q(i*.203,j*.198,0),q(i*.177,j*.167,.452),.012,.012,oxide,8)
                cafe.stem(q(i*.177,.167,.452),q(i*.177,.226,.819),.012,.012,oxide,8)
            for i in range(4):
                cafe.box(q(0.,-.153+i*.102,.461),(.422,.091,.023),oxide,R)
            for j in range(3):
                cafe.box(q(0.,.197+.012*j,.654+.069*j),(.418,.019,.061),oxide,R)
            solid('Patio chair',q(0.,0.,.391),(.428,.453,.782),R)
    put('Patio and landings',terrace,.003)
    put('Painted concrete Pride installation',mural)
    put('Two stair approaches',steps)
    put('Tubular rails and panes',handrails)
    put('Laminated glass',glass)
    put('Patio furniture',cafe)

    for name,eye,target,offset,lens in (
        ('BosqueGate',(120.517,-96.914),(116.035,-105.152),2.761,24.2),
        ('BosqueLawn',(119.068,-137.745),(124.196,-142.364),.794,22.6),
        ('BosquePath',(159.035,-115.453),(151.57,-111.607),1.854,23.8),
        ('PrideTerrace',(159.124,-144.418),(169.187,-145.337),.965,21.8)):
        camera(col,name,(*eye,z(*eye)+1.64),(*target,z(*target)+offset),lens).parent = frame
    bpy.context.view_layer.update()
    stats['meshes'] = sum(ob.type=='MESH' for ob in col.objects)
    stats['colliders'] = sum('collider' in ob for ob in col.objects)
    stats['benches_m'] = round(stats['benches_m'],3)
    stats['drain_m'] = round(stats['drain_m'],3)
    return stats

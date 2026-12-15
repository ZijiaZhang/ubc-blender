"""University Boulevard production exterior, UBC Life Building VBL10248.

The previous LIFE block and its inferred envelope are archived by the
campus assembler. The narrow passage beside NEST is kept open. The 2014
renewal drawings describe the existing construction, but that development
permit was withdrawn. See Documentation/Research/UniversityStudies_Life.md.
"""
from math import atan2,cos,hypot,pi,sin
from random import Random
import numpy as np


SCANS = {'Life | '+k:('Architecture/concrete_wall_007_base.jpg',list(t))
         for k,t in (('Cast',(.966,.957,.917)),('Light precast',(1.216,1.217,1.173)),
                     ('Fluted precast',(1.075,1.079,1.031)),('Stained',(.623,.589,.522)),
                     ('Concrete cap',(1.32,1.279,1.201)),('Paving',(1.176,1.192,1.165)),
                     ('Aggregate',(.695,.678,.657)),('Soffit',(1.556,1.54,1.484)),
                     ('Roof ballast',(.806,.758,.695)))}

# The roof corners are taken from the project. The 21 entrance groups
# below are measured at different depths beneath the original copper eaves.
ENTRANCES = {
    34:(278.548,-123.715,2),35:(278.545,-95.220,2),36:(280.944,-88.233,1),
    37:(272.447,-80.153,3),38:(264.789,-80.216,1),122:(220.890,-86.053,2),
    123:(219.886,-144.813,4),232:(263.783,-147.559,1),271:(237.821,-147.599,1),
    1435:(280.889,-142.727,2),1436:(280.844,-113.732,3),1437:(260.200,-81.694,4),
    1438:(249.633,-81.711,2),1439:(260.306,-77.197,1),1440:(270.872,-77.929,1),
    1441:(276.477,-77.798,1),1442:(187.782,-100.871,3),1443:(190.305,-120.796,3),
    1444:(190.314,-126.618,3),1445:(201.213,-150.339,6),1446:(271.641,-150.258,3)}


def build(scene):
    import bpy
    from mathutils import Matrix,Vector
    import Garden_Materials as gm
    from Maquette import Form
    from Campus_Access import Grade,camera,group
    old = scene.objects['BLD_LIFE_UBCLifeBuilding_Blockout']
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    transform = world.inverted()@old.matrix_world
    ring = [transform@p.co for p in old.data.vertices]
    P = [tuple(min(ring,key=lambda p:hypot(p.x-x,p.y-y)).xy)
         for x,y in ((282.648,-152.264),(282.698,-78.651),(186.992,-78.587),(186.942,-152.199))]
    site = Grade(scene)
    col = group(scene,'147 | University Boulevard · UBC Life Building','LifeMall')
    col['source_uid'] = old['uid']
    col['sources'] = 'UBCV LIFE, DP14023 existing, DP13029, RCN 2022 site, VBST10299, NRCan DSM'
    col['status'] = 'Production exterior, pending testing'
    stats = dict(uid=old['uid'],doors=0,leaves=0,panes=0,ribs=0,treads=0,racks=0,
                 roof_m=101.018,verification='pending testing')
    rng = Random(10248)
    def grade(x,y): return site(*(world@Vector((x,y,0))).xy)
    def put(label,f,solid=False,bevel=0.):
        ob = gm.asset(col,'Life | '+label,f,bevel,np.mean(f.v,axis=0))
        ob.parent = frame
        if solid: ob['collider'] = 'mesh'
        if bevel: ob.modifiers[0].segments=2
        return ob
    def proxy(title,p,dims,R=None):
        ob = bpy.data.objects.new('Life | '+title,None)
        col.objects.link(ob)
        ob.parent = frame
        ob.location = p
        ob.empty_display_size = .025
        if R is not None: ob.rotation_euler = R.to_euler()
        ob['collider'] = 'box'
        ob['size_m'] = list(dims)
    def use(tag,size=1.):
        k='life_'+tag
        gm.materials[k] = bpy.data.materials[tag]
        gm.meters[k] = size
        return k
    def scan(tag):
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = tag
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*SCANS[tag][1],1.)
        return use(tag,2.467)
    def paint(title,rgb,rough,metal):
        k='life_'+title
        gm.basic(k,rgb,rough,metal,'Life | '+title)
        return k
    cast,light,precast,rain,cap,pave,pebble,soffit,roof = [scan(k) for k in SCANS]
    glass = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    zinc = use('Garden | Pewter')
    silver = use('Garden | Aluminium')
    slate = use('Garden | Slate')
    opal = use('Barber | Opal')
    dark = use('IBLC | Shadow')
    black = paint('Painted aluminium',(.022,.027,.031),.382,.383)
    lettering = paint('Enamel lettering',(.796,.815,.817),.317,.231)
    copper = paint('Brown copper',(.151,.106,.077),.409,.518)
    patina = paint('Copper patina',(.142,.179,.157),.538,.423)
    oxide = paint('Dull copper',(.112,.098,.088),.548,.357)
    teal = paint('Patinated soffit',(.048,.106,.101),.513,.381)

    def edge(a,b):
        x,y=a
        u,v=b
        R = Matrix.Rotation(atan2(v-y,u-x),3,'Z')
        base = Vector((x,y,0))
        def q(s,d,z): return base+R@Vector((s,-d,z))
        def B(f,s,d,z,w,depth,h,k): f.box(q(s,d,z),(w,depth,h),k,R)
        return hypot(u-x,v-y),q,B,R
    def mass(title,pts,lo,hi,k,under=soffit,top=roof):
        n = len(pts)
        f = Form()
        f.add([(x,y,z) for z in (lo,hi) for x,y in pts],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],k)
        f.add([(x,y,hi) for x,y in pts],[tuple(range(n))],top)
        f.add([(x,y,lo) for x,y in pts],[tuple(reversed(range(n)))],under)
        ob = put(title,f,True)
        ob['replaces_uid'] = old['uid']
        ob['top_m'] = hi
    def block(title,x,u,y,v,lo,hi,k):
        mass(title,[(x,y),(u,y),(u,v),(x,v)],lo,hi,k)

    # Base plan travels counterclockwise and recesses into four façades.
    # There is no interior path between the threshold groups.
    ground = [(187.782,-150.339),(214.799,-150.339),(214.799,-144.813),
              (224.968,-144.813),(224.968,-147.599),(266.471,-147.559),
              (266.471,-150.258),(280.889,-150.258),(280.889,-127.018),
              (278.548,-127.018),(278.548,-120.433),(280.844,-120.433),
              (280.844,-98.609),(278.545,-98.609),(278.545,-91.829),
              (280.944,-91.829),(280.944,-80.153),(263.819,-80.153),
              (263.819,-81.694),(231.503,-81.727),(231.503,-80.209),
              (226.336,-80.209),(226.336,-86.053),(215.679,-86.053),
              (215.679,-80.208),(187.782,-80.208),(187.782,-117.633),
              (190.305,-117.633),(190.314,-130.193),(187.782,-130.193)]
    mass('Recessed precast base',ground,82.723,91.562,cast)
    mass('Original outer ring',P,91.562,95.964,dark)
    # The DSM shows a depression between the upper roof runs. Its true
    # depth and the present skylight remain unresolved.
    block('West roof',199.441,208.579,-138.421,-90.991,95.964,97.644,precast)
    block('North roof',208.579,269.487,-99.173,-91.062,95.964,97.646,precast)
    block('South roof',208.579,269.487,-138.299,-128.636,95.964,97.697,precast)
    block('East roof',221.774,269.487,-128.636,-99.173,95.964,97.671,precast)
    block('Mechanical penthouse',232.541,266.791,-129.682,-96.436,97.672,101.018,patina)
    # The lower north loading cut remains below the upper pedestrian
    # connection. The three external lower points face the loading apron.
    block('Lower service return',257.884,280.822,-81.697,-77.951,82.824,87.341,cast)
    block('Service pier',259.474,261.404,-78.114,-77.197,82.824,87.327,cast)

    flutes,weather,glazing,frames,fascia,eaves,lamps,vents,doors,textface = (Form() for _ in range(10))
    def curtain(a,b,lo,hi,n,split=None):
        length,q,B,R=edge(a,b)
        w = length/n
        levels = [lo,hi] if split is None else [lo,split,hi]
        for j in range(n):
            for z,t in zip(levels,levels[1:]):
                k=glass[rng.choice((0,1,1,2,3,3))]
                B(glazing,(j+.5)*w,.055,(z+t)*.5,w-.022,.072,t-z-.019,k)
                stats['panes'] += 1
        for j in range(n+1):
            B(frames,j*w,.078,(lo+hi)*.5,.049,.122,hi-lo,black)
        for z in levels:
            B(frames,length*.5,.081,z,length+.037,.147,.06,black)
    def ribs(a,b,lo,hi):
        length,q,B,R = edge(a,b)
        n = max(1,round(length/.6096))
        w = length/n
        for j in range(n):
            k = rng.choice((cast,precast,precast,precast,light))
            c = (j+.5)*w
            B(flutes,c,.031,(lo+hi)*.5,w-.014,.074,hi-lo,k)
            B(flutes,(j+.079)*w,.093,(lo+hi)*.5,.084,.163,hi-lo,precast)
            stats['ribs'] += 1
            if j%4==3:
                B(weather,(j+.007)*w,.149,(lo+hi)*.5,.013,.066,hi-lo,rain)
            if rng.random()<.327:
                h = rng.uniform(.108,.461)
                B(weather,c+.091,.071,hi-h*.5,.014,.009,h,rain)
        B(weather,length*.5,.106,hi-.034,length,.164,.06,rain)
        if hi-lo>3.22:
            B(weather,length*.5,.079,hi-1.311,length,.074,.042,rain)
            B(weather,length*.5,.057,lo+.073,length,.052,.147,pebble)
    # Deep return piers frame the glazed thresholds. The north and south
    # inner portals use the existing 1968 levels recorded in DP14023.
    glazed = {2,9,13,22,27}
    for i,(a,b) in enumerate(zip(ground,ground[1:]+ground[:1])):
        length,q,B,R = edge(a,b)
        if i in glazed:
            curtain(a,b,87.483,90.706,max(4,round(length/1.414)),90.055)
            B(flutes,length*.5,.223,91.092,length,.538,.754,pebble)
        else:
            lo = 83.318 if i==16 else (85.009 if i in (25,28,29) else 87.379)
            ribs(a,b,lo,91.546)
        if i in (0,2,4,6,9,13,18,22,25,27):
            flutes.stem(q(.041,.187,91.439),q(length-.041,.187,91.439),.029,.029,black,9)
            for j in range(1,int(length/2.08)):
                flutes.stem(q(j*2.08,.18,91.332),q(j*2.08,.18,91.492),.039,.039,zinc)
    # Dark copper fascia with close seams and wider standing battens.
    for side,(a,b) in enumerate(zip(P,P[1:]+P[:1])):
        length,q,B,R = edge(a,b)
        n = round(length/.6096)
        for i in range(n):
            w = length/n
            mat = rng.choice((oxide,oxide,oxide,copper,patina))
            B(fascia,(i+.5)*w,.056,95.536,w-.008,.143,.984,mat)
            if not i%4:
                B(fascia,i*w,.143,95.538,.036,.083,1.019,patina)
        for z in (95.041,96.055):
            B(fascia,length*.5,.042,z,length+.11,.308,.061,oxide)
        B(fascia,length*.5,.017,91.764,length+.107,.168,.373,cap)
        # Alternate full-height ribbed returns and continuous clerestory
        # fields. Recessed dark horizontal frames sit behind the ribs.
        groups = ((0.,6.98),(21.338,24.588),(37.122,40.981),(60.304,64.443),(69.335,length))
        if side==1: groups = ((0.,7.44),(31.911,39.117),(66.941,72.201),(87.441,length))
        if side==2: groups = ((0.,11.853),(22.413,24.445),(47.681,51.261),(58.605,length))
        if side==3: groups = ((0.,9.584),(23.182,26.393),(40.327,52.162),(74.358,81.477),(91.337,length))
        last = 0.
        for u,v in groups:
            if u>last:
                p,s = tuple(q(last,0.,0.).xy),tuple(q(u,0.,0.).xy)
                curtain(p,s,91.972,95.033,round((u-last)/1.241),94.263)
                if side in (0,2):
                    for j in range(round((u-last)/2.444)):
                        c=last+.327+j*2.444
                        B(frames,c,.282,93.406,.136,.498,2.964,precast)
                        B(frames,c,.525,93.439,.164,.081,3.023,light)
            ribs(tuple(q(u,0.,0.).xy),tuple(q(v,0.,0.).xy),91.954,95.021)
            last = v
        overhang=(1.742,1.549,.791,1.812)[side]
        n = round(length/1.524)
        for j in range(n):
            w = length/n
            B(eaves,(j+.5)*w,-overhang*.5,91.541,w-.013,overhang,.053,teal if side==2 else soffit)
            if j%3==1:
                s = (j+.5)*w
                lamps.stem(q(s,-overhang*.55,91.283),q(s,-overhang*.55,91.531),.086,.086,black,12)
                lamps.stem(q(s,-overhang*.55,91.274),q(s,-overhang*.55,91.297),.066,.066,opal,12)
    for x,y,w,d in ((219.876,-147.673,10.133,5.731),(221.017,-83.322,10.616,5.442),
                    (279.825,-123.727,2.645,6.481),(279.816,-95.221,2.643,6.658)):
        pieces = round(w/1.225)
        for j in range(pieces):
            xx = x+w*((j+.5)/pieces-.5)
            eaves.box((xx,y,91.511),(w/pieces-.009,d,.057),soffit)
            lamps.stem((xx,y,91.217),(xx,y,91.516),.083,.083,black,12)
            lamps.stem((xx,y,91.204),(xx,y,91.219),.061,.061,opal,12)
    # Plant room below the historic height datum. The central ridge and
    # parapet steps remain visible from the nearby higher student buildings.
    main = ((232.541,-129.682),(266.791,-129.682),(266.791,-96.436),(232.541,-96.436))
    for a,b in zip(main,main[1:]+main[:1]):
        length,q,B,R = edge(a,b)
        for j in range(37):
            B(vents,length*(j+.5)/37,.071,99.39,length/37-.024,.099,3.227,oxide if j%5 else copper)
        for j in (4,5,6,15,16,26,27,28,31):
            u = (j+.5)*length/37.
            B(vents,u,.14,99.312,length/37-.071,.083,1.784,dark)
            for k in range(13):
                B(vents,u,.187,98.505+k*.134,length/37-.085,.081,.051,patina)
        B(vents,length*.5,.058,101.037,length+.159,.244,.157,zinc)
    for x,y,z,n in ((201.961,-127.513,97.644,4),(227.482,-108.228,97.671,3),
                    (244.115,-104.851,101.018,4),(263.814,-137.188,97.697,2)):
        for j in range(n):
            u = x+j*.641
            vents.stem((u,y,z-.084),(u,y,z+.933),.157,.159,zinc,12)
            vents.stem((u,y,z+.931),(u,y,z+1.078),.245,.193,silver,12)
    for i in range(22):
        y = -128.011+i*1.303
        vents.box((215.193,y,96.081),(13.013,.073,.246),oxide)

    def text(body,q,R,u,d,z,width):
        face = bpy.data.curves.new('Life street type','FONT')
        face.body = body
        face.align_x = face.align_y = 'CENTER'
        face.resolution_u = 3
        face.extrude = .021
        temp = bpy.data.objects.new('Life street type',face)
        col.objects.link(temp)
        try:
            mesh = bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(temp,do_unlink=True)
            bpy.data.curves.remove(face)
        scale = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        verts = [q(u,d,z)+R@Vector((v.co.x,-v.co.z,v.co.y))*scale for v in mesh.vertices]
        faces = [tuple(t.vertices) for t in mesh.loop_triangles if t.area>1e-10]
        bpy.data.meshes.remove(mesh)
        textface.add(verts,faces,lettering)
    for row,(x,y,n) in ENTRANCES.items():
        angle = (pi*.5 if row in (34,35,36,1435,1436) else
                 -pi*.5 if row in (1442,1443,1444) else 0. if row in (123,232,271,1445,1446) else pi)
        _,q,B,R = edge((x,y),(x+cos(angle),y+sin(angle)))
        low = row in (1439,1440,1441)
        z = 83.642 if low else grade(x,y)+.038
        if row in (1443,1444):z = 87.739
        if row==1442:z=87.667
        if row in (37,38,1437,1438):z=87.783
        w = n*1.011
        B(doors,0,.163,z+1.355,w+.274,.215,2.734,black)
        for j in range(n):
            u = (j+.5-n*.5)*1.011
            B(doors,u,.272,z+1.306,.963,.063,2.456,zinc if low else glass[2])
            for h,t in ((.118,.178),(1.021,.063),(2.512,.117)):
                B(doors,u,.304,z+h,.997,.083,t,black)
            s = u+(.349 if not j%2 else -.349)
            for h in (.831,1.266): doors.stem(q(s,.341,z+h),q(s,.474,z+h),.019,.019,silver)
            doors.stem(q(s,.473,z+.761),q(s,.473,z+1.376),.023,.023,silver)
        for j in range(n+1):
            B(doors,(j-.5*n)*1.011,.304,z+1.304,.086,.082,2.627,black)
        if row in (122,123,34,35,1442,1445,1446):
            B(doors,0,.129,z+2.911,w+.196,.12,.605,black)
            for j in range(n):
                B(doors,(j+.5-n*.5)*1.011,.194,z+2.911,.951,.111,.539,glass[1])
            B(doors,0,.373,z+3.298,1.783,.194,.381,black)
            text('6138',q,R,-.449,.481,z+3.298,.668)
            text('Student Union',q,R,.359,.481,z+3.362,.833)
            text('Boulevard',q,R,.359,.481,z+3.235,.653)
        proxy('Entrance '+str(row),q(0,.213,z+1.344),(w+.21,.36,2.698),R)
        stats['doors'] += 1
        stats['leaves'] += n
    for title,f in (('Vertical fluting',flutes),('Construction joints',weather),
                    ('Glazing',glazing),('Window frames',frames),('Copper fascia',fascia),
                    ('Canopy panels',eaves),('Downlights',lamps),('Copper screens and vents',vents),
                    ('Entry groups',doors),('Civic numbers',textface)):
        put(title,f)
    _ground(put,proxy,grade,stats,rng,(cast,light,pave,pebble,rain,cap,slate,silver,zinc,teal))
    for title,x,y,aim,lens in (
            ('LifeWest',171.094,-106.442,(187.782,-100.871,90.803),21.846),
            ('LifeEast',298.547,-120.774,(278.548,-123.715,91.043),21.784),
            ('LifePassage',218.643,-153.631,(219.886,-144.813,89.683),19.447)):
        camera(col,title,(x,y,grade(x,y)+1.642),aim,lens).parent = frame
    stats['cameras'] = [o.name for o in col.objects if o.type=='CAMERA']
    stats['colliders'] = sum('collider' in o for o in col.objects)
    return stats


def _ground(put,proxy,grade,stats,rng,mats):
    from Maquette import Form
    from mathutils import Matrix,Vector
    cast,light,pave,pebble,rain,cap,slate,silver,zinc,teal = mats
    paving,slabs,stairs,sleeves,rails,racks,caps,fixtures = (Form() for _ in range(8))
    def gradebar(f,a,b,r=.025,k=silver,n=9):
        f.stem(a,b,r,r,k,n)
    def walk(a,b,w,label,visible=True):
        v = b-a
        R = Matrix.Rotation(atan2(v.y,v.x),3,'Z')@Matrix.Rotation(-atan2(v.z,hypot(v.x,v.y)),3,'Y')
        p = (a+b)*.5+R@Vector((0,0,-.163))
        dims = (v.length,w,.326)
        proxy(label,p,dims,R)
        if visible:slabs.box(p,dims,pave,R)
        return R
    def railing(a,b,n,gap=.938,k=silver,guard=False):
        v = b-a
        h = Vector((0,0,gap))
        gradebar(rails,a+h,b+h,.026,k)
        for i in range(n+1):
            p = a+v*(i/n)
            gradebar(rails,p-Vector((0,0,.059)),p+h,.024,k)
            gradebar(sleeves,p-Vector((0,0,.007)),p+Vector((0,0,.057)),.063,zinc)
        if guard:
            for z in (.138,.553):
                offset = Vector((0,0,z))
                gradebar(rails,a+offset,b+offset,.018,k)
            for i in range(8*n):
                p = a+v*((i+.5)/(8*n))
                gradebar(sleeves,p+Vector((0,0,.138)),p+h,.011,k,6)
    def flight(x1,x2,y,w,z1,z2,count,offsets):
        a,b = Vector((x1,y,z1)),Vector((x2,y,z2))
        walk(a,b,w,'Stair contact',False)
        run = (x2-x1)/count
        for i in range(count):
            x,z = x1+(i+.5)*run,z1+(i+1)*(z2-z1)/count
            stairs.box((x,y,z-.387),(run,w,.774),light if i%3 else cast)
            stairs.box((x-.5*run+.048,y,z+.002),(.043,w-.038,.004),pebble)
            stairs.box((x-.5*run-.004,y,z-.024),(.008,w-.037,.048),zinc)
        stats['treads'] += count
        for offset in offsets:
            o = Vector((0,offset,0))
            railing(a+o,b+o,2)
            for p,sign in ((a,-1.),(b,1.)):
                top = p+o+Vector((0,0,.938))
                q = top+Vector((sign*.277,0,0))
                gradebar(rails,top,q)
                gradebar(rails,q,q-Vector((0,0,.253)))
    def terrace(x1,x2,y,w,z):
        walk(Vector((x1,y,z)),Vector((x2,y,z)),w,'Landing')
    # Two short flights under the copper edge opposite the bosque. The
    # southwest landing leaves the mapped maple and the lower cut open.
    y,w = -102.143,5.417
    low = grade(179.746,y)+.018
    flight(179.746,181.535,y,w,low,86.649,5,(-2.536,2.536))
    terrace(181.535,183.182,y,w,86.649)
    flight(183.182,185.071,y,w,86.649,87.667,6,(-2.536,2.536))
    terrace(185.071,187.679,y,w,87.667)
    y,w = -120.781,5.811
    low = grade(179.744,y)+.016
    flight(179.744,182.408,y,w,low,86.702,7,(-2.736,.862,2.736))
    terrace(182.408,183.834,y,w,86.702)
    flight(183.834,186.124,y,w,86.702,87.739,6,(-2.736,.862,2.736))
    terrace(186.124,190.272,y,w,87.739)
    terrace(187.055,190.269,-126.715,6.03,87.739)
    for yy in (-123.609,-117.945):
        caps.box((186.853,yy,86.442),(6.718,.164,2.764),cast)
        caps.box((186.853,yy,87.845),(6.724,.211,.046),cap)
        caps.box((186.853,yy,87.776),(6.724,.167,.033),rain)
    for x,y,d in ((187.029,-126.678,5.962),(187.011,-138.668,13.474)):
        caps.box((x,y,86.335),(.143,d,2.801),cast)
        caps.box((x,y,87.746),(.199,d,.053),cap)
        caps.box((x,y,87.668),(.155,d,.037),rain)
    fixtures.box((186.519,-106.795,86.959),(1.271,1.725,1.812),teal)
    fixtures.box((186.519,-106.795,87.898),(1.352,1.782,.079),zinc)
    for i in range(14):
        fixtures.box((185.864,-106.792,87.172+i*.036),(.047,1.537,.021),slate)
    proxy('Cabinet',(186.519,-106.795,86.959),(1.271,1.725,1.812))
    # Elevated north-side link. Keep the lower service bays and parking
    # route below the connection to the new Recreation Centre North.
    z = 87.783
    terrace(254.95,264.397,-78.689,5.984,z)
    terrace(264.397,281.072,-78.036,4.021,z)
    p = Vector((281.072,-78.036,z))
    q = Vector((295.302,-78.113,grade(295.302,-78.113)+.025))
    walk(p,q,3.376,'Upper eastern return')
    for a,b in (((260.17,-75.649,z),(264.339,-75.649,z)),
                ((264.402,-76.018,z),(281.062,-76.018,z)),
                ((281.044,-76.346,z),(293.778,-76.414,q.z))):
        railing(Vector(a),Vector(b),max(2,round((b[0]-a[0])/1.5)),1.132,slate,True)
    for x in (265.212,273.608,280.731):
        g=grade(x,-76.282)
        sleeves.stem((x,-76.282,g-.186),(x,-76.282,z-.132),.147,.147,cast,12)
    put('West flights',stairs)
    put('Upper walks',slabs)
    put('Handrails and loading guard',rails,True)
    put('Balusters and anchors',sleeves)
    put('Maple bed returns',caps,True)
    put('Service cabinet',fixtures)

    def loop(x,y,horizontal,z):
        def p(d,h):return (x+d,y,z+h) if horizontal else (x,y+d,z+h)
        for s in (-1,1):
            gradebar(racks,p(s*.294,-.127),p(s*.294,.561),.027)
            gradebar(racks,p(s*.294,-.019),p(s*.294,.043),.06,zinc)
        def arc(i):return p(.294*cos(i*pi/9),.561+.294*sin(i*pi/9))
        for i in range(9):gradebar(racks,arc(i),arc(i+1),.026)
        dims = (.642,.067,.866) if horizontal else (.067,.642,.866)
        proxy('Cycle hoop',(x,y,z+.418),dims)
        stats['racks'] += 1
    for j in range(14):
        x,y = 179.588,-98.691+j*.816
        loop(x,y,True,grade(x,y))
    for j in range(7):
        x,y = 181.151,-127.982+j*.591
        loop(x,y,True,grade(x,y))
    for j in range(11):
        x,y = 226.559+j*.64,-148.467
        loop(x,y,False,grade(x,y))
    put('Steel cycle hoops',racks)

    def panels(x1,x2,y1,y2,n,m):
        for i in range(n):
            for j in range(m):
                pts = []
                for a,b in ((0,0),(1,0),(1,1),(0,1)):
                    x=x1+(x2-x1)*(i+a)/n+.004*(1-2*a)
                    y=y1+(y2-y1)*(j+b)/m+.004*(1-2*b)
                    pts.append((x,y,grade(x,y)+.016))
                k=rng.choice((pave,pave,pave,light)) if j%7 else pebble
                paving.add(pts+[(x,y,z-.065) for x,y,z in pts],
                           [(0,1,2),(2,3,0),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
    panels(187.501,280.689,-153.814,-150.381,75,4)
    panels(214.848,224.931,-150.355,-145.066,9,7)
    panels(225.016,266.41,-150.311,-147.709,33,4)
    panels(215.731,226.28,-85.911,-76.831,9,9)
    panels(280.999,285.01,-149.664,-94.081,4,49)
    panels(285.021,295.111,-129.111,-117.201,8,10)
    panels(278.723,280.967,-126.948,-120.536,2,6)
    panels(278.723,280.967,-98.511,-91.972,2,6)
    put('Banded concrete walks',paving)
    stats['paving_panels'] = len(paving.v)//8

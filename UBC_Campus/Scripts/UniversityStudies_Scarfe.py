"""VBL10095 · Neville Scarfe, 2125 Main Mall. Exterior only.

Build into a fresh incremental scene. The caller archives BLD_SCRF_* and
SCRF | Campus envelope. See Documentation/Research/UniversityStudies_Scarfe.md
for photos, height sampling, door residuals and remaining uncertainties.
"""
from math import atan2, cos, hypot, pi, sin
from random import Random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import Garden_Materials as gm
from Campus_Access import Grade, camera, group
from Mall_North import _mesh
from Maquette import Form
from UniversityStudies_ScarfeGIS import DOORS, RING


SCANS = {'Scarfe | '+name: ('Architecture/concrete_wall_007_base.jpg', rgb)
         for name,rgb in (
             ('Silver cast',[1.27,1.26,1.225]), ('Board form',[1.08,1.015,.941]),
             ('Rain wash',[.734,.701,.651]), ('Mortar',[.644,.635,.659]),
             ('Porcelain',[1.635,1.57,1.554]), ('Fired white',[1.51,1.46,1.453]),
             ('Ash',[1.346,1.296,1.277]), ('Exposed walk',[1.103,1.055,1.012]))}


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    old, = [o for o in scene.objects if o.name.startswith('BLD_SCRF_')]
    assert old['uid']=='VBL10095' and scene.unit_settings.scale_length==1.
    world = frame.matrix_world.copy()
    matrix = world.inverted() @ old.matrix_world
    corners = [matrix @ v.co for v in old.data.vertices]
    # Match by position rather than relying on an exporter-specific vertex order.
    plan = [min(corners,key=lambda v: (v-Vector((x,y,114.593))).length) for x,y in RING]
    drift = max(hypot(p.x-x,p.y-y) for p,(x,y) in zip(plan,RING))
    assert drift < .004 and len(set(tuple(v) for v in plan))==58
    assert abs(plan[0].z-114.593)<.005
    P = [tuple(p.xy) for p in plan]
    col = group(scene,'85 | University Boulevard · Neville Scarfe','ScarfeMall')
    col['source_uid'] = old['uid']
    col['sources'] = 'UBCV VBL10095 and VSBL10284, DSM, 2019 F14, UBC LCA and ECPS photos'
    rng = Random(10095)
    tin = Grade(scene)
    stats = dict(uid=old['uid'],corner_drift_m=round(drift,6),panes=0,
                 bricks=0,tiles=0,door_offsets_m={},racks=0,treads=0)

    def grade(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def put(label,form,edge=0.,solid=False):
        ob = gm.asset(col,'Scarfe | '+label,form,edge,np.mean(form.v,axis=0))
        ob.parent = frame
        if edge: ob.modifiers[0].segments = 2
        if solid: ob['collider'] = 'mesh'
        return ob

    def proxy(label,p,dims,rotation=None):
        ob = bpy.data.objects.new('Scarfe | '+label,None)
        col.objects.link(ob)
        ob.parent = frame
        ob.empty_display_size = .035
        ob.location = p
        if rotation is not None: ob.rotation_euler = rotation.to_euler()
        ob['collider'] = 'box'
        ob['size_m'] = list(dims)

    def use(tag,tile=1.):
        key = 'scrf_'+tag
        gm.materials[key] = bpy.data.materials[tag]
        gm.meters[key] = tile
        return key

    def scan(name):
        tag = 'Scarfe | '+name
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = tag
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*SCANS[tag][1],1.)
        return use(tag,3.1)

    def paint(name,rgb,rough=.47,metal=.15):
        key = 'scrf_'+name
        gm.basic(key,rgb,rough,metal,'Scarfe | '+name)
        return key

    silver,cast,rain,mortar,porcelain,fired,ash,walk = [
        scan(k.split(' | ')[1]) for k in SCANS]
    aluminium = use('Garden | Aluminium')
    pewter = use('Garden | Pewter')
    dark = use('Street | Black gasket')
    slate = use('Garden | Slate')
    opal = use('Barber | Opal')
    shadow = use('IBLC | Shadow')
    daylight = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    enamel = paint('Ice enamel',(.493,.539,.569),.329,.31)
    white = paint('White extrusion',(.699,.701,.674),.38,.264)
    bronze = paint('Bronze edge',(.082,.064,.053),.36,.594)
    charcoal = paint('Anodized',(.047,.056,.064),.343,.535)
    celadon = paint('Spandrel',(.092,.211,.187),.217,.385)
    blue = paint('Blue enamel',(.009,.032,.107))
    burgundy = paint('Maroon lettering',(.163,.033,.045),.43,.38)
    oxidized = paint('Aged bronze',(.039,.144,.106),.497,.47)

    def letters(body,point,width,mat):
        font = bpy.data.curves.new('Scarfe title','FONT')
        font.body = body
        font.align_x = font.align_y = 'CENTER'
        font.resolution_u = 3
        font.space_character = 1.032
        font.extrude = .014
        tmp = bpy.data.objects.new('Scarfe title',font)
        col.objects.link(tmp)
        try:
            mesh = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(tmp,do_unlink=True)
            bpy.data.curves.remove(font)
        size = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        verts = [(v.co.z*size,v.co.x*size,v.co.y*size) for v in mesh.vertices]
        faces = [tuple(t.vertices) for t in mesh.loop_triangles if t.area>1.e-10]
        bpy.data.meshes.remove(mesh)
        form = Form()
        form.add([Vector(point)+Vector(p) for p in verts],faces,mat)
        put(body,form)

    # UBC footprint order is CCW. Split along the wing joints, retaining
    # all perimeter kinks and recessing the foyer beneath two classroom floors.
    def volume(label,ring,top,base=89.674,material=cast):
        pts = [P[i] if isinstance(i,int) else i for i in ring]
        n = len(pts)
        assert sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))>0
        mesh = Form()
        mesh.add([(x,y,z) for z in (base,top) for x,y in pts],
                 [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],material)
        mesh.add([(x,y,top) for x,y in pts],[tuple(range(n))],slate)
        mesh.add([(x,y,base) for x,y in pts],[tuple(reversed(range(n)))],silver)
        ob = put(label,mesh,solid=True)
        ob['replaces_uid'] = old['uid']
        ob['roof_m'] = top

    volume('University Boulevard wing',[0,1,2,3,52,53,54,55,56,57],105.433)
    volume('Offices',[30,31,32,33,34,35],113.151)
    spine = [3,4,5,6,27,28,29,30,35,36,37,38,45,46,49]
    volume('Lecture block',spine+[50,51,52],105.188,97.481,silver)
    volume('Recessed foyer',spine+[(-121.553,-343.873),(-121.553,-334.65),51,52],97.481)
    volume('Lecture theatre',[46,47,48,49],98.100,material=mortar)
    volume('Lounge',[38,39,40,41,42,43,44,45],99.053,material=silver)
    volume('Education Library',range(6,28),101.58,material=silver)
    walls,windows,frames,caps,roof,entries,brick,art = (Form() for _ in range(8))

    def side(a,b=None):
        x,y = P[a]
        u,v = P[(0 if a==57 else a+1) if b is None else b]
        rot = Matrix.Rotation(atan2(x-u,v-y),3,'Z')
        def point(q,d,z):
            return Vector((x,y,0))+rot@Vector((q,d,z))
        def box(form,q,d,z,depth,w,h,key):
            form.box(point(q,d,z),(depth,w,h),key,rot)
        return hypot(u-x,v-y),box,point,rot

    # Recessed silver window banks with paired lights and lower ventilation
    # rails. Infill proportions and partial blinds are estimated from photos.
    def bank(a,n,levels,left=0.,right=None,mode='class'):
        length,B,_,rot = side(a)
        right = length if right is None else right
        pitch = (right-left-.24)/n
        tint = charcoal if mode=='library' else white
        for z,h in levels:
            B(windows,.008,(left+right)/2,z+h/2,.044,right-left-.097,h+.131,shadow)
            B(caps,.094,(left+right)/2,z-.068,.235,right-left,.124,aluminium)
            B(caps,.087,(left+right)/2,z+h+.072,.208,right-left,.141,enamel)
            for index in range(n):
                u = left+.12+(index+.5)*pitch
                glass = rng.choice(daylight)
                B(windows,.052,u,z+h/2,.042,pitch-.043,h,glass)
                stats['panes'] += 1
                B(frames,.104,u,z+h*.243,.097,pitch-.02,.051,tint)
                if mode!='library' and rng.random()<.246:
                    depth = rng.choice((.215,.396,.619))*h
                    B(windows,.077,u,z+h-depth*.5,.006,pitch-.052,depth,
                      rng.choice((ash,rain,pewter)))
                if index%2==0 and mode=='class' and rng.random()<.128:
                    # Slightly pushed-out top-hinged vent.
                    R = rot @ Matrix.Rotation(-.226,3,'Y')
                    windows.box(Vector(P[a]+(0.,))+rot@Vector((.164,u,z+.121*h)),
                                (.024,pitch-.108,.211*h),daylight[0],R)
                    B(frames,.222,u,z+.026,.033,pitch-.088,.033,aluminium)
            for index in range(n+1):
                u = left+.12+index*pitch
                major = index%2==0 and mode=='class'
                B(frames,.114,u,z+h*.5,.154,.163 if major else .057,h+.154,tint)
                if major: B(walls,.105,u,z-.621,.155,.164,1.057,silver)
            if mode!='library':
                for index in range(n):
                    u = left+.12+(index+.5)*pitch
                    B(walls,.055,u,z-.614,.101,pitch-.013,1.026,enamel)

    classroom = [(94.872,2.454),(98.596,2.47),(102.344,2.431)]
    bank(0,46,classroom)
    bank(2,32,classroom)
    bank(52,6,classroom[1:])
    bank(5,12,classroom[1:])
    bank(27,18,classroom)
    office = [(94.631+i*3.136,2.095) for i in range(6)]
    for a,n in ((32,34),(30,10),(34,18)):
        bank(a,n,office,mode='office')
    # Street View, south and north. External X frames span the end bays.
    for a,u,v,lo,hi in ((32,.94,14.47,96.927,109.63),(32,32.04,45.86,96.927,109.63),
                        (0,52.4,63.59,93.385,101.612),(2,.53,11.92,93.83,101.612)):
        _,B,Q,_ = side(a)
        for d,z,t in ((.429,lo,hi),(.636,hi,lo)):
            p,q = Q(d,u,z),Q(d,v,t)
            frames.box((p+q)/2,(.184,.377,(p-q).length),enamel,
                       (q-p).to_track_quat('Z','X').to_matrix())
            for side_u,side_z in ((u,z),(v,t)):
                B(frames,.368,side_u,side_z,.756,.605,.531,pewter)
                for dy in (-.213,.213):
                    for dz in (-.164,.164):
                        frames.stem(Q(.721,side_u+dy,side_z+dz),
                                    Q(.777,side_u+dy,side_z+dz),.038,.038,aluminium,6)
    for a,n in ((37,4),(45,6),(49,6)):
        bank(a,n,classroom[1:])
    # 46..49 is a single upper wall behind the theatre.
    P.extend(((-119.552,-362.664),(-119.400,-343.873)))
    bank(58,14,classroom[1:])
    for a,n in ((40,10),(41,10),(42,10)):
        bank(a,n,[(94.947,3.233)],mode='lounge')
    for a,n in ((7,8),(8,10),(9,10),(10,6),(14,6),(18,8),(19,6),
                (20,6),(21,6),(23,6),(25,2)):
        bank(a,n,[(93.996,3.284),(97.825,3.203)],mode='library')
    for edge in range(58):
        if 6<=edge<=26: continue
        length,B,_,_ = side(edge)
        top = (105.433 if edge in (0,1,2) or edge>=52 else
               113.151 if 30<=edge<=34 else 99.053 if 38<=edge<=44 else
               98.100 if 46<=edge<=48 else 105.188)
        B(caps,.063,length*.5,top-.137,.316,length+.073,.322,silver)
        B(caps,.081,length*.5,top+.041,.377,length+.091,.054,pewter)
        B(caps,.121,length*.5,top-.313,.086,length,.025,rain)
        if edge in (1,31,33,53,55,57,50,28,4):
            for j in range(1,round(length/2.5)):
                B(walls,.009,j*2.5,top-5.793,.019,.012,11.452,rain)
            for j in range(1,round((top-91)/1.247)):
                B(walls,.009,length*.5,top-j*1.247,.018,length-.023,.016,rain)

    # Mechanical blocks have different DSM signatures at each roof.
    for x,y,w,d,z,h in ((-132.35,-314.2,10.64,19.1,105.433,109.646),
                         (-134.61,-352.9,10.68,20.3,105.188,108.726),
                         (-136.15,-396.6,15.44,6.05,113.151,117.283)):
        roof.box((x,y,(z+h)/2),(w,d,h-z),silver)
        roof.box((x,y,h+.052),(w+.272,d+.274,.115),pewter)
        for sign in (-1,1):
            q = x+sign*(w/2+.025)
            roof.box((q,y,h-1.443),(.083,d*.676,1.683),dark)
            for j in range(15):
                roof.box((q+sign*.062,y,h-2.222+j*.112),(.098,d*.684,.046),pewter)
    # The library gable rises towards the north. Two canted margins turn up
    # at the eaves. Use the measured plan taper rather than a rectangular cap.
    north = [(-183.24,-339.08,103.71),(-178.33,-337.47,103.17),(-167.1,-334.11,105.804),
             (-155.51,-337.22,103.17),(-150.51,-338.54,103.71)]
    south = [(-177.72,-381.85,102.61),(-174.41,-382.52,102.16),(-166.85,-384.67,103.91),
             (-159.09,-382.88,102.16),(-155.74,-381.87,102.61)]
    for i in range(4):
        quad = [north[i],south[i],south[i+1],north[i+1]]
        roof.add(quad+[(x,y,z-.227) for x,y,z in quad],
                 [(0,1,2),(0,2,3),(6,5,4),(7,6,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],enamel)
    for a in (7,8,9,10,14,18,19,20,21,23,25):
        length,B,_,_ = side(a)
        # Close the gable below the folded eaves with dark clerestory glass.
        for i in range(round(length/.73)):
            w = length/round(length/.73)
            x,y = Vector(P[a]).lerp(Vector(P[a+1]),(i+.5)*w/length)
            t = max(0.,min(1.,(y+384.67)/50.56))
            ridge = 103.91+1.894*t
            span = 7.66+3.77*t
            dz = ridge-101.53-min(1.,abs(x+166.85+.25*t)/span)*(1.75+.884*t)
            B(windows,.018,(i+.5)*w,101.53+dz/2,.077,w+.013,dz,celadon)
            B(frames,.083,i*w,101.53+dz/2,.077,.052,dz,pewter)
    # Frost-white running bond, drip band and a small dark projecting board.
    for a in (46,47,48):
        length,B,Q,_ = side(a)
        rows = 54
        n = round(length/.256)
        for row in range(rows):
            h = .089
            z = 92.952+(row+.5)*h
            for i in range(n+row%2):
                x = (i-.5*(row%2))*length/n
                left,right = max(x,0)+.0043,min(x+length/n,length)-.0043
                q = rng.uniform(.011,.015)
                brick.add([Q(q,u,v) for u,v in ((left,z-.04),(right,z-.04),(right,z+.04),(left,z+.04))],
                          [(0,1,2,3)],rng.choice((porcelain,porcelain,fired,fired,fired,ash)))
                stats['bricks'] += 1
        B(caps,.025,length/2,97.761,.158,length+.046,.063,white)
        B(walls,.05,.112,95.29,.116,.227,4.926,fired)
    walls.box((-102.59,-347.16,96.861),(.112,2.793,.237),bronze)
    letters('Neville V. Scarfe Education Building',(-102.526,-347.16,96.861),2.53,white)

    # Three original folded-metal studies mark the relief positions in the
    # UBC entrance photograph. No scanned or traced artwork.
    _,_,Q,_ = side(48)
    for index,k in enumerate((oxidized,aluminium,charcoal)):
        for j in range(15):
            t = j/14
            u = 4.61+index*1.76+1.08*t
            z = 95.892+.29*sin(4.93*t+index*1.9)
            r = (.707+.26*(index==1))*(.653+.347*sin(pi*t))
            ridge = .28+.143*cos(4.49*t)
            art.add([Q(.028,u,z-r),Q(ridge,u-.178,z-.201),Q(ridge,u+.116,z+.103),
                     Q(.031,u,z+r),Q(.091,u+.077,z+.019)],[(0,1,4),(1,2,4),(2,3,4)],k)

    # University Boulevard end wall. Two rows of fired mosaic tiles mark
    # each level. The outer edge of the projecting sign is the GIS face.
    ceramic = [paint('Mosaic '+str(i),c,.256,.06) for i,c in enumerate(
        ((.04,.187,.191),(.024,.079,.158),(.058,.201,.242),(.092,.146,.194),
         (.367,.042,.037),(.622,.509,.281),(.083,.119,.253)))]
    for a in (53,55,57):
        length,B,Q,_ = side(a)
        count = round(length/.111)
        for z in (96.276,100.145,104.019):
            B(walls,.016,length/2,z,.023,length,.242,mortar)
            for j in range(count):
                for row in (-1,1):
                    u = (j+.5)*length/count
                    d = .474*length/count
                    v = z+row*.057
                    art.add([Q(.032,y,h) for y,h in ((u-d,v-.054),(u+d,v-.054),(u+d,v+.054),(u-d,v+.054))],
                            [(0,1,2,3)],rng.choices(ceramic,[7,7,6,6,1,1,4])[0])
                    stats['tiles'] += 1
    letters('Neville Scarfe Building',(-112.546,-312.321,98.251),5.329,burgundy)
    letters('Faculty of Education',(-112.546,-311.368,97.782),3.418,burgundy)

    # GIS door points are projections to different wall planes. The deep
    # main recess follows the four-leaf entrance itself, not the roof line.
    for row,(x,y,n,edge) in DOORS.items():
        length,B,Q,rot = side(edge)
        q,u,_ = rot.transposed() @ (Vector((x,y,0))-Q(0,0,0))
        u = max(.636,min(length-.636,u))
        d = q if row==524 else .106
        z = 94.096 if row==524 else grade(*Q(.381,u,0).xy)+.027
        stats['door_offsets_m'][str(row)] = round((Q(d,u,0)-Vector((x,y,0))).length,4)
        w = 1.022
        B(entries,d-.042,u,z+1.472,.224,n*w+.238,2.944,dark)
        for i in range(n):
            b = u+(i+.5-n*.5)*w
            B(entries,d+.085,b,z+1.251,.054,w-.101,2.176,daylight[1])
            B(entries,d+.085,b,z+2.653,.053,w-.087,.459,daylight[2])
            for v,h in ((.121,.215),(1.039,.089),(2.383,.112),(2.921,.103)):
                B(entries,d+.141,b,z+v,.079,w-.005,h,aluminium)
            v = b+(.363 if i%2==0 else -.363)
            for h in (.86,1.275):
                entries.stem(Q(d+.119,v,z+h),Q(d+.248,v,z+h),.021,.021,pewter)
            entries.stem(Q(d+.24,v,z+.838),Q(d+.24,v,z+1.297),.022,.022,white)
        for i in range(n+1):
            B(entries,d+.146,u+(i-n/2)*w,z+1.484,.092,.091,2.96,aluminium)
        if row==524:
            for sign in (-1,1):
                for j in range(2):
                    v = u+sign*(2.662+j*1.044)
                    B(entries,d+.028,v,z+1.572,.142,1.028,3.132,daylight[2+j])
                    B(entries,d+.152,v+.518,z+1.572,.078,.063,3.13,pewter)
                    B(entries,d+.152,v,z+2.387,.079,1.039,.061,pewter)
        proxy('Door '+str(row),Q(d+.036,u,z+1.45),(.223,n*w+.142,2.9),rot)
    # Black canopy, tied return beams and steel posts beneath the overhang.
    entries.box((-118.171,-339.56,97.355),(6.66,8.808,.188),charcoal)
    for i in range(12):
        entries.box((-118.162,-343.577+.729*i,97.242),(6.547,.719,.071),pewter)
    for y in (-343.571,-335.487):
        entries.box((-118.031,y,97.145),(6.261,.168,.224),charcoal)
        for x in (-119.6,-115.69):
            entries.box((x,y,95.542),(.201,.204,3.274),charcoal)
            entries.box((x,y,94.143),(.289,.289,.102),pewter)
            proxy('Entry post',(x,y,95.575),(.213,.213,3.03))
    for x in (-119.73,-117.15,-115.55):
        for y in (-341.42,-337.59):
            entries.box((x,y,97.181),(.153,.153,.068),opal)
    # Glazed return and diagonal bracing across the northern link.
    length,B,Q,_ = side(51)
    for j in range(7):
        v = (j+.5)*length/7
        for z in (98.037,101.672):
            B(windows,.09,v,z+1.582,.194,length/7-.053,3.331,celadon)
            B(frames,.239,v-length/14,z+1.582,.121,.061,3.663,aluminium)
    for i in range(2):
        for low,high in ((98.13,104.82),(104.82,98.13)):
            frames.stem(Q(.323,i*length/2,low),Q(.323,(i+1)*length/2,high),.081,.081,white)
    for label,mesh in (('Concrete and porcelain',walls),('Window banks',windows),('Operable sash frames',frames),
                       ('Drips and copings',caps),('Roof folds and plant',roof),('Entrance metalwork',entries),
                       ('Running bond',brick),('Ceramic bands and relief studies',art)):
        put(label,mesh)
    _approach(grade,put,proxy,letters,stats,rng,frame,col,
              (walk,cast,silver,rain,pewter,dark,blue,white,aluminium,charcoal))
    for label,x,y,aim,lens in (('ScarfeFront',-98.855,-340.702,(-116.3,-341.521,96.32),22.6),
                               ('ScarfeMallView',-106.25,-328.14,(-114.35,-314.812,98.14),21.45)):
        camera(col,label,(x,y,grade(x,y)+1.64),aim,lens).parent = frame
    stats['cameras'] = [ob.name for ob in col.objects if ob.type=='CAMERA']
    stats['colliders'] = sum('collider' in ob for ob in col.objects)
    return stats


def _approach(grade,put,proxy,letters,stats,rng,frame,col,mats):
    walk,cast,silver,rain,pewter,dark,blue,white,aluminium,charcoal = mats
    treads,rails,ramp,slabs,curbs,signs,racks = (Form() for _ in range(7))

    def bar(f,p,q,r=.025,k=pewter,n=9):
        f.stem(p,q,r,r,k,n)

    def surface(name,x1,x2,y,w,z1,z2,visible):
        a,b = Vector((x1,y,z1)),Vector((x2,y,z2))
        R = Matrix.Rotation(atan2(z2-z1,x1-x2),3,'Y')
        p = (a+b)*.5+R @ Vector((0,0,-.133))
        dims = ((a-b).length,w,.266)
        proxy(name,p,dims,R)
        if visible: ramp.box(p,dims,walk,R)

    def rail(x1,x2,y,z1,z2,posts):
        bar(rails,(x1,y,z1+.953),(x2,y,z2+.953),.026)
        for i in range(posts+1):
            t = i/posts
            x,z = x1+(x2-x1)*t,z1+(z2-z1)*t
            bar(rails,(x,y,z-.063),(x,y,z+.953),.023)
            bar(rails,(x,y,z+.058),(x,y,z+.097),.058,charcoal,10)

    def flight(title,x1,x2,y,w,z1,z2,count,rail_offsets):
        # Keep each weathered nosing visible. A separate smooth incline
        # supplies capsule contact and does not replace the original TIN.
        surface(title,x1,x2,y,w,z1,z2,False)
        dx = (x1-x2)/count
        for i in range(count):
            x,z = x1-(i+.5)*dx,z1+(i+1)*(z2-z1)/count
            treads.box((x,y,z-.201),(dx,w,.402),cast if i%3==0 else walk)
            treads.box((x+.5*dx-.052,y,z+.002),(.042,w-.034,.004),rain)
            treads.box((x+.5*dx+.001,y,z-.019),(.009,w-.015,.038),pewter)
            stats['treads'] += 1
        for offset in rail_offsets:
            rail(x1,x2,y+offset,z1,z2,2)

    # Route 6886, two short flights separated by the wide terrace. The
    # photographic step count is fitted to the actual v017 terrain profile.
    ztop = 94.096
    y,w = -341.425,4.022
    offsets = (-1.89,-.797,1.88)
    flight('East stair foot',-109.46,-111.10,y,w,93.355,93.852,5,offsets)
    surface('East stair rest',-111.10,-114.55,y,w,93.852,93.852,True)
    flight('East stair head',-114.55,-115.54,y,w,93.852,ztop,3,offsets)
    for offset in offsets:
        rail(-111.10,-114.55,y+offset,93.852,93.852,2)
        bar(rails,(-115.54,y+offset,ztop+.953),(-115.871,y+offset,ztop+.953))
    # Route 4177. Keep a clear 1.8 m at the turning pad near door 524.
    surface('Upper court',-115.54,-121.485,y,w,ztop,ztop,True)
    surface('Threshold return',-116.284,-121.485,-337.533,3.762,ztop,ztop,True)
    x1,x2,y,z1 = -109.351,-116.284,-337.537,93.338
    surface('Accessible approach',x1,x2,y,2.105,z1,ztop,True)
    stats['ramp_grade'] = round((ztop-z1)/(x1-x2),4)
    for yy in (y-1.008,y+1.008):
        rail(x1,x2,yy,z1,ztop,5)
        bar(rails,(x1,yy,z1+.953),(x1+.299,yy,z1+.953))
        bar(rails,(x2,yy,ztop+.953),(x2-.291,yy,ztop+.953))
        a,b = Vector((x1,yy,z1)),Vector((x2,yy,ztop))
        R = Matrix.Rotation(atan2(ztop-z1,x1-x2),3,'Y')
        curbs.box((a+b)/2+Vector((0,0,-.049)),((b-a).length,.158,.264),silver,R)
    # North flight by projecting sign wall, GIS route 5825.
    flight('North stair',-110.29,-112.432,-328.68,5.73,93.161,94.11,7,(-2.65,1.069,2.657))
    surface('North stair rest',-112.432,-118.692,-328.68,5.73,94.11,94.11,True)
    for yy in (-331.33,-327.611,-326.023):
        bar(rails,(-112.432,yy,95.063),(-112.893,yy,95.063))
        bar(rails,(-112.893,yy,94.091),(-112.893,yy,95.063))
    put('Treads and nosings',treads)
    put('Terraces and ramp',ramp)
    put('Tubular handrails',rails,solid=True)

    # Saw cuts east of the stairs follow hardscape 692. Keep collision on
    # the terrain. Landings above the existing terrain use explicit solids.
    def path(x1,x2,y1,y2,n,m):
        for i in range(n):
            for j in range(m):
                pts = []
                for a,b in ((0,0),(1,0),(1,1),(0,1)):
                    x = x1+(x2-x1)*(i+a)/n + (.004 if not a else -.004)
                    y = y1+(y2-y1)*(j+b)/m + (.004 if not b else -.004)
                    pts.append((x,y,grade(x,y)+.016))
                slabs.add(pts+[(x,y,z-.057) for x,y,z in pts],
                          [(0,1,2),(2,3,0),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                          rng.choice((walk,walk,walk,cast)))
    path(-109.46,-99.8,-343.84,-339.87,8,3)
    path(-110.29,-99.8,-331.81,-325.78,8,5)
    path(-109.35,-107.27,-339.86,-331.82,2,7)
    put('Exposed aggregate and tooled joints',slabs)
    # GIS planting beds 2307, 2339 and 11425. Mature trees remain linked.
    for x,y,w,d,top in ((-101.276,-353.075,.159,18.31,94.163),
                        (-104.411,-343.951,6.407,.161,94.163),
                        (-104.412,-315.322,.156,16.89,93.562),
                        (-102.217,-325.528,6.815,.18,93.562),
                        (-111.212,-322.29,.187,6.141,94.322)):
        curbs.box((x,y,top-.822),(w,d,1.644),cast)
        curbs.box((x,y,top+.031),(w+.053,d+.053,.063),silver)
    put('Retaining concrete and ramp upstands',curbs,solid=True)
    # Two runs of U-racks on the hard edge from the UBC Studios F14 view.
    for near in (-345.753,-367.96):
        for j in range(18):
            x,y = -100.468,near-j*.731
            h = grade(x,y)
            for sign in (-1,1):
                q = x+.316*sign
                bar(racks,(q,y,h-.094),(q,y,h+.55),.031,pewter)
                bar(racks,(q,y,h-.029),(q,y,h+.05),.063,aluminium)
            for i in range(9):
                def arc(t):
                    return x+.316*cos(t*pi/9),y,h+.55+.316*sin(t*pi/9)
                bar(racks,arc(i),arc(i+1),.031,pewter)
            stats['racks'] += 1
            proxy('Cycle stand',(x,y,h+.423),(.679,.064,.884))
    put('Loop racks',racks)
    # Main Mall blue identifier beside the north flight, a slatted seat and
    # the steel litter bin. Lettering is mesh geometry shared by both engines.
    x,y = -99.12,-324.092
    z = grade(x,y)
    for yy in (y-.962,y+.962):
        bar(signs,(x,yy,z-.186),(x,yy,z+1.867),.061,aluminium,12)
    signs.box((x,y,z+1.291),(.083,1.879,1.041),blue)
    for t,dy,h,width in (('Neville Scarfe',-.112,1.596,1.33),('Building',-.349,1.348,.857),
                         ('Faculty of Education',-.153,1.099,1.255),('2125 Main Mall',-.332,.89,.895)):
        letters(t,(x+.051,y+dy,z+h),width,white)
    for h in (1.21,.986): signs.box((x+.046,y,z+h),(.014,1.862,.018),dark)
    x,y = -98.753,-321.66
    z = grade(x,y)
    for j in range(4):
        signs.box((x-.182+j*.126,y,z+.467),(.116,2.293,.048),silver)
        signs.box((x-.21-j*.021,y,z+.566+.106*j),(.053,2.293,.095),silver)
    for yy in (y-.864,y+.864):
        for xx in (x-.143,x+.14):
            bar(signs,(xx,yy,z-.135),(xx,yy,z+.459),.046,charcoal)
        for h in (.424,.722):
            bar(signs,(x-.257,yy,z+h),(x+.172,yy,z+h),.029,charcoal)
        bar(signs,(x+.172,yy,z+.416),(x+.172,yy,z+.722),.033,charcoal)
        bar(signs,(x-.257,yy,z+.416),(x-.257,yy,z+.911),.032,charcoal)
    x,y = -108.786,-343.632
    z = grade(x,y)
    bar(signs,(x,y,z-.081),(x,y,z+.827),.258,dark,20)
    for j in range(26):
        xx,yy = x+.278*cos(j*pi/13),y+.278*sin(j*pi/13)
        bar(signs,(xx,yy,z+.065),(xx,yy,z+.882),.021,charcoal,6)
    put('Wayfinding and street furniture',signs,solid=True)

    # Folded, per-vertex coloured leaves in the existing summer foliage shader.
    xyz,tri,colours = [],[],[]
    def leaf(p,w,h,tonal):
        i = len(xyz)
        xyz.extend((p-h,p+w,p+.18*w+h*.414,p+h,p-w,p+Vector((.013,0,0))))
        tri.extend((i+5,i+j,i+(j+1)%5) for j in range(5))
        colours.extend(tonal*k for k in (.45,.96,1.09,1.22,.86,.76))
    def clump(x,y,z,scale,colour):
        a = rng.uniform(-.63,.63)
        w = Vector((rng.uniform(-.29,.29),cos(a),sin(a)))*scale
        h = Vector((rng.uniform(-.55,.55),-sin(a),cos(a)))*scale*1.12
        leaf(Vector((x,y,z)),w,h,colour*rng.uniform(.52,1.463))
    green = np.array((.066,.161,.026))
    for x,y1,y2,base,top in ((-116.288,-325.65,-315.858,94.17,103.784),
                             (-116.594,-308.718,-303.174,93.2,104.876),
                             (-112.588,-315.727,-308.962,93.612,96.03)):
        for i in range(round((y2-y1)*67)):
            y = rng.uniform(y1,y2)
            height = top-.914*(1+sin(y*1.95))-.29*cos(y*5.12)
            z = rng.uniform(base,height)
            for j in range(6):
                v = min(y2,max(y1,y+rng.uniform(-.185,.185)))
                clump(x+rng.uniform(.031,.191),v,z+rng.uniform(-.183,.183),
                      rng.uniform(.057,.139),green)
    for x,y,w,d,h in ((-101.876,-353.047,.904,17.62,94.55),
                      (-104.508,-344.453,5.573,.659,94.46),
                      (-102.601,-324.447,5.743,1.554,93.97)):
        for _ in range(round(w*d*86)):
            a,b = x+rng.uniform(-.5,.5)*w,y+rng.uniform(-.5,.5)*d
            z = h+rng.uniform(-.328,.173)+.064*cos(b*2.848)
            clump(a,b,z,rng.uniform(.071,.171),green*.884)
    ob = _mesh(col,frame,'Scarfe planting',np.asarray(xyz),np.asarray(tri,'i'),
               'Wells | Summer foliage',{'Patina':np.asarray(colours)})
    ob.name = ob.data.name = 'Scarfe | Ivy and clipped hedges'
    ob['ground_source'] = 'UBCV 2307, 11425 and F14. Garden frame.'

"""UBC Bookstore and NCE, VBL10065. Modular exterior in the Garden frame.

The assembler must archive only BOOK and its inferred envelope, preserving
both touching neighbours. Run with GIS Python to check the plan without bpy.
See Documentation/Research/UniversityStudies_Bookstore.md for evidence.
"""
from math import atan2,cos,hypot,pi,sin
from random import Random
import numpy as np


# GIS order. The Phase 1 shell omitted the collinear first point on MSL.
RING = (
    (95.715,-356.710),(95.715,-351.569),(96.822,-351.571),(98.222,-350.116),
    (98.223,-347.372),(96.540,-347.373),(96.543,-344.682),(95.567,-344.664),
    (95.611,-335.673),(98.361,-335.666),(98.338,-308.528),(58.819,-308.432),
    (58.819,-311.502),(57.746,-311.505),(57.746,-308.567),(54.426,-308.571),
    (54.423,-310.340),(46.443,-310.315),(46.446,-325.025),(48.347,-325.030),
    (48.355,-348.083),(45.858,-348.072),(45.910,-361.648),(51.371,-361.627),
    (51.372,-365.777),(95.720,-365.803),
)
DOORS = {73:(97.229,-335.669),75:(88.379,-355.760),76:(93.188,-351.605),
         258:(67.873,-308.118),290:(45.600,-317.618),291:(47.817,-332.133),
         526:(96.733,-330.278)}
SCANS = {'Bookstore | '+key:('Architecture/concrete_wall_007_base.jpg',list(tint))
         for key,tint in (('Salt brick',(1.724,1.695,1.672)),('Pearl brick',(1.593,1.58,1.539)),
                          ('Grey brick',(1.448,1.437,1.408)),('Cast',(1.035,.971,.914)),
                          ('Mineral',(1.171,1.158,1.147)),('Runoff',(.664,.611,.562)),
                          ('Paving',(1.34,1.303,1.236)))}
SCANS['Bookstore | Fir'] = ('Architecture/fine_grained_wood_base.jpg',[1.816,1.274,.693])


def check():
    from Geo import Heights, ROT, TOWER, read, s,project
    def local(g):
        return s.transform(g,lambda xy:(xy-TOWER) @ ROT.T)
    outlines = {p['BLDG_CODE']:local(g) for p,g in read('buildings')
                if p['BLDG_CODE'] in ('BOOK','MSL','BIOL')}
    book = outlines['BOOK']
    err = s.hausdorff_distance(s.Polygon(RING).boundary,book.boundary)
    print('Footprint, drift',book.area,err)
    assert err<.001
    for other in ('BIOL','MSL'):
        print(other,'shared lengths',s.to_wkt(book.boundary.intersection(
              outlines[other].boundary),rounding_precision=3))
    for row,pt in DOORS.items():
        p,g = read('building_entraces')[row]
        assert p['BLDG_UID'] in ('VBL10065','VSBL10209','VSBL10210')
        assert local(g).distance(s.Point(pt))<.001
        print(row,p['NUM_DOORS'],round(local(g).distance(book.boundary),4))
    for row in (531,536,702,2855):
        print(row,s.to_wkt(local(read('routes')[row][1]),rounding_precision=3))
    h = Heights()
    for label,b in {'North':(78,-316,95,-311),'Cafe':(64,-323,86,-320),
                    'West':(50,-327,56,-313),'Centre':(61,-345,89,-335),
                    'Lower':(51,-360,64,-351),'South':(72,-356,89,-351)}.items():
        pts = h.cells(s.transform(s.box(*b),lambda a:a@ROT+TOWER))
        print(label,len(pts),np.quantile(h.sample(pts,True),[.1,.5,.9]).round(3))
    for point in ((-123.2504815,49.2653596),(-123.2502945,49.2651664),
                  (-123.2502929,49.2651646),(-123.2497813,49.264857)):
        print(point,((project(np.array([point]))-TOWER)@ROT.T).round(3))


def build(scene):
    import bpy
    from mathutils import Matrix,Vector
    from Campus_Access import Grade,camera,group
    import Garden_Materials as gm
    from Maquette import Form

    old, = [o for o in scene.objects if o.name.startswith('BLD_BOOK_')]
    assert old['uid']=='VBL10065' and scene.unit_settings.scale_length==1
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    local = world.inverted() @ old.matrix_world
    top = [local@v.co for v in old.data.vertices if (local@v.co).z>109.]
    corners = [min(top,key=lambda p:hypot(p.x-x,p.y-y)) for x,y in RING[1:]]
    drift = max(hypot(v.x-x,v.y-y) for v,(x,y) in zip(corners,RING[1:]))
    assert drift<.004 and len(set(tuple(v) for v in corners))==len(top)==25
    P = [RING[0]]+[tuple(p.xy) for p in corners]
    col = group(scene,'104 | University Boulevard · Bookstore and NCE','BookstoreMall')
    col['source_uid'] = old['uid']
    col['sources'] = 'UBCV BOOK, omb DP 2012 A101 A102 A201, UBC Properties, UBC Studios 2019, NRCan DSM'
    rng = Random(10065)
    terrain = Grade(scene)
    stats = dict(uid=old['uid'],corner_drift_m=round(drift,6),panes=0,bricks=0,
                 frit_runs=0,door_offset_m={},racks=0,patio_sets=0)
    def grade(x,y):
        return terrain(*(world@Vector((x,y,0))).xy)
    def put(label,f,solid=False,bevel=0.):
        obj = gm.asset(col,'Bookstore | '+label,f,bevel,np.mean(f.v,axis=0))
        obj.parent = frame
        if solid: obj['collider'] = 'mesh'
        if bevel: obj.modifiers[0].segments = 2
        return obj
    def proxy(label,p,dims,R=None):
        obj = bpy.data.objects.new('Bookstore | '+label,None)
        col.objects.link(obj)
        obj.parent = frame
        obj.location = p
        obj.empty_display_size = .025
        if R is not None: obj.rotation_euler = R.to_euler()
        obj['collider'] = 'box'
        obj['size_m'] = list(dims)
    def use(tag,size=1.):
        k = 'book_'+tag
        gm.materials[k] = bpy.data.materials[tag]
        gm.meters[k] = size
        return k
    def scan(tag):
        template = 'Garden | Cedar' if tag.endswith('Fir') else 'Garden | Coping'
        mat = bpy.data.materials[template].copy()
        mat.name = tag
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*SCANS[tag][1],1.)
        return use(tag,2.49)
    def paint(name,rgb,rough=.431,metal=.263):
        k = 'book_'+name
        gm.basic(k,rgb,rough,metal,'Bookstore | '+name)
        return k
    salt,pearl,grey,cast,mineral,rain,paving,fir = [scan(k) for k in SCANS]
    glass = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    dark = use('IBLC | Shadow')
    zinc = use('Garden | Pewter')
    aluminium = use('Garden | Aluminium')
    slate = use('Garden | Slate')
    opal = use('Barber | Opal')
    white = paint('Powder coat',(.703,.738,.74),.36,.24)
    silver = paint('Clear anodized',(.486,.491,.492),.341,.529)
    rubber = paint('Silicone',(.021,.023,.026),.684,.053)
    lime = paint('Chartreuse enamel',(.571,.667,.049),.338,.265)
    ceramic = paint('Ceramic frit',(.494,.534,.521),.421,.119)
    shale = paint('Sill bronze',(.164,.128,.086),.394,.487)

    def mass(label,plan,z1,z2,mat):
        pts = [P[i] if isinstance(i,int) else i for i in plan]
        n = len(pts)
        assert sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))>0,label
        f = Form()
        f.add([(x,y,z) for z in (z1,z2) for x,y in pts],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat)
        f.add([(x,y,z2) for x,y in pts],[tuple(range(n))],slate)
        f.add([(x,y,z1) for x,y in pts],[tuple(reversed(range(n)))],mineral)
        ob = put(label,f,True)
        ob['replaces_uid'] = old['uid']
        ob['top_m'] = z2
    def block(label,x1,x2,y1,y2,z1,z2,k):
        mass(label,[(x1,y1),(x2,y1),(x2,y2),(x1,y2)],z1,z2,k)
    # West stair core and bridge. The ground-floor lane follows route 2855
    # between Biology's x=46.44 party line and this recessed x=48.35 wall.
    mass('West core',[20,(57.746,-348.08),14,15,16,(48.347,-310.326),19],84.65,101.053,cast)
    mass('Biology party return',[17,18,19,(48.347,-310.326)],92.84,101.053,cast)
    mass('North masonry',[(57.746,-327.55),(72.562,-327.55),(72.562,-308.465),
                          11,12,13],84.65,93.85,grey)
    block('North storefront',72.562,94.394,-327.55,-312.486,84.65,90.271,dark)
    block('East entrance',94.394,96.667,-335.666,-323.535,84.65,90.271,dark)
    mass('Corner cantilever',[(72.562,-323.535),(98.349,-323.535),10,
                               (72.562,-308.465)],90.271,93.85,dark)
    block('Cafe return',72.562,94.394,-327.55,-323.535,90.271,91.85,mineral)
    mass('Anodized return',[(94.394,-335.668),9,(98.349,-323.535),(94.394,-323.535)],
         90.271,93.85,grey)
    mass('Original teaching wing',[(57.746,-348.08),(88.309,-348.08),(88.309,-351.568),
                                  1,2,3,4,5,6,7,8,(94.394,-335.668),(94.394,-327.55),
                                  (57.746,-327.55)],84.65,101.033,cast)
    block('Setback laboratory',61.723,93.127,-347.568,-334.481,101.033,104.212,mineral)
    # MSL touches the lower and eastern party boundaries. Leave an open
    # approach from East Mall to the two subbuilding doors under the return.
    mass('Service court',[21,22,23,24,(66.267,-365.786),(66.267,-348.08),20],
         84.65,93.912,cast)
    mass('Southern link',[(66.267,-365.786),25,0,(88.309,-356.71),(88.309,-348.08),
                          (66.267,-348.08)],84.65,100.933,cast)
    block('East underpass',88.309,95.714,-356.71,-351.568,92.866,100.933,cast)
    masonry,window,joints,soffit,txt,frit,doors,service = (Form() for _ in range(8))
    def side(x,y,angle):
        R = Matrix.Rotation(angle,3,'Z')
        p = Vector((x,y,0))
        def Q(d,u,z): return p+R@Vector((d,u,z))
        def B(f,d,u,z,depth,w,h,k): f.box(Q(d,u,z),(depth,w,h),k,R)
        return Q,B,R
    def word(body,x,y,z,width,angle=0.,colour=white):
        face = bpy.data.curves.new('BOOK letters','FONT')
        face.body = body
        face.align_x = face.align_y = 'CENTER'
        face.resolution_u = 3
        face.extrude = .016
        temp = bpy.data.objects.new('BOOK letters',face)
        col.objects.link(temp)
        try:
            mesh = bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(temp,do_unlink=True)
            bpy.data.curves.remove(face)
        factor = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        R = Matrix.Rotation(angle,3,'Z')
        verts = [Vector((x,y,z))+R@Vector((v.co.z,v.co.x,v.co.y))*factor for v in mesh.vertices]
        faces = [tuple(t.vertices) for t in mesh.loop_triangles if t.area>1e-10]
        bpy.data.meshes.remove(mesh)
        txt.add(verts,faces,colour)
    def bond(x,y,angle,length,bottom,cap):
        Q,B,_ = side(x,y,angle)
        rows = round((cap-bottom)/.085)
        n = round(length/.254)
        for row in range(rows):
            z = bottom+(row+.5)*(cap-bottom)/rows
            h = (cap-bottom)/rows*.451
            for j in range(n+row%2):
                u = (j-.5*(row%2))*length/n
                a,b = max(0.,u)+.004,min(length,u+length/n)-.004
                d = rng.uniform(.014,.018)
                masonry.add([Q(d,v,t) for v,t in ((a,z-h),(b,z-h),(b,z+h),(a,z+h))],
                            [(0,1,2,3)],rng.choice((salt,salt,pearl,pearl,pearl,grey)))
                stats['bricks'] += 1
    def curtain(x,y,angle,w,n,z1,z2,printed=False):
        Q,B,_ = side(x,y,angle)
        span = w/n
        for j in range(n):
            u = (j+.5)*span
            B(window,.052,u,(z1+z2)/2,.081,span-.027,z2-z1,glass[rng.choice((0,1,2,3,1))])
            stats['panes'] += 1
            if printed:
                # Approximate the alphabetic frit as small interrupted strokes
                # at normal viewing distance. Use a narrower edge at each joint.
                for row in range(51):
                    base = z1+.081+row*(z2-z1-.139)/51
                    a = j*span+.049+rng.uniform(0,.043)
                    while a<(j+1)*span-.098:
                        b = min((j+1)*span-.043,a+rng.uniform(.099,.342))
                        h = rng.uniform(.009,.015)
                        frit.add([Q(.096,v,t) for v,t in ((a,base),(b,base),(b,base+h),(a,base+h))],
                                 [(0,1,2,3)],ceramic)
                        stats['frit_runs'] += 1
                        a = b+rng.uniform(.019,.072)
        for j in range(n+1):
            u = j*span
            B(joints,.094,u,(z1+z2)/2,.109,.042,z2-z1,rubber)
            B(joints,.153,u,(z1+z2)/2,.026,.027,z2-z1,silver)
        for z in (z1,z2):
            B(joints,.081,w/2,z,.209,w+.054,.113,aluminium)
        if printed:
            B(joints,.079,w/2,z1+.116,.091,w,.166,white)
            B(joints,.035,w/2,z2-.177,.149,w,.215,silver)
        else:
            B(joints,.138,w/2,z2-.596,.062,w,.041,aluminium)
    def entry(key,x,y,z,angle,n,wordmark=False):
        Q,B,R = side(x,y,angle)
        w = 1.011*n
        if key in DOORS: stats['door_offset_m'][str(key)] = round(hypot(x-DOORS[key][0],y-DOORS[key][1]),4)
        B(doors,.031,0,z+1.323,.135,w+.204,2.667,dark)
        for i in range(n):
            u = (i+.5-n*.5)*1.011
            B(doors,.128,u,z+1.327,.061,.942,2.544,glass[1])
            for h,t in ((.132,.221),(1.016,.061),(2.56,.131)):
                B(doors,.178,u,z+h,.098,1.016,t,aluminium)
            b = u+(.359 if not i%2 else -.359)
            for h in (.767,1.254):
                doors.stem(Q(.186,b,z+h),Q(.293,b,z+h),.019,.019,zinc)
            doors.stem(Q(.291,b,z+.745),Q(.291,b,z+1.276),.022,.022,silver)
            B(doors,.163,u,z+1.481,.008,.213,.041,white)
        for j in range(n+1):
            B(doors,.178,(j-n*.5)*1.011,z+1.32,.115,.098,2.651,white)
        proxy('Door '+str(key),Q(.104,0,z+1.282),(.245,w+.144,2.57),R)
        if wordmark:
            B(doors,.141,-1.571,z+2.725,.112,.956,.469,dark)
            word('6200',x+.212,y-1.571,z+2.801,.481)
            word('University Boulevard',x+.212,y-1.571,z+2.642,.814)
            word('UBC bookstore',x+.174,y+3.748,z+2.519,3.494)

    # The 2012 permit gives 25.775 m of high glazing on the north and
    # 15.05 m around the corner. The UBC outline fixes the outer joint.
    curtain(98.337,-308.43,pi/2,25.775,17,90.377,93.763,True)
    curtain(98.352,-323.535,0,15.019,10,90.377,93.763,True)
    curtain(94.454,-312.486,pi/2,21.883,14,86.758,90.206)
    curtain(94.394,-323.535,0,11.049,7,86.758,90.206)
    curtain(96.667,-323.535,pi/2,2.272,2,86.852,90.19)
    curtain(96.662,-331.946,0,8.411,6,87.015,90.199)
    curtain(71.931,-308.419,pi/2,6.939,5,87.565,90.215)
    bond(72.558,-308.421,pi/2,13.721,90.204,93.793)
    bond(64.973,-308.421,pi/2,6.139,87.48,90.204)
    bond(72.559,-308.421,pi/2,.596,87.48,90.204)
    bond(98.367,-335.665,0,12.125,90.387,93.788)
    bond(98.367,-335.665,0,3.717,87.028,90.387)
    bond(98.361,-331.938,pi/2,1.674,87.028,90.387)
    # True timber reveals on both returns. Keep the corner clear of posts.
    for j in range(194):
        soffit.box((72.619+j*.1327,-310.452,90.248),(.128,4.058,.077),fir)
    for j in range(84):
        soffit.box((96.382,-312.54-j*.131,90.248),(3.979,.126,.077),fir)
    for j in range(92):
        soffit.box((97.499,-323.62-j*.131,90.237),(1.706,.125,.075),fir)
    for x in (76.125,82.103,88.036,93.591,96.931):
        soffit.box((x,-310.277,90.193),(.153,3.268,.068),slate)
        soffit.box((x,-310.277,90.154),(.071,3.198,.041),opal)
    for x,y,w,d in ((78.563,-308.464,39.822,.318),(98.37,-322.079,.309,27.338)):
        soffit.box((x,y,93.85),(w,d,.135),silver)
        soffit.box((x,y,90.302),(w,d,.136),white)
    entry(526,96.733,-330.278,grade(96.956,-330.278)+.034,0,2,True)
    entry(258,67.873,-308.324,87.682,pi/2,1)
    entry('Cafe',84.412,-312.371,grade(84.412,-312.121)+.034,pi/2,1)
    entry('North pair',91.108,-312.371,grade(91.108,-312.121)+.034,pi/2,2)
    entry(75,88.379,-355.59,88.825,0,2)
    entry(76,93.188,-351.605,88.825,-pi/2,1)
    entry(291,48.236,-332.133,grade(47.943,-332.133)+.033,pi,1)
    # Row 73 belongs to the underside of the projecting upper bay. Carry
    # the exterior wall beneath the wing only here. Row 290 falls inside
    # Biology's retained footprint and remains unresolved.
    block('Exit recess',96.667,98.347,-335.549,-331.946,84.65,90.271,grey)
    entry(73,97.229,-335.669,grade(97.229,-335.975)+.034,-pi/2,2)
    # Original block seen above the glass extension. Narrow horizontal
    # ribbons, operable highlights, concrete fascia and roof support rails.
    for x,y,angle,w,n,lo,hi in ((94.355,-327.542,pi/2,36.547,24,94.177,96.187),
                               (57.732,-308.542,pi/2,3.247,2,94.083,96.169),
                               (57.65,-327.432,0,15.48,10,94.136,96.114),
                               (48.314,-325.033,pi,22.925,13,93.524,95.402),
                               (95.546,-344.644,0,8.951,6,92.721,94.621),
                               (95.546,-344.644,0,8.951,6,96.885,98.653)):
        curtain(x,y,angle,w,n,lo,hi)
        Q,B,R = side(x,y,angle)
        for i in range(n):
            if i%3:
                B(joints,.145,(i+.5)*w/n,hi-.438,.125,w/n-.297,.551,dark)
                B(joints,.215,(i+.5)*w/n,hi-.438,.058,w/n-.439,.406,mineral)
        for z in (lo-.132,hi+.124):
            B(service,.087,w/2,z,.354,w+.041,.231,cast)
    for i in range(4):
        x = 59.97+i*8.925
        for z in (97.043,100.602):
            service.box((x+4.357,-327.481,z),(8.898,.137,.022),rain)
        service.box((x,-327.483,98.681),(.021,.141,4.255),rain)
    for x,y,n in ((56.203,-319.34,5),(70.012,-338.05,5),(87.652,-339.27,4)):
        z = 101.053 if x<58 else 104.212
        for j in range(n):
            v = y+j*.463
            service.stem((x,v,z-.086),(x,v,z+2.225),.088,.075,aluminium,10)
        service.box((x,y+(n-1)*.2315,z+.75),(.257,n*.474,.093),slate)
    for i in range(18):
        service.box((53.896,-349.318-i*.63,93.933),(9.322,.039,.058),zinc)
    # East Mall cycle parking and a shallow service grille. Keep the
    # approach axis 702 and the entire sidewalk at x=103.7 unobstructed.
    racks = Form()
    for j in range(12):
        x,y = 99.67,-334.942+j*.342
        z = grade(x,y)
        for sign in (-1,1):
            u = x+.291*sign
            racks.stem((u,y,z-.117),(u,y,z+.577),.026,.026,silver)
            racks.stem((u,y,z-.027),(u,y,z+.036),.059,.059,zinc)
        def arc(i): return (x+.291*cos(i*pi/8),y,z+.577+.291*sin(i*pi/8))
        for i in range(8):
            racks.stem(arc(i),arc(i+1),.026,.026,silver)
        proxy('Cycle hoop',(x,y,z+.408),(.641,.065,.852))
        stats['racks'] += 1
    for label,f in (('Pearl running bond',masonry),('Curtain wall',window),
                    ('Anodized pressure plates',joints),('Fir soffit and flashing',soffit),
                    ('Street lettering',txt),('Frit strokes',frit),('Entry metal',doors),
                    ('Legacy office wing',service),('East cycle hoops',racks)):
        put(label,f)
    red = paint('Valve red',(.608,.046,.012),.482,.207)
    yellow = paint('Valve yellow',(.768,.429,.073),.412,.186)
    _court(grade,put,proxy,stats,rng,(paving,mineral,cast,rain,zinc,silver,slate,lime,fir,shale,red,yellow))
    for label,x,y,aim,lens in (('BookstoreNorth',75.224,-289.778,(79.319,-308.641,90.54),18.51),
                               ('BookstoreEast',103.307,-323.261,(96.763,-329.287,89.423),18.35)):
        camera(col,label,(x,y,grade(x,y)+1.64),aim,lens).parent = frame
    stats['colliders'] = sum('collider' in ob for ob in col.objects)
    stats['cameras'] = [ob.name for ob in col.objects if ob.type=='CAMERA']
    return stats


def _court(grade,put,proxy,stats,rng,mats):
    from Maquette import Form
    from mathutils import Matrix,Vector
    paving,mineral,cast,rain,zinc,silver,slate,lime,fir,shale,red,yellow = mats
    rails,stairs,deck,path,sets,site = (Form() for _ in range(6))

    def surface(name,x1,x2,y,w,z1,z2,visible=True):
        a,b = Vector((x1,y,z1)),Vector((x2,y,z2))
        R = Matrix.Rotation(atan2(z2-z1,x1-x2),3,'Y')
        p = (a+b)*.5+R@Vector((0,0,-.143))
        dims = ((b-a).length,w,.286)
        proxy(name,p,dims,R)
        if visible: deck.box(p,dims,paving,R)

    def handrail(x1,x2,y,z1,z2,count):
        rails.stem((x1+.008,y,z1+.935),(x2-.008,y,z2+.935),.027,.027,silver)
        for i in range(count+1):
            t = i/count
            u,h = x1+(x2-x1)*t,z1+(z2-z1)*t
            rails.stem((u,y,h-.057),(u,y,h+.937),.022,.022,zinc)
            rails.stem((u,y,h-.016),(u,y,h+.035),.062,.059,silver)
        rails.stem((x2,y,z2+.935),(x2-.335,y,z2+.935),.027,.027,silver)
        rails.stem((x2-.335,y,z2+.936),(x2-.335,y,z2-.029),.022,.022,zinc)

    def steps(name,x1,x2,y,w,z1,z2,count):
        surface(name,x1,x2,y,w,z1,z2,False)
        for i in range(count):
            run = (x1-x2)/count
            x,z = x1-(i+.5)*run,z1+(z2-z1)*(i+1)/count
            stairs.box((x,y,z-.353),(run,w,.706),cast)
            stairs.box((x+run/2-.041,y,z+.003),(.044,w-.037,.006),rain)
            stairs.box((x+run/2+.006,y,z-.021),(.012,w-.037,.042),silver)
        for yy in (y-w*.5+.135,y+w*.5-.135):
            handrail(x1,x2,yy,z1,z2,2)
        stats[name+'_risers'] = count

    # Routes 531 and 536 end at two different doorways under a common
    # covered pad. The southern edge stays inside the MSL party boundary.
    y,top = -355.53,88.825
    low = grade(103.65,y)+.024
    stats['ramp_grade'] = round((top-low)/(103.65-94.2),5)
    surface('NCE incline',103.65,94.2,y,2.04,low,top)
    for yy in (y-.929,y+.929):
        handrail(103.65,94.2,yy,low,top,7)
        R = Matrix.Rotation(atan2(top-low,9.45),3,'Y')
        deck.box((98.925,yy,(low+top)*.5-.112),(hypot(top-low,9.45),.147,.387),cast,R)
    surface('Covered ramp landing',94.2,88.325,y,2.04,top,top)
    steps('NCE stair',102.98,101.61,-353.04,2.938,grade(102.98,-353.04)+.015,top,4)
    surface('Covered stair landing',101.61,88.325,-353.04,2.94,top,top)
    # Outer cheek and raised capping at the exposed edge of the landing.
    deck.box((98.704,-351.696,top-.429),(5.799,.155,1.059),cast)
    handrail(101.589,96.119,-351.694,top,top,5)
    # Three visible risers on the north terrace in the UBC Studios survey.
    steps('Patio stair',75.026,73.847,-305.453,5.773,grade(75.026,-305.453)+.014,87.682,3)
    surface('Patio landing',73.847,65.09,-305.453,5.773,87.682,87.682)
    put('Risers and nosing strips',stairs)
    put('NCE and patio handrails',rails,True)
    put('Slabs and cheeks',deck)

    # Individual tile corners sample exactly the same TIN as the pedestrian
    # collision. Keep the large north lawn panels and eastern bed exposed.
    def panels(x1,x2,y1,y2,n,m):
        for i in range(n):
            for j in range(m):
                pts = []
                for a,b in ((0,0),(1,0),(1,1),(0,1)):
                    x = x1+(x2-x1)*(i+a)/n+.005*(1-2*a)
                    y = y1+(y2-y1)*(j+b)/m+.005*(1-2*b)
                    pts.append((x,y,grade(x,y)+.017))
                path.add(pts+[(x,y,z-.058) for x,y,z in pts],
                         [(0,1,2),(2,3,0),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                         rng.choice((paving,paving,paving,mineral)))
    panels(75.026,98.427,-312.42,-298.09,19,12)
    panels(65.09,75.026,-302.56,-298.09,8,4)
    panels(98.427,103.563,-335.627,-298.09,4,31)
    panels(96.781,98.427,-331.931,-323.541,2,7)
    panels(94.502,98.427,-323.532,-312.422,3,9)
    stats['paving_panels'] = len(path.v)//8
    put('Scored sidewalk panels',path)

    def set_pair(x,y,angle,paint):
        pos = Vector((x,y,grade(x,y)+.017))
        R = Matrix.Rotation(angle,3,'Z')
        def q(u,v,z): return pos+R@Vector((u,v,z))
        def b(u,v,z,w,d,h,k): sets.box(q(u,v,z),(w,d,h),k,R)
        def rod(a,b,r=.014,k=paint): sets.stem(q(*a),q(*b),r,r,k,6)
        b(0,0,.733,.641,.637,.028,paint)
        for i in (-1,1):
            for j in (-1,1):
                rod((i*.251,j*.234,-.043),(-i*.244,j*.234,.722),.013,paint)
            rod((i*.251,-.254,.689),(i*.251,.254,.689),.015,paint)
            # Two folded steel chairs with separate slats and crossed legs.
            u = i*rng.uniform(.631,.773)
            for v in (-.175,.175):
                rod((u-i*.191,v,-.044),(u+i*.238,v,.829),.013)
                rod((u+i*.167,v,-.044),(u-i*.18,v,.432),.013)
                rod((u-i*.197,v,.425),(u+i*.178,v,.425))
            for t in range(5): b(u+i*(t-2)*.083,0,.446,.073,.413,.017,paint)
            for t in range(3): b(u+i*(.165+.045*t),0,.668+t*.075,.021,.414,.059,paint)
            rod((u+i*.118,-.167,.233),(u+i*.118,.167,.233),.012,zinc)
            proxy('Folding chair',q(u,0,.366),(.426,.417,.746),R)
        proxy('Patio table',q(0,0,.357),(.641,.637,.741),R)
        stats['patio_sets'] += 1

    for x,y in ((77.34,-303.557),(80.165,-304.687),(84.441,-303.466),(87.416,-304.948),
                (92.75,-301.965),(95.921,-302.777),(95.378,-306.021),(92.528,-305.849),
                (78.862,-299.887),(81.634,-300.323),(85.721,-300.036)):
        set_pair(x,y,rng.uniform(-1.23,1.21),lime if y<-301 else slate)
    put('Folding terrace furniture',sets)
    # The open corner has a hydrant and dark bollards, with no columns.
    for y in (-300.139,-302.379,-304.619,-306.859):
        x = 100.328
        z = grade(x,y)
        for a,b,r1,r2,k in ((-.079,.057,.111,.099,zinc),(.057,.773,.078,.078,slate),
                            (.773,.814,.078,.078,mineral),(.814,.864,.078,.041,slate)):
            site.stem((x,y,z+a),(x,y,z+b),r1,r2,k,12)
        proxy('Bollard',(x,y,z+.417),(.161,.161,.88))
    x,y = 99.643,-301.094
    z = grade(x,y)+.013
    site.stem((x,y,z-.071),(x,y,z+.024),.473,.473,zinc,24)
    for a,b,r1,r2,k in ((.023,.104,.182,.182,red),(.104,.648,.13,.13,red),
                        (.648,.707,.161,.161,red),(.707,.8,.147,.054,yellow),
                        (.79,.847,.041,.041,yellow)):
        site.stem((x,y,z+a),(x,y,z+b),r1,r2,k,14)
    for j in (-1,1):
        site.stem((x,y,z+.492),(x+j*.179,y,z+.492),.069,.069,red,12)
        site.stem((x+j*.179,y,z+.492),(x+j*.208,y,z+.492),.086,.086,shale,10)
    proxy('Hydrant',(x,y,z+.41),(.416,.341,.821))
    put('East Mall fixtures',site)


if __name__ == '__main__':
    check()

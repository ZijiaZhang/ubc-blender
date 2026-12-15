"""AMS Student Nest, 6133 University Boulevard, VBL10407.

Runs in the Blender campus increment, with separate garden and knoll
planting by Landscape. The driver retires NEST only after a successful
build. The standalone check uses the GIS Python and leaves no products.
"""
from math import atan2,cos,hypot,pi,sin
from random import Random
import numpy as np


RING = ((231.626,-179.104),(231.640,-154.084),(176.193,-154.034),
        (176.221,-179.493),(176.855,-179.491),(176.855,-178.675),
        (182.589,-178.626),(182.640,-218.703),(176.699,-218.433),
        (176.716,-217.461),(176.185,-217.618),(176.300,-246.920),
        (198.074,-246.957),(198.074,-249.220),(201.454,-249.216),
        (207.812,-273.185),(209.188,-273.194),(209.185,-275.029),
        (231.784,-274.910),(231.684,-232.825),(229.323,-232.900),
        (229.297,-179.109))
DOORS = {19:(205.135,-160.994),20:(182.381,-172.064),117:(218.352,-206.431),
         273:(176.297,-221.595),700:(176.298,-230.539),1454:(204.814,-248.986)}
SCANS = {'Nest | '+k: ('Architecture/concrete_wall_007_base.jpg',list(t))
         for k,t in (('Precast',(.971,.972,.951)),('Satin concrete',(1.178,1.157,1.137)),
                     ('Weathered',(.557,.53,.477)),('Paving',(1.225,1.199,1.188)),
                     ('Dark inset',(.531,.527,.541)),('Lining',(1.523,1.545,1.563)),
                     ('Iron oxide',(.377,.261,.237)),('Red earth',(.493,.328,.271)),
                     ('Aubergine',(.336,.231,.234)))}
SCANS['Nest | Fir'] = ('Architecture/fine_grained_wood_base.jpg',[1.682,1.053,.569])


def check():
    from Geo import Heights, ROT, TOWER, project, read, s
    def local(g):
        return s.transform(g,lambda xy:(xy-TOWER)@ROT.T)
    def source(g):
        return s.transform(g,lambda xy:xy@ROT+TOWER)
    plans = {p['BLDG_CODE']:local(g) for p,g in read('buildings')
             if p['BLDG_CODE'] in ('LIFE','ALUM','NEST','ULOT')}
    geom = plans['NEST']
    err = s.hausdorff_distance(geom.boundary,s.Polygon(RING).boundary)
    print('Area, ring drift',geom.area,err)
    assert err<.001
    for code in ('LIFE','ALUM','ULOT'):
        print('Clearance',code,geom.distance(plans[code]))
        assert geom.disjoint(plans[code])
    for row,point in DOORS.items():
        p,g = read('building_entraces')[row]
        assert p['BLDG_UID']=='VBL10407' and local(g).distance(s.Point(point))<.001
        print(row,p['NUM_DOORS'],local(g).distance(geom.boundary))
    for row in (850,1123,1670,1672,1726,5291,5292,5293,5874,5876,6792,7035,7036):
        p,g = read('routes')[row]
        print(row,p['ROAD_TYPE'],p['STAIRS'],s.to_wkt(local(g),rounding_precision=2))
    h = Heights()
    for title,bounds in (('Sawtooth',(183,-211,202,-167)),('North terrace',(183,-162,201,-155)),
                         ('Gallery',(210,-228,222,-166)),('Canopy',(210,-272,229,-252)),
                         ('Garden',(180,-243,195,-219)),('Services',(209,-241,220,-235))):
        pts = h.cells(source(s.box(*bounds)))
        print(title,len(pts),np.quantile(h.sample(pts,True),[.1,.5,.9]).round(3))
    requested = (-123.24916663,49.26597595)
    resolved = (-123.2492068,49.2659067)
    p = project(np.array([requested,resolved]))
    print('E11',((p-TOWER)@ROT.T).round(3),np.linalg.norm(p[0]-p[1]))


def build(scene):
    import bpy
    from mathutils import Matrix,Vector
    import Garden_Materials as gm
    from Maquette import Form
    from Campus_Access import Grade,camera,group
    old, = [o for o in scene.objects if o.name.startswith('BLD_NEST_')]
    assert old['uid']=='VBL10407' and scene.unit_settings.scale_length==1.
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    local = world.inverted()@old.matrix_world
    v = [local@p.co for p in old.data.vertices if (local@p.co).z>117.]
    corners = [min(v,key=lambda p:hypot(p.x-x,p.y-y)) for x,y in RING]
    drift = max(hypot(p.x-x,p.y-y) for p,(x,y) in zip(corners,RING))
    assert drift<.004 and len(set(tuple(p) for p in corners))==len(v)==22
    P = [tuple(p.xy) for p in corners]
    col = group(scene,'132 | University Boulevard · AMS Student Nest','NestMall')
    col['source_uid'] = old['uid']
    col['sources'] = 'UBCV NEST, VBST10509, DP10040, UCOM08, DIALOG, UBC Studios, E11'
    stats = dict(uid=old['uid'],corner_drift_m=round(drift,6),panes=0,slots=0,
                 door_offset_m={},glulam_teeth=0,pv_panels=0,treads=0)
    rng = Random(10407)
    site = Grade(scene)
    def grade(x,y): return site(*(world@Vector((x,y,0))).xy)
    def put(label,f,solid=False,bevel=0.):
        ob = gm.asset(col,'Nest | '+label,f,bevel,np.mean(f.v,axis=0))
        ob.parent = frame
        if solid: ob['collider']='mesh'
        if bevel: ob.modifiers[0].segments=2
        return ob
    def proxy(label,p,dims,R=None):
        ob = bpy.data.objects.new('Nest | '+label,None)
        col.objects.link(ob)
        ob.parent = frame
        ob.location = p
        ob.empty_display_size = .025
        if R is not None: ob.rotation_euler = R.to_euler()
        ob['collider'] = 'box'
        ob['size_m'] = list(dims)
    def use(tag,size=1.):
        key='nest_'+tag
        gm.materials[key] = bpy.data.materials[tag]
        gm.meters[key] = size
        return key
    def scan(tag):
        base = 'Garden | Cedar' if tag.endswith('Fir') else 'Garden | Coping'
        mat = bpy.data.materials[base].copy()
        mat.name = tag
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*SCANS[tag][1],1.)
        return use(tag,2.418)
    def paint(title,rgb,rough=.435,metal=.262):
        key='nest_'+title
        gm.basic(key,rgb,rough,metal,'Nest | '+title)
        return key
    cast,satin,rain,paving,inset,white,oxide,earth,plum,fir = [scan(k) for k in SCANS]
    zinc = use('Garden | Pewter')
    silver = use('Garden | Aluminium')
    slate = use('Garden | Slate')
    opal = use('Barber | Opal')
    dark = use('IBLC | Shadow')
    glass = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    neoprene = paint('Neoprene',(.014,.02,.027),.684,.054)
    flash = paint('Pale metal',(.627,.659,.661),.338,.485)
    blue = paint('Ocean spandrel',(.051,.133,.166),.147,.387)
    seam = paint('Seamed zinc',(.406,.431,.452),.421,.566)
    solar = paint('Solar glass',(.036,.051,.088),.146,.459)
    yellow = paint('Traffic enamel',(.816,.554,.079),.467,.129)

    def point(p): return P[p] if isinstance(p,int) else p
    def edge(a,b):
        x,y = point(a)
        u,v = point(b)
        R = Matrix.Rotation(atan2(v-y,u-x),3,'Z')
        base = Vector((x,y,0))
        def pt(s,d,z):return base+R@Vector((s,-d,z))
        def box(f,s,d,z,w,depth,h,k):f.box(pt(s,d,z),(w,depth,h),k,R)
        return hypot(u-x,v-y),pt,box,R
    def mass(label,plan,base,cap,side,under=white,top=inset):
        pts = [point(i) for i in plan]
        n = len(pts)
        assert sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))>0,label
        f = Form()
        f.add([(x,y,z) for z in (base,cap) for x,y in pts],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],side)
        f.add([(x,y,cap) for x,y in pts],[tuple(range(n))],top)
        f.add([(x,y,base) for x,y in pts],[tuple(reversed(range(n)))],under)
        ob = put(label,f,True)
        ob['replaces_uid'] = old['uid']
        ob['top_m'] = cap
    def rect(label,x1,x2,y1,y2,z1,z2,k,under=white):
        mass(label,[(x1,y1),(x2,y1),(x2,y2),(x1,y2)],z1,z2,k,under)
    # Six measured threshold groups. Continuous public routes run below
    # the projecting northwest and southern floors. Keep the covered
    # driveway between University Boulevard and the curved shopfront.
    nw = (182.381,-160.994)
    ne = (229.303,-160.994)
    n0,n1 = (182.381,-178.629),(229.303,-178.629)
    w0,w1 = (182.591,-178.629),(182.639,-218.603)
    e0,e1 = (218.352,-193.617),(218.352,-216.883)
    e2,e3 = (229.307,-193.617),(229.307,-216.883)
    e4 = (229.307,-218.603)
    mass('North threshold',[n0,n1,ne,nw],83.064,92.691,dark)
    mass('Commons atrium',[w1,e4,e3,e1,e0,e2,n1,w0],82.63,92.691,dark)
    # Polygonal glass follows the rounded retail corners seen beneath
    # the upper floors. Facets double as collision without a bulk proxy.
    west = (176.297,-218.617)
    arc = [(185.198+8.901*cos(pi+i*pi/20),-234.288+8.901*sin(pi+i*pi/20)) for i in range(11)]
    retail = [(215.929+13.378*cos(1.5*pi+j*pi/24),-235.608+13.378*sin(1.5*pi+j*pi/24))
              for j in range(13)]
    south = [west]+arc+[(198.074,-243.189),(198.074,-248.986)]+retail+[e4]
    mass('Rounded exterior shopfronts',south,82.73,92.691,dark)
    # Upper outline. Main roof from 83.03 + 30.15, independently supported
    # by the DSM. The former shell applied that height at street grade.
    rect('Atrium backing',182.607,204.451,-218.607,-178.629,92.691,108.073,dark)
    mass('North end',[6,(204.451,-178.629),(204.451,-154.061),
                      2,3,4,5],92.691,103.018,plum)
    rect('North roof return',182.371,204.451,-178.629,-154.212,103.018,106.933,white)
    mass('East upper gallery',[20,21,0,1,(204.451,-154.061),(204.451,-232.900)],
         92.691,109.093,seam)
    rect('Great Hall screen',204.452,225.933,-232.107,-163.985,109.093,113.18,white)
    mass('Roof garden wing',[10,11,12,13,14,(204.451,-249.216),(204.451,-218.603),
                             7,8,9],92.691,103.,plum,white,paving)
    mass('Arrival canopy',[(201.454,-249.216),15,16,17,18,19,20,
                           (204.451,-232.900),(204.451,-249.216)],92.691,103.,slate)
    rect('South services',198.618,220.719,-245.702,-232.944,103.,108.738,seam)
    panes,joints,frames,soffit,doors,letters,service,screens,columns = (Form() for _ in range(9))
    def glasswall(a,b,n,levels,kind='clear'):
        length,pt,B,R = edge(a,b)
        pitch = length/n
        for j in range(n):
            for row,(lo,hi) in enumerate(zip(levels,levels[1:])):
                k = blue if kind=='shade' and row==0 else glass[rng.choice((0,1,2,3,3))]
                B(panes,(j+.5)*pitch,.064,(lo+hi)*.5,pitch-.022,.085,hi-lo-.025,k)
                stats['panes'] += 1
                if kind=='shade' and row==1 and j%2==0:
                    for h in (hi-.667,hi-.065):
                        B(joints,(j+.5)*pitch,.128,h,pitch-.065,.084,.052,slate)
                    for d in (-1,1):
                        B(joints,(j+.5)*pitch+(pitch-.114)*.5*d,.137,hi-.366,.056,.118,.61,slate)
        for j in range(n+1):
            B(joints,j*pitch,.053,(levels[0]+levels[-1])*.5,.047,.168,levels[-1]-levels[0],slate)
            B(joints,j*pitch,.141,(levels[0]+levels[-1])*.5,.022,.023,levels[-1]-levels[0],silver)
        for h in levels:
            B(joints,length*.5,.093,h,length+.066,.114,.049,zinc)
        if kind=='shade':
            for j in range(7):
                start,end = 0.,length
                if j in (2,5): start,end = length*.191,length*.792
                if j==3: start = length*.339
                B(screens,(start+end)*.5,.439,96.853+j*.823,end-start,.729,.087,flash)
                for i in range(1,n,2):
                    if start<i*pitch<end:
                        B(screens,i*pitch,.407,96.775+j*.823,.046,.596,.101,slate)
    for a,b,n,z in ((ne,nw,28,87.469),(nw,n0,11,87.318),(n1,ne,10,87.469),
                    (e0,e2,6,87.35),(e1,e0,14,87.123),(e3,e1,6,86.958),
                    (e2,n1,9,87.407),(e4,e3,1,87.187)):
        glasswall(a,b,n,[z,z+2.992,92.625])
    for a,b in zip(south,south[1:]):
        n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/1.447))
        lo = 84.525 if a==west else 86.307
        glasswall(a,b,n,[lo,89.546,92.625])
    glasswall(w0,w1,30,[84.071,87.606,90.462,92.703,95.686,98.774,101.793,104.887,108.104])
    glasswall((182.607,-218.608),(204.451,-218.608),14,[103.007,106.112,108.103])
    glasswall((182.368,-154.212),(182.368,-178.629),14,[103.057,106.844])
    glasswall(n0,w0,1,[87.408,90.462,92.631])
    glasswall(17,18,13,[92.786,94.359,96.612,98.834,101.441,102.943],'shade')
    glasswall(18,19,26,[92.786,94.359,96.612,98.834,101.441,102.943],'shade')
    glasswall(14,15,14,[92.786,94.359,96.612,98.834,101.441,102.943],'shade')
    # Punched windows across the brown metal panels at either end of the
    # commons. The photograph shows alternate paired and two-storey slots.
    def bar(a,b,n,cap=103.,return_end=False):
        length,pt,B,R = edge(a,b)
        pitch = length/n
        for j in range(n):
            c = (j+.5)*pitch
            for flush in (-.25,.25):
                k = rng.choice((oxide,oxide,plum,oxide,earth))
                B(frames,c+flush*pitch,.021,97.867,pitch*.5-.013,.048,10.281,k)
            for row,(lo,hi) in enumerate(((94.494,97.906),(98.836,101.573))):
                end = return_end and j>=n-2
                if not row and j%7==2 and j<n-4: continue
                w = pitch*.482
                u = c
                if end:
                    w = pitch-.032
                elif row==0 and j%7==3 and j<n-3:
                    w,u = pitch*1.648,c-pitch*.5
                if not row and j%5 in (1,3): lo-=.696
                if (j+2)%5==0:
                    if row: lo-=.887
                    else: hi+=.035
                B(frames,u,.079,(lo+hi)*.5,w+.107,.116,hi-lo+.124,zinc)
                B(panes,u,.147,(lo+hi)*.5,w,.047,hi-lo,glass[rng.choice((1,1,3,4))])
                for h in (lo,hi):
                    B(joints,u,.184,h,w+.093,.108,.053,flash)
                for sign in (-1,1):
                    B(joints,u+sign*(w*.5+.014),.183,(lo+hi)*.5,.046,.107,hi-lo,flash)
                if j%4!=2: B(joints,u,.173,lo+.531,w,.073,.041,slate)
                stats['slots'] += 1
        for h in (92.714,cap+.018):
            B(joints,length*.5,.038,h,length+.086,.212,.137,slate)
    bar(2,3,13,return_end=True)
    bar(10,11,15,return_end=True)
    bar(11,12,11)
    bar(5,6,3)
    bar(7,8,3)
    bar((204.451,-154.061),2,15,return_end=True)
    # Eastern service façade. Horizontal returns at the glazed corners,
    # split dark cladding and a continuous screen below the high volumes.
    for a,b,n in ((19,20,1),(20,21,34),(0,1,15),(1,(204.451,-154.061),17)):
        length,pt,B,R = edge(a,b)
        for j in range(n):
            w = length/n
            B(service,(j+.5)*w,.026,100.903,w-.018,.072,16.306,white if j%6 else seam)
        for row,h in enumerate((94.022,98.315,102.612,106.903)):
            if n==1: continue
            for l,r in ((0,n//3),(n//3+2,n-1)):
                if r<=l: continue
                for j in range(l,r):
                    c = (j+.5)*w
                    B(service,c,.088,h+.874,w-.032,.068,1.945,slate)
                    B(panes,c,.132,h+.933,w-.09,.076,1.706,glass[rng.choice((0,1,2,3))])
                    B(joints,c,.189,h+.315,w-.096,.033,.051,silver)
                    stats['panes'] += 1
            B(service,length*.5,.131,h-.153,length,.324,.169,silver)
    for x,y in ((179.096,-157.667),(179.079,-175.652),(178.348,-223.644),
                (178.327,-241.969),(228.617,-179.803),(228.473,-233.703),
                (222.794,-196.557),(222.794,-214.642)):
        z = grade(x,y)
        columns.stem((x,y,z-.364),(x,y,92.794),.379,.379,satin,16)
        columns.stem((x,y,z-.144),(x,y,z+.114),.404,.399,cast,16)
    # True recessed entrance geometry, with separate operating hardware.
    def entrance(row,angle,count,datum=None):
        x,y = DOORS[row]
        z = grade(x,y)+.035 if datum is None else datum
        length,pt,B,R = edge((x,y),(x+cos(angle),y+sin(angle)))
        w = count*1.013
        stats['door_offset_m'][str(row)] = round(hypot(pt(0,0,z).x-x,pt(0,0,z).y-y),5)
        B(doors,0,.135,z+1.368,w+.148,.106,2.772,dark)
        for i in range(count):
            u = (i+.5-count*.5)*1.013
            B(doors,u,.188,z+1.361,.989,.081,2.66,glass[2])
            for h,d in ((.126,.193),(1.071,.093),(2.641,.146)):
                B(doors,u,.237,z+h,1.013,.083,d,flash)
            v = u+(.363 if not i%2 else -.363)
            for h in (.853,1.314): doors.stem(pt(v,.249,z+h),pt(v,.375,z+h),.018,.018,silver)
            doors.stem(pt(v,.38,z+.771),pt(v,.38,z+1.39),.023,.023,zinc)
        for j in range(count+1):
            B(doors,(j-count*.5)*1.013,.239,z+1.361,.078,.101,2.728,flash)
        proxy('Door '+str(row),pt(0,.171,z+1.36),(w+.174,.292,2.744),R)
    for e in ((19,pi,4),(20,-pi/2,6),(117,pi/2,4),(273,-pi/2,2),
              (700,-pi/2,4,86.678),(1454,0.,4)):
        entrance(*e)
    def text(body,x,y,z,angle,width):
        face = bpy.data.curves.new('Nest type','FONT')
        face.body = body
        face.align_x = face.align_y = 'CENTER'
        face.resolution_u = 3
        face.extrude = .017
        temp = bpy.data.objects.new('Nest type',face)
        col.objects.link(temp)
        try:
            mesh = bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(temp,do_unlink=True)
            bpy.data.curves.remove(face)
        factor = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        R = Matrix.Rotation(angle,3,'Z')
        verts = [Vector((x,y,z))+R@Vector((v.co.x,-v.co.z,v.co.y))*factor for v in mesh.vertices]
        faces = [tuple(t.vertices) for t in mesh.loop_triangles if t.area>1e-10]
        bpy.data.meshes.remove(mesh)
        letters.add(verts,faces,flash)
    soffit.box((230.884,-275.079,93.497),(1.056,.147,.869),slate)
    text('6133',230.884,-275.163,93.622,0.,.817)
    text('University Blvd',230.884,-275.168,93.277,0.,.831)
    text('AMS STUDENT NEST',209.776,-249.124,88.763,0.,3.929)
    soffit.stem((207.834,-249.831,86.404),(207.834,-249.831,87.697),.056,.052,silver,12)
    soffit.box((207.834,-249.833,87.55),(.147,.151,.318),zinc)
    soffit.stem((207.834,-249.91,87.55),(207.834,-249.948,87.55),.052,.052,flash,12)
    proxy('Push post',(207.834,-249.831,87.15),(.155,.151,1.256))
    for j in range(4):
        y = -208.166+j*1.17
        soffit.box((218.492,y,91.747),(.091,1.146,1.379),slate)
        for k in range(13):
            soffit.box((218.592,y,91.109+.104*k),(.144,1.081,.052),silver)
    for label,f,solid in (('Reflected light',panes,False),('Pressure plates',joints,False),
                          ('Slot returns',frames,False),('Entry leaves',doors,False),
                          ('Arrival screen',screens,False),('East return',service,False),
                          ('Address board',soffit,False),('Street lettering',letters,False),
                          ('Cylindrical columns',columns,True)):
        put(label,f,solid)
    _roof(put,stats,(fir,zinc,flash,slate,seam,blue,solar,dark,white,silver))
    _ground(grade,put,proxy,stats,rng,(cast,satin,rain,paving,inset,white,flash,zinc,slate,opal,yellow,fir))
    for title,x,y,aim,lens in (('NestCommons',131.36,-219.6,(179.98,-204.58,97.52),16.407),
                               ('NestArrival',238.04,-290.045,(218.37,-272.33,93.771),18.817)):
        camera(col,title,(x,y,grade(x,y)+1.649),aim,lens).parent = frame
    camera(col,'NestRoof',(131.312,-278.271,155.72),(198.502,-208.005,103.85),24.643).parent = frame
    stats['colliders'] = sum('collider' in o for o in col.objects)
    stats['cameras'] = [o.name for o in col.objects if o.type=='CAMERA']
    return stats


def _roof(put,stats,mats):
    from mathutils import Matrix,Vector
    from Maquette import Form
    fir,zinc,flash,slate,seam,blue,solar,dark,white,silver = mats
    truss,pv,screens,edge,sky = (Form() for _ in range(5))
    # UCOM08 aerial and DIALOG west elevation. Short clerestories face
    # north with a longer solar slope to the south. Each timber reveal
    # and verge follows the roof plane in three dimensions.
    x1,x2 = 178.341,204.611
    first,last = -163.434,-216.394
    pitch = (first-last)/11
    valley,peak = 108.415,110.846
    def roofplane(y1,h1,y2,h2,high,panels):
        angle = atan2(h1-h2,y1-y2)
        R = Matrix.Rotation(angle,3,'X')
        L = hypot(y1-y2,h1-h2)
        base = Vector(((x1+x2)*.5,(y1+y2)*.5,(h1+h2)*.5))
        def q(x,t,d):return base+R@Vector((x-base.x,t,d))
        truss.box(base,(x2-x1,L,.163),fir,R)
        truss.box(q(base.x,0,.106),(x2-x1+.035,L+.063,.059),blue if high else white,R)
        truss.box(q(x1,0,.038),(.213,L+.099,.231),flash,R)
        truss.box(q(x2,0,.009),(.184,L+.063,.234),silver,R)
        if high:
            for j in range(15):
                truss.box(q(x1+(x2-x1)*(j+.5)/15,0,.166),(.073,L+.037,.087),zinc,R)
        else:
            for j in range(14):
                truss.box(q(x1+.399+j*.279,0,-.089),(.014,L-.082,.022),slate,R)
        if panels:
            for i in range(11):
                x = x2-1.015-i*1.147
                pv.box(q(x,0,.253),(1.133,2.634,.099),flash,R)
                pv.box(q(x,0,.316),(1.064,2.543,.031),solar,R)
                pv.box(q(x,0,.334),(.011,2.541,.009),silver,R)
                for j in range(1,6):
                    pv.box(q(x,-1.272+j*.424,.334),(1.063,.009,.009),silver,R)
                stats['pv_panels'] += 1
        y = (y1,y2)
        h = (h1,h2)
        # Alternate gable facets are visible at the ends of the atrium.
        if min(y)<-178.59:
            verts = [(182.607,t,z) for t,z in ((y[0],108.041),(y[1],108.041),
                                               (y[1],h[1]),(y[0],h[0]))]
            truss.add(verts,[(0,1,2,3)],blue)
    for i in range(11):
        y = first-i*pitch
        roofplane(y,valley,y-pitch*.236,peak,True,False)
        roofplane(y-pitch*.236,peak,y-pitch,valley,False,1<=i<=8)
        truss.box(((x1+x2)*.5,y,valley-.118),(x2-x1,.179,.286),fir)
        stats['glulam_teeth'] += 1
    for x in (180.4,190.2,201.77):
        truss.box((x,-215.08,105.85),(.308,.457,6.033),fir)
        truss.box((x,-215.08,103.171),(.359,.502,.334),zinc)
    for i in range(14):
        y = -179.057-i*2.958
        z1 = (89.81,92.716,90.124,88.804)[i%4]
        z2 = (108.159,106.741,108.082)[i%3]
        for x,k,w in ((182.021,flash,.122),(182.158,seam,.354)):
            screens.box((x,y,(z1+z2)*.5),(w,.386,z2-z1),k)
        for z in (93.307,97.732,102.211,106.189):
            screens.box((182.418,y,z),(.29,.159,.211),slate)
    # Garden roof at 103.000 m. Preserve the separate planting module's
    # beds and ellipse. The glazed strip was read from the UBC aerial.
    for j in range(12):
        y = -236.986+j*1.345
        sky.box((186.46,y,103.434),(1.809,1.329,.76),white)
        sky.box((186.46,y,103.841),(1.806,1.294,.079),blue)
        sky.box((186.46,y-.663,103.874),(1.836,.047,.079),silver)
    for x in (185.567,187.354):
        sky.box((x,-229.604,103.875),(.073,16.229,.087),silver)
    for x,y,w,d,cap in ((176.306,-232.632,.265,28.566,103.971),
                         (187.142,-246.827,21.667,.248,103.971),
                         (198.032,-247.976,.223,2.341,103.971),
                         (179.585,-218.739,6.255,.216,103.971),
                         (209.379,-260.972,.209,22.067,103.348),
                         (220.557,-274.794,22.27,.202,103.348),
                         (231.612,-253.906,.245,41.713,103.348)):
        edge.box((x,y,103.+(cap-103.)*.5),(w,d,cap-103.+.021),slate)
        edge.box((x,y,cap+.033),(w+.055,d+.052,.074),zinc)
    for x,y,w,d,cap in ((215.214,-198.066,21.527,68.141,113.18),
                         (209.666,-239.328,22.033,12.714,108.738)):
        for i in range(round(d/.456)):
            v = y-d*.5+.217+.456*i
            edge.box((x-w*.5-.026,v,cap-1.981),(.062,.062,3.922),seam)
        for j in range(3):
            edge.box((x-w*.5-.042,y,cap-.612-j*1.071),(.083,d-.047,.027),slate)
        for s in (-1,1):
            edge.box((x+s*w*.5,y,cap+.113),(.199,d,.237),silver)
            edge.box((x,y+s*d*.5,cap+.113),(w,.199,.236),silver)
    put('North light folds and glulam',truss)
    put('Solar arrays',pv)
    put('Staggered atrium fins',screens)
    put('Garden strip light',sky)
    put('Coping and standing seams',edge)


def _ground(grade,put,proxy,stats,rng,mats):
    from mathutils import Matrix,Vector
    from Maquette import Form
    cast,satin,rain,paving,inset,white,flash,zinc,slate,opal,yellow,fir = mats
    piers,ceiling,light,tiles,steps,pads,rails,racks,seat = (Form() for _ in range(9))
    def bar(f,a,b,r=.023,k=zinc,n=8): f.stem(a,b,r,r,k,n)
    # Concrete V and a deep soffit above the open vehicle route at 6133.
    # Raked cylinders meet the same foot. Three light rings are separate
    # layered meshes so they remain visible in the exterior night pass.
    for s in (-1,1):
        piers.stem((220.159+s*.91,-273.438,85.485),
                   (220.159+s*4.091,-273.438,93.061),.995,1.028,satin,28)
    piers.box((220.159,-273.438,86.421),(3.631,1.726,.927),cast)
    for x,y,w,d in ((220.162,-274.821,5.625,.162),(220.162,-272.183,5.625,.162),
                    (217.452,-273.528,.153,2.661),(222.863,-273.528,.153,2.661)):
        piers.box((x,y,86.335),(w,d,.354),satin)
    for i in range(20):
        x = 209.771+i*1.129
        ceiling.box((x,-261.948,92.668),(1.122,25.722,.063),white)
        for j in range(1,11):
            ceiling.box((x,-274.7+j*2.514,92.632),(1.106,.016,.009),zinc)
    for y in (-273.032,-264.262,-255.492):
        ceiling.box((220.314,y,92.47),(22.707,.327,.441),fir)
    for x,y,rx,ry in ((214.113,-260.142,4.664,3.449),(223.474,-265.683,4.831,3.392),
                      (223.072,-256.195,3.914,3.173)):
        def p(i,z):
            a = i*pi/24
            return (x+rx*cos(a),y+ry*sin(a),z)
        for j in range(48):
            light.add((p(j,92.623),p(j+1,92.623),p(j+1,92.071),p(j,92.071)),
                      [(0,3,2,1)],white)
            bar(light,p(j,92.053),p(j+1,92.053),.087,opal,7)
        light.add([p(i,92.147) for i in range(48)],[tuple(reversed(range(48)))],white)
    for x,y,w,d in ((179.315,-169.625,6.107,17.361),(187.051,-157.319,23.191,6.537),
                    (205.119,-157.388,12.919,6.611),(220.449,-157.372,16.614,6.519),
                    (223.819,-206.039,11.041,26.751)):
        n = round(w/1.03)
        for i in range(n):
            u = x-w*.5+(i+.5)*w/n
            ceiling.box((u,y,92.661),(w/n-.009,d,.046),white)
            if i%3==1:
                ceiling.box((u,y,92.617),(.213,d-.387,.047),slate)
                for j in range(3):
                    v = y+(j-1)*d/3.
                    light.box((u,v,92.588),(.115,d/4.05,.021),opal)
    put('Arrival V pier',piers,True)
    put('Jointed soffits and beams',ceiling)
    put('Circular light coves',light)
    # A smooth contact plane follows each group of individual treads.
    # The broad northwest stairs have a full middle landing. A short
    # three-riser flight reaches the southern west entry by the Knoll.
    def surface(title,a,b,width,visible):
        A,B = Vector(a),Vector(b)
        v = B-A
        R = Matrix.Rotation(atan2(v.y,v.x),3,'Z')@Matrix.Rotation(-atan2(v.z,hypot(v.x,v.y)),3,'Y')
        dims = (v.length,width,.338)
        center = (A+B)*.5+R@Vector((0,0,-.169))
        proxy(title,center,dims,R)
        if visible: pads.box(center,dims,paving,R)
    def flight(title,a,b,width,count,offsets):
        A,B = Vector(a),Vector(b)
        v = B-A
        run = hypot(v.x,v.y)/count
        R = Matrix.Rotation(atan2(v.y,v.x),3,'Z')
        surface(title,a,b,width,False)
        for j in range(count):
            p = A+(j+.5)*v/count
            p.z += .5*v.z/count
            steps.box(p+Vector((0,0,-.363)),(run,width,.726),satin if j%3 else cast,R)
            steps.box(p+R@Vector((-.5*run+.057,0,.003)),(.048,width-.036,.006),inset,R)
            steps.box(p+R@Vector((-.5*run-.003,0,-.021)),(.009,width-.041,.042),zinc,R)
        stats['treads'] += count
        for off in offsets:
            u = R@Vector((0,off,0))
            h = Vector((0,0,.949))
            bar(rails,A+u+h,B+u+h,.027)
            for j in range(max(2,count//4)+1):
                t = j/max(2,count//4)
                p = A+t*v+u
                bar(rails,p-Vector((0,0,.058)),p+h,.021)
                bar(rails,p-Vector((0,0,.023)),p+Vector((0,0,.047)),.061,flash,9)
            for p,s in ((A,-1),(B,1)):
                q = p+R@Vector((s*.276,off,0))
                bar(rails,p+u+h,q+h,.027)
                bar(rails,q+h,q+h*.702,.022)
    y = -161.921
    width = 17.014
    flight('Lower commons flight',(166.053,y,86.081),(168.328,y,86.848),width,5,(-8.244,-2.731,2.732,8.242))
    surface('Half landing',(168.328,y,86.848),(169.815,y,86.848),width,True)
    flight('Upper commons flight',(169.815,y,86.848),(172.13,y,87.548),width,5,(-8.244,-2.731,2.732,8.242))
    surface('North forecourt',(172.13,y,87.548),(182.327,y,87.548),width,True)
    y = -230.539
    width = 10.246
    flight('West steps',(168.49,y,86.226),(169.801,y,86.678),width,3,(-4.923,1.275,4.879))
    surface('West door pad',(169.801,y,86.678),(176.271,y,86.678),width,True)
    # The narrow arrival stair stays outside the covered pedestrian line,
    # inside the 236.576 m boundary of the former ULOT parking envelope.
    x = 235.188
    flight('Arrival lower',(x,-253.642,86.634),(x,-260.005,89.637),2.622,18,(-1.184,1.184))
    surface('Arrival half landing',(x,-260.005,89.637),(x,-261.959,89.637),2.622,True)
    flight('Arrival upper',(x,-261.959,89.637),(x,-268.196,92.914),2.622,19,(-1.184,1.184))
    surface('Arrival balcony',(233.762,-269.359,92.914),(231.696,-269.359,92.914),2.381,True)
    surface('Arrival end',(235.123,-268.197,92.914),(235.123,-270.548,92.914),2.722,True)
    for y1,y2,z1,z2 in ((-253.642,-260.005,86.634,89.637),
                         (-260.005,-261.959,89.637,89.637),(-261.959,-268.196,89.637,92.914)):
        L = hypot(y2-y1,z2-z1)
        R = Matrix.Rotation(atan2(z1-z2,y1-y2),3,'X')
        p = Vector((x,(y1+y2)*.5,(z1+z2)*.5))
        steps.box(p+R@Vector((0,0,-.443)),(2.686,L,.374),white,R)
        for s in (-1,1):
            steps.box(p+R@Vector((1.295*s,0,.124)),(.083,L,1.217),white,R)
    bar(rails,(231.729,-270.477,93.895),(236.347,-270.477,93.895),.045)
    for j in range(6):
        q = 231.729+j*.921
        bar(rails,(q,-270.477,92.776),(q,-270.477,93.895),.029)
    put('Treads and stringers',steps)
    put('Terraces and landings',pads)
    put('Stair rails',rails,True)

    def path(x1,x2,y1,y2,n,m):
        for i in range(n):
            for j in range(m):
                pts = []
                for s,t in ((0,0),(1,0),(1,1),(0,1)):
                    x = x1+(x2-x1)*(i+s)/n+.004*(1-2*s)
                    y = y1+(y2-y1)*(j+t)/m+.004*(1-2*t)
                    pts.append((x,y,grade(x,y)+.017))
                k = inset if j%8==7 else rng.choice((paving,paving,paving,satin))
                tiles.add(pts+[(x,y,z-.051) for x,y,z in pts],
                          [(0,1,2),(2,3,0),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
    path(166.017,168.488,-235.637,-225.429,2,10)
    path(166.017,176.143,-244.724,-235.684,8,9)
    path(182.412,229.231,-160.948,-153.857,38,6)
    path(218.493,230.611,-216.673,-193.708,10,19)
    path(198.225,233.514,-266.343,-249.166,29,14)
    path(209.181,233.514,-274.972,-266.398,20,7)
    stats['pavement_slabs'] = len(tiles.v)//8
    for x,y in ((212.675,-272.177),(226.125,-272.177)):
        for j in range(8):
            v = y-1.031*j
            tiles.box((x,v,grade(x,v)+.032),(.103,.773,.009),yellow)
    put('Banded plinth paving and markings',tiles)

    # East approach. Low curved seats in front of the recessed doors and
    # U-racks below the sloping access stair at University Boulevard.
    for y in (-200.785,-212.079):
        x = 223.32
        z = grade(x,y)
        for j in range(19):
            t = (j-9)*.086
            p = x+2.358*(1-cos(t)),y+2.358*sin(t)
            R = Matrix.Rotation(-t,3,'Z')
            seat.box((*p,z+.143),(.674,.229,.533),white,R)
            seat.box((*p,z+.443),(.669,.194,.065),fir,R)
    put('Curved benches',seat,True)
    for j in range(9):
        x,y = 235.163,-263.151-j*.734
        z = grade(x,y)
        for s in (-1,1):
            u = x+s*.303
            bar(racks,(u,y,z-.082),(u,y,z+.577),.025)
            bar(racks,(u,y,z-.037),(u,y,z+.041),.058,flash)
        def arc(i):return x+.303*cos(i*pi/9),y,z+.577+.303*sin(i*pi/9)
        for i in range(9): bar(racks,arc(i),arc(i+1),.025)
        proxy('Cycle hoop',(x,y,z+.419),(.663,.069,.888))
    put('Under stair hoops',racks)


if __name__ == '__main__':
    check()

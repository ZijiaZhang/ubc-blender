"""Chemistry Physics Building A, UBC VBL10327, 6221 University Boulevard.

Build the exterior in Blender, then archive BLD_CHPH_* and CHPH | Campus
envelope in the driver. Run directly with the GIS Python for an offline
footprint and DSM check. See Documentation/Research/UniversityStudies_ChemPhys.md.
"""
from math import atan2, cos, hypot, pi, sin
from random import Random
import numpy as np


# UBCV footprint in Garden metres. Intermediate collinear point 48 along
# the shared west wall is omitted by the project's Phase 1 importer.
RING = (
    (15.275,-245.120),(17.857,-245.114),(17.859,-246.186),(19.000,-246.183),
    (18.999,-245.356),(23.558,-245.346),(23.560,-246.387),(25.521,-246.382),
    (25.517,-245.115),(30.163,-245.106),(30.166,-246.257),(32.415,-246.252),
    (32.412,-245.252),(37.010,-245.242),(37.012,-246.254),(39.012,-246.250),
    (39.010,-245.305),(43.654,-245.296),(43.656,-246.157),(45.933,-246.153),
    (45.931,-245.400),(50.301,-245.391),(50.303,-246.352),(52.400,-246.348),
    (52.397,-245.144),(57.379,-245.133),(57.381,-246.177),(58.368,-246.175),
    (58.365,-244.788),(65.347,-244.772),(65.341,-241.804),(71.988,-241.790),
    (71.982,-238.759),(78.837,-238.744),(78.830,-235.633),(85.438,-235.618),
    (85.429,-231.818),(92.989,-231.801),(92.973,-223.994),(91.829,-223.997),
    (91.811,-216.429),(64.411,-216.419),(64.406,-224.341),(58.450,-224.354),
    (58.447,-222.966),(17.829,-222.965),(17.820,-224.627),(15.241,-224.633),
)
ENTRY = (68.651,-240.476)
SCANS = {'ChemPhys | '+k: ('Architecture/concrete_wall_007_base.jpg',v)
         for k,v in (('Aggregate',[.861,.811,.75]),('Soaked concrete',[.523,.487,.43]),
                     ('Mineral film',[.962,.927,.858]),('Threshold',[1.172,1.137,1.102]))}


def check():
    from Geo import Heights, ROT, TOWER, project, read, s
    def local(g):
        return s.transform(g,lambda xy:(xy-TOWER) @ ROT.T)
    geom = local(next(g for p,g in read('buildings') if p['BLDG_CODE']=='CHPH'))
    chemical = local(next(g for p,g in read('buildings') if p['BLDG_CODE']=='CHEM'))
    plan = s.Polygon(RING)
    drift = s.hausdorff_distance(geom.boundary,plan.boundary)
    print('area, pin drift, near-shared west wall',geom.area,drift,
          geom.boundary.intersection(chemical.buffer(.01)).length)
    assert drift<.002
    p,g = read('building_entraces')[482]
    assert p['BLDG_UID']=='VBL10327' and p['NUM_DOORS']==1
    assert local(g).distance(s.Point(ENTRY))<.001
    print('door setback',local(g).distance(geom.boundary))
    print('walk 6851',s.to_wkt(local(read('routes')[6851][1]),rounding_precision=3))
    heights = Heights()
    for label,bounds in (('West ridge',(17,-236,59,-232)),('South eave',(17,-244,58,-241)),
                         ('North eave',(17,-227,58,-224)),('East plant',(81,-228,90,-222)),
                         ('Step 1',(59,-244,63,-242)),('Step 2',(67,-241.5,72,-239)),
                         ('Step 3',(73,-238.7,78,-236)),('Step 4',(80,-235.6,85,-233))):
        pts = heights.cells(s.transform(s.box(*bounds),lambda a:a@ROT+TOWER))
        print(label,len(pts),np.quantile(heights.sample(pts,True),[.1,.5,.9]).round(3))
    for label,requested,resolved in (
            ('South',(-123.25176514,49.26525723),(-123.2517643,49.2652774)),
            ('West',(-123.25233287,49.26562351),(-123.2525042,49.2660541)),
            ('East',(-123.25096357,49.26623541),(-123.2510841,49.2661349))):
        p = project(np.array([requested,resolved]))
        print(label,'panorama shift (m)',round(np.linalg.norm(p[1]-p[0]),3))


def build(scene):
    import bpy
    from mathutils import Matrix,Vector
    from Campus_Access import Grade,camera,group
    from Mall_North import _mesh
    from Maquette import Form
    import Garden_Materials as gm

    old, = [o for o in scene.objects if o.name.startswith('BLD_CHPH_')]
    assert old['uid']=='VBL10327' and scene.unit_settings.scale_length==1.
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    local = world.inverted() @ old.matrix_world
    top = [local@v.co for v in old.data.vertices if (local@v.co).z>108]
    corners = [min(top,key=lambda p:hypot(p.x-x,p.y-y)) for x,y in RING]
    drift = max(hypot(v.x-x,v.y-y) for v,(x,y) in zip(corners,RING))
    assert drift<.004 and len(set(tuple(v) for v in corners))==len(top)==48
    P = [tuple(p.xy) for p in corners]
    col = group(scene,'95 | University Boulevard · Chemistry Physics A','ChemPhysMall')
    col['source_uid'] = old['uid']
    col['sources'] = 'UBCV locations CHPH, door 482, route 6851, NRCan DSM, UBC Planning, Leoboudv, Daderot and Weixi Zeng'
    rng = Random(10327)
    terrain = Grade(scene)
    stats = dict(uid=old['uid'],corner_drift_m=round(drift,6),panels=0,lights=0,
                 windows=0,stacks=0,walk_panels=0)
    def grade(x,y):
        return terrain(*(world @ Vector((x,y,0))).xy)
    def put(label,f,solid=False,bevel=0.):
        ob = gm.asset(col,'ChemPhys | '+label,f,bevel,np.mean(f.v,axis=0))
        ob.parent = frame
        if bevel: ob.modifiers[0].segments = 2
        if solid: ob['collider'] = 'mesh'
        return ob
    def use(tag,tile=1.):
        key = 'chph_'+tag
        gm.materials[key] = bpy.data.materials[tag]
        gm.meters[key] = tile
        return key
    def paint(name,tint,rough=.39,metal=.29):
        key = 'chph_'+name
        gm.basic(key,tint,rough,metal,'ChemPhys | '+name)
        return key
    def scan(tag):
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = tag
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*SCANS[tag][1],1.)
        return use(tag,3.447)
    concrete,rain,film,walk = [scan(name) for name in SCANS]
    slate = use('Garden | Slate')
    zinc = use('Garden | Pewter')
    steel = use('Garden | Aluminium')
    dark = use('IBLC | Shadow')
    glass = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    opal = use('Barber | Opal')
    tile = [paint('Silver '+str(i),rgb,.373,.351) for i,rgb in enumerate(
            ((.482,.506,.541),(.559,.583,.611),(.513,.535,.581),(.466,.484,.516)))]
    light = paint('Satin trim',(.719,.72,.684),.373,.327)
    soot = paint('Gasket',(.035,.033,.031),.597,.088)
    shadow = paint('Window recess',(.081,.088,.087),.771,.05)
    blind = paint('Ivory louvres',(.432,.44,.387),.692,.059)
    bronze = paint('Aged steel',(.172,.14,.104),.464,.507)

    def shell(label,ring,z1,z2,mat):
        pts = [P[k] if isinstance(k,int) else k for k in ring]
        n = len(pts)
        assert sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))>0,label
        f = Form()
        f.add([(x,y,z) for z in (z1,z2) for x,y in pts],
              [(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],mat)
        f.add([(x,y,z2) for x,y in pts],[tuple(range(n))],slate)
        f.add([(x,y,z1) for x,y in pts],[tuple(reversed(range(n)))],film)
        ob = put(label,f,True)
        ob['replaces_uid'] = old['uid']
        ob['roof_m'] = z2

    # West joins CHEM. Front pier faces retain every GIS notch. Infill is
    # behind that heavy grid. East bays retreat north in three metre steps.
    shell('West laboratories',[0,(15.298,-242.78),(58.428,-242.78),43,44,45,46,47],
          83.4766,105.315,concrete)
    shell('South return',[28,29,(P[29][0],-232.277),(58.405,-232.277)],
          83.4766,99.806,shadow)
    shell('Recessed lobby',[(65.334,-240.54),(71.987,-240.54),32,33,34,35,36,
                          (65.334,-231.818)],83.4766,99.758,shadow)
    shell('Higher services',[(58.406,-232.277),(65.338,-232.277),
                            (65.338,-231.817),37,38,39,(64.409,-223.996),42,43],
          83.4766,104.452,concrete)
    shell('Northern offices',[(64.409,-223.996),39,40,41],83.4766,101.734,concrete)
    heavy,soffits,glasswork,frames,marks,alucobond,cladding = (Form() for _ in range(7))
    service,pipes,entry,plaques,screen,paving,walls = (Form() for _ in range(7))

    def side(a,b):
        x,y = P[a] if isinstance(a,int) else a
        u,v = P[b] if isinstance(b,int) else b
        R = Matrix.Rotation(atan2(x-u,v-y),3,'Z')
        def pt(d,s,z):
            return Vector((x,y,0))+R@Vector((d,s,z))
        def B(f,d,s,z,depth,width,height,mat):
            f.box(pt(d,s,z),(depth,width,height),mat,R)
        return hypot(u-x,v-y),pt,B,R

    def bank(face,n,base,h,d=.073,style='lab'):
        w,Q,B,R = face
        B(glasswork,d-.036,w/2,base+h/2,.102,w-.026,h+.048,dark)
        span = (w-.098)/n
        for j in range(n):
            u = .049+(j+.5)*span
            B(glasswork,d+.047,u,base+h/2,.041,span-.042,h-.034,rng.choice(glass))
            stats['windows'] += 1
            if j==0 or j==n-1 or (style!='office' and rng.random()<.22):
                shade = h*rng.choice((.237,.488,.762,.93))
                B(glasswork,d+.079,u,base+h-.5*shade,.012,span-.063,shade,blind)
                if style=='office' and base<91.:
                    for k in range(8):
                        B(frames,d+.093,u+(k-3.5)*span/8,base+h-.5*shade,.019,.017,shade,light)
            if j%3==1 and style!='north':
                # Alternating awning window, hinged along the upper rail.
                tilt = -.193 if rng.random()<.26 else 0.
                B(frames,d+.124,u,base+h*.465,.097,span-.044,.048,zinc)
                if tilt:
                    glasswork.box(Q(d+.149,u,base+h*.306),(.021,span-.093,h*.286),
                                  glass[1],R@Matrix.Rotation(tilt,3,'Y'))
                    B(frames,d+.213,u,base+h*.169,.038,span-.082,.043,steel)
        for j in range(n+1):
            B(frames,d+.115,.049+j*span,base+h/2,.102,.058,h+.066,steel)
        for v in (.012,h*.719,h-.012):
            B(frames,d+.113,w/2,base+v,.093,w,.057,steel)
        B(soffits,d+.124,w/2,base-.033,.258,w,.055,zinc)

    # Six deep laboratory bays between seven poured concrete piers.
    for edge in (2,6,10,14,18,22,26):
        w,Q,B,R = side(edge,edge+1)
        depth = -242.716-P[edge][1]
        B(heavy,-depth/2,w*.5,94.608,depth,w,21.31,concrete)
        B(heavy,-depth/2,w*.5,105.272,depth+.091,w+.041,.119,zinc)
        for z in (88.495,92.288,96.462,100.636,104.81):
            B(marks,.011,w/2,z,.026,w,.017,rain)
            for b in (.281,w-.281):
                for level in (-.498,.438):
                    marks.stem(Q(.002,b,z+level),Q(.019,b,z+level),.022,.022,rain)
        for _ in range(round(w*7)):
            h = rng.uniform(.174,1.942)
            B(marks,.006,rng.uniform(.03,w-.03),105.2-h/2,.012,rng.uniform(.017,.041),h,rain)
    for a in (4,8,12,16,20,24):
        x0,x1 = P[a][0],P[a+1][0]
        p,q = (x0,-242.78),(x1,-242.78)
        w,Q,B,R = side(a,a+1)
        for j in range(4):
            z = 87.966+4.174*j
            bank(side(p,q),4,z,2.548)
            B(heavy,-.822,w/2,z+3.36,2.166,w+.024,1.619,concrete)
            B(marks,.267,w/2,z+2.79,.021,w,.017,rain)
            B(soffits,-1.174,w/2,z+2.528,2.771,w-.038,.053,rain)
            B(cladding,-2.289,w/2,z+2.965,.912,w-.012,.776,tile[2])
        # Inclined outer crest on each bay, silver capping towards the sky.
        profile = [(x0,-246.154,105.31),(x0+1.031,-246.154,105.817),
                   (x1-1.1,-246.154,105.817),(x1,-246.154,105.31)]
        for p,q in zip(profile,profile[1:]):
            for h,kind in ((.0,concrete),(.105,steel)):
                x,y,z = p
                u,v,t = q
                soffits.add([(x,y,z+h),(u,v,t+h),(u,v+3.56,t+h),(x,y+3.56,z+h)],
                            [(0,1,2,3)],kind)
            soffits.add([p,q,(q[0],q[1],104.601),(p[0],p[1],104.601)],[(0,3,2,1)],concrete)
    # Shaded laboratory areaway extends below the boulevard lawn.
    heavy.box((37.111,-242.934,85.801),(41.77,.319,3.836),rain)
    for j in range(6):
        bank(side((19.19+6.667*j,-243.11),(23.428+6.667*j,-243.11)),4,85.035,1.967)
    # Service drive at rear. Preserve the overlap with the original Chemistry
    # west wing. The building census contains no second public doorway.
    for j in range(6):
        start,end = 18.141+j*6.669,18.141+(j+1)*6.669
        face = side((end,-222.951),(start,-222.951))
        w,Q,B,R = face
        for tier in range(4):
            z = 88.812+tier*3.979
            bank(face,5,z,2.152,style='north')
            B(heavy,.127,w/2,z+2.91,.347,w-.018,1.426,concrete)
        B(heavy,.229,.219,95.499,.645,.451,19.622,film)
    # Four stepped aluminium bays. The middle entrance is 1.32 m behind
    # the Census line. Cladding follows the overhang and the window plane
    # follows the surveyed door axis.
    for edge in range(28,36):
        face = side(edge,edge+1)
        w,Q,B,R = face
        inset = -1.255 if edge==30 else .066
        n = 5 if edge%2==0 else 2
        if edge==29:
            face = side(29,(P[30][0],-240.54))
            w,Q,B,R = face
            n = 3
        elif edge==31:
            face = side((P[31][0],-240.54),32)
            w,Q,B,R = face
        for j in range(3):
            z = 88.258+j*3.858
            if edge!=30 or j: bank(face,n,z,2.015,inset,'office')
        w,Q,B,R = side(edge,edge+1)
        span = w/n
        for j in range(3):
            # Lift the bottom band locally for the tall entrance transom.
            lift = .993 if edge==30 and j==0 else 0.
            z = 90.285+3.858*j+lift
            half = .911-lift*.5
            B(cladding,-.451,w/2,z+half,1.742,w+.008,2*half-.011,shadow)
            for k in range(n):
                for i in range(2):
                    B(alucobond,.458,(k+.5)*span,z+(.5+i)*half,
                      .094,span-.018,half-.017,rng.choice(tile))
                    stats['panels'] += 1
            B(soffits,-.419,w/2,z-.03,1.804,w+.012,.073,tile[0])
            if edge%2==0:
                for u in (w*.18,w*.82):
                    soffits.stem(Q(.19,u,z-.088),Q(.19,u,z-.05),.078,.078,opal,12)
                    stats['lights'] += 1
    # East services, three cases of ivy-sheltered northern ribbon windows.
    for a,b in ((39,40),(40,41),(41,42)):
        face = side(a,b)
        w,Q,B,R = face
        n = round(w/1.277)
        for j in range(3):
            bank(face,n,88.377+4.18*j,2.657,style='north')
        for j in range(5 if a==40 else 2):
            B(heavy,.262,j*w/(4 if a==40 else 1),94.301,.537,.68,14.884,concrete)
        B(heavy,.146,w/2,101.587,.622,w+.433,.392,film)
    # East vertical grille and the dark fire-stair recess under the ivy.
    service.box((91.832,-231.954,94.587),(1.061,.263,12.401),steel)
    service.box((91.832,-232.108,94.587),(.946,.071,12.231),shadow)
    for j in range(118):
        service.box((91.832,-232.173,88.575+j*.103),(.953,.116,.036),zinc)
    service.box((93.028,-228.737,94.588),(.108,2.137,12.661),dark)
    for x,y,w,d,z in ((92.982,-227.957,.33,7.94,104.452),
                      (89.214,-231.814,7.972,.351,104.452),
                      (78.161,-216.419,27.799,.343,101.743)):
        service.box((x,y,z+.032),(w,d,.159),zinc)
    # NRCan ridge profile, with two banks of roof stacks visible from
    # University Boulevard and East Mall. Count and diameters are estimates.
    service.box((39.636,-233.965,106.947),(48.537,7.295,3.894),concrete)
    service.box((39.636,-233.965,108.906),(48.808,7.544,.126),steel)
    service.box((60.529,-235.323,103.618),(5.983,5.807,8.187),concrete)
    service.box((60.529,-235.323,107.751),(6.129,5.947,.11),zinc)
    for j in range(13):
        service.box((17.715+3.748*j,-237.622,106.916),(.021,.042,3.708),rain)
    for x0,y,count,pitch,z0,z1 in ((31.754,-236.21,12,.993,108.887,110.124),
                                   (66.289,-225.93,6,1.483,104.451,109.663)):
        for i in range(count):
            x = x0+i*pitch
            for z,h,r,k in ((z0-.038,z1,.418,steel),(z0,z0+.243,.542,zinc),
                            (z1-.208,z1-.091,.439,soot),(z1-.092,z1+.031,.45,steel),
                            (z1+.032,z1+.043,.367,dark)):
                pipes.stem((x,y,z),(x,y,h),r,r,k,16)
            for j in range(1,4):
                z = z0+j*(z1-z0)/4
                pipes.stem((x,y,z),(x,y,z+.065),.432,.432,bronze,16)
            stats['stacks'] += 1

    x,y = ENTRY
    floor = grade(x,y-.48)+.025
    stats.update(door_xy=ENTRY,threshold_m=round(floor,4),
                 door_setback_m=round(y-P[30][1],4))
    entry.box((x,y-.007,floor+1.418),(6.399,.108,2.921),dark)
    for j in range(6):
        q = x+(j-2.5)*1.046
        entry.box((q,y-.08,floor+1.274),(.985,.043,2.437),glass[1+j%3])
        entry.box((q,y-.081,floor+2.673),(.985,.046,.304),glass[0])
        entry.box((q-.522,y-.136,floor+1.47),(.069,.118,2.9),steel)
        for h in (.069,.949,2.509,2.858):
            entry.box((q,y-.142,floor+h),(1.043,.123,.063),light if j in (2,3) else steel)
        if j in (2,3):
            entry.box((q,y-.142,floor+.116),(1.044,.124,.153),steel)
            entry.box((q,y-.161,floor+1.274),(.917,.062,2.279),glass[1])
            q = x+(.148 if j==3 else -.148)
            for z in (.847,1.297):
                entry.stem((q,y-.166,floor+z),(q,y-.271,floor+z),.017,.017,zinc)
            entry.stem((q,y-.265,floor+.818),(q,y-.265,floor+1.322),.021,.021,steel)
    entry.box((x+3.142,y-.136,floor+1.47),(.074,.118,2.906),steel)
    entry.box((x,-241.116,floor+2.916),(6.664,1.378,.119),tile[2])
    entry.box((x,-242.343,91.675),(.942,.069,.558),soot)

    def title(body,x,y,z,width):
        font = bpy.data.curves.new('CHPH sign','FONT')
        font.body = body
        font.align_x = font.align_y = 'CENTER'
        font.resolution_u = 3
        font.extrude = .023
        ob = bpy.data.objects.new('CHPH sign',font)
        col.objects.link(ob)
        try:
            mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(font)
        size = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        verts = [(x+v.co.x*size,y-v.co.z*size,z+v.co.y*size) for v in mesh.vertices]
        faces = [tuple(t.vertices) for t in mesh.loop_triangles if t.area>1.e-10]
        bpy.data.meshes.remove(mesh)
        plaques.add(verts,faces,light)
    title('6221',x,-242.384,91.76,.573)
    title('University Boulevard',x,-242.384,91.573,.755)

    # Concrete flags on the public entrance and actual grade along the
    # areaway. No new collider beneath the walk, only on physical obstacles.
    for i in range(5):
        for j in range(9):
            pts = []
            for a,b in ((0,0),(1,0),(1,1),(0,1)):
                x = 65.365+(i+a)*1.315+(.005 if not a else -.005)
                y = -253.435+(j+b)*1.413+(.005 if not b else -.005)
                pts.append((x,y,grade(x,y)+.015))
            paving.add(pts+[(x,y,z-.065) for x,y,z in pts],
                       [(0,1,2),(0,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                       walk if rng.random()<.76 else film)
            stats['walk_panels'] += 1
    def rail(a,b,count):
        for i in range(count+1):
            t = i/count
            x,y = a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
            z = grade(x,y)
            screen.stem((x,y,z-.127),(x,y,z+1.039),.031,.031,steel)
            if i:
                for h in (.511,1.017):
                    screen.stem((u,v,w+h),(x,y,z+h),.026,.026,zinc)
            u,v,w = x,y,z
    rail((19.267,-251.105),(57.11,-251.105),24)
    for i in range(14):
        x = 19.041+(i+.5)*2.731
        z = grade(x,-251.116)
        walls.box((x,-250.935,z-1.559),(2.722,.31,3.414),concrete)
    # Shrub-bed coping edges from GIS polygon 3521, with short breaks
    # around the existing survey tree pits. Separate meshes for collision.
    for x,y,w,d in ((73.383,-241.881,2.771,.216),(74.772,-243.048,.19,2.426),
                    (77.155,-242.921,2.505,.157),(78.757,-241.291,.214,3.006),
                    (80.051,-239.828,2.454,.153),(83.801,-239.783,3.156,.147)):
        z = grade(x,y)
        walls.box((x,y,z-.045),(w,d,.758),concrete)
        walls.box((x,y,z+.349),(w+.023,d+.044,.055),film)
    for label,f in (('Window returns',glasswork),('Extrusions',frames),('Weathering',marks),
                    ('Shadow reveals',soffits),('Metal backing',cladding),('Silver panels',alucobond),
                    ('Mechanical roofs',service),('Flues',pipes),('Door group 482',entry),
                    ('Street numerals',plaques),('Entrance paving',paving)):
        put(label,f)
    put('Laboratory grid',heavy,True)
    put('Area rail',screen,True)
    put('Areaway and planter walls',walls,True)
    # Ivy on the NE corner and clipped shrubs. Tapered clusters preserve
    # the dark return window slots visible on the Planning photograph.
    leaves,faces,colors = [],[],[]
    for i in range(2700):
        if i<900:
            y = rng.uniform(-231.76,-223.988)
            x = rng.uniform(93.19,93.42)
            z = rng.uniform(87.01,104.52)
            if -229.88<y<-227.56 and z<101.34: continue
            axis = 1
        elif i<1410:
            x = rng.uniform(85.547,93.041)
            y = rng.uniform(-232.087,-232.035)
            z = 104.494-rng.uniform(.02,1.)*(x-84.89)*.719
            axis = 0
        elif i<1940:
            x = rng.uniform(85.595,92.08)
            y = rng.uniform(-215.718,-215.593)
            z = rng.uniform(87.8,101.579)
            if x<90.74 and any(t<z<t+2.669 for t in (88.38,92.56,96.74)): continue
            axis = 0
        else:
            x = rng.uniform(19.62,56.677)
            y = rng.uniform(-249.603,-246.765)
            z = grade(x,y)+rng.uniform(.211,.842)
            axis = 0
        p = Vector((x,y,z))
        width = rng.uniform(.121,.249)
        w = Vector((1-axis,axis,rng.uniform(-.69,.64)))*width
        h = Vector((rng.uniform(-.6,.6),rng.uniform(-.43,.48),1.))*width
        for j in range(3):
            p = p+Vector((rng.uniform(-.056,.056),rng.uniform(-.074,.076),rng.uniform(-.189,.19)))
            k = len(leaves)
            leaves.extend((p-h,p+w,p+h,p-w))
            faces.extend(((k,k+1,k+2),(k+2,k+3,k)))
            c = np.array((.067,.129,.019))*rng.uniform(.424,1.45)
            colors.extend((c*.51,c,c*1.45,c*.79))
            w,h = (w+h)*.623,(h-w)*.686
    ivy = _mesh(col,frame,'ChemPhys planting',np.asarray(leaves),np.asarray(faces,'i'),
                'Wells | Summer foliage',{'Patina':np.asarray(colors)})
    ivy.name = ivy.data.name = 'ChemPhys | East Mall ivy and sunken verge'
    ivy['ground_source'] = 'VBL10327, UBC 2656 and 3569'
    for label,x,y,aim,lens in (('ChemPhysFront',75.272,-259.951,(64.156,-240.158,93.785),22.2),
                               ('ChemPhysEast',103.745,-238.08,(87.04,-225.36,94.81),21.5)):
        camera(col,label,(x,y,grade(x,y)+1.64),aim,lens).parent = frame
    stats['cameras'] = [ob.name for ob in col.objects if ob.type=='CAMERA']
    stats['colliders'] = sum('collider' in ob for ob in col.objects)
    return stats


if __name__=='__main__':
    check()

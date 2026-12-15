"""Robert H. Lee Alumni Centre. Garden frame, UBC VBL10256.

The adjoining square and The Nest retain their own geometry. Build the
exterior before archiving the ALUM shell and inferred envelope. Run as a
standalone script with the GIS Python for plan, entrance and DSM checks.
"""
from math import atan2,cos,hypot,pi,sin
from random import Random
import numpy as np


RING = ((191.764,-271.831),(191.754,-255.734),(168.752,-255.746),
        (168.752,-254.130),(139.909,-254.145),(139.920,-275.113),
        (155.512,-275.106),(187.820,-283.920),(187.814,-271.833))
DOORS = {263:(144.570,-272.205),313:(164.394,-255.796),525:(164.307,-275.686)}
SCANS = {'Alumni | '+title: ('Architecture/concrete_wall_007_base.jpg',list(tint))
         for title,tint in (('Light block',(1.621,1.63,1.545)),('Grey block',(1.412,1.445,1.422)),
                            ('Masonry joint',(.847,.808,.773)),('Riser',(1.32,1.33,1.35)),
                            ('Pavement',(1.223,1.235,1.251)),('Cool joint',(.626,.632,.655)),
                            ('Rain',(.572,.51,.428)),('Parapet',(1.42,1.44,1.415)))}
SCANS['Alumni | Cedar lining'] = ('Architecture/fine_grained_wood_base.jpg',[1.519,.903,.419])


def check():
    from Geo import Heights, ROT, TOWER, project, read, s
    def local(g):
        return s.transform(g,lambda p:(p-TOWER)@ROT.T)
    def source(g):
        return s.transform(g,lambda p:p@ROT+TOWER)
    props,geom = next((p,g) for p,g in read('buildings') if p['BLDG_CODE']=='ALUM')
    assert props['BLDG_UID']=='VBL10256' and props['BLDG_HEIGHT']==16.3
    plan = local(geom)
    d = s.hausdorff_distance(s.Polygon(RING).boundary,plan.boundary)
    print('Area, perimeter, drift (m)',plan.area,plan.length,d)
    assert d<.001
    nest = local(next(g for p,g in read('buildings') if p['BLDG_CODE']=='NEST'))
    print('Nearest Nest distance',plan.distance(nest))
    for row,pt in DOORS.items():
        p,g = read('building_entraces')[row]
        assert p['BLDG_UID']==props['BLDG_UID'] and local(g).distance(s.Point(pt))<.001
        print(row,p['NUM_DOORS'],float(local(g).distance(plan.boundary)))
    for row in (1675,1688,1690,1692,6982):
        p,g = read('routes')[row]
        print(row,p['STAIRS'],s.to_wkt(local(g),rounding_precision=3))
    h = Heights()
    for title,bounds in (('Main roof',(149,-270,166,-258)),('West screen',(144,-264,148,-260)),
                         ('East service',(177,-271,184,-265)),('Central unit',(168,-267,172,-264)),
                         ('East stair roof',(178,-278,185,-274))):
        pts = h.cells(source(s.box(*bounds)))
        print(title,len(pts),np.quantile(h.sample(pts,True),[.1,.5,.9]).round(3))
    for label,requested,resolved in (
            ('E12',(-123.25029786,49.26609109),(-123.2503117,49.2660942)),
            ('S',(-123.24944076,49.26566820),(-123.2497865,49.2658239)),
            ('E',(-123.24916663,49.26597595),(-123.2492068,49.2659067))):
        ref = project(np.array([requested,resolved]))
        print(label,((ref-TOWER)@ROT.T).round(3),np.linalg.norm(ref[0]-ref[1]))


def build(scene):
    import bpy
    from mathutils import Matrix,Vector
    from Campus_Access import Grade,camera,group
    from Maquette import Form
    import Garden_Materials as gm

    old, = [o for o in scene.objects if o.name.startswith('BLD_ALUM_')]
    assert old['uid']=='VBL10256' and scene.unit_settings.scale_length==1
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    local = world.inverted()@old.matrix_world
    v = [local@p.co for p in old.data.vertices if (local@p.co).z>102]
    corners = [min(v,key=lambda p:hypot(p.x-x,p.y-y)) for x,y in RING]
    drift = max(hypot(p.x-x,p.y-y) for p,(x,y) in zip(corners,RING))
    assert drift<.004 and len(set(tuple(p) for p in corners))==len(v)==9
    P = [tuple(p.xy) for p in corners]
    terrain = Grade(scene)
    col = group(scene,'119 | University Boulevard · Robert H. Lee Alumni Centre','AlumniMall')
    col['source_uid'] = old['uid']
    col['sources'] = 'UBCV ALUM, DP10033, HCMA, UBC Properties, UBC Studios E12, DSM, VBST10319'
    stats = dict(uid=old['uid'],corner_drift_m=round(drift,6),glass_panes=0,frit_bands=0,
                 blocks=0,door_offset_m={},riser_count=0)
    rng = Random(10256)
    def grade(x,y):
        return terrain(*(world@Vector((x,y,0))).xy)
    def put(label,f,solid=False,bevel=0.):
        obj = gm.asset(col,'Alumni | '+label,f,bevel,np.mean(f.v,axis=0))
        obj.parent = frame
        if solid: obj['collider'] = 'mesh'
        if bevel: obj.modifiers[0].segments = 2
        return obj
    def proxy(label,p,dims,R=None):
        obj = bpy.data.objects.new('Alumni | '+label,None)
        col.objects.link(obj)
        obj.parent = frame
        obj.location = p
        obj.empty_display_size = .025
        if R is not None: obj.rotation_euler = R.to_euler()
        obj['collider'] = 'box'
        obj['size_m'] = list(dims)
    def use(tag,size=1.):
        k = 'alum_'+tag
        gm.materials[k] = bpy.data.materials[tag]
        gm.meters[k] = size
        return k
    def scan(tag):
        base = 'Garden | Cedar' if tag.endswith('lining') else 'Garden | Coping'
        mat = bpy.data.materials[base].copy()
        mat.name = tag
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*SCANS[tag][1],1.)
        return use(tag,2.38)
    def paint(title,rgb,rough,metal):
        k='alum_'+title
        gm.basic(k,rgb,rough,metal,'Alumni | '+title)
        return k
    pale,grey,mortar,riser,pave,stone,rain,coping,cedar = [scan(k) for k in SCANS]
    glass = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    zinc = use('Garden | Pewter')
    silver = use('Garden | Aluminium')
    slate = use('Garden | Slate')
    opal = use('Barber | Opal')
    dark = use('IBLC | Shadow')
    white = paint('Powder coated',(.758,.778,.776),.311,.133)
    frit = paint('Screen print',(.589,.648,.663),.246,.178)
    gasket = paint('Black neoprene',(.022,.028,.035),.694,.076)
    blind = paint('Shadow box',(.064,.095,.129),.171,.399)
    def mass(label,plan,base,cap,surface,under=slate,collision=True):
        pts = [P[i] if isinstance(i,int) else i for i in plan]
        n = len(pts)
        assert sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))>0,label
        f = Form()
        f.add([(x,y,z) for z in (base,cap) for x,y in pts],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],surface)
        f.add([(x,y,cap) for x,y in pts],[tuple(range(n))],stone)
        f.add([(x,y,base) for x,y in pts],[tuple(reversed(range(n)))],under)
        ob = put(label,f,collision)
        ob['replaces_uid'] = old['uid']
        ob['top_m'] = cap
    def edge(start,end):
        x,y = P[start] if isinstance(start,int) else start
        u,v = P[end] if isinstance(end,int) else end
        length = hypot(u-x,v-y)
        R = Matrix.Rotation(atan2(v-y,u-x),3,'Z')
        origin = Vector((x,y,0))
        def pt(a,d,z):return origin+R@Vector((a,-d,z))
        def box(f,a,d,z,w,depth,h,k): f.box(pt(a,d,z),(w,depth,h),k,R)
        return length,pt,box,R

    # The overall height is measured from the centre grade, not the
    # lowest exterior step. The lower block projects as a single wedge.
    top = float(old['grade_m'])+float(old['reported_height_m'])
    stats['parapet_m'] = round(top,4)
    west = (144.571,-273.338)
    knee = (155.499,-273.331)
    east = (186.187,-281.538)
    turn = (186.186,-271.833)
    nw = (144.559,-255.814)
    ne = (168.752,-255.792)
    service = (168.752,-271.833)
    mass('Recessed lobby',[west,knee,east,turn,service,ne,nw],84.78,90.095,dark)
    mass('North east masonry',[service,0,1,2],84.78,top-.144,mortar)
    mass('Glazed upper volume',[2,3,4,5,6,7,8,service],90.095,top-.114,dark,cedar)
    panes,joints,lines,lining,blocks,doors,metal,lettering,roof = (Form() for _ in range(9))

    def screen(start,end,n,kind,board=0.):
        length,pt,B,R = edge(start,end)
        pitch = length/n
        upper = kind!='street'
        if upper:
            z = [90.164,91.699,94.769,96.305,97.840,100.277,top-.048]
            if kind=='stair': z.pop(3)
        else:
            z = [86.406,90.068]
        for j in range(n):
            c = (j+.5)*pitch
            for row,(lo,hi) in enumerate(zip(z,z[1:])):
                spandrel = upper and (row==0 or hi>102 or (kind!='stair' and row==3))
                w = pitch-.023
                h = hi-lo-.021
                mat = blind if spandrel else glass[rng.choice((1,2,3,3,4) if upper else (0,1,1,3))]
                B(panes,c,.044,(lo+hi)*.5,w,.077,h,mat)
                stats['glass_panes'] += 1
                if upper:
                    # A white ceramic print on the plane of each sealed unit,
                    # sparser at the open stair than over the shaded offices.
                    spacing = pitch/9
                    sw = .076 if hi>102 else (.059 if spandrel or lo>97 else .036)
                    if kind=='stair' and not spandrel: sw=.022
                    for i in range(9):
                        x = j*pitch+(i+.5)*spacing
                        lines.add([pt(a,.085,t) for a,t in ((x-sw*.5,lo+.01),(x+sw*.5,lo+.01),
                                                            (x+sw*.5,hi-.01),(x-sw*.5,hi-.01))],
                                  [(0,1,2,3)],frit)
                        stats['frit_bands'] += 1
        for j in range(n+1):
            B(joints,j*pitch,.044,(z[0]+z[-1])*.5,.022,.098,z[-1]-z[0],gasket)
            if not upper:
                B(joints,j*pitch,.074,(z[0]+z[-1])*.5,.041,.108,z[-1]-z[0],silver)
        for h in z:
            B(joints,length*.5,.05,h,length,.079,.022,gasket)
        if upper:
            for h in (z[0]-.037,z[-1]+.012):
                B(joints,length*.5,.012,h,length+.077,.204,.126,white)
            B(roof,length*.5,-.114,top-.339,length,.126,.499,coping)
        else:
            for h in (86.647,90.037):
                B(joints,length*.5,.075,h,length,.159,.082,zinc)
        if board:
            nplanks = round(length/.14)
            for j in range(nplanks):
                B(lining,(j+.5)*length/nplanks,-board*.5,90.076,length/nplanks-.005,board,.054,cedar)
            for j in range(1,n,2):
                cx = j*pitch
                lining.stem(pt(cx,-board*.41,90.023),pt(cx,-board*.41,90.053),.076,.076,dark,12)
                lining.stem(pt(cx,-board*.41,90.016),pt(cx,-board*.41,90.024),.05,.05,opal,12)

    # Control lines from the UBC corners, including the slight south turn.
    split = (165.469,-277.822)
    for a,b,n,kind,depth in ((4,5,14,'west',4.73),(5,6,11,'west',1.889),
                              (6,split,7,'wing',1.823),(split,7,15,'stair',1.823),
                              (7,8,8,'stair',1.683),(2,3,1,'north',0.),
                              (3,4,19,'north',1.74),(nw,west,12,'street',0.),
                              (west,knee,7,'street',0.),(knee,east,21,'street',0.),
                              (east,turn,6,'street',0.),(ne,nw,16,'street',0.)):
        screen(a,b,n,kind,depth)
    # The masonry return is a single wall around the northeast service
    # block. Keep the loading door gap open in the applied blockwork.
    for a,b,kind in ((0,1,'east'),(1,2,'north'),(8,0,'south')):
        length,pt,B,R = edge(a,b)
        n = round(length/.403)
        for j in range(81):
            lo = 86.531+j*.1995
            hi = lo+.19
            for i in range(n+j%2):
                c = (i-.5*(j%2))*length/n
                u,v = max(0.,c)+.004,min(length,c+length/n)-.004
                if kind=='east' and ((lo<90.015 and 9.15<u<13.04) or (lo<89.17 and 1.39<u<2.65)
                                     or (lo>93.61 and 6.72<u<7.74)):continue
                if kind=='north' and 98.472<lo<99.736 and 2.4<u<20.81: continue
                d = rng.uniform(.011,.015)
                blocks.add([pt(q,d,h) for q,h in ((u,lo),(v,lo),(v,hi),(u,hi))],
                           [(0,1,2,3)],rng.choice((grey,pale,pale,pale)))
                stats['blocks'] += 1
        B(roof,length*.5,-.012,top-.051,length+.094,.258,.164,silver)
        B(roof,length*.5,.032,86.445,length,.152,.292,stone)
        if kind=='north':
            B(metal,11.709,.042,99.074,18.881,.111,1.267,dark)
            for j in range(12):
                B(panes,3.058+j*1.572,.092,99.076,1.539,.084,1.197,glass[2])
                stats['glass_panes'] += 1
        if kind=='east':
            B(metal,7.216,.041,98.152,1.36,.114,9.177,slate)
            for j in range(4):
                B(panes,7.216,.083,94.732+j*2.276,1.261,.088,2.245,glass[3])
                stats['glass_panes'] += 1
            B(metal,11.192,.044,88.268,3.841,.116,3.489,slate)
            for i in range(22):
                B(metal,11.192,.108,86.653+i*.153,3.703,.073,.143,silver)
            for c in (9.32,13.042):
                B(metal,c,.126,88.268,.107,.155,3.56,zinc)
            B(metal,1.996,.069,87.852,1.32,.136,2.627,slate)
            B(metal,1.996,.116,87.822,1.199,.095,2.579,zinc)
            B(metal,2.451,.207,87.621,.051,.119,.376,white)
            for c in (4.261,7.524,14.486):
                B(metal,c,.035,87.315,.181,.113,1.241,stone)
                for i in range(15):
                    B(metal,c,.118,86.77+i*.077,.179,.069,.025,silver)
    # Roof service units follow the DSM high spots, below the early
    # permit maximum. They remain visible from taller neighbouring areas.
    for x,y,w,d,h in ((145.933,-262.223,3.114,4.326,103.309),
                       (170.299,-265.891,3.776,4.153,103.773),
                       (180.833,-267.719,7.973,6.428,104.032),
                       (174.051,-274.204,12.723,2.56,103.361)):
        roof.box((x,y,(h+top-.272)*.5),(w,d,h-top+.272),zinc)
        roof.box((x,y,h+.054),(w+.124,d+.117,.117),silver)
        for sign in (-1,1):
            for j in range(max(1,round((h-top)/.106))):
                roof.box((x,y+sign*(d*.5+.038),top+.085+j*.103),(w-.114,.056,.034),slate)

    def text(body,x,y,z,angle,width):
        face = bpy.data.curves.new('Alumni type','FONT')
        face.body = body
        face.align_x = face.align_y = 'CENTER'
        face.resolution_u = 3
        face.extrude = .019
        temp = bpy.data.objects.new('Alumni type',face)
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
        lettering.add(verts,faces,white)

    def entry(row,a,b,count,name):
        x,y = DOORS.get(row,(186.187,-273.939))
        _,pt,B,R = edge(a,b)
        u = (R.inverted()@Vector((x-a[0],y-a[1],0))).x
        p = pt(u,0,0)
        if row in DOORS:
            stats['door_offset_m'][str(row)] = round(hypot(p.x-x,p.y-y),5)
            assert stats['door_offset_m'][str(row)]<.003
        z = 86.641 if row!=313 else grade(x,y+.16)+.032
        w = count*1.027
        B(doors,u,.122,z+1.294,w+.16,.173,2.635,dark)
        for i in range(count):
            v = u+(i+.5-.5*count)*1.027
            B(doors,v,.215,z+1.285,.988,.074,2.481,glass[1])
            for h,t in ((.128,.171),(2.51,.113)):
                B(doors,v,.277,z+h,1.027,.12,t,white)
            v += .377 if not i%2 else -.377
            for h in (.822,1.222):
                doors.stem(pt(v,.312,z+h),pt(v,.406,z+h),.016,.016,silver)
            doors.stem(pt(v,.411,z+.715),pt(v,.411,z+1.346),.023,.023,zinc)
        for i in range(count+1):
            B(doors,u+(i-count*.5)*1.027,.267,z+1.288,.067,.115,2.562,white)
        if name:
            B(doors,u,.162,z+2.924,7.083,.095,.482,cedar)
            text('ROBERT H. LEE ALUMNI CENTRE',*pt(u,.226,z+2.943),R.to_euler().z,6.383)
        proxy('Entrance '+str(row),pt(u,.143,z+1.317),(w+.13,.335,2.654),R)
    entry(263,nw,west,2,False)
    entry(313,ne,nw,4,True)
    entry(525,knee,east,4,True)
    entry('East pair',east,turn,2,False)
    for title,f in (('Curtain wall',panes),('Gaskets and sills',joints),('Ceramic lines',lines),
                    ('Cedar reveals',lining),('Polished blocks',blocks),('Entry groups',doors),
                    ('Arrivals court services',metal),('Raised lettering',lettering),('Roof edge and screens',roof)):
        put(title,f)
    _terraces(put,proxy,grade,stats,rng,(riser,pave,stone,rain,coping,zinc,silver,slate))
    for tag,x,y,aim,lens in (('AlumniSouth',151.108,-314.403,(160.751,-276.802,93.779),20.031),
                             ('AlumniSquare',127.834,-234.305,(157.812,-256.373,93.208),23.943)):
        camera(col,tag,(x,y,grade(x,y)+1.649),aim,lens).parent = frame
    stats['colliders'] = sum('collider' in o for o in col.objects)
    stats['cameras'] = [o.name for o in col.objects if o.type=='CAMERA']
    return stats


def _terraces(put,proxy,grade,stats,rng,mats):
    from Maquette import Form
    from mathutils import Matrix,Vector
    riser,pave,stone,rain,coping,zinc,silver,slate = mats
    deck,rails,steps,path,curbs,hoops = (Form() for _ in range(6))
    datum = 86.641
    def slab(points,top,depth=.632):
        n = len(points)
        assert sum(x*v-y*u for (x,y),(u,v) in zip(points,points[1:]+points[:1]))>0,points
        deck.add([(x,y,z) for z in (top-depth,top) for x,y in points],
                 [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],pave)
    def bar(a,b,r=.025,mat=zinc):
        rails.stem(a,b,r,r,mat,9)
    def basis(x,y,rot):
        R = Matrix.Rotation(rot,3,'Z')
        p = Vector((x,y,0))
        def q(u,v,h):return p+R@Vector((u,v,h))
        return R,q
    def flight(x,y,rot,width,run,count,low,offsets):
        R,q = basis(x,y,rot)
        tread,rise = run/count,(datum-low)/count
        # Start at the top edge of the stair. Local positive y is uphill.
        for i in range(count):
            z = datum-i*rise
            v = -(i+.5)*tread
            steps.box(q(width*.5,v,z-.298),(width,tread,.596),riser,R)
            steps.box(q(width*.5,v-tread*.5+.057,z+.003),(width-.033,.043,.006),stone,R)
            steps.box(q(width*.5,v-tread*.5-.004,z-.022),(width-.052,.009,.042),silver,R)
        stats['riser_count'] += count
        incline = R@Matrix.Rotation(atan2(datum-low,run),3,'X')
        p = q(width*.5,-run*.5,(low+datum)*.5)+incline@Vector((0,0,-.166))
        proxy('Smooth step contact',p,(width,hypot(run,datum-low),.332),incline)
        for u in offsets:
            bar(q(u,-run,low+.933),q(u,0,datum+.933))
            for v,h in ((-run,low),(0,datum)):
                end = v+(-.292 if v<0 else .292)
                bar(q(u,v,h+.933),q(u,end,h+.933))
                bar(q(u,end,h-.061),q(u,end,h+.933),.022,silver)
                bar(q(u,end,h+.005),q(u,end,h+.042),.057,silver)

    # The secondary doorway at the west corner sits on a small plateau.
    # Separate return flights lead up from the south and the square.
    slab([(138.183,-276.248),(146.015,-276.248),(146.015,-273.282),
          (144.525,-273.282),(144.525,-269.657),(138.183,-269.657)],datum)
    flight(138.183,-276.248,0.,7.833,1.327,4,86.178,())
    flight(138.183,-269.657,-pi*.5,6.591,1.231,3,86.323,(.202,))
    # Main approach. Route 1692 reaches the terrace at an angle. Route
    # 1690 climbs alongside the building, clear of the stair at its head.
    a = atan2(-6.523,24.566)
    R,q = basis(160.763,-279.397,a)
    width = 9.562
    flight(160.763,-279.397,a,width,1.154,3,86.125,(.166,width-.166))
    left,right = [tuple(q(u,0,0).xy) for u in (0.,width)]
    corner = tuple(q(width,2.808,0).xy)
    slab([left,right,corner,(160.544,-274.604),(160.304,-278.053)],datum)
    slab([(146.015,-276.248),(154.507,-276.366),(160.304,-278.053),
          (160.544,-274.604),(155.499,-273.095),(146.015,-273.095)],datum)
    length = 19.577
    lower = grade(*q(width+length,1.364,0).xy)+.029
    stats['approach_grade'] = round((datum-lower)/length,4)
    incline = R@Matrix.Rotation(atan2(datum-lower,length),3,'Y')
    p = q(width+length*.5,1.404,(datum+lower)*.5)+incline@Vector((0,0,-.164))
    dims = (hypot(length,datum-lower),2.808,.328)
    steps.box(p,dims,pave,incline)
    proxy('Arrival slope',p,dims,incline)
    p = q(width+length*.5,.078,(datum+lower)*.5)
    curbs.box(p,(dims[0],.157,.467),riser,incline)
    curbs.box(p+Vector((0,0,.248)),(dims[0],.192,.055),coping,incline)
    for j in range(1,16):
        x = j*length/16
        t = datum-(datum-lower)*x/length
        steps.box(q(width+x,1.478,t+.002),(.012,2.638,.004),stone,incline)
    put('Raised terraces',deck,True)
    put('Flight nosings and sloping path',steps)
    put('Return handrails',rails,True)

    # The rail and wall solids stop short of the connecting paths. Elevations
    # use the adjoining terrain, with the mapped planting polygons retained.
    def border(x,y,u,v,h,thickness=.151):
        R,_ = basis(x,y,atan2(v-y,u-x))
        d = hypot(u-x,v-y)
        n = max(1,round(d/1.84))
        for i in range(n):
            t = (i+.5)/n
            p = x+t*(u-x),y+t*(v-y)
            z = grade(*p)+h if h<1. else h
            curbs.box((*p,z-.38),(d/n,thickness,.76),riser,R)
            curbs.box((*p,z+.027),(d/n-.005,thickness+.039,.058),coping,R)
            curbs.box((*p,z-.036),(d/n-.006,thickness+.004,.017),rain,R)
    border(137.056,-269.579,137.05,-255.983,86.693)
    border(137.05,-255.983,139.901,-255.983,86.693)
    border(137.05,-269.579,142.886,-269.579,86.693)
    border(137.185,-252.582,162.401,-246.272,.311)
    border(162.425,-246.372,162.416,-254.045,.311)
    border(146.077,-278.753,159.231,-282.146,86.638)
    border(146.047,-276.471,146.077,-278.753,86.638)
    border(159.231,-282.146,160.464,-278.21,86.638)
    put('Planted terrace walls',curbs,True)

    def pavers(x1,x2,y1,y2,n,m):
        for i in range(n):
            for j in range(m):
                pts = []
                for u,v in ((0,0),(1,0),(1,1),(0,1)):
                    x = x1+(x2-x1)*(i+u)/n+.0045*(1-2*u)
                    y = y1+(y2-y1)*(j+v)/m+.0045*(1-2*v)
                    pts.append((x,y,grade(x,y)+.018))
                mat = stone if j%6==4 else rng.choice((pave,pave,pave,riser))
                path.add(pts+[(x,y,z-.062) for x,y,z in pts],
                         [(0,1,2),(2,3,0),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],mat)
    pavers(162.526,191.734,-255.713,-248.128,25,12)
    pavers(191.785,194.504,-284.256,-255.731,3,42)
    pavers(132.746,136.882,-276.184,-254.073,4,32)
    pavers(132.746,146.006,-279.626,-277.614,12,3)
    pavers(160.493,170.032,-285.196,-282.623,8,4)
    stats['tiles'] = len(path.v)//8
    put('Banded plaza pavers',path)

    # North rack run as seen from the E12 station. Existing mapped trees
    # and bollards remain linked, outside the new entrance landing.
    stats['racks'] = 0
    for i in range(17):
        x,y = 172.704+i*.827,-254.473
        z = grade(x,y)+.017
        for s in (-1,1):
            t = y+.288*s
            hoops.stem((x,t,z-.128),(x,t,z+.569),.024,.024,silver)
            hoops.stem((x,t,z-.026),(x,t,z+.033),.062,.062,zinc)
        def arc(j): return x,y+.288*cos(j*pi/9),z+.569+.288*sin(j*pi/9)
        for j in range(9):
            hoops.stem(arc(j),arc(j+1),.024,.024,silver)
        stats['racks'] += 1
        proxy('Hairpin rack',(x,y,z+.423),(.064,.628,.864))
    put('Cycle racks',hoops)


if __name__ == '__main__':
    check()

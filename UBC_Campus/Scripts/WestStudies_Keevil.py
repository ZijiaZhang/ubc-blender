"""2332 West Mall. MINL and the Keevil addition, including the walk above the bank.

Archive BLD_MINL and MINL | Campus envelope at integration. The ground-floor
breezeway and north loggia are external. See WestStudies_Keevil.md.
"""
from math import atan2, cos, pi, sin, tau
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import prism, span


VIEWS = ('KeevilWest','KeevilEast')
SCANS = {
    'Keevil | '+key: ('Architecture/concrete_wall_007_base.jpg',list(rgb))
    for key,rgb in [('Formwork',(.849,.825,.778)),('Exposed aggregate',(.645,.617,.593)),
                    ('Precast',(1.454,1.464,1.472)),('Ballast',(.314,.334,.343)),
                    ('Lichen',(.289,.307,.238)),('Stair tread',(1.831,1.867,1.937))]
}
SCANS['Keevil | Glulam'] = ('Architecture/fine_grained_wood_base.jpg',[3.21,1.826,.779])
DOORS = {
    769: (-235.36478,-648.68780), 1234: (-233.07382,-666.97262),
    1235: (-229.20733,-664.37179), 1236: (-230.41874,-661.55461),
    1237: (-233.04517,-661.82322), 1238: (-202.15853,-664.69372),
    1273: (-202.15868,-663.37294)
}


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    shape, = [o for o in scene.objects if o.name.startswith('BLD_MINL_')]
    assert shape['uid']=='VBL10068'
    transform = world.inverted() @ shape.matrix_world
    surveyed = [transform@v.co for v in shape.data.vertices if (transform@v.co).z>95.]
    assert len(surveyed)==8 and all(abs(v.z-102.838)<.002 for v in surveyed)
    anchors = [(-202.452,-675.550),(-202.508,-648.571),(-229.712,-648.594),
               (-229.710,-645.163),(-239.192,-645.156),(-239.136,-672.835),
               (-230.088,-672.817),(-230.082,-675.607)]
    p = [min(surveyed,key=lambda v:(v.xy-Vector(q)).length).xy for q in anchors]
    fit = max((v-Vector(q)).length for v,q in zip(p,anchors))
    assert fit<.002 and len(set(map(tuple,p)))==8
    col = group(scene,'West | Coal Laboratory and Keevil Institute','KeevilMall')
    col['source'] = 'UBC GIS VBL10068 VSBL10004, Johnston Davidson, UBC Sustainability, Maps, HRDEM'
    tin = Grade(scene)
    rng = random.Random(10068)
    shell, cap, zinc, slats, frames, glass, wood, steel, stairs, path, props, plants = [
        Form() for _ in range(12)]
    metrics = dict(zinc_tiles=0, glass_lights=0, sunshades=0, bicycle_stands=0,
                   tread_count=0, paving=0, mesh_panels=0)
    doors = {}

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def box(name,p,size,rot=None):
        o = bpy.data.objects.new('Keevil | '+name,None)
        col.objects.link(o)
        o.parent = frame
        o.location = p
        o.empty_display_size = .026
        o['collider'] = 'box'
        o['size_m'] = list(size)
        if rot is not None:
            o.rotation_euler = rot.to_euler()

    def use(name,tile=1.):
        key = 'keevil_'+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def tint(name):
        label = 'Keevil | '+name
        source,rgb = SCANS[label]
        mat = bpy.data.materials['Garden | Cedar' if 'wood' in source else 'Garden | Coping'].copy()
        mat.name = label
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1)
        return use(label,3.498 if 'wood' in source else 3.058)

    def finish(name,rgb,rough=.414,metal=.218):
        key = 'keevil_'+name
        gm.basic(key,rgb,rough,metal,'Keevil | '+name)
        return key

    form,grit,pale,ballast,moss,tread,glulam = [tint(n) for n in
        ('Formwork','Exposed aggregate','Precast','Ballast','Lichen','Stair tread','Glulam')]
    metal = use('Garden | Aluminium')
    dark = use('Garden | Slate')
    seal = use('IBLC | Shadow')
    pewter = use('Garden | Pewter')
    glass_colours = [use('Street | Reflected daylight '+str(j)) for j in range(5)]
    silver = finish('Silver powder coat',(.413,.468,.501),.283,.55)
    zinc_mat = [finish('Rain screen '+str(i),(.242*v,.311*v,.398*v),.323,.463)
                for i,v in enumerate([.93,.96,1.,1.024,1.069])]
    panel = finish('Plum',(.086,.047,.042),.472,.274)
    fold = finish('Rib',(.129,.081,.075),.443,.312)
    green = finish('Pea green',(.278,.382,.098),.389,.181)
    lime = finish('Apple green',(.418,.501,.152),.318,.169)
    blue = finish('Dark blue',(.011,.034,.098))
    gravel = [grit,form,ballast,moss]
    leaves = [finish('Groundcover '+str(i),rgb,.823,.012) for i,rgb in enumerate(
        [(.043,.111,.034),(.068,.152,.037),(.131,.222,.034),(.031,.085,.017)])]

    def grid(w,left,right,low,high,n,m,mat=silver,d=.059,project=False):
        w.box(frames,d-.018,(left+right)*.5,(low+high)*.5,.051,
              right-left+.119,high-low+.113,seal)
        for i in range(n):
            l,r = left+i*(right-left)/n,left+(i+1)*(right-left)/n
            c = rng.choice(glass_colours[:4])
            for j in range(m):
                z0,z1 = low+j*(high-low)/m,low+(j+1)*(high-low)/m
                vent = project and i%3==2 and j==1
                if vent:
                    rot = w.rot@Matrix.Rotation(-.234,3,'Y')
                    q = w.p(d+.016,(l+r)*.5,z1)+rot@Vector((0,0,(z0-z1)*.5))
                    glass.box(q,(.024,r-l,z1-z0),glass_colours[1],rot)
                    frames.box(q+rot@Vector((.011,0,(z0-z1)*.5)),(.038,r-l,.043),mat,rot)
                else:
                    w.sheet(glass,d+.016,l,r,z0,z1,c if j else rng.choice(glass_colours[:3]))
                metrics['glass_lights'] += 1
        for i in range(n+1):
            v = left+i*(right-left)/n
            w.box(frames,d+.062,v,(low+high)*.5,.126,.066 if i in (0,n) else .043,
                  high-low+.056,mat)
        for i in range(m+1):
            w.box(frames,d+.065,(left+right)*.5,low+i*(high-low)/m,.124,right-left+.042,
                  .065 if i in (0,m) else .041,mat)
        w.box(steel,d+.094,(left+right)*.5,low-.049,.232,right-left+.168,.058,mat)

    def door(w,num,z=None,d=.117,width=1.061):
        ref = Vector(DOORS[num])
        v = (ref-w.start).dot(w.axis)
        assert width*.5+.014 < v < w.span-width*.5-.014, (num,v,w.span)
        xy = w.p(d,v,0).xy
        if z is None:
            z = grade(*w.p(d+.179,v,0).xy)+.017
        doors[str(num)] = [round(t,4) for t in (*xy,z,(xy-ref).length)]
        w.box(frames,d-.03,v,z+1.14,.123,width+.154,2.317,seal)
        w.sheet(glass,d+.041,v-width*.5,v+width*.5,z+.028,z+2.238,
                glass_colours[1] if num in (769,1273,1238) else pewter)
        for x in (v-width*.5,v+width*.5):
            w.box(frames,d+.068,x,z+1.128,.103,.062,2.271,silver)
        for dz,ht in ((.116,.169),(.923,.091),(2.228,.081)):
            w.box(frames,d+.071,v,z+dz,.111,width-.055,ht,silver)
        x = v+(.5*width-.149)*(1 if num!=1273 else -1)
        for dz in (.725,1.288):
            steel.stem(w.p(d+.111,x,z+dz),w.p(d+.17,x,z+dz),.016,.016,metal,8)
        steel.stem(w.p(d+.171,x,z+.706),w.p(d+.171,x,z+1.317),.019,.019,metal,10)
        return v

    def sconce(w,v,z):
        w.box(props,.134,v,z,.274,.341,.189,dark)
        w.box(props,.174,v,z-.102,.193,.297,.052,silver)

    def letters(w,d,u,z,label,width):
        font = bpy.data.curves.new('Temporary Keevil address','FONT')
        font.body = label
        font.align_x = font.align_y = 'CENTER'
        font.resolution_u = 4
        font.extrude = .011
        temp = bpy.data.objects.new('Temporary Keevil text',font)
        col.objects.link(temp)
        try:
            me = bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(temp,do_unlink=True)
            bpy.data.curves.remove(font)
        scale = width/(max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices))
        coords = [(v.co.z*scale,v.co.x*scale,v.co.y*scale) for v in me.vertices]
        faces = [tuple(f.vertices) for f in me.loop_triangles if f.area*scale**2>1.e-11]
        me.clear_geometry()
        me.from_pydata(coords,[],faces)
        me.update()
        me.materials.append(gm.materials[silver])
        o = bpy.data.objects.new('Keevil | '+label,me)
        col.objects.link(o)
        o.parent = frame
        o.rotation_euler = w.rot.to_euler()
        o.location = w.p(d,u,z)

    # Original laboratory. HRDEM resolves a taller centre on a low crossfall.
    east,north,south = span(p[0],p[1]),span(p[1],p[2]),span(p[7],p[0])
    original = [*p[:3],p[6],p[7]]
    main_top = 100.582
    prism(shell,original,85.492,main_top,panel)
    prism(cap,original,main_top,main_top+.073,ballast)
    cap.box((-215.054,-658.823,101.289),(4.674,3.187,1.346),pewter)
    cap.box((-215.054,-658.823,102.018),(4.829,3.283,.118),silver)
    for w in (east,north,south):
        w.box(cap,.049,w.span*.5,main_top+.076,.216,w.span+.142,.142,fold)
        w.box(slats,.037,w.span*.5,87.899 if w!=east else 89.41,.157,w.span,2.82,form)
        for i in range(108):
            z = main_top-.115-.105*i
            if w==east and z<90.8:
                continue
            w.box(slats,.029,w.span*.5,z,.052,w.span+.043,.037,fold)
        for u in np.linspace(.092,w.span-.098,10):
            w.box(slats,.048,u,94.854 if w!=east else 95.702,.037,.022,11.31 if w!=east else 9.489,panel)
        if w is east:
            grid(w,.094,9.313,97.74,99.298,12,2,lime,.122)
            grid(w,17.665,w.span-.072,97.74,99.298,12,2,lime,.122)
            w.box(slats,.123,13.491,98.509,.145,8.208,1.63,seal)
            for i in range(19):
                w.box(slats,.207,13.491,97.773+i*.081,.091,8.139,.029,pewter)
            continue
        for j in range(3):
            v0,v1 = j*w.span/3,(j+1)*w.span/3
            m = j*2+2 if w is north else 6-j*2
            grid(w,v0+.078,v1-.078,99.298-m*.779,99.298,12,m,lime,.129)

    # Two overhead doors, six horizontal rows each, plus the separate glass
    # pair and sidelights at the measured 1238 and 1273 stations.
    for u in (16.53,22.34):
        z = grade(*east.p(.343,u,0).xy)
        east.box(frames,.151,u,z+2.207,.198,4.391,4.579,seal)
        for i in range(6):
            for j in (-1,0,1):
                v = u+1.382*j
                t = z+.349+i*.721
                east.box(frames,.261,v,t,.114,1.361,.698,green)
                if i in (2,3):
                    east.box(frames,.319,v,t,.042,1.218,.578,seal)
                    east.sheet(glass,.351,v-.555,v+.555,t-.248,t+.248,rng.choice(glass_colours[:3]))
                else:
                    east.box(frames,.323,v,t,.027,1.228,.572,lime)
                    east.box(frames,.338,v,t,.024,1.165,.505,green)
        for v in (u-2.139,u+2.139):
            east.box(steel,.261,v,z+2.187,.192,.111,4.507,silver)
        east.box(steel,.247,u,z+4.439,.278,4.579,.108,metal)
        sconce(east,u,z+4.906)
    grid(east,9.968,13.116,90.526,93.175,5,3,pewter,.147)
    for n in (1238,1273):
        door(east,n,d=.342,width=1.114)
    east.box(props,.156,11.581,93.698,.113,1.48,.719,blue)
    letters(east,.217,11.581,93.831,'UBC',.513)
    letters(east,.217,11.581,93.581,'2332 West Mall',1.157)

    # Keevil ground floor. The recess under the middle of the west frontage
    # contains the four grouped external service exits from the UBC point set.
    west = span(p[4],p[5])
    west_jamb = (-239.185,-648.792)
    opening_a = (-239.157,-662.528)
    opening_b = (-239.151,-665.036)
    foot = [(-232.965,-648.792),west_jamb,opening_a,(-232.965,-662.528)]
    low = [(-232.965,-665.036),opening_b,p[5],(-232.965,-672.821)]
    back_a = [p[2],(-232.965,-648.593),(-232.965,-660.816),(-229.578,-660.816)]
    back_b = [(-229.643,-668.579),(-232.965,-668.579),(-232.965,-672.821),p[6]]
    landing = 90.348
    for outline in [foot,low,back_a,back_b]:
        prism(shell,outline,85.934,landing-.096,form)
    outside = span((-232.965,-668.579),(-232.965,-660.816))
    inside = span((-229.851,-660.816),(-229.819,-668.579))
    # The open court is exterior, with its own back wall at the surveyed returns.
    prism(shell,[(-229.444,-668.598),(-229.444,-660.799),inside.start,inside.p(0,inside.span,0).xy],
          85.94,landing-.097,grit)
    for w,num in ((outside,1234),(outside,1237),(inside,1235),(inside,1236)):
        door(w,num)
    low_west = span(west_jamb,opening_a)
    for j in range(3):
        u = 5.498+j*3.144
        grid(low_west,u-.846,u+.846,87.898,89.614,2,1,metal,.072)
        sconce(low_west,u,89.952)

    # Two zinc-clad upper levels. The northwest loggia is open underneath
    # the fully glazed north elevation. Ridge and cap are lower than MINL.
    x0,x1,yy = -239.192,-229.71,-648.792
    canopy = 93.581
    roof = 98.739
    front = span((x1,yy),west_jamb)
    middle = [(x1,yy),west_jamb,p[5],p[6]]
    upper = [p[3],p[4],p[5],p[6]]
    prism(shell,middle,landing-.105,canopy,pewter)
    prism(shell,upper,canopy,roof,pewter)
    prism(cap,upper,roof,roof+.081,ballast)
    head,end = span(p[3],p[4]),span(p[5],p[6])
    for w in (west,head,end):
        w.box(cap,.036,w.span*.5,roof+.074,.184,w.span+.131,.124,silver)
    def tiles(w,l,r,lo,hi):
        pitch = 1.222
        n = max(1,round((hi-lo)/.529))
        for j in range(n):
            z0,z1 = lo+j*(hi-lo)/n,lo+(j+1)*(hi-lo)/n
            start = l-.5*pitch*(j%2)
            while start < r-.014:
                a,b = max(l,start),min(r,start+pitch)
                if b-a>.019:
                    w.box(zinc,.042,(a+b)*.5,(z0+z1)*.5,.084+rng.uniform(-.004,.004),
                          b-a-.008,z1-z0-.008,rng.choice(zinc_mat))
                    metrics['zinc_tiles'] += 1
                start += pitch
    tiles(west,0,west.span,canopy,roof)
    tiles(west,10.164,west.span,landing,canopy)
    tiles(west,19.901,west.span,87.754,landing)
    tiles(end,0,end.span,87.708,roof)
    tiles(head,0,2.409,canopy,roof)
    grid(head,2.491,head.span-.107,93.916,98.422,5,7,metal,.116)
    for i in range(7):
        head.box(steel,.283,5.94,94.013+.639*i,.466,7.103,.072,pewter)
    grid(west,3.721,10.099,90.412,93.514,4,5,silver,.123)
    letters(west,.171,4.171,91.952,'2332',.545)
    letters(west,.171,4.851,91.914,'West Mall',.637)
    grid(west,4.528,21.953,94.752,95.918,15,2,silver,.123,True)
    grid(west,12.073,21.953,91.43,92.594,9,2,silver,.123,True)
    for z,us in [(94.641,[6.32,10.192,14.083,17.991,21.895]),
                 (91.312,[13.716,17.824,21.895])]:
        for u in us:
            for dz in (0,1.387):
                west.box(steel,.689,u,z+dz,1.372,.048,.059,metal)
            for d in np.linspace(.239,1.362,6):
                west.box(steel,d,u,z+.692,.048,.054,1.427,silver)
            metrics['sunshades'] += 1
    # Independent concrete rain leader with exposed scupper and rock drain.
    west.box(steel,.365,24.167,93.099,.549,.375,11.693,pale)
    for j in range(51):
        west.box(steel,.648,24.162,87.598+j*.218,.041,.321,.068,grit)
    west.box(steel,.298,24.172,98.856,.509,.431,.184,metal)
    box('Rain leader',west.p(.39,24.167,92.817),(.523,.389,12.042),west.rot)
    for u in [2.814,23.146,26.428]:
        sconce(west,u,93.993 if u<5 else 89.021)
    # The doors sit behind the top of the stair, aligned with entrance 769.
    grid(front,.097,front.span-.103,landing+.091,93.495,7,5,silver,.068)
    door(front,769,z=landing,d=.256,width=1.259)
    for u in (1.947,5.632,head.span-.221):
        head.box(wood,-.224,u,91.973,.239,.278,3.295,glulam)
        head.box(wood,-1.812,u,93.459,3.671,.237,.244,glulam)
        box('Timber post',head.p(-.224,u,91.976),(.248,.288,3.278),head.rot)
    for i in range(67):
        head.box(wood,-.056-.054*i,head.span*.5,93.55,.041,head.span,.037,glulam)
    for u in [1.062,3.384,6.902,8.409]:
        q = head.p(-1.757,u,93.523)
        props.stem(q,q-Vector((0,0,.031)),.109,.109,pale,14)

    def ramp(a,b,width,thick,label,draw=True):
        a,b = Vector(a),Vector(b)
        tilt = -atan2(b.z-a.z,b.x-a.x)
        rot = Matrix.Rotation(tilt,3,'Y')
        c = (a+b)*.5 + rot@Vector((0,0,-thick*.5))
        size = ((b-a).length+.011,width,thick)
        box(label,c,size,rot)
        if draw:
            stairs.box(c,size,grit,rot)

    def mesh_wall(a,b,solid=True):
        a,b = Vector(a),Vector(b)
        d = b-a
        U = Vector((0,0,1))
        n = max(1,round(d.length/1.057))
        for i in range(n+1):
            q = a.lerp(b,i/n)
            steel.box(q+U*.532,(.047,.082,1.147),metal)
        for j in np.linspace(.088,1.089,17):
            steel.stem(a+U*j,b+U*j,.006,.006,pewter,5)
        for t in np.linspace(.006,.994,n*11):
            q = a.lerp(b,t)
            steel.box(q+U*.581,(.009,.011,1.049),silver)
        steel.stem(a+U*1.102,b+U*1.102,.024,.024,metal,8)
        if solid:
            box('Stair mesh',(a+b)*.5+U*.512,(d.length,.073,1.26),
                Matrix.Rotation(-atan2(d.z,d.x),3,'Y'))
        metrics['mesh_panels'] += n

    # GIS 6027 ascends from the rain garden to the elevated north walk 868.
    # A wide lower flight narrows across a landing. Two inclined collision
    # surfaces and three landing surfaces keep the physical walk continuous.
    north_y = -645.213
    xstart,xbreak,xupper = -246.192,-244.153,-243.267
    low_z = grade(xstart,-646.767)-.012
    break_z = low_z+(landing-low_z)*7/22
    bottom_width = 5.613
    width = 3.417
    for xa,xb,za,zb,n,w in [(xstart,xbreak,low_z,break_z,7,bottom_width),
                            (xupper,x0,break_z,landing,15,width)]:
        y = north_y-w*.5
        ramp((xa,y,za),(xb,y,zb),w,.253,'Stair incline',False)
        for k in range(n):
            left = xa+(xb-xa)*k/n
            right = xa+(xb-xa)*(k+1)/n
            z = za+(zb-za)*(k+1)/n
            stairs.box(((left+right)*.5,y,(85.726+z)*.5),(right-left+.002,w,z-85.726),tread)
            stairs.box((left+.027,y,z-.024),(.071,w+.007,.043),pale)
            metrics['tread_count'] += 1
        v = north_y-w
        for j in range(4):
            q = Vector((xa,v,za)).lerp(Vector((xb,v,zb)),j/3)
            steel.stem(q-Vector((0,0,.274)),q+Vector((0,0,.956)),.028,.028,metal,9)
        steel.stem((xa,v,za+.952),(xb,v,zb+.952),.029,.029,metal,10)
        box('Handrail',((xa+xb)*.5,v,(za+zb)*.5+.487),
            (((xb-xa)**2+(zb-za)**2)**.5,.062,1.163),Matrix.Rotation(-atan2(zb-za,xb-xa),3,'Y'))
    ramp((xbreak,north_y-bottom_width*.5,break_z),(xupper,north_y-bottom_width*.5,break_z),
         bottom_width,1.822,'Intermediate platform')
    # Return wall where the upper flight narrows. Retain the open treads.
    stairs.box((xupper+.09,-649.762,(break_z+86.173)*.5),(.189,2.293,break_z-86.173),form)
    steel.stem((xstart,-648.279,low_z+.936),(xbreak,-648.279,break_z+.936),.033,.033,metal,10)
    for x,z in [(xstart,low_z),(xbreak,break_z)]:
        steel.stem((x,-648.279,z-.083),(x,-648.279,z+.936),.033,.033,metal,10)
    box('Centre handrail',((xstart+xbreak)*.5,-648.279,(low_z+break_z)*.5+.477),
        (2.416,.074,1.178),Matrix.Rotation(-atan2(break_z-low_z,xbreak-xstart),3,'Y'))
    for l,r,z0,z1 in [(xstart,xbreak,low_z,break_z),(xbreak,xupper,break_z,break_z),
                      (xupper,x0,break_z,landing),(x0,x1,landing,landing)]:
        mesh_wall((l,north_y,z0),(r,north_y,z1))
    ramp((x0,-646.981,landing),(x1,-646.981,landing),3.593,4.326,'Upper landing')
    end_x = -202.541
    end_z = grade(end_x,-647.071)+.011
    mid_y = -646.812
    ramp((x1,mid_y,landing),(end_x,mid_y,end_z),3.49,4.023,'North ramp')
    def deck(x):
        return landing if x<=x1 else landing+(end_z-landing)*(x-x1)/(end_x-x1)
    for j in range(28):
        l = x1+(end_x-x1)*j/28
        r = x1+(end_x-x1)*(j+1)/28
        if l < -207.928:
            mesh_wall((l,-645.174,deck(l)),(r,-645.174,deck(r)))
    for start,stop,n in [(x0,x1,12),(x1,end_x,28)]:
        for j in range(n):
            l = start+(stop-start)*j/n+.003
            r = start+(stop-start)*(j+1)/n-.003
            for k in range(4):
                y = -648.563+.847*k
                path.add([(l,y,deck(l)+.009),(r,y,deck(r)+.009),
                          (r,y+.843,deck(r)+.009),(l,y+.843,deck(l)+.009)],[(0,1,2,3)],pale)
                metrics['paving'] += 1

    # Low U-rails, gravel and river stone below the scupper, south garden.
    for i in range(5):
        x,y = -241.685,-657.287-i*.908
        z = grade(x,y)
        polyline = [(x-.421,y,z-.127)]
        polyline.extend((x-.421*cos(k*pi/12),y,z+.421+.421*sin(k*pi/12)) for k in range(13))
        polyline.append((x+.421,y,z-.127))
        for q,r in zip(polyline,polyline[1:]):
            props.stem(q,r,.027,.027,silver,9)
        for off in (-.421,.421):
            props.stem((x+off,y,z-.102),(x+off,y,z+.036),.081,.081,metal,10)
        box('Bicycle stand',(x,y,z+.4),(.917,.081,.945))
        metrics['bicycle_stands'] += 1
    for i in range(206):
        x,y = rng.uniform(-244.813,-240.549),rng.uniform(-675.906,-665.012)
        z = grade(x,y)
        size = rng.uniform(.121,.411) if i<48 else rng.uniform(.044,.134)
        plants.crown((x,y,z+.193*size),(size*1.419,size,size*.751),rng.choice(gravel),rng,1)
        if size>.261:
            box('Boulder',(x,y,z-.09*size),(size*2.14,size*1.633,size*1.787))
    for x in (-226.879,-205.497):
        y = -678.317
        z = grade(x,y)
        props.stem((x,y,z-.176),(x,y,z+4.323),.079,.051,pewter,11)
        props.stem((x,y,z-.105),(x,y,z+.186),.232,.232,form,12)
        props.stem((x,y,z+4.186),(x,y,z+4.448),.138,.24,pale,12)
        props.stem((x,y,z+4.438),(x,y,z+4.549),.277,.158,pewter,12)
        box('Slope lamp',(x,y,z+2.142),(.183,.183,4.718))
        for j in range(12):
            a,b = -.942+.157*j,-.942+.157*(j+1)
            left = (x+3.285*sin(a),y+.372-1.635*cos(a))
            right = (x+3.285*sin(b),y+.372-1.635*cos(b))
            w = span(left,right)
            block = w.p(0,w.span*.5,0)
            ht = grade(*block.xy)+.14
            w.box(path,0,w.span*.5,ht,.316,w.span+.009,.644,grit)
            w.box(path,0,w.span*.5,ht+.335,.382,w.span+.013,.085,form)
            box('Curved wall',w.p(0,w.span*.5,ht),(.326,w.span+.025,.702),w.rot)
    for k in range(571):
        x,y = rng.uniform(-229.375,-203.019),rng.uniform(-678.076,-675.946)
        z = grade(x,y)
        hgt = rng.uniform(.172,.466)
        for n in range(11):
            a = rng.random()*tau
            q = Vector((x,y,z-.076))
            t = Vector((cos(a),sin(a),rng.uniform(.742,1.571)))*hgt
            v = Vector((-sin(a),cos(a),.278))*.136*hgt
            plants.add([q,q+t*.672-v,q+t,q+t*.672+v,q+t*.725],[(0,1,4),(4,1,2),(4,2,3),(0,4,3)],
                       rng.choice(leaves))

    for f,label in [(shell,'Exterior solids'),(cap,'Roof'),(zinc,'Zinc shingles'),
                    (slats,'Metal cladding'),(frames,'Lime sashes and roller doors'),
                    (glass,'Windows'),(wood,'Glulam and slatted loggia soffit'),
                    (steel,'Mesh and metalwork'),(stairs,'Flights and ramp'),
                    (path,'Paths and curbs'),(props,'Fixtures'),(plants,'Rain garden')]:
        o = gm.asset(col,'Keevil | '+label,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f is shell:
            o['collider'] = 'mesh'
    for name,x,y,target,lens in [
        (VIEWS[0],-251.37,-641.65,(-239.19,-654.244,92.877),18.796),
        (VIEWS[1],-182.708,-669.404,(-202.467,-662.392,94.471),23.28)]:
        camera(col,name,(x,y,grade(x,y)+1.642),target,lens).parent = frame
    assert set(map(int,doors))==set(DOORS)
    return dict(uid='VBL10068',addition='VSBL10004',cameras=list(VIEWS),doors=doors,
                outline_fit_m=round(fit,6),stair_rise_m=round(landing-low_z,4),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**metrics)

"""West Mall Swing Space, VBL10304. Street exterior in Garden metres.

Replace BLD_SWNG and SWNG | Campus envelope. The neighbouring West Parkade
wall is less than 0.2 m from the long high-wall joint. Leave PARW untouched.
See Documentation/Research/WestStudies_Swing.md.
"""
from math import cos, sin, tau
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import prism, span


VIEWS = ('SwingEntrance','SwingSouth')
SCANS = {
    'Swing | '+name: ('Architecture/concrete_wall_007_base.jpg',list(rgb))
    for name,rgb in [('Exposed slab',(1.121,1.134,1.173)),('Rainsplash',(.588,.553,.534)),
                     ('Muted concrete',(.892,.871,.84)),('Granite',(.725,.729,.731)),
                     ('Warm grey',(.941,.923,.868)),('Flashing',(1.27,1.31,1.42)),
                     ('Roof membrane',(.383,.398,.423))]
}
ANCHORS = [
    (-300.766,-413.604),(-295.983,-413.604),(-295.980,-388.664),(-286.360,-388.666),
    (-286.359,-385.073),(-277.745,-385.074),(-277.746,-388.382),(-271.283,-388.383),
    (-271.286,-411.695),(-275.801,-411.695),(-275.803,-415.231),(-270.582,-415.231),
    (-269.462,-423.526),(-275.728,-423.612),(-274.744,-456.428),(-278.274,-456.424),
    (-278.282,-454.468),(-279.823,-454.467),(-279.823,-454.777),(-300.523,-454.774),
    (-300.522,-448.967)]
DOORS = {434: (-276.290675,-413.393715),215: (-285.091607,-454.706257)}


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    shell, = [o for o in scene.objects if o.name.startswith('BLD_SWNG_')]
    assert shell['uid']=='VBL10304'
    local = world.inverted() @ shell.matrix_world
    pts = [local@v.co for v in shell.data.vertices]
    survey = [p.xy for p in pts if abs(p.z-108.31)<.002]
    assert len(survey)==21
    # UBC gives the ring clockwise. Reverse each directed edge for Wall.
    p = [min(survey,key=lambda v:(v-Vector(q)).length) for q in ANCHORS]
    fit = max((v-Vector(q)).length for v,q in zip(p,ANCHORS))
    assert fit<.002 and len(set(map(tuple,p)))==21
    col = group(scene,'West | Swing Space and Biological Sciences Road','SwingMall')
    col['source'] = 'VBL10304, UBC routes 637 and 2034, door points 434 and 215, HRDEM, photos'
    tin = Grade(scene)
    rng = random.Random(10304)
    mass,cap,glass,framebars,slabs,skin,props,walk,planting = [Form() for _ in range(9)]
    metrics = dict(window_lights=0,paving=0)
    doors = {}

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def wall(i):
        return span(p[(i+1)%len(p)],p[i])

    def box(label,pt,size,rot=None):
        o = bpy.data.objects.new('Swing | '+label,None)
        col.objects.link(o)
        o.parent = frame
        o.location = pt
        o.empty_display_size = .027
        o['collider'] = 'box'
        o['size_m'] = list(size)
        if rot is not None:
            o.rotation_euler = rot.to_euler()

    def use(name,m=1.):
        key = 'swing_'+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = m
        return key

    def tint(name):
        label = 'Swing | '+name
        _,rgb = SCANS[label]
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = label
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1)
        return use(label,3.256)

    def finish(name,rgb,rough=.419,metal=.121):
        key = 'swing_'+name
        gm.basic(key,rgb,rough,metal,'Swing | '+name)
        return key

    concrete,base,aged,granite,warm,sill,felt = [tint(n) for n in
        ('Exposed slab','Rainsplash','Muted concrete','Granite','Warm grey','Flashing','Roof membrane')]
    panes = [use('Street | Reflected daylight '+str(j)) for j in range(5)]
    alloy = use('Garden | Aluminium')
    black = use('IBLC | Shadow')
    graphite = use('Garden | Slate')
    steel = use('Garden | Pewter')
    enamel = finish('Enamel',(.679,.714,.737),.356,.137)
    blue = finish('Navy',(.007,.023,.091),.321)
    trim = finish('Oxidised cap',(.211,.239,.252),.342,.53)
    silver = finish('Satin finish',(.413,.446,.469),.327,.473)

    # Tuck the double doors below the upper storeys of the narrow portal.
    # Row 434 lies 0.489 m west of the line between points 9 and 10.
    approach = wall(9)
    exit_wall = wall(18)
    def inset(w,num,depth,half):
        u = (Vector(DOORS[num])-w.start).dot(w.axis)
        return [w.p(d,v+u,0).xy for d,v in [(0,half),(-depth,half),(-depth,-half),(0,-half)]]
    recess = inset(approach,434,.617,1.534)
    exit_recess = inset(exit_wall,215,.194,1.062)
    lower = [*p[:10],*recess,*p[10:19],*exit_recess,*p[19:]]
    prism(mass,lower[::-1],81.879,89.237,concrete)
    prism(mass,p[::-1],89.237,95.974,concrete)
    prism(cap,p[::-1],95.974,96.069,felt)
    # DSM separates the lower south wing, higher east projection, main
    # classroom slab and a taller recessed volume on its roof.
    tower = [*p[1:14],(-275.926,-416.517),(-295.984,-416.517)]
    prism(mass,tower[::-1],96.069,102.917,concrete)
    prism(cap,tower[::-1],102.917,103.029,felt)
    upper = [(-289.198,-407.849),(-289.197,-388.665),*p[3:7],
             (-276.149,-388.382),(-276.154,-411.695),*p[9:14],
             (-275.917,-416.512),(-293.206,-416.51),(-293.212,-407.849)]
    prism(mass,upper[::-1],103.029,107.036,steel)
    prism(cap,upper[::-1],107.036,107.151,felt)
    cap.box((-285.757,-413.224,107.511),(6.832,4.166,.741),steel)
    cap.box((-285.757,-413.224,107.946),(6.961,4.241,.137),silver)
    for outline,z in [(upper,107.136),(tower,103.011),(p,96.036)]:
        for j,q in enumerate(outline):
            if outline is p and j not in (0,13,14,15,16,17,18,19,20):
                continue
            if outline is tower and j not in (0,1,5,6,7,14):
                continue
            w = span(outline[(j+1)%len(outline)],q)
            d = -.037 if outline is p and j==20 else .014
            # The 2023 campus model gives 96.95 for the low wing. The DSM
            # resolves the roof deck at about 96.1, below the edge coping.
            if outline is p:
                w.box(cap,-.048,w.span*.5,96.449,.157,w.span+.028,.868,trim)
            w.box(cap,d,w.span*.5,96.869 if outline is p else z,.207,w.span+.117,.169,silver)

    def grid(w,a,b,lo,hi,n,m=2,mat=silver,d=.112,solid=False):
        u,z = (a+b)*.5,(lo+hi)*.5
        w.box(framebars,d-.039,u,z,.116,b-a+.078,hi-lo+.096,black)
        for i in range(n):
            left = a+(b-a)*i/n
            right = a+(b-a)*(i+1)/n
            tone = rng.choice(panes[:4])
            for j in range(m):
                z0 = lo+(hi-lo)*j/m
                z1 = lo+(hi-lo)*(j+1)/m
                w.sheet(glass,d+.032,left,right,z0,z1,
                        tone if j or not solid else graphite)
                metrics['window_lights'] += 1
        for i in range(n+1):
            w.box(framebars,d+.079,a+(b-a)*i/n,z,.129,.077 if i in (0,n) else .049,
                  hi-lo+.078,mat)
        for j in range(m+1):
            w.box(framebars,d+.086,u,lo+(hi-lo)*j/m,.135,b-a+.023,
                  .069 if j in (0,m) else .041,mat)
        w.box(framebars,d+.107,u,lo-.067,.261,b-a+.146,.079,mat)

    def door(w,num,width,d=.127):
        q = Vector(DOORS[num])
        u = (q-w.start).dot(w.axis)
        xy = w.p(d,u,0).xy
        assert width*.5+.02 < u < w.span-width*.5-.02
        z = grade(*w.p(d+.178,u,0).xy)+.012
        doors[str(num)] = [round(v,4) for v in (*xy,z,(q-xy).length)]
        w.box(skin,d-.041,u,z+1.211,.113,width+.193,2.514,black)
        for sign in (-1,1):
            v = u+sign*width*.25
            w.sheet(glass,d+.023,v-width*.25,v+width*.25,z+.116,z+2.341,panes[0])
            for x in (v-width*.25+.031,v+width*.25-.031):
                w.box(framebars,d+.066,x,z+1.216,.111,.061,2.418,alloy)
            for h,t in ((.136,.209),(.948,.084),(2.356,.139)):
                w.box(framebars,d+.069,v,z+h,.132,width*.5-.108,t,alloy)
            x = u+sign*.116
            for t in (.76,1.342):
                props.stem(w.p(d+.127,x,z+t),w.p(d+.214,x,z+t),.016,.016,alloy,10)
            props.stem(w.p(d+.214,x,z+.732),w.p(d+.214,x,z+1.378),.018,.018,alloy,10)
        w.box(framebars,d+.126,u,z+.027,.206,width+.128,.051,alloy)
        w.box(framebars,d+.089,u,z+2.476,.182,width+.164,.093,silver)
        return u,z

    entry = span(recess[2],recess[1])
    u,z = door(entry,434,1.927)
    grid(entry,.047,entry.span-.047,z+2.559,89.113,3,2,alloy,.071)
    for off in (-1.242,1.242):
        grid(entry,u+off-.191,u+off+.191,z+.107,z+2.413,1,2,alloy,.079)
    door(span(exit_recess[2],exit_recess[1]),215,1.818)

    # UBC hardscape 543 runs through the entrance recess, around both ends
    # of the classroom wing and along the low office wing beside bed 2589.
    def paving(a,b,c,d,n,m):
        def q(i,j):
            xy = Vector(a).lerp(Vector(b),i/n).lerp(Vector(c).lerp(Vector(d),i/n),j/m)
            return (*xy,grade(*xy)+.017)
        for i in range(n):
            for j in range(m):
                pts = [q(i+.003,j+.003),q(i+.997,j+.003),q(i+.997,j+.997),q(i+.003,j+.997)]
                walk.add(pts+[(x,y,z-.075) for x,y,z in pts],
                         [(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                         rng.choice((concrete,warm,aged,concrete,warm)))
                metrics['paving'] += 1
    def path(l,r,low,high,n,m):
        paving((l,low),(r,low),(l,high),(r,high),n,m)
    path(-276.361,-275.812,-414.883,-411.884,1,3)
    path(-275.802,-266.65,-415.222,-411.706,8,3)
    path(-271.278,-266.653,-411.695,-388.381,4,20)
    paving((-269.454,-423.517),(-266.650,-423.517),(-270.573,-415.233),(-266.65,-415.233),3,7)
    path(-269.451,-266.652,-456.429,-423.534,2,27)
    path(-274.731,-266.652,-462.608,-456.441,7,5)
    path(-299.864,-279.825,-462.611,-454.79,17,7)
    path(-278.259,-274.746,-462.61,-456.442,3,5)
    path(-279.814,-278.277,-462.611,-454.486,1,7)
    path(-276.689,-271.295,-386.608,-384.981,5,1)
    path(-300.771,-295.986,-413.582,-388.856,4,21)
    # Water drains toward West Mall. The curb is kept flush across door
    # access 637. No changes to the original terrain or regional road mesh.
    for a,b in [(-456.42,-415.326),(-411.581,-388.476)]:
        for y in np.arange(a,b-.11,1.19):
            stop = min(y+1.177,b-.017)
            if stop<=y+.01:
                continue
            p0,p1 = [Vector((-266.674,v,grade(-266.674,v)+.011)) for v in (y,stop)]
            walk.box((p0+p1)*.5-Vector((0,0,.032)),(.174,.107,(p1-p0).length),granite,
                     (p1-p0).to_track_quat('Z','Y').to_matrix())
    for y in (-418.448,-433.409,-452.232,-401.417):
        x = -266.973
        z = grade(x,y)+.031
        props.box((x,y,z-.015),(.328,.658,.029),black)
        for j in range(13):
            props.box((x,y-.301+.05*j,z),(.334,.027,.011),steel)

    # Dark blue address plaque in front of the glazed entrance. No bitmap
    # is used. The lettering remains geometry when exported to Godot.
    def letters(w,body,d,u,z,width):
        font = bpy.data.curves.new('Temporary Swing text','FONT')
        font.body = body
        font.align_x = font.align_y = 'CENTER'
        font.resolution_u = 4
        font.extrude = .013
        tmp = bpy.data.objects.new('Temporary Swing text',font)
        col.objects.link(tmp)
        try:
            me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(tmp,do_unlink=True)
            bpy.data.curves.remove(font)
        scale = width/(max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices))
        coords = [(v.co.z*scale,v.co.x*scale,v.co.y*scale) for v in me.vertices]
        faces = [tuple(t.vertices) for t in me.loop_triangles if t.area*scale**2>1.e-11]
        me.clear_geometry()
        me.from_pydata(coords,[],faces)
        me.update()
        me.materials.append(gm.materials[enamel])
        o = bpy.data.objects.new('Swing | '+body,me)
        col.objects.link(o)
        o.parent = frame
        o.location = w.p(d,u,z)
        o.rotation_euler = w.rot.to_euler()

    def plaque(xx,yy):
        z = grade(xx,yy)
        sign = span((xx,yy-.762),(xx,yy+.762))
        sign.box(props,0,.762,z+1.199,.179,1.519,1.926,blue)
        sign.box(props,0,.762,z+.138,.296,1.632,.269,aged)
        for label,v,t,width in [('UBC',.356,1.901,.418),('West Mall',.699,1.469,1.143),
                                ('Swing Space',.768,1.198,1.262),('Building',.573,.956,.884),
                                ('2175 West Mall',.682,.504,1.085)]:
            letters(sign,label,.099,v,z+t,width)
        box('Entrance sign',(xx,yy,z+1.038),(.198,1.541,2.198))

    # Main stair prism, opposite projecting north prism and return banks.
    # Glass is an opaque daylight approximation. Only the dark silhouette
    # of each visible diagonal is dropped into the exterior rebate.
    cream = finish('Pale limestone',(.618,.578,.479),.642,.017)
    shade = finish('Stringer shadow',(.059,.091,.114),.333,.267)
    reveal = finish('Recess',(.163,.186,.197),.474,.237)
    bench = finish('Oiled cedar',(.227,.108,.048),.558,.022)
    bench_light = finish('Worn cedar',(.344,.181,.086),.523,.02)
    metrics.update(stair_banks=0,racks=0,windows=0,shrubs=0)

    def curtain(w,n,lo,hi,d=.134,diagonals=False):
        grid(w,.033,w.span-.033,lo,hi,n,20,alloy,d)
        for j in range(4):
            z = lo+(hi-lo)*j/4
            w.box(skin,d+.068,w.span*.5,z+.168,.069,w.span-.091,.157,steel)
            w.box(framebars,d+.149,w.span*.5,z+.044,.122,w.span+.064,.105,silver)
            if diagonals:
                for k in range(2):
                    y0,y1 = .411,w.span-.411
                    if k==1:
                        y0,y1 = y1,y0
                    t = z+.162+(hi-lo)*k/8
                    u = t+(hi-lo)/8-.11
                    # Printed as dark depth in the glass, outside the solid
                    # wall but behind the vertical curtain-wall members.
                    a,b = w.p(d+.041,y0,t),w.p(d+.041,y1,u)
                    rot = w.rot@Matrix.Rotation(np.arctan2(u-t,y1-y0),3,'X')
                    framebars.box((a+b)*.5,(.012,(b-a).length,.172),shade,rot)
        for u in (.024,w.span-.024):
            w.box(framebars,d+.086,u,(hi+lo)*.5,.191,.157,hi-lo+.208,silver)
        metrics['stair_banks'] += 1

    for idx,n,diag in [(11,5,True),(10,3,False),(12,4,False),
                       (3,3,False),(4,5,True),(5,3,False)]:
        w = wall(idx)
        curtain(w,n,85.637,105.957,.147,diag)
        w.box(slabs,.181,w.span*.5,106.497,.132,w.span+.177,1.042,black)
        for j in range(13):
            w.box(framebars,.287,w.span*.5,106.004+.08*j,.156,w.span+.156,.032,silver)
        for u in np.linspace(0,w.span,n+1):
            w.box(framebars,.272,u,106.485,.151,.055,1.116,silver)
        w.box(framebars,.237,w.span*.5,107.086,.342,w.span+.183,.163,trim)

    def classroom(w,count,return_end=False):
        step = w.span/count
        for j in range(4):
            floor = 85.565+j*4.339
            w.box(skin,.062,w.span*.5,floor+2.164,.126,w.span+.036,4.331,cream)
            for i in range(count):
                v = (i+.5)*step
                if return_end:
                    v = (w.span-1.847 if return_end=='end' else 1.847)
                width = 2.469 if not return_end else 2.017
                low = floor+(.698 if j==0 else .903)
                high = low+2.465
                # Recessed metal liner, narrow stone reveals and a proud sill.
                grid(w,v-width*.5,v+width*.5,low,high,2,2,steel,.161)
                for s in (-1,1):
                    w.box(slabs,.18,v+s*(width*.5+.109),(low+high)*.5,.261,.134,2.676,cream)
                w.box(slabs,.159,v,low-.162,.389,width+.382,.148,sill)
                w.box(slabs,.16,v,high+.116,.314,width+.394,.152,cream)
                metrics['windows'] += 1
            for u in np.arange(.1,w.span-.05,min(1.952,step*.5)):
                w.box(slabs,.133,u,floor+2.173,.015,.014,4.327,reveal)
            w.box(skin,.143,w.span*.5,floor+.027,.084,w.span,.053,reveal)
        w.box(skin,.151,w.span*.5,89.937,.259,w.span+.13,.309,silver)
        w.box(skin,.081,w.span*.5,84.753,.233,w.span,1.669,base)
        w.box(cap,.121,w.span*.5,102.967,.337,w.span+.133,.299,trim)
    classroom(wall(7),6)
    classroom(wall(6),1,'start')
    classroom(wall(2),2)
    classroom(wall(1),6)

    # Roof volume stepped back from both long classroom elevations.
    for i in (0,6,13,14,15):
        w = span(upper[(i+1)%len(upper)],upper[i])
        if w.span<1.21:
            continue
        for j in range(21):
            w.box(skin,.049,w.span*.5,103.136+j*.189,.104,w.span,.172,trim)
        for u in np.linspace(.051,w.span-.052,max(2,round(w.span/1.312))):
            w.box(skin,.113,u,105.051,.062,.051,3.937,silver)
    # Shaded east vestibule, horizontal blade above, glazing around corner.
    grid(approach,.069,approach.span-.069,89.339,106.848,3,16,steel,.076)
    grid(wall(8),.062,wall(8).span-.061,85.69,102.63,3,16,silver,.121)
    for u in (.201,approach.span-.18):
        approach.box(slabs,.027,u,87.224,.239,.171,4.018,aged)
    slabs.box((-272.966,-413.396,89.225),(7.073,3.412,.191),silver)
    slabs.box((-269.506,-413.392,89.183),(.158,3.562,.216),trim)
    slabs.box((-270.598,-408.681,89.383),(2.11,6.293,.162),silver)
    for i in range(12):
        slabs.box((-272.963,-414.916+.276*i,89.107),(6.905,.262,.054),enamel)
    for x in (-270.17,-272.531,-274.714):
        props.stem((x,-413.473,89.095),(x,-413.473,89.063),.103,.103,enamel,13)
    plaque(-270.611,-410.368)

    # Timber bench facing the sidewalk, with gapped seats and steel ribs.
    w = wall(11)
    v = w.span*.482
    d = .931
    z = grade(*w.p(d,v,0).xy)
    for i in range(6):
        w.box(props,d-.223+.087*i,v,z+.471,.076,2.386,.044,rng.choice([bench,bench_light]))
    for i in range(5):
        w.box(props,d-.259-.024*i,v,z+.568+.081*i,.046,2.387,.069,rng.choice([bench,bench_light]))
    for u in (v-.837,v+.837):
        w.box(props,d,u,z+.222,.165,.071,.483,graphite)
        w.box(props,d,u,z+.418,.583,.088,.062,steel)
        w.box(props,d,u,z+.033,.361,.143,.039,steel)
        w.box(props,d-.339,u,z+.66,.084,.08,.469,graphite)
    box('Seat',w.p(d-.016,v,z+.438),(.637,2.391,.961),w.rot)
    # Bicycle racks run along the glass return, outside route 637.
    w = wall(12)
    for j in range(6):
        u = .653+j*.924
        d = 1.141
        z = grade(*w.p(d,u,0).xy)
        pts = [w.p(d-.339,u,z-.094)]
        pts += [w.p(d-.339*cos(k*tau/24),u,z+.476+.339*sin(k*tau/24)) for k in range(13)]
        pts += [w.p(d+.339,u,z-.094)]
        for a,b in zip(pts,pts[1:]):
            props.stem(a,b,.026,.026,steel,10)
        for side in (-1,1):
            t = d+side*.339
            props.stem(w.p(t,u,z-.087),w.p(t,u,z+.046),.076,.076,silver,11)
        box('Cycle hoop',w.p(d,u,z+.379),(.738,.069,.873),w.rot)
        metrics['racks'] += 1

    # Low southern flank. Horizontal silver rails stand proud of the two
    # dark spandrel bands. Glazing on the short return faces the stair.
    w = wall(13)
    for j in range(10):
        z = 85.519+j*1.039
        spandrel = j in (4,9)
        for k in range(15):
            l,r = k*w.span/15,(k+1)*w.span/15
            mat = graphite if spandrel else rng.choice((panes[1],panes[1],panes[2]))
            w.sheet(glass,.063,l,r,z,z+1.039,mat)
            w.box(framebars,.073,l,z+.511,.026,.019,1.029,black)
        w.box(framebars,.103,w.span*.5,z,.114,w.span+.054,.052,silver)
    w.box(slabs,.041,w.span*.5,84.712,.117,w.span,1.611,base)
    for j in (14,15):
        w = wall(j)
        grid(w,.044,w.span-.044,85.385,95.873,3 if j==14 else 2,10,alloy,.061)
    # Rear and south concrete planes. Keep the narrow joint to PARW clear.
    for idx in (0,18,19,20):
        w = wall(idx)
        n = max(2,round(w.span/2.22))
        for j in range(n):
            u = w.span*(j+.5)/n
            if idx==18 and abs(u-(Vector(DOORS[215])-w.start).dot(w.axis))<2.291:
                continue
            w.box(skin,.009,u,89.048,.053,w.span/n-.013,13.814,
                  rng.choice([concrete,concrete,concrete,aged]))
        if idx not in (18,20):
            for z in (86.064,89.913,93.849):
                w.box(skin,.049,w.span*.5,z,.019,w.span,.017,base)
    # Exposed switch in grade on the southwest end. The white stair rises
    # east to the glazed corner and bridges over the GIS service exit.
    y = -455.846
    width = 1.642
    low = -292.153
    z0 = grade(low,y)-.012
    z1 = 90.466
    halfz = (z0+z1)*.5
    metrics['stair_risers'] = 30
    metrics['stair_rise_m'] = round(z1-z0,4)

    def run(a,b,u,v,n):
        rot = Matrix.Rotation(-np.arctan2(v-u,b-a),3,'Y')
        mid = Vector(((a+b)*.5,y,(u+v)*.5))+rot@Vector((0,0,-.106))
        size = (((b-a)**2+(v-u)**2)**.5+.014,width,.212)
        box('External stair' if n else 'External landing',mid,size,rot)
        if n:
            for j in range(n):
                dx = (b-a)/n
                x = a+(j+.5)*dx
                z = u+(j+1)*(v-u)/n
                slabs.box((x,y,z-.046),(dx+.013,width,.092),enamel)
                slabs.box((x-dx*.5+.017,y,z-.018),(.049,width+.008,.036),silver)
        else:
            slabs.box(mid,size,enamel,rot)
        for sign in (-1,1):
            rail_y = y+sign*(width*.5-.044)
            if n:
                slabs.box(((a+b)*.5,rail_y,(u+v)*.5-.096),(size[0],.109,.276),enamel,rot)
            for dz,r in ((.157,.021),(.967,.031)):
                props.stem((a,rail_y,u+dz),(b,rail_y,v+dz),r,r,alloy,10)
            count = round((b-a)/.114)
            for j in range(count):
                x,z = a+(b-a)*j/count,u+(v-u)*j/count
                post = j%9==0
                radius = .022 if post else .011
                props.stem((x,rail_y,z+(-.127 if post else .147)),(x,rail_y,z+.969),
                           radius,radius,silver,7)
            box('Stair guard',((a+b)*.5,rail_y,(u+v)*.5+.448),(size[0],.078,1.184),rot)

    run(low,-287.413,z0,halfz,15)
    run(-287.413,-286.101,halfz,halfz,0)
    run(-286.101,-281.361,halfz,z1,15)
    run(-281.361,-278.357,z1,z1,0)
    for x,top in [(-286.786,halfz),(-280.893,z1),(-278.734,z1)]:
        for v in (y-.671,y+.671):
            z = grade(x,v)
            slabs.box((x,v,(top+z)*.5),(.123,.116,top-z),enamel)
            slabs.box((x,v,z+.072),(.295,.302,.211),aged)
            box('Stair column',(x,v,(top+z)*.5),(.151,.157,top-z+.114))
    for x in (-293.403,-290.6,-287.221,-282.663,-279.823,-276.391):
        v = -458.101
        z = grade(x,v)
        for lo,hi,r,mat in [(-.12,.052,.147,base),(.041,.862,.097,blue),
                            (.86,.904,.098,enamel),(.901,.971,.102,blue)]:
            props.stem((x,v,z+lo),(x,v,z+hi),r,r,mat,18)
        box('Blue post',(x,v,z+.465),(.198,.198,.989))

    # Soft layers 2589 and 3601 abut the sidewalk, preserving surveyed trees.
    bark = finish('Bark',(.068,.043,.024),.895,.003)
    leaves = [finish('Low foliage '+str(j),rgb,.823,.008) for j,rgb in enumerate(
        [(.043,.107,.028),(.061,.147,.019),(.081,.173,.032),(.109,.208,.046)])]
    for i in range(386):
        x,y = rng.uniform(-272.614,-269.886),rng.uniform(-455.828,-425.244)
        z = grade(x,y)
        h = rng.uniform(.223,1.117)
        base_pt = Vector((x,y,z-.059))
        for j in range(4):
            a = i+j*2.399
            b = base_pt+Vector((.242*cos(a),.242*sin(a),h*rng.uniform(.729,1.16)))
            planting.stem(base_pt,b,.012,.004,bark,5)
            for k in range(6):
                theta = a+k*2.399
                q = base_pt.lerp(b,.316+.135*k)
                d = Vector((cos(theta),sin(theta),rng.uniform(.039,.717)))*rng.uniform(.128,.229)
                side = Vector((-d.y,d.x,-.003))*.251
                planting.add([q,q+d*.521-side,q+d,q+d*.498+side,q+d*.487+Vector((0,0,.027))],
                             [(0,1,4),(4,1,2),(4,2,3),(0,4,3)],rng.choice(leaves))
        metrics['shrubs'] += 1

    for f,name in [(mass,'Stepped mass'),(cap,'Upper roof and parapets'),
                   (glass,'Glazing'),(framebars,'Curtain wall frames'),(slabs,'Sunshades and stairs'),
                   (skin,'Stone and cladding'),(props,'Seats, hoops and hardware'),
                   (walk,'West Mall promenade'),(planting,'Low planting')]:
        o = gm.asset(col,'Swing | '+name,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f is mass:
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-257.663,-409.432,(-271.007,-414.919,91.441),18.662),
        (VIEWS[1],-270.132,-467.27,(-284.38,-455.267,89.543),20.134)]:
        camera(col,name,(x,y,grade(x,y)+1.642),aim,lens).parent = frame
    return dict(uid='VBL10304',cameras=list(VIEWS),doors=doors,
                outline_fit_m=round(fit,6),meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**metrics)

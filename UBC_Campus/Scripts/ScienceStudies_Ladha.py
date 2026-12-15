"""Abdul Ladha Science Student Centre, 2055 East Mall, VBL10163.

Garden metres. Replace both BLD_ALSC_* and ALSC | Campus envelope at
integration. UBC GIS includes the overhang. Entrance points 762 and 139
anchor the wall planes. See Documentation/Research/ScienceStudies_Ladha.md
for dated photographic observations, roof calibration and assumptions.
"""
from math import cos, sin, pi, atan2, hypot
import random

import bpy
import numpy as np
from mathutils import Vector, Matrix

from Campus_Access import Grade, camera, group
from Maquette import Form
import Garden_Materials as gm


UID = 'VBL10163'
MODULE = 'LadhaMall'
CAMERA = 'LadhaFront'
MAIN = (86.8082, -209.3152)
EAST = (92.6502, -201.4037)
RING = ((94.151,-208.858),(94.161,-196.725),(86.414,-196.714),
        (86.414,-197.064),(84.734,-197.071),(84.734,-196.656),
        (67.971,-196.669),(67.948,-209.027),(73.350,-209.033),
        (73.349,-210.306),(77.033,-210.312),(77.033,-211.253),
        (81.328,-211.245),(81.332,-210.644),(84.061,-210.665),
        (84.062,-210.142),(86.991,-210.159),(86.991,-208.859))
SCANS = {
    'ALSC | Cedar clear': ('Architecture/fine_grained_wood_base.jpg',[2.71,1.51,.701]),
    'ALSC | Cedar heart': ('Architecture/fine_grained_wood_base.jpg',[2.11,1.13,.538]),
    'ALSC | Cedar dry': ('Architecture/fine_grained_wood_base.jpg',[2.47,1.43,.859]),
    'ALSC | Silver cast': ('Architecture/concrete_wall_007_base.jpg',[1.33,1.29,1.256]),
    'ALSC | Wet sill': ('Architecture/concrete_wall_007_base.jpg',[.663,.634,.544]),
    'ALSC | Broom finish': ('Architecture/concrete_wall_007_base.jpg',[1.055,1.033,.988]),
}


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    survey = next(o for o in scene.objects if o.name.startswith('BLD_ALSC_'))
    assert survey['uid'] == UID and abs(scene.unit_settings.scale_length-1) < 1e-6
    m = world.inverted() @ survey.matrix_world
    crown = [m @ v.co for v in survey.data.vertices if (m @ v.co).z > 98.]
    error = max(min(hypot(p.x-x,p.y-y) for p in crown) for x,y in RING)
    assert len(crown) == len(RING) and error < .003
    high = max(p.z for p in crown)
    assert abs(high-98.7847) < .003
    col = group(scene,'87 | East Mall · Abdul Ladha Science Student Centre',MODULE)
    col['source_uid'] = UID
    col['sources'] = 'UBCV 885732d, entrances 762 / 139, route 387, JDa, UBC Sustainability, C13'
    rng = random.Random(10163)
    grade = Grade(scene)

    def hit(x,y):
        return grade.hit(*(world @ Vector((x,y,0))).xy)

    def ground(x,y):
        return hit(x,y)[0]

    def asset(label,form,edge=0.,collision=False):
        obj = gm.asset(col,'ALSC | '+label,form,edge,np.mean(form.v,axis=0))
        obj.parent = frame
        if edge:
            obj.modifiers[0].segments = 2
        if collision:
            obj['collider'] = 'mesh'
        return obj

    def solid(label,pos,dims,pitch=0.):
        o = bpy.data.objects.new('ALSC | '+label,None)
        col.objects.link(o)
        o.parent = frame
        o.location = pos
        o.empty_display_size = .035
        o.rotation_euler.y = pitch
        o['collider'] = 'box'
        o['size_m'] = list(dims)

    def use(name,tile=1.):
        key = 'alsc_'+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def tint(name):
        label = 'ALSC | '+name
        timber = 'wood' in SCANS[label][0]
        mat = bpy.data.materials['Garden | Cedar' if timber else 'Garden | Coping'].copy()
        mat.name = label
        mix = next(n for n in mat.node_tree.nodes if n.type == 'MIX_RGB'
                   and n.blend_type == 'MULTIPLY' and not n.inputs[2].is_linked)
        mix.inputs[2].default_value = (*SCANS[label][1],1.)
        return use(label,2.171 if timber else 2.631)

    def finish(name,color,rough=.43,metal=.24):
        key = 'alsc_'+name
        gm.basic(key,color,rough,metal,'ALSC | '+name)
        return key

    cedar,heart,dry,cast,wet,walk = [tint(k.split(' | ')[1]) for k in SCANS]
    zinc = use('Garden | Pewter')
    alum = use('Garden | Aluminium')
    black = use('Street | Black gasket')
    recess = use('IBLC | Shadow')
    opal = use('Barber | Opal')
    white = use('IBLC | Porcelain')
    mulch = use('Garden | Earth',1.31)
    silver = finish('Anodised caps',(.59,.617,.646),.327,.46)
    green = finish('Fritted spruce',(.029,.1,.086),.206,.44)
    blue = finish('Enamel blue',(.004,.032,.187),.31,.33)
    graphite = finish('Satin iron',(.044,.057,.061),.454,.527)
    glass = [use('Street | Reflected daylight '+str(j)) for j in range(5)]

    def lettering(text,x,y,z,width):
        font = bpy.data.curves.new('ALSC temporary type','FONT')
        font.body = text
        font.align_x = font.align_y = 'CENTER'
        font.space_character = 1.21
        font.extrude = .012
        font.resolution_u = 3
        obj = bpy.data.objects.new(font.name,font)
        col.objects.link(obj)
        try:
            me = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(font)
        size = width/(max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices))
        verts = [(v.co.z*size,v.co.x*size,v.co.y*size) for v in me.vertices]
        me.calc_loop_triangles()
        faces = [tuple(t.vertices) for t in me.loop_triangles if t.area > 1e-10]
        me.clear_geometry()
        me.from_pydata(verts,[],faces)
        me.update()
        me.name = 'ALSC | '+text
        me.materials.append(gm.materials[white])
        obj = bpy.data.objects.new(me.name,me)
        col.objects.link(obj)
        obj.parent = frame
        obj.location = (x,y,z)

    def block(f,x0,x1,y0,y1,z0,z1,k):
        assert x0<x1 and y0<y1 and z0<z1
        f.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),k)

    # Only the stair enclosure reaches the GIS datum. DSM plateau over the
    # projecting metal roof is about 97.5 m. The surveyed wood entry is lower.
    mass,roof,ribs,rafters = Form(),Form(),Form(),Form()
    block(mass,69.37,92.56,-207.292,-198.264,85.12,97.33,recess)
    block(mass,69.37,73.35,-209.02,-207.29,85.12,97.30,cast)
    block(mass,73.35,77.04,-210.303,-207.29,85.12,97.30,cast)
    block(mass,77.04,81.33,-211.245,-207.29,85.12,97.30,cast)
    block(mass,81.33,84.06,-210.64,-207.29,85.12,97.30,cast)
    block(mass,84.06,86.705,-210.136,-207.29,85.12,93.53,recess)
    main_shell = asset('Stepped outer shell',mass,collision=True)
    main_shell['replaces_uid'] = UID
    block(roof,67.95,94.155,-208.857,-196.72,97.31,97.464,graphite)
    block(roof,67.95,84.067,-209.03,-208.85,97.307,97.463,graphite)
    block(roof,73.34,84.062,-210.293,-209.03,97.29,97.462,zinc)
    block(roof,77.027,81.33,-211.248,-210.293,97.287,97.461,zinc)
    block(roof,81.324,84.063,-210.643,-210.293,97.282,97.459,zinc)
    block(roof,84.04,86.985,-210.152,-207.24,93.51,93.618,zinc)
    # Two local DSM high spots. Their curb and coping dimensions are inferred.
    for x,y,w,d,top in [(72.,-204.1,3.61,3.97,98.24),(81.91,-205.34,3.91,5.52,high)]:
        roof.box((x,y,(97.46+top)/2),(w,d,top-97.46),cast)
        roof.box((x,y,top-.047),(w+.087,d+.087,.094),zinc)
    for j in range(87):
        ribs.box((68.091+j*.301,-202.782,97.479),(.026,12.131,.044),zinc)
        ribs.box((68.091+j*.301,-202.782,97.298),(.053,12.131,.05),black)
    for j in range(5):
        y = -207.278+j*2.237
        rafters.box((93.43,y,97.144),(1.676,.158,.292),heart)
        rafters.box((94.259,y,97.144),(.033,.154,.282),cedar)
    for j in range(7):
        x = 84.179+j*1.379
        rafters.box((x,-208.058,97.138),(.157,1.767,.302),heart)
        rafters.box((x,-208.934,97.138),(.151,.042,.298),cedar)
    for j in range(17):
        rafters.box((69.26+j*1.465,-197.45,97.117),(.153,1.578,.337),heart)
    for y in (-208.845,-196.728):
        ribs.box((81.05,y,97.382),(26.242,.066,.185),zinc)
    for x in (67.958,94.15):
        ribs.box((x,-202.783,97.381),(.061,12.173,.187),zinc)
    asset('Standing seam overhang and concrete upstands',roof,collision=True)
    asset('Folded roof deck and flashings',ribs)
    asset('Projecting glulam beam ends',rafters,.005)

    # Three broad bays facing East Mall, with narrow horizontal snap caps.
    # Side return and three upper sections on the lane follow the same datum.
    panes,stops,timber,vents = Form(),Form(),Form(),Form()
    sill = ground(*EAST)+.055
    head = 97.013
    spacing = (head-sill)/16
    counts = dict(panes=0,transom_rows=16)
    for side,start,end,n,z0 in [('east',-207.361,-198.201,3,sill),
                                ('south',86.753,92.65,3,sill+.141),
                                ('south',84.065,86.753,1,93.652),
                                ('north',84.70,92.65,3,sill+.354),
                                ('west',-207.19,-198.223,3,sill+11*spacing)]:
        def face(f,u,d,z,w,t,h,k):
            if side=='east': f.box((EAST[0]+d,u,z),(t,w,h),k)
            if side=='south': f.box((u,-207.361-d,z),(w,t,h),k)
            if side=='north': f.box((u,-198.201+d,z),(w,t,h),k)
            if side=='west': f.box((69.29-d,u,z),(t,w,h),k)
        pitch = (end-start)/n
        for j in range(n+1):
            u = start+j*pitch
            low = sill+4*spacing if side=='east' and abs(u-EAST[1])<.554 else z0
            face(timber,u,-.027,(head+low)/2,.187,.147,head-low,heart)
            face(stops,u,.042,(head+low)/2,.101,.157,head-low+.036,silver)
            face(stops,u,.125,(head+low)/2,.055,.024,head-low+.03,alum)
        for j in range(n):
            u = start+(j+.5)*pitch
            for i in range(16):
                lo,hi = max(z0,sill+i*spacing),sill+(i+1)*spacing
                if hi <= lo+.035: continue
                # Frame the tertiary leaf without passing mullions through it.
                extents = [(u-pitch/2,u+pitch/2)]
                if side=='east' and i<4:
                    a,b = extents[0]
                    extents = [(a,min(b,EAST[1]-.554)),(max(a,EAST[1]+.554),b)]
                for a,b in extents:
                    if b-a<.06: continue
                    k = (green if i<5 and side=='east' else glass[(j+2+(i//7))%5])
                    face(panes,(a+b)/2,-.011,(lo+hi)/2,b-a-.027,.054,hi-lo-.025,k)
                    face(stops,(a+b)/2,.045,lo,b-a,.124,.058,silver)
                    face(stops,(a+b)/2,.047,lo-.034,b-a-.009,.044,.013,black)
                    counts['panes'] += 1
                if (side,j,i) in [('east',2,8),('south',1,6),('north',0,9)]:
                    face(vents,u,.079,lo+spacing*.5,pitch-.13,.077,spacing-.084,zinc)
                    for l in range(5):
                        face(vents,u,.152,lo+.121+l*.108,pitch-.153,.103,.032,alum)
        face(stops,(start+end)/2,.036,head,end-start,.114,.126,zinc)
        if side!='west':
            face(timber,(start+end)/2,-.01,head+.163,end-start,.172,.224,heart)
            face(timber,(start+end)/2,-.034,z0-.317,end-start,.194,.636,cast)
    asset('Garden glass and green lower lights',panes)
    asset('Anodised pressure plates and gaskets',stops)
    asset('Glulam reveals and concrete sill',timber)
    asset('Window louvre openings',vents)

    # Cedar-clad vestibule, slit windows and blind returns. Break the
    # horizontal siding at openings so the silver reveals have real depth.
    boards,trim,core = Form(),Form(),Form()
    main_z = ground(*MAIN)+.024
    def siding(a,b,plane,lo,hi,side,openings=()):
        count = round((hi-lo)/.126)
        pitch = (hi-lo)/count
        for j in range(count):
            z = lo+(j+.5)*pitch
            spans = [(a,b)]
            for l,r,s,t in openings:
                if s-pitch*.5<z<t+pitch*.5:
                    spans = [(u,v) for x0,x1 in spans for u,v in
                             ((x0,min(x1,l)),(max(x0,r),x1)) if v-u>.021]
            for u,v in spans:
                k = rng.choice([cedar,cedar,cedar,dry,heart])
                if side=='east': boards.box((plane,(u+v)/2,z),(.064,v-u,pitch-.006),k)
                if side=='south': boards.box(((u+v)/2,plane,z),(v-u,.064,pitch-.006),k)
                if side=='north': boards.box(((u+v)/2,plane,z),(v-u,.064,pitch-.006),k)
                if side=='west': boards.box((plane,(u+v)/2,z),(.064,v-u,pitch-.006),k)
    siding(-210.14,-207.36,86.908,main_z,93.523,'east',
           [(-210.103,-208.201,main_z,main_z+2.347),(-209.9,-209.16,90.17,92.47)])
    siding(84.054,86.928,-210.177,main_z,93.531,'south',[(84.57,85.2,90.17,92.47)])
    siding(69.3,84.736,-198.207,88.016,97.303,'north')
    siding(-207.28,-198.18,69.334,88.,sill+11*spacing,'west')
    block(core,69.268,84.72,-198.27,-198.15,85.883,88.034,wet)
    block(core,69.264,69.418,-207.31,-198.21,85.883,88.032,wet)
    for x,y,w,d in [(86.789,-209.53,.059,.74),(84.885,-210.15,.63,.057)]:
        trim.box((x,y,91.32),(w,d,2.30),glass[3])
        for sign in (-1,1):
            trim.box((x+sign*w*.5,y+sign*d*.5,91.32),(.106,.105,2.373),silver)
            trim.box((x,y,91.32+sign*1.151),(w+.104,d+.115,.084),silver)
    for x,y in ((86.918,-210.151),(84.04,-210.125),(86.95,-207.353)):
        trim.box((x,y,89.963),(.078,.081,7.131),zinc)
    # Lift and stair walls use recessed tie marks and darker lower pours.
    for a,b,y in [(69.37,73.35,-209.02),(73.35,77.04,-210.303),
                  (77.04,81.33,-211.245),(81.33,84.06,-210.64)]:
        for i in range(5):
            z = 86.21+(i+.5)*2.215
            core.box(((a+b)/2,y-.02,z),(b-a-.014,.059,2.206),wet if not i else cast)
            for j in range(5):
                x = a+(j+.5)*(b-a)/5
                for dz in (-.731,.731):
                    core.stem((x,y-.046,z+dz),(x,y-.053,z+dz),.016,.016,wet,8)
        core.box(((a+b)/2,y-.046,97.34),(b-a+.023,.109,.123),zinc)
    for x in (70.04,76.87,83.9):
        trim.stem((x,-198.101,87.17),(x,-198.101,97.296),.062,.062,zinc,12)
        for j in range(6):
            z = 87.541+j*1.884
            trim.stem((x,-198.101,z),(x,-198.101,z+.061),.073,.073,alum,12)
    asset('Horizontal Western red cedar courses',boards)
    asset('Slit window reveals and rain leaders',trim)
    asset('Board joints and cast stair enclosure',core)

    doors,signs,pulls = Form(),Form(),Form()
    for x,y,z,main in [(*MAIN,main_z,True),(*EAST,sill-.031,False)]:
        doors.box((x-.024,y,z+1.151),(.063,1.012,2.27),glass[1])
        for dy in (-.513,.513):
            doors.box((x+.019,y+dy,z+1.159),(.123,.076,2.318),silver)
        for h,depth in ((.088,.159),(.955,.091),(2.253,.114)):
            doors.box((x+.019,y,z+h),(.136,.972,depth),silver)
        for h in (.796,1.243):
            pulls.stem((x+.072,y-.38,z+h),(x+.181,y-.38,z+h),.014,.014,alum,10)
        pulls.stem((x+.177,y-.38,z+.762),(x+.177,y-.38,z+1.278),.018,.018,alum,12)
        doors.box((x+.067,y,z+.009),(.253,1.126,.038),zinc)
        solid('Entry leaf', (x+.01,y,z+1.175),(.159,1.114,2.35))
        if main:
            doors.box((x,y+.82,z+1.153),(.066,.545,2.303),glass[2])
            doors.box((x+.046,y+1.092,z+1.153),(.091,.063,2.307),silver)
            doors.box((x+.035,y+.811,z+.955),(.108,.565,.089),silver)
            doors.box((x+.15,y+.152,z+2.482),(.107,1.284,.236),graphite)
            lettering('2055',x+.213,y-.131,z+2.483,.541)
            lettering('EAST MALL',x+.212,y+.452,z+2.484,.481)
            doors.box((x+.643,y+.175,z+2.836),(1.267,2.082,.119),blue)
            doors.box((x+1.266,y+.175,z+2.786),(.057,2.104,.181),blue)
            for dy in (-.759,1.108):
                pulls.stem((x+.14,y+dy,z+3.389),(x+1.18,y+dy,z+2.886),.016,.016,zinc)
            for dy in (-.139,.571):
                pulls.box((x+.633,y+dy,z+2.763),(.158,.156,.026),opal)
        else:
            doors.box((x,y,z+2.505),(.051,1.071,.359),glass[1])
            doors.box((x+.051,y,z+2.694),(.129,1.153,.075),silver)
    sign_z = sill+5.5*spacing
    signs.box((92.836,-204.304,sign_z),(.108,6.086,spacing-.012),blue)
    for dz in (-spacing/2,0.,spacing/2):
        signs.box((92.899,-204.304,sign_z+dz),(.036,6.116,.023 if dz==0 else .054),silver)
    lettering('Abdul Ladha',92.908,-205.562,sign_z+.161,2.303)
    lettering('Science Student Centre',92.908,-204.35,sign_z-.161,4.72)
    asset('Main and tertiary door groups',doors,.003)
    asset('Stainless pulls, stays and canopy lights',pulls)
    asset('East Mall identity sign',signs)

    # GIS path 387 rises westward between CHPH and ALSC. Preserve the
    # existing ground. Two flights bridge the excessive crossfall in the TIN.
    stair,rails,aprons,pavers = Form(),Form(),Form(),Form()
    along = -212.336
    width = 1.984
    y0,y1 = along-width/2,along+width/2
    rise,run = .149,.412
    foot = 86.355
    top = foot+8*rise

    def deck(f,xa,xb,ya,yb,sample,k,skirt=.04,sides=(True,True,True,True)):
        pts = [(x,y,sample(x,y)) for x,y in ((xa,ya),(xb,ya),(xb,yb),(xa,yb))]
        faces = [(0,1,2),(0,2,3)]
        for i,show in enumerate(sides):
            if show:
                nxt = (i+1)%4
                faces.append((4+i,4+nxt,nxt,i))
        f.add(pts+[(x,y,z-skirt) for x,y,z in pts],faces,k)

    def apron(a,b,ylo,yhi,cols,rows,level):
        # A continuous triangulated collider supports the separate panel lips.
        for i in range(cols):
            for j in range(rows):
                xa,xb = a+i*(b-a)/cols,a+(i+1)*(b-a)/cols
                ya,yb = ylo+j*(yhi-ylo)/rows,ylo+(j+1)*(yhi-ylo)/rows
                deck(aprons,xa,xb,ya,yb,level,wet,1.02,(j==0,i==cols-1,j==rows-1,i==0))
                deck(pavers,xa+.006,xb-.006,ya+.006,yb-.006,
                     lambda x,y: level(x,y)+.012,rng.choice([walk,walk,cast]),.031)

    flights = ((86.11,foot),(83.718,foot+4*rise))
    for start,z in flights:
        for i in range(4):
            x = start-(i+.5)*run
            h = z+(i+1)*rise
            stair.box((x,along,h-.543),(run,width,1.086),walk)
            stair.box((x+run*.5-.02,along,h+.001),(.045,width-.032,.008),alum)
            for yy in (y0+.125,y1-.125):
                stair.box((x,yy,h+.003),(run-.013,.219,.016),wet)
        slope = atan2(rise,run)
        solid('Flight slope',(start-2*run-.07*sin(slope),along,z+2*rise-.07*cos(slope)),
              (hypot(4*run,4*rise),width,.14),slope)
    apron(83.718,86.11-4*run,y0,y1,1,3,lambda x,y: foot+4*rise)
    west = 83.718-4*run
    def transition(x,y):
        t = (x-79.721)/(west-79.721)
        return max(ground(x,y)+.006, (1.-t)*(ground(79.721,y)+.006)+t*top)
    apron(79.721,west,y0,y1,4,3,transition)
    def approach(x,y):
        t = max(0.,min(1.,(x-87.755)/4.889))
        h = foot + .068*max(0.,min(1.,(y-y1)/2.038))
        return max(ground(x,y)+.006,h*(1.-t)+(ground(92.644,y)+.006)*t)
    apron(86.11,92.644,y0,y1,9,3,approach)
    apron(87.006,92.644,y1,-208.814,8,4,approach)
    apron(86.11,87.006,y1,-210.685,1,1,approach)
    for yy in (y0+.075,along,y1-.075):
        knots = [(86.37,foot),(86.11,foot),(86.11-4*run,foot+4*rise),
                 (83.718,foot+4*rise),(west,top),(west-.261,top)]
        for x,h in knots[1:-1]:
            rails.stem((x,yy,h-.042),(x,yy,h+.974),.023,.023,alum,10)
            rails.stem((x,yy,h-.031),(x,yy,h+.043),.058,.058,zinc,12)
        for (x,h),(xe,he) in zip(knots,knots[1:]):
            for d in (.619,.971):
                rails.stem((x,yy,h+d),(xe,yy,he+d),.024,.024,alum,12)
        for x,h in (knots[0],knots[-1]):
            rails.stem((x,yy,h+.616),(x,yy,h+.977),.024,.024,alum,10)
        solid('Handrail',(84.075,yy,87.425),(4.612,.069,2.251))
    asset('Two exposed concrete flights',stair,.001)
    asset('Rail returns and foot plates',rails)
    asset('Grade transitions and landings',aprons,collision=True)

    # Three surveyed tree beds on East Mall. Leave the two Styrax root
    # locations unchanged. Dress only the exposed apron and existing beds.
    beds = [(94.152,97.555,-208.039,-206.875),(94.145,97.549,-203.366,-201.959),
            (94.159,97.608,-198.815,-197.381)]
    edging,sprigs = Form(),Form()
    tips = [finish('Groundcover '+str(i),v,.682,0.) for i,v in enumerate(
            ((.051,.094,.023),(.092,.126,.034),(.137,.182,.059),(.206,.155,.067)))]
    for a,b,lo,hi in beds:
        deck(edging,a,b,lo,hi,lambda x,y: ground(x,y)+.026,mulch,.094)
        for y in (lo,hi):
            edging.box(((a+b)*.5,y,ground((a+b)/2,y)+.014),(b-a,.053,.082),wet)
        for x in (a,b):
            edging.box((x,(lo+hi)*.5,ground(x,(lo+hi)/2)+.014),(.052,hi-lo,.082),wet)
        for _ in range(151):
            x,y = rng.uniform(a+.073,b-.073),rng.uniform(lo+.11,hi-.11)
            p = Vector((x,y,ground(x,y)+.021))
            for j in range(8):
                r = Matrix.Rotation(rng.random()*2*pi,3,'Z')
                h = rng.uniform(.067,.227)
                verts = [p+r@Vector(q) for q in ((0,-.009,0),(0,.009,0),(.48*h,.019,h*.78),
                                                 (.48*h,-.019,h*.78),(.81*h,0,h*.963))]
                sprigs.add(verts,[(0,1,2,3),(3,2,4)],rng.choices(tips,[7,5,3,1])[0])
    asset('Tree well edging and mulch',edging)
    asset('Underplanting and dry tips',sprigs)
    for a,b,lo,hi,nx,ny in [(92.644,99.665,-213.301,-195.31,10,26),
                             (87.006,92.644,-208.814,-207.376,8,2),
                             (86.82,92.644,-198.163,-195.106,8,4)]:
        for i in range(nx):
            for j in range(ny):
                xa,xb = a+i*(b-a)/nx+.005,a+(i+1)*(b-a)/nx-.005
                ya,yb = lo+j*(hi-lo)/ny+.005,lo+(j+1)*(hi-lo)/ny-.005
                if any(xb>l and xa<r and yb>d and ya<u for l,r,d,u in beds): continue
                if hit((xa+xb)/2,(ya+yb)/2)[1] not in (0,16,17): continue
                deck(pavers,xa,xb,ya,yb,lambda x,y: ground(x,y)+.017,
                     rng.choice([walk,walk,walk,walk,cast]),.044)
    asset('Jointed plaza and entry paving',pavers)

    # Bench slats with cast iron legs flank the planting rectangles in the
    # JDa exterior photo. Keep a clear route to door 139 between them.
    seat,iron,fixtures = Form(),Form(),Form()
    for x,y,sign in [(95.581,-206.49,1),(95.581,-203.741,-1),(95.581,-199.191,-1)]:
        z = ground(x,y)+.014
        for i in range(5):
            seat.box((x,y+sign*(i-2)*.097,z+.441),(1.84,.09,.046),dry if i%3 else heart)
        for j in range(3):
            seat.box((x,y-sign*(.246+j*.017),z+.598+j*.103),(1.841,.051,.092),heart)
        for xx in (x-.773,x+.773):
            for side in (-1,1):
                iron.stem((xx,y+.238*side,z-.056),(xx,y+.153*side,z+.425),.027,.027,graphite)
                iron.box((xx,y+.235*side,z+.018),(.107,.113,.036),graphite)
            iron.stem((xx,y-.174*sign,z+.385),(xx,y-.309*sign,z+.856),.023,.023,graphite)
            iron.box((xx,y,z+.396),(.062,.527,.062),graphite)
            iron.stem((xx,y+.146*sign,z+.429),(xx,y+.146*sign,z+.664),.019,.019,graphite)
            iron.stem((xx,y+.146*sign,z+.664),(xx,y-.256*sign,z+.664),.019,.019,graphite)
        solid('Courtyard bench',(x,y,z+.435),(1.857,.599,.86))
    for x in (89.09,90.07,91.05):
        y = -209.709
        z = approach(x,y)
        outline = [(x,y-.347,z-.061)]
        outline.extend((x,y-.347*cos(i*pi/14),z+.516+.347*sin(i*pi/14)) for i in range(15))
        outline.append((x,y+.347,z-.061))
        for p,q in zip(outline,outline[1:]):
            iron.stem(p,q,.025,.025,alum,10)
        for yy in (y-.347,y+.347):
            iron.stem((x,yy,z),(x,yy,z+.046),.067,.067,zinc,12)
        solid('Cycle arch',(x,y,z+.417),(.09,.755,.913))
    # June 2022 UBC Studios, looking across East Mall. Relative positions
    # of the movable carts and hydrant are photographic estimates.
    bottle = finish('Organics lid',(.011,.19,.045))
    red = finish('Vermilion enamel',(.523,.023,.009))
    yellow = finish('Yellow bonnet',(.881,.477,.012))
    for i,k in enumerate((bottle,graphite,graphite,graphite,blue,blue)):
        x,y = 98.47,-207.95+i*.688
        z = ground(x,y)+.014
        fixtures.box((x,y,z+.563),(.709,.578,.837),blue if k==blue else graphite)
        fixtures.box((x,y,z+1.002),(.787,.621,.091),k)
        fixtures.box((x+.362,y,z+.699),(.019,.235,.214),white)
        fixtures.box((x+.375,y,z+.699),(.015,.193,.119),k)
        for dy in (-.233,.233):
            fixtures.stem((x-.247,y+dy-.047,z+.122),(x-.247,y+dy+.047,z+.122),.122,.122,black,12)
        solid('Sorting cart',(x,y,z+.512),(.756,.597,1.055))
    x,y = 98.376,-209.072
    z = ground(x,y)
    for t,u,r0,r1,k in [(-.067,.09,.19,.19,graphite),(.09,.626,.14,.14,red),
                        (.626,.704,.169,.169,red),(.704,.826,.158,.091,yellow),
                        (.826,.875,.057,.057,yellow)]:
        fixtures.stem((x,y,z+t),(x,y,z+u),r0,r1,k,16)
    for dy in (-1,1):
        fixtures.stem((x,y,z+.441),(x,y+.248*dy,z+.441),.076,.076,red,12)
        fixtures.stem((x,y+.241*dy,z+.441),(x,y+.276*dy,z+.441),.091,.091,yellow,12)
    solid('Hydrant',(x,y,z+.431),(.373,.538,.886))
    asset('Cedar seat boards',seat,.004)
    asset('Cast frames and silver cycle arches',iron)
    asset('Six sorting carts and hydrant',fixtures,.003)

    x,y = 104.425,-216.803
    camera(col,CAMERA,(x,y,ground(x,y)+1.634),(89.493,-205.441,92.067),19.35).parent = frame
    bpy.context.view_layer.update()
    return dict(uid=UID,camera=CAMERA,gis_error_m=round(error,5),highest_m=round(high,4),
                main=(*MAIN,round(main_z,4)),east=(*EAST,round(sill-.031,4)),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),
                units=len(pavers.f)//6,steps=8,benches=3,bike_arch_count=3,**counts)

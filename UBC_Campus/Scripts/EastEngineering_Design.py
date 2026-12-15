"""Wayne and William White Engineering Design Centre, 2345 East Mall.

The GIS shape includes the overhanging roof and screened atrium. Replace
both the extrusion and the inferred curtain wall during scene assembly.
Exterior only. See Documentation/Research/EastEngineering_Design.md.
"""
from math import atan2, ceil, cos, hypot, pi, sin, tau
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm


UID = 'VBL10064'
MODULE = 'DesignMall'
VIEWS = ('DesignFront', 'DesignStair')
SCANS = {
    'EDC | Formwork': ('Architecture/concrete_wall_007_base.jpg', [1.285, 1.238, 1.176]),
    'EDC | Water table': ('Architecture/concrete_wall_007_base.jpg', [.765, .724, .648]),
    'EDC | Broom finish': ('Architecture/concrete_wall_007_base.jpg', [1.12, 1.15, 1.164]),
    'EDC | Cedar': ('Architecture/fine_grained_wood_base.jpg', [2.33, 1.464, .659]),
    'EDC | Silvered cedar': ('Architecture/fine_grained_wood_base.jpg', [1.83, 1.323, .896]),
}


def materials():
    def use(tag, tile=1.):
        key = 'edc_' + tag
        gm.materials[key] = bpy.data.materials[tag]
        gm.meters[key] = tile
        return key

    def coat(name, rgb, roughness, metal):
        key = 'edc_' + name
        gm.basic(key, rgb, roughness, metal, 'EDC | ' + name)
        return key

    for tag, (path, tint) in SCANS.items():
        orig = 'Garden | Cedar' if 'wood_' in path else 'Garden | Coping'
        mat = bpy.data.materials[orig].copy()
        mat.name = tag
        mul = next(n for n in mat.node_tree.nodes if n.type == 'MIX_RGB' and
                   n.blend_type == 'MULTIPLY' and not n.inputs[2].is_linked)
        mul.inputs[2].default_value = (*tint, 1.)
    return dict(
        cast=use('EDC | Formwork', 3.426), wash=use('EDC | Water table', 2.73),
        pave=use('EDC | Broom finish', 3.18), cedar=use('EDC | Cedar', 2.43),
        dry=use('EDC | Silvered cedar', 2.64), gasket=use('Street | Black gasket'),
        glass=tuple(use('Street | Reflected daylight ' + str(i)) for i in range(5)),
        zinc=use('Learners | zinc'), alloy=use('Garden | Aluminium'),
        slate=use('Garden | Slate'), dark=use('IBLC | Shadow'), white=use('IBLC | Porcelain'),
        lamp=use('Barber | Opal'), soil=use('Garden | Earth', .94),
        canopy=use('Arrival | Laminated glass'),
        pearl=coat('Frost silver', (.551, .59, .625), .356, .492),
        fog=coat('Oxidised seam', (.427, .467, .51), .415, .426),
        warm=coat('Anodised clear', (.562, .535, .491), .311, .628),
        enamel=coat('Iron enamel', (.032, .043, .044), .414, .374),
        lichen=coat('Damp joint', (.127, .119, .068), .88, .03),
    )


class Face:
    """Wall metres along its local right, out from the wall, and vertical."""
    def __init__(self, x, y, angle):
        self.origin = Vector((x, y, 0.))
        self.R = Matrix.Rotation(angle, 3, 'Z')

    def point(self, u, d, z):
        return self.origin + self.R @ Vector((u, -d, z))

    def put(self, form, u, d, z, w, t, h, mat):
        form.box(self.point(u, d, z), (w, t, h), mat, self.R)


def build(scene):
    assert scene.unit_settings.scale_length == 1.
    assert (scene['Easting'], scene['Northing']) == (481536, 5457152)
    frame = scene.objects['EPSG 32610 · Garden frame']
    old, = [o for o in scene.objects if o.name.startswith('BLD_EDC_')]
    assert old['uid'] == UID
    transform = frame.matrix_world.inverted() @ old.matrix_world
    vertices = [transform @ v.co for v in old.data.vertices]
    roof = max(v.z for v in vertices)
    survey = [(110.2404,-687.0457), (110.2333,-669.8042), (66.5527,-669.8305),
              (66.5462,-687.2352), (78.7298,-687.2632), (78.7144,-692.9797),
              (101.5155,-694.106), (101.5343,-687.0516)]
    residual = max(min((v.xy - Vector(p)).length for v in vertices) for p in survey)
    assert len(vertices) == 16 and residual < .003 and abs(roof-109.7026) < .002
    # Preserve permit intervals and use the GIS roof datum throughout.
    level, second, third, soffit = [roof-h for h in (14.335, 8.06, 4.385, .575)]
    col = group(scene, '82 | East Mall · Engineering Design Centre', MODULE)
    col['source_uid'] = UID
    col['sources'] = 'UBCV 885732d / EDC. Planning A301–2, A111, A113–4, A105. Derek Lepper, F08.'
    col['survey_height_m'] = 14.34
    rng = random.Random(10064)
    tin = Grade(scene)
    world = frame.matrix_world.copy()
    M = materials()
    cast, wash, gasket = M['cast'], M['wash'], M['gasket']
    alloy, zinc, silver, slate = M['alloy'], M['zinc'], M['pearl'], M['slate']
    glass = M['glass']
    body, trim, metal, glasswork, doors = [Form() for _ in range(5)]
    shade, timber, fittings, lamps, terrace, awning = [Form() for _ in range(6)]
    steps, rails, grounds, street, roofs, plants = [Form() for _ in range(6)]
    portals, flights = {}, []
    counts = dict(glazing_panels=0, cedar_courses=0, paving_panels=0, operable_lights=0)

    def grade(x, y):
        return tin(*(world @ Vector((x, y, 0))).xy)

    def mesh(name, form, bevel=0., solid=False):
        obj = gm.asset(col, 'EDC | ' + name, form, bevel, np.mean(form.v, axis=0))
        obj.parent = frame
        if bevel:
            obj.modifiers[0].segments = 2
        if solid:
            obj['collider'] = 'mesh'
        return obj

    def collider(name, centre, size, rotation=None):
        obj = bpy.data.objects.new('EDC | ' + name, None)
        col.objects.link(obj)
        obj.parent = frame
        obj.location = centre
        obj.empty_display_size = .032
        obj['collider'] = 'box'
        obj['size_m'] = list(size)
        assert min(size) > .001
        if rotation is not None:
            obj.rotation_euler = rotation.to_euler()

    def slab(form, x0, x1, y0, y1, z0, z1, mat):
        assert x1 > x0 and y1 > y0 and z1 > z0
        form.box(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0), mat)

    def bar(form, a, b, radius=.023, mat=zinc, sides=8):
        form.stem(a, b, radius, radius, mat, sides)

    # A111 and A113 show a deep, sheltered work court beneath the roof.
    # Use separate closed volumes for the two building lines and each return.
    slab(body, 68.854, 106.563, -684.204, -671.31, 94.05, second-.22, cast)
    slab(body, 88.222, 106.562, -671.312, -669.817, 94.04, second-.22, cast)
    slab(body, 100.062, 106.561, -687.058, -684.202, 94.03, second-.22, cast)
    slab(body, 73.783, 110.141, -684.273, -671.333, second-.229, soffit+.04, slate)
    slab(body, 78.766, 110.14, -687.018, -684.26, second-.228, soffit+.04, slate)
    slab(body, 101.66, 110.142, -671.342, -669.91, second-.227, soffit+.04, slate)
    # Angled lower glass box, narrowing toward its base. The entry faces east.
    front, back = 100.17176, 78.72621
    def face_y(x, z):
        return -691.047 - .0494*(x-back) - .0879*(z-level)

    verts = [(x,y,z) for z in (94.02, third-.24) for x,y in (
        (back+.047, face_y(back,z)+.058), (front-.047, face_y(front,z)+.058),
        (front-.047,-684.194), (back+.047,-684.194))]
    body.add(verts, [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], M['dark'])
    mesh('Stepped cast podium and upper shell', body, solid=True)['replaces_uid'] = UID

    def glazing(face, start, end, n, heights, vents=(), frame_mat=alloy):
        """Separate pressure plates, sill returns and operable sashes."""
        pitch = (end-start)/n
        for i in range(n):
            u = start+pitch*(i+.5)
            for j,(lo,hi) in enumerate(zip(heights, heights[1:])):
                h, z = hi-lo, (lo+hi)*.5
                tint = rng.choice((glass[0],glass[1],glass[1],glass[2],glass[3]))
                face.put(glasswork,u,.038,z,pitch-.016,.052,h-.014,tint)
                counts['glazing_panels'] += 1
                if (i,j) in vents:
                    counts['operable_lights'] += 1
                    for sign in (-1,1):
                        face.put(trim,u+sign*(pitch/2-.052),.112,z,.073,.079,h-.055,silver)
                        face.put(trim,u,.112,z+sign*(h/2-.056),pitch-.121,.086,.074,silver)
                    face.put(fittings,u,.132,lo+.087,.307,.085,.039,M['warm'])
            face.put(trim,u,.112,heights[0]-.016,pitch,.201,.105,frame_mat)
        for i in range(n+1):
            u = start+i*pitch
            face.put(trim,u,.074,(heights[0]+heights[-1])/2,.055,.147,
                     heights[-1]-heights[0]+.047,frame_mat)
        for h in heights:
            face.put(trim,(start+end)/2,.091,h,end-start,.116,.057,frame_mat)

    def siding(face, width, lo, hi, cutouts=()):
        # Trim each standing seam at the light opening. Windows are set back
        # from the drip edge and have an independent, darker reveal.
        n = round((hi-lo)/.302)
        dz = (hi-lo)/n
        for row in range(n):
            z0 = lo+dz*row
            z1 = z0+dz
            strips = [(0.,width)]
            for a,b,c,d in cutouts:
                if z0 >= d or z1 <= c:
                    continue
                remain = []
                for x,y in strips:
                    if x >= b or y <= a:
                        remain.append((x,y))
                    else:
                        if a-x>.03:
                            remain.append((x,a))
                        if y-b>.03:
                            remain.append((b,y))
                strips = remain
            for a,b in strips:
                strips_n = max(1,ceil((b-a)/4.58))
                pitch = (b-a)/strips_n
                for i in range(strips_n):
                    u = a+pitch*(i+.5)
                    mat = M['fog'] if rng.random()<.043 else silver
                    face.put(metal,u,.061,(z0+z1)/2,pitch-.012,.161,dz-.015,mat)
                    face.put(metal,u,.119,z0+.021,pitch-.014,.073,.028,mat)
        for a,b,c,d in cutouts:
            for u in (a,b):
                face.put(trim,u,.086,(c+d)/2,.069,.219,d-c+.12,zinc)
            for z in (c,d):
                face.put(trim,(a+b)/2,.072,z,b-a+.068,.291,.077,zinc)

    # East Mall curtain wall. Twin vent lights and the asymmetric end light
    # follow the built facade, including the smaller recessed podium glazing.
    east = Face(110.143,-687.011,pi/2)
    vents = (0,1,4,5,8,9,11)
    glazing(east,0.,17.11,12,[second-.105,second+1.,second+1.92,third-.04,
                               third+1.,third+1.92,soffit-.032],
            {(i,j) for i in vents for j in (1,4)})
    base_east = Face(106.563,-684.20,pi/2)
    glazing(base_east,.362,14.133,10,[96.655,97.52,98.31,99.42,100.181,100.807],
            {(i,j) for i in (1,2,5,6,9) for j in (0,3)})
    for y in (-670.122,-671.351,-676.216,-679.286,-684.121,-686.91):
        slab(terrace,106.45,110.08,y-.132,y+.132,second-.671,second-.21,cast)

    north = Face(101.66,-671.333,pi)
    north_open = [(1.438,24.332,z+1.023,z+2.507) for z in (second,third)]
    siding(north,27.91,second-.17,soffit,north_open)
    for a,b,c,d in north_open:
        glazing(north,a,b,15,[c,c+.692,d],{(i,0) for i in range(1,15,2)})
    siding(Face(110.14,-669.91,pi),8.48,second-.184,soffit)
    siding(Face(101.66,-669.91,-pi/2),1.423,second-.182,soffit)
    glazing(Face(88.22,-671.31,pi),.382,18.89,12,[96.018,96.765,97.398,99.031],
            {(i,0) for i in (0,3,6,9)})

    west = Face(73.783,-671.333,-pi/2)
    side_open = [(a,a+2.037,z+1.013,z+2.494) for a in (1.812,5.34,8.765)
                 for z in (second,third)]
    siding(west,12.935,second-.156,soffit,side_open)
    for a,b,c,d in side_open:
        glazing(west,a,b,2,[c,c+.746,d],{(0,0),(1,0)})
    south = Face(78.766,-687.018,0.)
    siding(south,31.411,second-.171,soffit,[(2.763,19.536,third+1.075,third+2.512)])
    glazing(south,2.763,19.536,11,[third+1.075,third+1.816,third+2.512],
            {(i,0) for i in range(1,11,2)})
    south.put(trim,11.16,.388,third+2.599,17.051,.966,.086,alloy)
    for i in range(6):
        south.put(trim,11.16,.196+.129*i,third+2.665,17.04,.068,.058,silver)
    siding(Face(73.783,-684.273,0.),4.983,second-.17,soffit,
           [(2.027,3.614,z+1.03,z+2.48) for z in (second,third)])
    for z in (second,third):
        glazing(Face(73.783,-684.273,0.),2.027,3.614,1,[z+1.03,z+1.76,z+2.48],{(0,0)})
    siding(Face(78.766,-684.273,-pi/2),2.745,third-.024,soffit,
           [(1.,2.09,third-.024,third+2.339)])
    glazing(Face(68.854,-684.204,0.),.442,8.88,6,[96.069,96.821,97.466,99.037],
            {(1,0),(4,0)})

    # The atrium glazing leans toward Engineering Lane. Transform the frame
    # and divisions together so both lower and upper returns meet the skin.
    shear = Matrix(((1.,0.,0.),(-.0494,1.,-.0879),(0.,0.,1.)))
    def atrium(form, x, d, z, w, t, h, mat):
        form.box((x,face_y(x,z)-d,z),(w,t,h),mat,shear)

    pitch = (front-back)/18.
    for i in range(18):
        x = back+(i+.5)*pitch
        levels = [95.897,96.919,98.005,second-.095,third-.243]
        for j,(lo,hi) in enumerate(zip(levels,levels[1:])):
            atrium(glasswork,x,.013,(lo+hi)*.5,pitch-.018,.046,hi-lo-.014,
                   rng.choice((glass[0],glass[1],glass[1],glass[2])))
            counts['glazing_panels'] += 1
            if j == 0 and i%4 in (0,1):
                for sign in (-1,1):
                    atrium(trim,x+sign*(pitch/2-.058),.088,(lo+hi)/2,.074,.094,hi-lo-.075,silver)
                    atrium(trim,x,.088,(lo+hi)/2+sign*((hi-lo)/2-.055),pitch-.1,.098,.072,silver)
                counts['operable_lights'] += 1
    for i in range(19):
        x = back+i*pitch
        atrium(trim,x,.071,(95.88+third-.24)/2,.063,.172,third-.24-95.88,alloy)
        if i%2 == 0:
            atrium(trim,x,.108,(95.88+third-.24)/2,.112,.154,third-.24-95.88,M['warm'])
    for z in levels:
        atrium(trim,(front+back)/2,.09,z,front-back,.138,.072,alloy)
    atrium(terrace,(front+back)/2,.019,95.23,front-back,.268,1.334,cast)

    # Close the splayed returns with an additional trapezoidal light apiece.
    for x,angle,sign,south_y,north_y in ((front,pi/2,1,-692.16,-687.059),
                                        (back,-pi/2,-1,-691.081,-684.201)):
        side = Face(x,south_y if sign>0 else north_y,angle)
        glazing(side,0.,north_y-south_y,6,[95.205,97.92,second-.131,third-.243])
        pts = [(x+.038*sign,y,z) for y,z in (
            (south_y,96.053),(south_y,third-.247),(face_y(x,third-.247),third-.247))]
        glasswork.add(pts,[(0,1,2) if sign>0 else (0,2,1)],glass[1])
        bar(trim,pts[0],pts[2],.056,silver)

    # A projecting cedar brise-soleil, weathered blind ends and underside.
    front_slope = atan2(-.0494,1.)
    angle = Matrix.Rotation(front_slope,3,'Z')
    for i in range(15):
        h = second+.038+i*.219
        for j in range(6):
            x = 76.425+(j+.5)*4.258
            y = face_y(x,third)-.726-.025*(14-i)
            shade.box((x,y,h),(4.253,.078,.113),M['dry' if (j+i)%7==0 else 'cedar'],angle)
        counts['cedar_courses'] += 1
    for j in range(13):
        x = 76.425+j*2.129
        y = face_y(x,third)-.654
        bar(fittings,(x,y-.34,second-.042),(x,y,third-.341),.028,zinc)
        for dz in (.123,1.568,2.997):
            bar(fittings,(x,y-.34+.10*dz,second+dz),(x+.024,y+1.291,third-.295),.017,zinc)
    # Flat top cap with a sloping plan edge, plus the lower soffit boards.
    x0,x1 = 78.204,100.886
    canopy_verts = [(x,y,z) for z in (third-.247,third+.043)
                    for x,y in ((x0,face_y(x0,third)-1.314),(x1,face_y(x1,third)-1.314),
                                (x1,-687.112),(x0,-687.112))]
    roofs.add(canopy_verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                            (2,3,7,6),(3,0,4,7)],silver)
    for i in range(121):
        x = x0+(x1-x0)*(i+.5)/121
        y = face_y(x,third)-.649
        timber.box((x,y,third-.265),(.181,1.262,.053),M['cedar' if i%9 else 'dry'])
    mesh('Cedar screening and butt joints',shade,.004)
    mesh('Underside of atrium eaves',timber)

    # Roof deck, cast return beams, flashing and two set-back screened AHUs.
    slab(roofs,66.55,110.23,-687.126,-669.815,soffit,roof-.054,cast)
    slab(roofs,66.685,110.095,-686.995,-669.945,roof-.054,roof-.032,slate)
    for y in (-687.098,-669.861):
        roofs.box((88.39,y,roof-.191),(43.75,.143,.397),silver)
    for x in (66.576,110.213):
        roofs.box((x,-678.471,roof-.191),(.164,17.435,.397),silver)
    for x,y,w,d,h in ((81.906,-677.121,8.61,4.216,2.076),(102.155,-677.56,4.837,3.936,1.709)):
        roofs.box((x,y,roof+h/2-.074),(w,d,h),M['fog'])
        roofs.box((x,y,roof+h-.044),(w+.148,d+.148,.082),silver)
        for sign in (-1,1):
            for j in range(11):
                roofs.box((x,y+sign*(d*.5+.037),roof+.262+j*.113),(w-.304,.098,.062),zinc)
    for i in range(3):
        bar(roofs,(90.433+.492*i,-682.733,roof-.096),(90.433+.492*i,-682.733,roof+.87+.14*i),.123,alloy,14)
    mesh('Roof and mechanical screens',roofs)

    # Actual exterior doors only. Internal GIS events are left unresolved.
    def entry(tag, x, y, z, angle, n, width, transom=True):
        face = Face(x,y,angle)
        portals[tag] = [round(f,4) for f in (x,y,z)]
        top = 2.294
        for i in range(n):
            u = (i-(n-1)*.5)*width
            face.put(doors,u,.094,z+top/2,width-.012,.096,top,glass[0])
            for s in (-1,1):
                face.put(doors,u+s*(width/2-.059),.152,z+top/2,.11,.125,top,M['warm'])
                face.put(doors,u,.144,z+top/2+s*(top/2-.077),width-.174,.126,.154,alloy)
            face.put(doors,u,.179,z+1.077,width-.168,.082,.042,zinc)
            v = u+(.338 if i==0 else -.338)
            for h in (.864,1.324):
                bar(fittings,face.point(v,.192,z+h),face.point(v,.307,z+h),.016,alloy)
            bar(fittings,face.point(v,.308,z+.823),face.point(v,.308,z+1.374),.021,alloy,12)
            if transom:
                face.put(doors,u,.155,z+2.576,width-.03,.122,.498,glass[1])
        face.put(doors,0,.149,z+top+.017,width*n+.186,.162,.067,silver)
        face.put(doors,0,.156,z+.016,width*n+.134,.279,.029,zinc)
        face.put(fittings,n*width*.5+.227,.159,z+1.116,.118,.104,.279,M['enamel'])
        face.put(fittings,n*width*.5+.227,.217,z+1.163,.093,.035,.083,silver)

    zmain = grade(front+.267,-688.44085)+.024
    zside = grade(back-.267,-688.57758)+.027
    entry('main',front,-688.44085,zmain,pi/2,2,1.016)
    entry('west',back,-688.57758,zside,-pi/2,1,1.054)
    entry('north',94.661,-669.814,grade(94.661,-669.532)+.027,pi,1,.99)
    entry('north service',97.389,-669.814,grade(97.389,-669.532)+.027,pi,1,1.008,False)
    entry('workshop',68.838,-680.39144,grade(68.591,-680.39144)+.019,-pi/2,1,1.051)
    entry('deck',73.75,-675.12735,second+.018,-pi/2,1,1.058,False)
    entry('upper',78.746,-685.82,third+.016,-pi/2,1,1.059,False)
    loading = Face(68.85,-677.659,-pi/2)
    zload = grade(68.5,-677.659)+.035
    glazing(loading,-1.362,1.362,2,[zload+.418*i for i in range(8)])
    for y in (-679.158,-676.151):
        trim.box((68.805,y,zload+1.524),(.225,.176,3.284),alloy)
    slab(trim,68.597,68.853,-679.196,-676.115,zload+2.981,zload+3.132,zinc)
    # Entrance transom lettering facing East Mall, converted to exportable mesh.
    for label,y,width in [('2345',-688.949,.554),('East Mall',-687.931,.599)]:
        font = bpy.data.curves.new('EDC entry','FONT')
        font.body = label
        font.align_x = font.align_y = 'CENTER'
        font.resolution_u = 3
        font.extrude = .011
        tmp = bpy.data.objects.new('EDC entry',font)
        col.objects.link(tmp)
        try:
            data = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(tmp,do_unlink=True)
            bpy.data.curves.remove(font)
        factor = width/(max(v.co.x for v in data.vertices)-min(v.co.x for v in data.vertices))
        data.calc_loop_triangles()
        pts = [(front+.233+v.co.z*factor,y+v.co.x*factor,zmain+2.58+v.co.y*factor) for v in data.vertices]
        fittings.add(pts,[tuple(f.vertices) for f in data.loop_triangles if f.area>1.e-9],M['white'])
        bpy.data.meshes.remove(data)
    mesh('Thresholds and exterior doors',doors,solid=True)
    mesh('Insulated glass and vent panes',glasswork)

    # Low east approach. Keep glass as its own object for Godot transparency.
    for j in range(8):
        x = 100.38+j*1.314
        trim.box((x,-688.487,zmain+3.008),(.118,3.126,.171),zinc)
        trim.box((x,-689.81,zmain+2.952),(.142,.272,.201),alloy)
        if j<7:
            awning.box((x+.657,-688.48,zmain+3.121),(1.304,2.986,.048),M['canopy'])
    trim.box((104.981,-689.993,zmain+3.104),(9.419,.083,.124),alloy)
    for x in (100.734,103.013,105.572):
        lamps.box((x,-687.113,zmain+2.39),(.13,.121,.092),zinc)
        lamps.box((x,-687.151,zmain+2.334),(.107,.082,.034),M['lamp'])
    mesh('Laminated entry canopy',awning)
    # Wall panel joints, form-tie holes and selective rain staining.
    for face,length in ((Face(100.172,-687.058,0.),6.389),
                        (Face(68.854,-671.314,-pi/2),12.84),
                        (Face(68.854,-684.204,0.),9.831),
                        (Face(106.559,-669.817,pi),18.292)):
        for j in range(ceil(length/2.39)):
            u = j*2.39
            face.put(terrace,u,.006,98.138,.013,.014,6.393,wash)
            for i in range(5):
                z = 95.603+i*1.174
                if u+.375<length:
                    bar(terrace,face.point(u+.375,-.01,z),face.point(u+.375,.009,z),.024,wash)
                if rng.random()<.29:
                    h = rng.uniform(.096,.487)
                    face.put(terrace,u+.019,.011,z-h/2,.026,.009,h,wash)
        for z in (96.078,98.42,100.76):
            face.put(terrace,length/2,.003,z,length,.016,.012,wash)
    mesh('Standing seams and drip hems',metal)
    mesh('Mullions, operable windows and canopy beams',trim)

    # Courtyard stair. The landing spans the loading shutter, with space
    # beneath the floating treads. Sloping collision boxes share endpoints
    # with the landings, independent of the grated tread and rail meshes.
    def guard(a, b, height=1.08, solid=True):
        p, q = Vector(a), Vector(b)
        along = q-p
        length = along.xy.length
        angle = atan2(along.y,along.x)
        tilt = atan2(-along.z,length)
        R = Matrix.Rotation(angle,3,'Z') @ Matrix.Rotation(tilt,3,'Y')
        for h,r in ((height,.023),(.105,.014)):
            centre = (p+q)*.5+Vector((0.,0.,h))
            rails.box(centre,(along.length+.04,r*2,r*1.68),alloy,R)
        n = ceil(length/1.42)
        for j in range(n+1):
            c = p.lerp(q,j/n)
            rails.box(c+Vector((0,0,height*.5)),(.04,.042,height+.078),zinc)
            if j == n:
                continue
            count = ceil(length/n/.119)
            for k in range(1,count):
                c = p.lerp(q,(j+k/count)/n)
                rails.box(c+Vector((0.,0.,height*.5+.047)),(.014,.016,height-.081),alloy)
        if solid:
            collider('Guard', (p+q)*.5+Vector((0,0,height*.47)),
                     (along.length+.067,.063,height+.057),R)

    def landing(a,b,c,d,z,h=.195):
        slab(terrace,a,b,c,d,z-h,z,cast)
        collider('Landing',((a+b)/2,(c+d)/2,z-h/2),(b-a,d-c,h))
        for x in (a+.04,b-.04):
            terrace.box((x,(c+d)/2,z-.039),(.108,d-c+.037,.089),zinc)

    def flight(x, start, end, low, high, n):
        width, depth = 1.34, .117
        span, rise, run = start-end, (high-low)/n, (start-end)/n
        slope = atan2(high-low,span)
        R = Matrix.Rotation(-slope,3,'X')
        length = hypot(span,high-low)
        mid = Vector((x,(start+end)/2,(low+high)/2))
        collider('Flight',mid+R @ Vector((0.,0.,-depth/2)),(width,length,depth),R)
        for j in range(n):
            y, z = start-(j+.5)*run, low+(j+1)*rise
            steps.box((x,y,z-.033),(width,run-.013,.066),zinc)
            steps.box((x,y+run*.5-.029,z-.014),(width-.058,.04,.036),alloy)
            for i in range(4):
                steps.box((x,y+(i-1.5)*run*.166,z+.002),(width-.112,.013,.006),slate)
        for sign in (-1,1):
            sx = x+sign*width*.49
            steps.box((sx,mid.y,mid.z-.045),(.072,length+.025,.236),alloy,R)
            steps.box((sx,mid.y,mid.z-.091),(.085,length+.023,.082),M['fog'],R)
            guard((sx,start,low),(sx,end,high))
        flights.append(dict(treads=n,x=x,north=start,south=end,
                            lower=round(low,4),upper=round(high,4)))

    bottom = grade(67.93,-670.471)+.009
    middle = bottom+3.052
    flight(67.93,-670.471,-675.911,bottom,middle,18)
    landing(67.217,68.646,-679.072,-675.911,middle,.121)
    flight(67.93,-679.072,-685.342,middle,second,21)
    for x in (67.273,68.587):
        guard((x,-675.911,middle),(x,-679.072,middle))
    landing(67.216,78.728,-687.058,-685.342,second)
    landing(68.714,73.751,-685.342,-670.996,second)
    landing(73.751,78.728,-685.342,-684.242,second)
    guard((67.273,-685.342,second),(67.273,-687.014,second))
    guard((67.273,-687.014,second),(78.692,-687.014,second))
    guard((68.779,-685.342,second),(68.779,-671.046,second))
    guard((68.779,-671.046,second),(73.714,-671.046,second))
    flight(72.472,-676.724,-683.211,second,third,21)
    landing(71.788,73.746,-684.24,-683.211,third)
    landing(71.788,78.728,-687.052,-684.24,third)
    guard((71.832,-683.211,third),(71.832,-687.007,third))
    guard((71.832,-687.007,third),(78.694,-687.007,third))
    for y in (-671.434,-676.252,-679.261,-684.081):
        slab(terrace,69.567,70.039,y-.238,y+.238,second,soffit+.006,cast)
        collider('Upper column',(69.803,y,(second+soffit)/2),(.472,.476,soffit-second))
        slab(terrace,66.732,73.821,y-.147,y+.147,soffit-.461,soffit,cast)
    for x in (67.915,71.344):
        bar(fittings,(x,-686.86,soffit-.037),(x,-670.025,soffit-.037),.016,zinc)
        for j in range(5):
            y = -672.011-3.157*j
            bar(lamps,(x,y,soffit-.262),(x,y,soffit-.018),.068,silver,12)
            bar(lamps,(x,y,soffit-.281),(x,y,soffit-.257),.052,M['lamp'],12)
    mesh('Galvanized open stairs and tread nosings',steps)

    # Photographed bench and planted edges, with dimensions taken from the
    # local terrain instead of extending the permit's level sidewalk.
    def bench(x,y,length,angle):
        R = Matrix.Rotation(angle,3,'Z')
        base = Vector((x,y,grade(x,y)))
        street.box(base+Vector((0,0,.129)),(length,.476,.548),cast,R)
        collider('Concrete seat',base+Vector((0,0,.162)),(length,.51,.631),R)
        for j in range(6):
            t = rng.choice((M['dry'],M['cedar'],M['cedar']))
            street.box(base+R @ Vector((0.,(j-2.5)*.087,.439)),(length+.042,.079,.073),t,R)
            for sign in (-1,1):
                pt = base+R @ Vector(((length*.5-.119)*sign,(j-2.5)*.087,.475))
                bar(fittings,pt,pt+Vector((0,0,.003)),.008,alloy)
    bench(104.199,-692.016,4.335,0.)
    bench(107.273,-681.586,3.089,pi/2)
    bench(107.271,-673.884,2.917,pi/2)
    # Drape top faces at fine intervals. Use the continuous terrain physics
    # surface below the 16 mm finish rather than colliding with saw cuts.
    def paving(x0,x1,y0,y1,n,m):
        for i in range(n):
            for j in range(m):
                x = x0+(x1-x0)*i/n+.005
                y = y0+(y1-y0)*j/m+.005
                dx,dy = (x1-x0)/n-.01,(y1-y0)/m-.01
                mat = M['pave'] if rng.random()>.126 else cast
                p = [(a,b,grade(a,b)+.016) for a in np.linspace(x,x+dx,4)
                     for b in np.linspace(y,y+dy,4)]
                faces = [(k,k+4,k+5,k+1) for k in (0,1,2,4,5,6,8,9,10)]
                grounds.add(p,faces,mat)
                counts['paving_panels'] += 1
    paving(100.173,111.854,-692.721,-687.075,10,5)
    paving(106.58,110.166,-687.075,-670.042,3,14)
    paving(111.854,114.197,-691.81,-687.075,2,4)
    paving(111.854,114.197,-687.075,-669.982,2,14)
    paving(67.256,78.726,-689.481,-684.211,10,5)
    paving(62.026,66.083,-694.911,-670.174,4,20)
    paving(66.083,68.858,-679.071,-676.19,3,3)
    for x,y in ((106.271,-690.879),(64.437,-689.063)):
        z = grade(x,y)
        bar(street,(x,y,z-.042),(x,y,z+.025),.201,zinc,24)
        for j in range(-4,5):
            street.box((x,y+.035*j,z+.027),(.336-.009*j*j,.012,.005),gasket)
    # West-side concrete change of level and short handrails. Raise the top
    # only where the terrain drops below it. Both ends meet the old TIN.
    s0,s1 = -689.435,-691.186
    ybase = grade(68.798,s0)+.025
    ytop = grade(68.798,s1)+.063
    for j in range(3):
        y = s0+(s1-s0)*(j+.5)/3
        z = ybase+(ytop-ybase)*(j+1)/3
        street.box((68.798,y,z-.189),(2.844,(s0-s1)/3+.002,.378),cast)
    R = Matrix.Rotation(-atan2(ytop-ybase,s0-s1),3,'X')
    mid = Vector((68.798,(s0+s1)/2,(ybase+ytop)/2))
    collider('Court ramp',mid+R @ Vector((0,0,-.064)),(2.844,hypot(s0-s1,ytop-ybase),.128),R)
    for x in (67.401,70.192):
        for y,z in ((s0,ybase),(s1,ytop)):
            bar(rails,(x,y,z-.086),(x,y,z+.863),.024,alloy)
        bar(rails,(x,s0,ybase+.863),(x,s1,ytop+.863),.025,alloy)
        collider('Court rail',(x,mid.y,mid.z+.398),(.064,1.839,.949),R)
    # West court rail along the lower glass curb.
    guard((78.56,-692.406,grade(78.56,-692.406)),
          (89.24,-692.943,grade(89.24,-692.943)),.934)
    mesh('Exterior balconies and cast features',terrace)
    mesh('Approach joints and slab panels',grounds)
    mesh('Courtyard balustrades and rails',rails)
    mesh('Lamp shells, lenses and downlights',lamps)
    mesh('Bench slats, steps and drain covers',street)
    mesh('Hardware, address letters and sunscreen rigging',fittings)

    # GIS beds 11971, 11972, 1911, 1959 and 1962. Leave the three tree
    # pits and all original survey trees in place. Patina exports as RGB.
    foliage, faces, colours = [], [], []
    def leaves(p, count, length, base):
        for _ in range(count):
            angle = rng.uniform(0.,tau)
            d = Vector((cos(angle),sin(angle),rng.uniform(-.38,1.4)))*length
            q = Vector((-d.y,d.x,.029))*.286
            start = p+d*rng.uniform(.01,.91)
            mid = start+d*.61+Vector((0,0,.026))
            k = len(foliage)
            foliage.extend((start,mid-q,start+d,mid+q))
            faces.extend(((k,k+1,k+2),(k,k+2,k+3)))
            tint = np.array(base)*rng.uniform(.69,1.37)
            colours.extend((tint*.389,tint*.861,tint*1.183,tint*.902))

    for x0,x1,y0,y1 in ((66.14,67.222,-684.63,-679.152),(66.14,67.222,-676.16,-670.82),
                        (70.51,78.649,-692.185,-689.565),(110.31,111.487,-679.012,-675.643),
                        (114.51,116.95,-690.302,-679.01)):
        points = [(x,y,grade(x,y)+.017) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        plants.add(points,[(0,1,2),(0,2,3)],M['soil'])
        for i in range(int((x1-x0)*(y1-y0)*8)):
            x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
            z = grade(x,y)
            h = rng.uniform(.151,.604)
            bar(plants,(x,y,z-.027),(x,y,z+h),.007,M['lichen'],5)
            leaves(Vector((x,y,z+h)),11,rng.uniform(.092,.198),
                   rng.choice(((.053,.109,.026),(.133,.179,.033),(.087,.157,.051))))
    for y0 in (-684.36,-675.84):
        for j in range(10):
            y = y0+.521*j
            z = grade(66.671,y)
            start = Vector((66.677,y,z-.025))
            bar(plants,start,(66.677,y,soffit),.007,zinc,5)
            for k in range(rng.randrange(24,74)):
                q = Vector((66.657+.082*sin(k*.91),y+.106*cos(k*.737),z+(k+1)*.187))
                bar(plants,start,q,.011,M['lichen'],5)
                leaves(q,5,.118,(.052,.107,.023))
                start = q
    mesh('Vine cables and planting beds',plants)
    plant = _mesh(col,frame,'EDC leaves',np.asarray(foliage),np.asarray(faces,'i'),
                  'Wells | Summer foliage',{'Patina':np.asarray(colours)})
    plant.name = plant.data.name = 'EDC | Courtyard vines and low planting'

    for name,x,y,target,lens in (
        (VIEWS[0],113.13,-699.43,(97.68,-688.79,99.974),19.55),
        (VIEWS[1],59.732,-699.68,(74.973,-683.994,100.416),21.18)):
        camera(col,name,(x,y,grade(x,y)+1.64),target,lens).parent = frame
    return dict(uid=UID,cameras=list(VIEWS),doors=portals,flights=flights,
                roof_m=round(roof,4),roof_corner_residual_m=round(residual,5),
                colliders=sum('collider' in o for o in col.objects),**counts)

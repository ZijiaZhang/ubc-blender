"""Rec North, 6140 Student Union Boulevard. Exterior only.

The 2025 GIS plan defines the roof envelope. Lower volumes follow SHAPE's
2022 permit drawings and make the through route between them walkable.
Sources and height reconciliations in Research/RecreationStudies_RecNorth.md.
"""
from math import atan2, ceil, cos, hypot, sin, pi
import random

import bpy
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form


MODULE = 'RecNorthMall'
VIEWS = ('RecNorthWest', 'RecNorthEntry')
UID = 'VBL10441'
SCANS = {
    'Rec North | Board cast': ('Architecture/concrete_wall_008_base.jpg', [1.16, 1.18, 1.24]),
    'Rec North | Broom finish': ('Architecture/concrete_wall_007_base.jpg', [1.42, 1.39, 1.34]),
    'Rec North | Runoff': ('Architecture/concrete_wall_007_base.jpg', [.60, .60, .57]),
    'Rec North | Membrane': ('Architecture/concrete_wall_007_base.jpg', [1.87, 1.86, 1.85]),
}

# Garden frame metres. The first four GIS pins face the straight north and
# south walls, the last two lie at the southwest entrance and return.
PINS = ((216.148,-37.012), (262.574,-68.850), (289.208,-28.373),
        (252.917,-68.879), (213.886,-66.576), (209.420,-69.488))
WALK_PROFILE = ((24.6,86.196), (29.7,86.171), (33.,86.007), (38.,85.744),
                (42.,85.950), (48.,86.126), (65.,87.313), (71.6,87.699),
                (73.0,87.684), (76.8,87.655))


def _profile(t):
    for (a, za), (b, zb) in zip(WALK_PROFILE, WALK_PROFILE[1:]):
        if t <= b:
            return za + (zb-za)*(t-a)/(b-a)
    return WALK_PROFILE[-1][1]


class Run:
    """A counterclockwise plan edge, with positive d outside."""
    def __init__(self, a, b):
        dx, dy = b[0]-a[0], b[1]-a[1]
        self.length = hypot(dx, dy)
        self.o = Vector((*a,0.))
        self.r = Matrix.Rotation(atan2(-dx,dy), 3, 'Z')

    def p(self, d, u, z):
        return self.o + self.r @ Vector((d,u,z))

    def box(self, f, d, u, z, depth, width, height, k):
        assert min(depth, width, height) > .0001
        f.box(self.p(d,u,z), (depth,width,height), k, self.r)

    def panel(self, f, u0, u1, z0, z1, z2, d, mat):
        assert u1 > u0 and min(z1,z2) > z0
        f.add([self.p(d,u,z) for u,z in ((u0,z0),(u1,z0),(u1,z2),(u0,z1))],
              [(0,1,2,3)], mat)

    def interval(self, u0, u1):
        return Run(tuple(self.p(0,u0,0).xy),tuple(self.p(0,u1,0).xy))


def _materials():
    def existing(label):
        key = 'Rec/' + label
        gm.materials[key] = bpy.data.materials[label]
        gm.meters[key] = 1.
        return key

    for label, (file, tint) in SCANS.items():
        mat = bpy.data.materials['Garden | Cast' if '008' in file else 'Garden | Coping'].copy()
        mat.name = label
        mix = next(n for n in mat.node_tree.nodes if n.type == 'MIX_RGB'
                   and n.blend_type == 'MULTIPLY' and not n.inputs[2].is_linked)
        mix.inputs[2].default_value = (*tint, 1.)
        mat.diffuse_color = (*[v*.21 for v in tint], 1.)
        key = 'Rec/' + label.split(' | ')[1]
        gm.materials[key] = mat
        gm.meters[key] = 3.43
    for key, color, rough, metal in [
            ('Seam', (.008,.010,.013), .47,.25),
            ('Graphite', (.026,.032,.038), .40,.55),
            ('Oxide', (.036,.044,.051), .38,.49),
            ('Zinc', (.052,.061,.071), .31,.67),
            ('Soffit', (.093,.099,.11), .34,.49),
            ('Ceramic', (.55,.556,.542), .39,.21),
            ('Handrail', (.235,.239,.215), .39,.72),
            ('Frit', (.111,.142,.15), .201,.31),
            ('Rubber', (.039,.04,.036), .83,.0),
            ('Amber', (.887,.72,.428), .23,.15),
            ('Service blue', (.009,.068,.219), .27,.29),
            ('Fescue', (.119,.177,.024), .71,.0),
            ('Sedge', (.069,.117,.023), .74,.0)]:
        gm.basic('Rec/'+key,color,rough,metal,'Rec North | '+key)
    return [existing('Street | Reflected daylight '+str(i)) for i in range(5)]


def build(scene):
    assert scene.unit_settings.scale_length == 1.
    assert (scene['Easting'], scene['Northing']) == (481536, 5457152)
    src, = [o for o in scene.objects if o.name.startswith('BLD_RCN_')]
    assert src['uid'] == UID and 'RCN | Campus envelope' in scene.objects
    col = group(scene,'98 | Student Union · Recreation Centre North',MODULE)
    col['sources'] = 'UBCV VBL10441, SHAPE DP A2.00 A2.01 A2.02 A2.04 A3.00 A3.01, UBC Properties Trust exterior photographs'
    frame = scene.objects['EPSG 32610 · Garden frame']
    M = frame.matrix_world.copy()
    W = M.inverted() @ src.matrix_world
    points = [W @ v.co for v in src.data.vertices]
    peak = max(v.z for v in points)
    assert len(points) == 12 and abs(peak-105.4569) < .002
    plan = [(191.671,-71.7945), (261.1133,-72.7574), (295.9686,-57.3755),
            (295.9955,-25.9406), (219.2045,-25.1385), (191.7811,-37.7174)]
    corners = [min(points, key=lambda v: (v.xy-Vector(q)).length) for q in plan]
    assert max((v.xy-Vector(q)).length for v,q in zip(corners,plan)) < .002
    plan = [tuple(v.xy) for v in corners]
    tin = Grade(scene)
    rng = random.Random(10441)
    glass = _materials()
    stone, walk, stain, felt = ['Rec/'+x for x in ('Board cast','Broom finish','Runoff','Membrane')]
    seam, graphite, oxide, zinc, soffit, white, rail, frit, mat, amber, grass, sedge = [
        'Rec/'+x for x in ('Seam','Graphite','Oxide','Zinc','Soffit','Ceramic','Handrail',
                           'Frit','Rubber','Amber','Fescue','Sedge')]
    stats = dict(uid=UID, roof_peak_m=round(peak,4), door_fits={}, panels=0, ribs=0, panes=0,
                 bike_stands=0, controller_legs=[], max_deck_fill_m=0.)
    skin, joint, caps, panes, frames, doors = (Form() for _ in range(6))
    roofs, steps, site, deck, details, planting = (Form() for _ in range(6))

    def ground(x,y):
        return tin(*(M @ Vector((x,y,0))).xy)

    def put(f, title, bevel=0., collider=False):
        obj = gm.asset(col, 'RCN | '+title, f, bevel, (235., -50., 88.))
        obj.parent = frame
        if bevel:
            obj.modifiers[0].segments = 1
        if collider:
            obj['collider'] = 'mesh'
        return obj

    def solid(label, center, size, rot=None):
        assert min(size) > 0.
        o = bpy.data.objects.new('RCN | '+label, None)
        col.objects.link(o)
        o.parent = frame
        o.location = center
        if rot is not None:
            o.rotation_euler = rot.to_euler()
        o.empty_display_size = .032
        o['collider'] = 'box'
        o['size_m'] = list(size)

    def beam(f,a,b,width,depth,k):
        a,b = Vector(a),Vector(b)
        f.box((a+b)*.5, (width,depth,(b-a).length), k,
              (b-a).to_track_quat('Z','Y').to_matrix())

    def line(f,a,b,r,k=rail):
        f.stem(a,b,r,r,k,8)

    def plate(zone, low, high, material, roof_material, colliders=False):
        n = len(zone)
        rows = [Run(zone[i],zone[(i+1)%n]) for i in range(n)]
        for edge in rows:
            edge.panel(skin,0,edge.length,low,high,high,0.,material)
            if colliders:
                solid('Exterior wall',edge.p(-.127,edge.length/2,(low+high)/2),
                      (.561,edge.length+.008,high-low), edge.r)
        skin.add([(*v,low) for v in zone],[tuple(reversed(range(n)))],soffit)
        skin.add([(*v,high) for v in zone],[tuple(range(n))],roof_material)
        return rows

    def ribbed(w, low, high, end=None, smooth=False):
        # SHAPE photos show a changing rhythm of deep and shallow folds in
        # two storey-high bands. Keep the shadows in relief at grazing angles.
        if end is None:
            end = high
        def roof(u):
            return high+(end-high)*u/w.length
        n = max(1,round(w.length/1.144))
        pitch = w.length/n
        for i in range(n):
            a,b = i*pitch, (i+1)*pitch
            style = (i//3 + i//8) % 4
            color = rng.choice((graphite,graphite,graphite,oxide))
            w.panel(skin,a+.006,b-.006,low+.012,roof(a)-.015,roof(b)-.015,.054,color)
            stats['panels'] += 1
            count = 1 if smooth else (3,6,9,4)[style]
            for j in range(count):
                u = a+j*pitch/count
                height = roof(u)-low-.028
                depth = .052 if smooth else (.12,.083,.078,.102)[style]
                w.box(joint,depth*.5+.026,u,low+.014+height*.5,depth,.021,height,oxide if j else zinc)
                stats['ribs'] += 1
        beam(caps,w.p(.083,.0,high),w.p(.083,w.length,end),.09,.117,zinc)
        w.box(joint,.065,w.length*.5,low+.008,.114,w.length,.045,seam)

    def curtain(w, lo, hi, num, deep=False, lines=(), spandrel=0.):
        # One exterior pane per light, with real edge depths and pressure caps.
        pitch = w.length/num
        for i in range(num):
            u = (i+.5)*pitch
            tone = (0,1,1,2)[(i//5)%4] if deep else (1,2,2,3)[(i//6)%4]
            w.box(panes,.066,u,(lo+hi)/2,.034,pitch-.027,hi-lo-.044,glass[tone])
            if spandrel:
                w.box(panes,.087,u,lo+spandrel/2,.011,pitch-.029,spandrel-.032,frit)
            stats['panes'] += 1
        for i in range(num+1):
            w.box(frames,.147 if deep else .066,i*pitch,(lo+hi)/2,.334 if deep else .061,
                  .131 if deep else .022,hi-lo,graphite if deep else seam)
            if deep:
                w.box(frames,.306,i*pitch,(lo+hi)/2,.029,.141,hi-lo,zinc)
        for z in (lo+.023,hi-.023,*lines):
            w.box(frames,.106,w.length/2,z,.087,w.length,.045,seam)

    def porcelain(w, lo, hi):
        n = ceil(w.length/1.388)
        rows = max(1,round((hi-lo)/1.672))
        pitch = w.length/n
        h = (hi-lo)/rows
        for i in range(n):
            for j in range(rows):
                w.box(skin,.037,(i+.5)*pitch,lo+(j+.5)*h,.082,pitch-.009,h-.011,white)

    def entrance(w, u, z, index, count=1, opaque=False):
        pitch = 1.002
        width = pitch*count
        assert width/2 < u < w.length-width/2, (index,u,w.length)
        anchor = w.p(.131,u,z)
        error = (anchor.xy-Vector(PINS[index])).length
        stats['door_fits'][str(index)] = dict(garden=[round(t,4) for t in anchor],
                                               offset_m=round(error,4), leaves=count)
        w.box(doors,.107,u,z+1.328,.09,width+.162,2.704,seam)
        for i in range(count):
            v = u+(i-(count-1)/2)*pitch
            k = oxide if opaque else glass[0]
            w.box(doors,.172,v,z+1.22,.056,pitch-.076,2.37,k)
            for side in (-1.,1.):
                w.box(doors,.197,v+side*(pitch-.052)*.5,z+1.195,.097,.043,2.356,zinc)
            w.box(doors,.227,v,z+.121,.053,pitch-.094,.176,graphite)
            w.box(doors,.212,v,z+2.359,.083,pitch-.068,.082,graphite)
            w.box(doors,.172,v,z+2.499,.038,pitch-.079,.171,k)
            handle = v+(.368 if i%2 == 0 else -.368)
            line(doors,w.p(.291,handle,z+.797),w.p(.291,handle,z+1.43),.018)
            for h in (.843,1.391):
                line(doors,w.p(.208,handle,z+h),w.p(.296,handle,z+h),.016)
            if not opaque:
                for j in range(5):
                    w.box(doors,.205,v+(j-2)*.143,z+1.251,.008,.094,.052,white)
        w.box(doors,.157,u+width/2+.19,z+1.215,.127,.189,.319,seam)
        w.box(doors,.224,u+width/2+.19,z+1.281,.016,.138,.081,rail)
        w.box(doors,.268,u,z+.014,.524,width+.192,.05,zinc)

    # Upper mass follows the six actual GIS corners. A3.00's high point is
    # near grid F. The long east pitch descends to the loading court.
    belt = 97.84
    elevation = [101.11,103.494,100.58,100.58,peak-.07,101.11]
    rim = plate(plan,belt,100.399,graphite,felt)
    for i, w in enumerate(rim):
        z0,z1 = elevation[i], elevation[(i+1)%6]
        if i == 0:
            split = 26.42
            ribbed(w.interval(0.,split),belt,z0,peak-.07)
            ribbed(w.interval(split,w.length),belt,peak-.07,z1)
            for a,b,z,zz in [(0.,split,z0,peak-.07),(split,w.length,peak-.07,z1)]:
                w.panel(roofs,a,b,100.399,z,zz,-.098,felt)
                beam(roofs,w.p(-.041,a,z),w.p(-.041,b,zz),.226,.086,zinc)
        else:
            ribbed(w,belt,z0,z1)
            w.panel(roofs,0.,w.length,100.399,z0,z1,-.098,felt)
            beam(roofs,w.p(-.041,0.,z0),w.p(-.041,w.length,z1),.226,.086,zinc)
    # Pale roof with the square west hatch and four offset curb penetrations
    # visible in tilted aerial imagery. The southeast terrace is left open.
    for i in range(20):
        y = -69.64+i*2.167
        x0 = 193.4+max(0.,y+38.)*2.20
        x1 = 294.4-max(0.,-y-56.)*2.22
        roofs.box(((x0+x1)/2,y,100.402),(x1-x0,.067,.011),stone)
    roofs.box((204.901,-53.16,100.535),(2.477,2.473,.29),zinc)
    roofs.box((204.901,-53.16,100.712),(2.581,2.579,.135),white)
    for i, x in enumerate((230.8,237.8,245.3,252.3)):
        y = -47.33-(i%2)*1.141
        roofs.box((x,y,100.683),(2.22,1.28,.568),graphite)
        for j in range(13):
            roofs.box((x+(j-6)*.164,y,100.983),(.118,1.072,.051),zinc)
    plant = [(259.31,-64.66),(265.86,-64.66),(279.46,-58.61),
             (279.46,-56.72),(259.31,-56.72)]
    roofs.add([(*p,100.441) for p in plant],[tuple(range(len(plant)))],graphite)
    for x,y in ((262.81,-60.30),(270.58,-58.829)):
        roofs.box((x,y,100.596),(3.137,1.499,.348),oxide)
        roofs.box((x,y,100.789),(2.981,1.373,.047),seam)
    for w in [Run(plant[i-1],plant[i]) for i in range(len(plant))]:
        w.box(roofs,0,w.length/2,101.64,.171,w.length,2.482,graphite)
        for i in range(13):
            w.box(roofs,.117,w.length/2,100.49+.188*i,.091,w.length,.112,zinc)

    # Open north recess and glazed track. The lower west wing steps clear
    # of the route and all colliders are built from actual inset wall runs.
    lower = [*plan[:5],(218.505,-37.143),(213.459,-37.143),(210.169,-29.282),plan[5]]
    mid = plate(lower,93.244,belt,seam,graphite)
    for i, w in enumerate(mid):
        if i == 0:
            curtain(w.interval(0.,6.37),93.244,belt,6,spandrel=1.056)
            ribbed(w.interval(6.37,17.51),93.244,belt)
            curtain(w.interval(17.51,31.73),93.244,belt,13,spandrel=1.056)
            ribbed(w.interval(31.73,64.59),93.244,belt)
            curtain(w.interval(64.59,w.length),93.244,belt,5,spandrel=1.056)
        elif i == 1:
            ribbed(w.interval(0.,24.36),93.244,belt)
            curtain(w.interval(24.36,w.length),93.244,belt,12,spandrel=1.056)
        elif i == 3:
            curtain(w,93.244,belt,62,spandrel=1.117)
            w.box(details,.03,w.length/2,93.199,.12,w.length,.044,amber)
        elif i in (4,5,6):
            curtain(w,93.244,belt,max(3,round(w.length/1.25)),spandrel=.981)
        elif i == 8:
            # One uninterrupted floor-to-ceiling wall is drawn below.
            ribbed(w.interval(22.55,w.length),93.244,belt)
        else:
            ribbed(w,93.244,belt)

    # Plan-controlled west and east wings bound the covered public shortcut.
    # The southern recess terminates at the current route pin, behind the
    # forward edge of the vestibule shown in the earlier permit drawings.
    west = [(191.689,-66.636),(209.551,-66.636),(209.551,-70.181),
            (211.128,-70.181),(211.128,-66.445),(215.429,-66.445),
            (218.505,-62.561),(218.505,-37.143),(213.459,-37.143),
            (210.169,-29.282),plan[5]]
    east = [(223.344,-68.728),(263.699,-68.728),(263.699,-59.413),
            (277.481,-59.413),(287.691,-54.688),(291.885,-49.539),
            (291.885,-28.504),(282.681,-28.504),(277.597,-26.833),
            (259.234,-26.833),(255.331,-28.504),(223.344,-28.504)]
    w = plate(west,81.875,93.244,seam,graphite,True)
    e = plate(east,81.875,93.244,seam,graphite,True)
    curtain(w[0].interval(0,5.76),85.14,93.244,4,lines=(89.69,))
    porcelain(w[0].interval(5.76,17.862),85.144,93.244)
    for face in w[1:9]:
        curtain(face,84.36,93.244,max(2,round(face.length/1.403)),lines=(89.69,))
    ribbed(w[9],84.584,88.749)
    ribbed(w[9],88.749,93.244)
    curtain(w[10].interval(0,22.55),84.60,belt,14,True,(89.69,94.39))
    ribbed(w[10].interval(22.55,w[10].length),84.6,89.69)
    ribbed(w[10].interval(22.55,w[10].length),89.69,93.244)
    curtain(e[0].interval(0,12.608),86.828,93.244,10,True,(92.072,))
    porcelain(e[0].interval(12.608,e[0].length),83.72,93.244)
    for face in e[1:6]:
        ribbed(face,82.158,87.6,smooth=True)
        ribbed(face,87.60,93.244)
    for face in e[6:10]:
        porcelain(face,84.114,93.244)
    curtain(e[10],87.449,93.244,24,True,(89.074,))
    e[10].box(site,.085,e[10].length/2,85.614,.215,e[10].length,3.736,stone)
    porcelain(e[11],84.15,93.244)
    # Continuous soffit jointing and inset strip lights across the breezeway.
    for i in range(18):
        x = 218.785 + i*.251
        details.box((x,-49.188,93.235),(.012,37.371,.021),oxide)
    for i in range(7):
        y = -32.266-i*5.336
        for x in (219.151,222.699):
            details.box((x,y,93.219),(.152,.166,.058),seam)
            details.box((x,y,93.191),(.096,.096,.016),amber)
    for y in (-29.097,-67.915):
        details.box((220.99,y,93.209),(4.55,.071,.066),amber)

    # The inherited DEM dips under the site before the building existed.
    # The outdoor passage needs a separate load-bearing surface, with a
    # grade transition at each public edge. Only the top is collision mesh.
    def paved(x,y):
        t = -y
        g = ground(x,y)
        z = _profile(t)
        if t < 38:
            z -= max(0.,min(1.,(38.-t)/8.)) * max(0.,223.-x)*.032
        if t > 65 and x < 217.:
            z = max(z,87.69)
        if t < 24.6:
            z = g + max(0.,(t-21.)/3.6)*max(0.,z-g)
        if t > 73.:
            z = g + max(0.,(76.8-t)/3.8)*max(0.,z-g)
        if t < 38 and x < 213.5:
            z = g + max(0.,(x-209.)/4.5)*max(0.,z-g)
        return max(z,g+.018)

    def path(x0,x1,y0,y1,rows,cols):
        assert x1>x0 and y1>y0
        pts = []
        tri = []
        for i in range(rows+1):
            y = y0+(y1-y0)*i/rows
            for j in range(cols+1):
                x = x0+(x1-x0)*j/cols
                z = paved(x,y)
                stats['max_deck_fill_m'] = max(stats['max_deck_fill_m'],round(z-ground(x,y),4))
                pts.append((x,y,z))
                if i and j:
                    d = len(pts)-1
                    a = d-cols-2
                    tri.extend(((a,a+1,d),(a,d,d-1)))
                    if i%2 == 0:
                        beam(details,pts[d-1],pts[d],.014,.008,stain)
                    if j%2 == 0:
                        beam(details,pts[a+1],pts[d],.014,.008,stain)
        deck.add(pts,tri,walk)
        # Separate skirts keep the flexible edge visible without adding
        # vertical collision faces across the traversable surface.
        for index in (0,cols):
            for i in range(rows):
                a = pts[i*(cols+1)+index]
                b = pts[(i+1)*(cols+1)+index]
                site.add([a,b,(*b[:2],b[2]-4.2),(*a[:2],a[2]-4.2)],[(0,1,2,3)],stone)

    path(209.02,223.42,-38.,-21.,24,20)
    path(218.38,223.42,-62.40,-38.,34,8)
    path(209.52,223.42,-76.8,-62.40,20,20)

    def balustrade(a,b,floor,guard=True):
        w = Run(a,b)
        count = max(2,ceil(w.length/1.48))
        points = []
        for i in range(count+1):
            p = w.p(0.,w.length*i/count,0.)
            p.z = floor(p.x,p.y)
            points.append(p)
            line(details,p-Vector((0,0,.075)),p+Vector((0,0,.998)),.023,zinc)
        for p,q in zip(points,points[1:]):
            lift = Vector((0,0,.998))
            line(details,p+lift,q+lift,.025,rail)
            if guard:
                for j in range(1,10):
                    v = p.lerp(q,j/10)
                    line(details,v+Vector((0,0,.04)),v+lift,.011,rail)
            solid('Rail', (p+q)/2+Vector((0,0,.464)),(.071,(q-p).length+.037,1.056),w.r)

    balustrade((222.853,-37.283),(222.853,-67.704),paved,False)
    balustrade((219.022,-41.188),(219.022,-62.334),paved,False)
    # Threshold datum is the fitted paving immediately outside each door.
    entrance(w[7],218.505-216.148,paved(216.148,-37.012),0,4)
    entrance(w[4],213.886-211.128,paved(213.886,-66.576),4)
    entrance(w[1],69.488-66.636,87.69,5)
    entrance(e[0],262.574-223.344,87.691,1,opaque=True)
    entrance(e[0],252.917-223.344,87.691,3,opaque=True)
    entrance(e[6],291.885-289.208,86.432,2,opaque=True)
    # Blue service marker and flush louvre on the northeast corner, from
    # UBC Studios' September 2026 Street View. Lettering is unresolved.
    e[6].box(doors,.147,4.05,87.857,.078,.539,.403,'Rec/Service blue')
    e[6].box(frames,.106,6.732,89.75,.089,3.39,4.103,graphite)
    for j in range(31):
        e[6].box(frames,.18,6.732,87.842+j*.129,.119,3.318,.072,zinc)

    # The west walk ascends a short flight before the guard beside Life.
    # Layer 1 uses a smooth incline under the actual step edges.
    def incline(a,b,width,name):
        a,b = Vector(a),Vector(b)
        tilt = -atan2(b.z-a.z,b.x-a.x)
        rot = Matrix.Rotation(tilt,3,'Y')
        p = (a+b)/2+rot@Vector((0,0,-.146))
        size = ((b-a).length,width,.292)
        solid(name,p,size,rot)
        return p,size,rot

    y = -68.905
    start, end, stop = 188.35,191.614,209.57
    z0 = ground(start,y)+.012
    z1,z2 = 86.776,87.69
    run,rise = (end-start)/8,(z1-z0)/8
    for i in range(8):
        x = start+(i+.5)*run
        z = z0+(i+1)*rise
        steps.box((x,y,(z+z0)/2-.126),(run,4.471,z-z0+.252),stone)
        steps.box((x-run/2+.025,y,z-.022),(.083,4.501,.054),walk)
        steps.box((x-run/2+.122,y,z+.004),(.035,4.324,.009),stain)
    incline((start,y,z0),(end,y,z1),4.471,'Eight risers')
    p,size,rot = incline((end,y,z1),(stop,y,z2),4.471,'Rising west walk')
    steps.box(p,size,walk,rot)
    for i in range(1,11):
        steps.box(p+rot@Vector(((i/11-.5)*size[0],0,.146)),(.016,size[1],.01),stain,rot)
    for side in (-1.,1.):
        y0 = y+side*2.093
        balustrade((start,y0),(end,y0),lambda x,_: z0+(x-start)*(z1-z0)/(end-start),False)
        balustrade((end,y0),(stop-.24,y0),lambda x,_: z1+(x-end)*(z2-z1)/(stop-end),side>0)
    # The east exit apron bridges over the old loading-yard depression.
    site.box((243.521,-70.53,87.431),(40.25,3.652,.52),walk)
    solid('Exit apron',(243.521,-70.53,87.431),(40.25,3.652,.52))
    site.box((261.827,-70.5,84.74),(3.65,3.759,5.451),stone)
    balustrade((263.458,-72.347),(263.458,-68.905),lambda x,y:87.691)
    site.box((289.208,-27.784,86.211),(2.072,1.47,.442),stone)
    solid('Service sill',(289.208,-27.784,86.211),(2.072,1.47,.442))

    # West planted strip and circular wheel frames are visible in DSC3366.
    for i in range(12):
        x,y = 184.966,-58.93+i*1.069
        z = ground(x,y)
        for j in range(20):
            def pt(k):
                a = k*pi/10
                return (x+.396*cos(a),y,z+.423+.397*sin(a))
            line(details,pt(j),pt(j+1),.024)
        for dx in (-.184,.184):
            line(details,(x+dx,y,z-.078),(x+dx,y,z+.084),.024)
        solid('Cycle ring',(x,y,z+.389),(.829,.091,.869))
        stats['bike_stands'] += 1
    for i in range(82):
        x,y = rng.uniform(185.87,190.92),rng.uniform(-64.61,-39.1)
        z = ground(x,y)
        for j in range(17):
            a = j*2.399+rng.uniform(-.21,.21)
            d = rng.uniform(.117,.36)
            h = rng.uniform(.16,.52)
            u,v = d*cos(a),d*sin(a)
            planting.add([(x-.016*sin(a),y+.016*cos(a),z-.019),
                          (x+.021*sin(a),y-.021*cos(a),z-.023),
                          (x+u*.38,y+v*.38,z+h*.71),
                          (x+u,y+v,z+h)], [(0,1,2),(2,1,3)], rng.choice((grass,sedge,sedge)))
    for i in range(18):
        x,y = 188.524,-65.701+i*1.631
        z = ground(185.405,y)
        site.box((185.405,y,z+.038),(.127,1.625,.221),stone)

    put(skin,'Inlaid panels and weather shells')
    put(joint,'Standing ribs and recessed seams')
    put(caps,'Parapet caps')
    put(panes,'Track glazing and the west window')
    put(frames,'Vertical fins and dark pressure plates',.004)
    put(doors,'Six exterior thresholds',.003)
    put(roofs,'Folded roof and ventilation screens')
    put(steps,'West steps and approach')
    put(site,'Retaining walls and exit aprons')
    put(deck,'Outdoor breezeway',collider=True)
    put(details,'Guards, wheel hoops and slab joints')
    put(planting,'West sedge bed')
    for name,x,y,aim,lens in (
            ('RecNorthWest',171.76,-74.22,(192.04,-54.45,92.82),23.0),
            ('RecNorthEntry',204.4,-10.25,(224.45,-30.32,92.711),22.0)):
        camera(col,name,(x,y,ground(x,y)+1.64),aim,lens).parent = frame
    bpy.context.view_layer.update()
    for title,x0,y0,x1,y1 in (
            ('RCN breezeway',221.69,-28.,221.46,-73.8),
            ('RCN main',216.45,-25.31,216.16,-36.04),
            ('RCN south door',214.04,-76.02,213.90,-67.40)):
        stats['controller_legs'].append([title,x0,y0,x1,y1,0.,
                                         round(paved(x0,y0),4),round(paved(x1,y1),4)])
    stats['colliders'] = sum('collider' in o for o in col.objects)
    return stats

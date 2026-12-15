"""Whole-campus ground margins. All dimensions are metres in the campus frame."""
from math import cos, sin, pi
import random

import bpy
import numpy as np

ROOT_LIMIT = 348000
SEED = 814005
# Each prototype is a strip, with +X along the edge and +Y on the soft side.
# Length classes keep gravel, leaf width and stem thickness near true scale.
NOMINAL = (.032, .145, .43, .86, 1.46, 2.05, 2.74)
BREAKS = (.065, .265, .63, 1.105, 1.76, 2.41)
TYPES = ('Verge', 'Meadow', 'Understory', 'Sand')
GREENS = ((.082,.134,.027), (.048,.111,.018), (.111,.145,.023),
          (.067,.106,.023), (.128,.167,.038), (.173,.173,.056))
DRY = ((.201,.128,.045), (.291,.199,.071), (.151,.115,.045), (.21,.161,.081))
GRAVEL = ((.128,.099,.064), (.109,.101,.088), (.192,.163,.126),
          (.245,.226,.185), (.112,.103,.091), (.294,.276,.225))
SOIL = ((.073,.053,.033), (.102,.078,.044), (.043,.031,.019), (.13,.093,.055))


def _mul(color, factor):
    return tuple(v*factor for v in color)


def _material(name, leaf):
    mat = bpy.data.materials.new('Margins | ' + name)
    mat.diffuse_color = (*((.086,.136,.026) if leaf else (.122,.101,.073)), 1.)
    mat.use_nodes = True
    t = mat.node_tree
    t.nodes.clear()
    def node(kind, x, y):
        item = t.nodes.new('ShaderNode' + kind)
        item.location = x, y
        return item
    pigment = node('VertexColor', -600, 150)
    pigment.layer_name = 'Pigment'
    link = t.links.new
    output = node('OutputMaterial', 240, 150)
    surface = node('BsdfDiffuse', -325, 200)
    surface.inputs['Roughness'].default_value = .66
    link(pigment.outputs[0], surface.inputs['Color'])
    if leaf:
        back = node('BsdfTranslucent', -325, 0)
        link(pigment.outputs[0], back.inputs['Color'])
        mix = node('MixShader', -50, 160)
        mix.inputs[0].default_value = .26
        link(surface.outputs[0], mix.inputs[1])
        link(back.outputs[0], mix.inputs[2])
        surface = mix
    link(surface.outputs[0], output.inputs[0])
    return mat


class _Strip:
    """Small re-usable meshes. Independent stones, curved blades and three-lobed weeds."""

    def __init__(self, length, family, rng):
        self.half = length*.5
        self.family = family
        self.rng = rng
        self.xyz = []
        self.rgba = []
        self.faces = []
        self.slots = []

    def add(self, points, faces, color, grades, slot):
        start = len(self.xyz)
        self.xyz.extend(points)
        self.rgba.extend((*_mul(color, factor), 1.) for factor in grades)
        self.faces.extend(tuple(i+start for i in poly) for poly in faces)
        self.slots.extend([slot]*len(faces))

    def stone(self, x, y, radius, color, flat=False):
        r = self.rng
        yaw = r.random()*2*pi
        count = 7 if flat else r.randint(4, 6) if radius > .0045 else 4
        high = r.uniform(.0007,.0019) if flat else radius*r.uniform(.39, .98)
        root = -.001 if flat else -min(radius*.25, .0028)
        cap = [(x + radius*.11, y + radius*.07, high)]
        width = r.uniform(.25,.52) if flat else r.uniform(.58, 1.)
        for i in range(count):
            angle = (i+r.uniform(-.13,.13))*2*pi/count
            dist = radius*r.uniform(.75,1.2)
            dx, dy = dist*cos(angle), width*dist*sin(angle)
            cap.append((x + dx*cos(yaw)-dy*sin(yaw), y + dx*sin(yaw)+dy*cos(yaw), root))
        self.add(cap, [(0,i+1,(i+1)%count+1) for i in range(count)], color,
                 [1.13] + [r.uniform(.51,.93) for _ in range(count)], 0)

    def tuft(self, x, y, h):
        r = self.rng
        base = r.choice(GREENS)
        dry = r.random() < .145
        for _ in range(r.randint(4, 9)):
            color = r.choice(DRY) if dry or r.random()<.093 else base
            p = max(-self.half*.975, min(self.half*.975, x+r.uniform(-.006,.006)))
            q = y+r.uniform(-.004,.004)
            yaw = r.uniform(0., 2*pi)
            height = r.uniform(.63,1.22)*h
            lean = height*r.uniform(.29,1.25)
            width = r.uniform(.0012,.00255)
            dx, dy = lean*cos(yaw), lean*sin(yaw)
            yaw += r.uniform(-.55,.55)
            sx, sy = -width*sin(yaw), width*cos(yaw)
            mx, my = p+.21*dx, q+.21*dy
            z = .61*height
            self.add([(p-sx,q-sy,-.004),(p+sx,q+sy,-.004),
                      (mx+sx*.78,my+sy*.78,z),(mx-sx*.78,my-sy*.78,z),(p+dx,q+dy,height)],
                     [(0,1,2,3),(3,2,4)],_mul(color,r.uniform(.71,1.26)),
                     [.32,.32,.91,.91,1.43],1)

    def clover(self, x, y, size, dry):
        r = self.rng
        angle = r.uniform(0,2*pi)
        color = r.choice(DRY if dry else GREENS)
        z = size*r.uniform(.82,1.64)
        u, v = x+size*.47*cos(angle), y+size*.47*sin(angle)
        w = .00072
        self.add([(x-w,y-w,-.003),(x+w,y+w,-.003),(u+w,v+w,z),(u-w,v-w,z)],
                 [(0,1,2,3)], color, [.28,.28,.94,.94],1)
        for j in range(3):
            theta = angle+j*2*pi/3 + r.uniform(-.12,.12)
            radius = size*r.uniform(.8,1.16)
            a, b = cos(theta)*radius, sin(theta)*radius
            # The broad end has a shallow notch. The central rib catches light.
            outline = ((0.,0.,0.),(.43,-.32,.2),(.82,-.44,.21),(1.02,-.19,.25),
                       (.91,0.,.21),(1.02,.19,.26),(.82,.44,.22),(.43,.32,.17),(.58,0.,.24))
            points = [(u+a*p-b*q,v+b*p+a*q,z+h*radius) for p,q,h in outline]
            self.add(points, [(8,i,(i+1)%8) for i in range(8)], _mul(color,r.uniform(.9,1.3)),
                     [.71,.96,1.,1.14,1.01,1.19,1.07,.96,1.32], 1)

    def form(self):
        r, L = self.rng, self.half*2
        kind = self.family
        def along():
            return r.uniform(-self.half*.96, self.half*.96)
        # Fine aggregate, local patches of exposed soil, dry fragments.
        n = max(1, round(L*r.uniform(16,31)))
        for _ in range(n):
            radius = min(L*.29, .0028 + .012*r.random()**2.5)
            y = radius + r.random()**2*.071
            color = r.choice(GRAVEL if kind == 3 or r.random()<.6 else SOIL)
            x = along()
            self.stone(x, y, radius, color)
            # Keep the finer fragments clustered around larger chips, with
            # occasional trails of fines parallel to the pavement edge.
            if L >= .10 and r.random() < .68:
                for _ in range(r.randint(2,6)):
                    rad = r.uniform(.00125,.0044)
                    dx, dy = r.gauss(0.,.023), r.gauss(0.,.009)
                    if abs(x+dx) < self.half and y+dy > .002:
                        self.stone(x+dx,y+dy,rad,_mul(color,r.uniform(.61,1.29)))
        for _ in range(round(L*r.uniform(2.6, 5.7))):
            radius = r.uniform(.014,.051)
            sand = kind == 3
            color = r.choice(GRAVEL if sand else DRY if r.random()<.34 else SOIL)
            self.stone(along(),r.uniform(.008,.061),radius,color,flat=True)
        if L < .06 or kind == 3:
            return
        density = (5.4, 9.4, 6.6)[kind]
        for _ in range(round(L*density*r.uniform(.52,1.37))):
            h = r.uniform(.029,.096 if kind==2 else .071)
            self.tuft(along(),r.uniform(.018,.121),h)
        abundance = (.49,.88,1.7)[kind]*L
        for _ in range(int(abundance+r.random())):
            x,y = along(),r.uniform(.034,.11)
            dry = r.random()<.2
            for _ in range(r.randint(1,3)):
                root = max(-self.half*.98,min(self.half*.98,x+r.uniform(-.019,.019)))
                self.clover(root, y+r.uniform(-.01,.01), r.uniform(.009,.022), dry)

    def object(self, name, materials):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.xyz, [], self.faces)
        for material in materials:
            mesh.materials.append(material)
        mesh.polygons.foreach_set('material_index', np.array(self.slots, dtype='i'))
        attr = mesh.color_attributes.new(name='Pigment', type='BYTE_COLOR', domain='POINT')
        attr.data.foreach_set('color', np.asarray(self.rgba,dtype='f').ravel())
        mesh.update()
        return bpy.data.objects.new(name, mesh)


def _catalog():
    # Collection Info reads these local meshes through the node graph. The
    # library collection has no scene link, so there is no source strip at 0,0.
    library = bpy.data.collections.new('Margins | Strip library')
    materials = (_material('Grains and wear', False), _material('Leaves and tips', True))
    rng = random.Random(SEED)
    offsets = np.empty((len(TYPES),len(NOMINAL)), dtype='i')
    sizes = np.empty_like(offsets)
    for family, title in enumerate(TYPES):
        for band, length in enumerate(NOMINAL):
            offsets[family,band] = len(library.objects)
            variants = 1 if length<.24 else 2 if length<.65 or family==3 else 4
            sizes[family,band] = variants
            for _ in range(variants):
                strip = _Strip(length, family, rng)
                strip.form()
                name = f'Margin {len(library.objects):03d} | {title} {length:.3f} m'
                library.objects.link(strip.object(name, materials))
    return library, offsets, sizes


def _distribution(path):
    with np.load(path) as d:
        a,b,n = (np.asarray(d[k], dtype='d') for k in ('a','b','normal'))
        s,h = d['soft'],d['hard']
    delta = b-a
    length = np.linalg.norm(delta, axis=1)
    valid = np.isfinite(length) & (length>1.e-5) & np.isfinite(n).all(axis=1)
    a,n,s,h,delta,length = (item[valid] for item in (a,n,s,h,delta,length))
    t = delta/length[:,None]
    n[n[:,2] < 0] *= -1
    tiny = np.linalg.norm(n,axis=1)<1.e-6
    n[tiny] = (0.,0.,1.)
    left = np.cross(n,t)
    left /= np.maximum(np.linalg.norm(left,axis=1)[:,None],1.e-10)
    up = np.cross(t,left)
    # Euler XYZ rotates each source X axis into the full 3D edge tangent.
    # In particular Y still points across the edge towards the verge.
    rot = np.column_stack((np.arctan2(left[:,2],up[:,2]),
                           -np.arcsin(np.clip(t[:,2], -1, 1)), np.arctan2(t[:,1],t[:,0])))
    shade = np.isin(s,[1,2,4,6]) | (h==10)
    family = np.where(shade, 2, np.where(np.isin(s,[3,5,7,8]), 1, 0))
    family[s==9] = 3
    # Preserve a root per measured segment when the budget permits. Longer
    # segments get more roots to avoid stretching plants along the path.
    width = 1.86
    def counts(w):
        return np.maximum(1, np.rint(length/w).astype('i'))
    per = counts(width)
    if len(per) < ROOT_LIMIT and per.sum() > ROOT_LIMIT:
        lo, hi = width, max(width*2, float(length.max()))
        for _ in range(23):
            mid = (lo+hi)*.5
            if counts(mid).sum() > ROOT_LIMIT:
                lo = mid
            else:
                hi = mid
        per = counts(hi)
    if len(per) >= ROOT_LIMIT:
        # Oversampled input fallback. Stratify along the total metric length.
        cumulative = length.cumsum()
        step = cumulative[-1]/ROOT_LIMIT
        distance = step*(np.arange(ROOT_LIMIT)+.5)
        ids = np.searchsorted(cumulative,distance)
        size = np.minimum(step, length[ids])
        along = np.clip(distance-cumulative[ids]+length[ids], size*.5, length[ids]-size*.5)
    else:
        ids = np.repeat(np.arange(len(per)),per)
        size = (length/per)[ids]
        starts = np.repeat(np.cumsum(per)-per,per)
        along = (np.arange(len(ids))-starts+.5)*size
    centers = a[ids]+t[ids]*along[:,None]
    return centers, rot[ids], family[ids], size, up[ids,2], len(length), float(length.sum())


def _geometry(library):
    tree = bpy.data.node_groups.new('Margins | Aligned strips', 'GeometryNodeTree')
    tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def add(kind,x,y):
        node = tree.nodes.new(kind)
        node.location = x,y
        return node
    source = add('NodeGroupInput',-655,370)
    sink = add('NodeGroupOutput',200,370)
    strips = add('GeometryNodeCollectionInfo',-655,210)
    strips.inputs['Collection'].default_value = library
    strips.inputs['Separate Children'].default_value = True
    strips.inputs['Reset Children'].default_value = True
    instances = add('GeometryNodeInstanceOnPoints',-50,370)
    instances.inputs['Pick Instance'].default_value = True
    link = tree.links.new
    link(source.outputs[0], instances.inputs['Points'])
    link(strips.outputs['Instances'], instances.inputs['Instance'])
    attrs = [('Profile','INT','Instance Index'),('Bank','FLOAT_VECTOR','Rotation'),
             ('Dimensions','FLOAT_VECTOR','Scale')]
    for idx,(name,kind,pin) in enumerate(attrs):
        attr = add('GeometryNodeInputNamedAttribute',-335,140-idx*190)
        attr.data_type = kind
        attr.inputs['Name'].default_value = name
        link(attr.outputs['Attribute'], instances.inputs[pin])
    link(instances.outputs['Instances'], sink.inputs[0])
    return tree


def build(collection, path):
    """Instance grass, grit and clover on world-space hard/soft junctions."""
    p, angles, family, span, nz, segments, metres = _distribution(path)
    if not len(p):
        return []
    library, base, counts = _catalog()
    tree = _geometry(library)
    rng = np.random.default_rng(SEED)
    band = np.searchsorted(BREAKS,span)
    profile = base[family,band] + rng.integers(counts[family,band])
    width = rng.uniform(.74,1.15,len(p))*np.clip(nz*1.4,.13,1.)
    size = np.column_stack((span/np.array(NOMINAL)[band],width,rng.uniform(.75,1.26,len(p))))
    # Spatial batches keep each point mesh small and independently inspectable.
    cells = np.floor(p[:,:2]/768).astype('i')
    keys = cells[:,0]*16384 + cells[:,1]
    order = keys.argsort(kind='stable')
    partitions = np.flatnonzero(np.diff(keys[order]))+1
    result = []
    for ix in np.split(order, partitions):
        i,j = cells[ix[0]]
        name = f'Margins | Campus {i:+d} {j:+d}'
        mesh = bpy.data.meshes.new(name)
        mesh.vertices.add(len(ix))
        mesh.vertices.foreach_set('co',p[ix].astype('f').ravel())
        for key, data in [('Bank',angles),('Dimensions',size)]:
            attr = mesh.attributes.new(name=key,type='FLOAT_VECTOR',domain='POINT')
            attr.data.foreach_set('vector',data[ix].astype('f').ravel())
        attr = mesh.attributes.new(name='Profile',type='INT',domain='POINT')
        attr.data.foreach_set('value',profile[ix].astype('i'))
        mesh.update()
        obj = bpy.data.objects.new(name,mesh)
        collection.objects.link(obj)
        obj.modifiers.new('Verge details', type='NODES').node_group = tree
        obj['metres'] = float(span[ix].sum())
        obj['sites'] = len(ix)
        result.append(obj)
    print(f'Campus margins: {segments:,} segments, {metres/1000:.3f} km, '
          f'{len(p):,} sites, {len(library.objects)} profiles, {len(result)} batches.',flush=True)
    return result

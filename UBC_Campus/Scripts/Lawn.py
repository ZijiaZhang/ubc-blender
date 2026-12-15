"""Library Garden, clipped turf and compacted margins for the v004 ground study."""
from pathlib import Path
import bpy
import numpy as np

BASE = Path(__file__).resolve().parents[1]
ORIGIN = np.array([-52., -38.], dtype='f')
RES = 32  # samples per metre
SIZE = (104*RES, 54*RES)


def _distance(vertices, faces):
    """Build an inward wear field from the original, unmodified lawn perimeter."""
    edges = np.sort(faces[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
    ids, counts = np.unique(edges, axis=0, return_counts=True)
    segments = (vertices[ids[counts == 1], :2] - ORIGIN)*RES
    w, h = SIZE
    mask = np.zeros((h, w), dtype='uint8')
    for a, b in segments:
        if np.any(np.maximum(a, b) < 0) or np.any(np.minimum(a, b) >= SIZE):
            continue
        points = np.linspace(a, b, 2 + int(2*np.linalg.norm(b-a))).astype('i')
        mask[points[:, 1].clip(0, h-1), points[:, 0].clip(0, w-1)] = 255
    # Integer chamfer distance. A diagonal step costs sqrt(2) times an axial step.
    for _ in range(10):
        x = mask.copy()
        y = np.maximum(x[:, :-1], x[:, 1:])
        z = np.maximum(x[:-1], x[1:])
        diag = np.maximum(y[:-1], y[1:])
        y -= np.minimum(y, 26)
        z -= np.minimum(z, 26)
        diag -= np.minimum(diag, 37)
        for offset in (0, 1):
            a = mask[:, offset:w-1+offset]
            b = mask[offset:h-1+offset]
            np.maximum(a, y, out=a)
            np.maximum(b, z, out=b)
            for other in (0, 1):
                q = b[:, other:w-1+other]
                np.maximum(q, diag, out=q)
    mask[:2] = mask[-2:] = 0
    mask[:, :2] = mask[:, -2:] = 0
    return mask


def _node(tree, kind, x, y, label):
    n = tree.nodes.new('ShaderNode' + kind)
    n.location = x, y
    n.label = label
    return n


def _variation(t, color, x, y):
    """World-space patches remain continuous across the ground and individual blades."""
    connect = t.links.new
    coord = _node(t, 'NewGeometry', x, y, 'World coordinates')
    noise = _node(t, 'TexNoise', x+195, y, 'Drying patches')
    noise.inputs['Scale'].default_value = .73
    noise.inputs['Detail'].default_value = 5.
    noise.inputs['Roughness'].default_value = .65
    connect(coord.outputs['Position'], noise.inputs[0])
    ramp = _node(t, 'ValToRGB', x+400, y, 'Grass colour by moisture')
    r = ramp.color_ramp
    r.elements[0].position, r.elements[0].color = .29, (.63, .83, .79, 1)
    r.elements[1].position, r.elements[1].color = .69, (1.98, 1.17, 1.17, 1)
    r.elements.new(.51).color = (.98, 1.04, 1., 1)
    connect(noise.outputs['Fac'], ramp.inputs[0])
    mix = _node(t, 'MixRGB', x+710, y-130, 'Green through straw')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1.
    connect(color, mix.inputs[1])
    connect(ramp.outputs[0], mix.inputs[2])
    return mix.outputs[0]


def _ground(mask):
    # Keep the packed leafy_grass albedo, normal map and roughness of the site.
    mat = bpy.data.materials['Garden | Turf'].copy()
    mat.name = 'Garden | Lawn with worn margins'
    t = mat.node_tree
    link = t.links.new
    bs = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
    bs.location, out.location = (1370, 280), (1710, 280)
    color = _variation(t, bs.inputs['Base Color'].links[0].from_socket, -50, 850)
    w, h = SIZE
    img = bpy.data.images.new('Lawn | Boundary wear', width=w, height=h, alpha=False)
    img.colorspace_settings.name = 'Non-Color'
    rgba = np.empty((h, w, 4), dtype='f')
    rgba[:, :, :3] = mask[:, :, None] / np.float32(255)
    rgba[:, :, 3] = 1.
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    uv = _node(t, 'TexCoord', -200, -300, 'Garden coordinates')
    scale = _node(t, 'VectorMath', 0, -300, 'Map local XY to wear field')
    scale.operation = 'MULTIPLY_ADD'
    scale.inputs[1].default_value = (RES/w, RES/h, 0.)
    scale.inputs[2].default_value = (-ORIGIN[0]*RES/w, -ORIGIN[1]*RES/h, 0.)
    link(uv.outputs['Object'], scale.inputs[0])
    image = _node(t, 'TexImage', 200, -300, 'Lawn boundary')
    image.image = img
    image.extension = 'CLIP'
    link(scale.outputs[0], image.inputs[0])
    noise = _node(t, 'TexNoise', 220, -610, 'Disturbed soil')
    noise.inputs['Scale'].default_value = 15.
    noise.inputs['Detail'].default_value = 4.
    link(uv.outputs['Object'], noise.inputs[0])
    value = _node(t, 'Math', 540, -290, 'Uneven wear')
    value.operation = 'MULTIPLY'
    link(image.outputs[0], value.inputs[0])
    link(noise.outputs['Fac'], value.inputs[1])
    weight = _node(t, 'MapRange', 755, -270, 'Compaction within 30 cm')
    weight.inputs[1].default_value = .08
    weight.inputs[2].default_value = .53
    link(value.outputs[0], weight.inputs[0])
    tint = _node(t, 'MixRGB', 925, 170, 'Grass to exposed earth')
    tint.inputs[1].default_value = (.71, .65, .57, 1)
    tint.inputs[2].default_value = (.99, .51, .60, 1)
    link(weight.outputs[0], tint.inputs[0])
    mod = _node(t, 'MixRGB', 1150, 355, 'Edge tint')
    mod.blend_type = 'MULTIPLY'
    mod.inputs[0].default_value = 1.
    link(color, mod.inputs[1])
    link(tint.outputs[0], mod.inputs[2])
    link(mod.outputs[0], bs.inputs['Base Color'])
    return mat


def _blade_material():
    m = bpy.data.materials.new('Garden | Fine fescue and dry tips')
    m.diffuse_color = (.085, .137, .033, 1.)
    m.use_nodes = True
    t = m.node_tree
    link = t.links.new
    t.nodes.clear()
    pigment = _node(t, 'VertexColor', -750, 75, 'Per-blade colour and tapered tips')
    pigment.layer_name = 'Pigment'
    color = _variation(t, pigment.outputs[0], -850, 490)
    diffuse = _node(t, 'BsdfDiffuse', 160, 340, 'Blade surface')
    diffuse.inputs['Roughness'].default_value = .52
    back = _node(t, 'BsdfTranslucent', 160, 120, 'Backlit leaves')
    link(color, diffuse.inputs[0])
    link(color, back.inputs[0])
    mix = _node(t, 'MixShader', 410, 340, 'Light through blade')
    mix.inputs[0].default_value = .33
    link(diffuse.outputs[0], mix.inputs[1])
    link(back.outputs[0], mix.inputs[2])
    output = _node(t, 'OutputMaterial', 660, 340, 'Surface')
    link(mix.outputs[0], output.inputs[0])
    return m


def _tuft(col, rng):
    """One patch of curved, tapering blades, in small tillers."""
    n = 136
    radii = np.sqrt(rng.random(n//4))*.136
    angles = rng.uniform(0, np.pi*2, n//4)
    p = np.repeat(np.column_stack((np.cos(angles)*radii, np.sin(angles)*radii,
                                  np.full(n//4, -.0055))), 4, axis=0)
    p[:, :2] += rng.normal(0, .0035, (n, 2))
    yaw = rng.uniform(0, np.pi*2, n)
    up = rng.uniform(.032, .066, n) * np.repeat(rng.uniform(.73, 1.21, n//4), 4)
    lean = up * rng.uniform(.18, 1.18, n)
    bend = np.column_stack((np.cos(yaw)*lean, np.sin(yaw)*lean, np.zeros(n)))
    yaw += rng.normal(0, .56, n)
    width = rng.uniform(.00105, .00235, n)
    side = np.column_stack((-np.sin(yaw)*width, np.cos(yaw)*width, np.zeros(n)))
    mid = p + bend*.26
    mid[:, 2] += up*.62
    tip = p + bend
    tip[:, 2] += up
    coords = np.stack((p-side, p+side, mid+side*.78, mid-side*.78, tip), axis=1)
    faces = []
    for i in range(0, n*5, 5):
        faces.extend(((i, i+1, i+2, i+3), (i+3, i+2, i+4)))
    me = bpy.data.meshes.new('Fescue | Bent blades')
    me.from_pydata(coords.reshape(-1, 3).tolist(), [], faces)
    me.update()
    colors = np.array([[.091,.158,.036], [.128,.193,.048], [.065,.145,.027],
                       [.157,.212,.058], [.235,.194,.082]])
    selected = colors[rng.choice(len(colors), n, p=[.34,.25,.21,.14,.06])]
    selected *= rng.uniform(.78, 1.31, (n, 1))
    rgba = np.ones((n, 5, 4), 'f')
    rgba[:, :, :3] = selected[:, None, :] * np.array([.34,.34,.93,.93,1.44])[None,:,None]
    rgba[:, 4, 0] *= 1.23
    attr = me.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='POINT')
    attr.data.foreach_set('color', rgba.ravel())
    me.materials.append(_blade_material())
    obj = bpy.data.objects.new('Fescue | Nursery', me)
    col.objects.link(obj)
    obj.hide_render = True
    obj.hide_set(True)
    return obj


def _scatter(vertices, faces, mask, perimeter, rng):
    t = vertices[faces]
    c = t.mean(axis=1)
    x, y = c[:, 0], c[:, 1]
    norm = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    area = np.linalg.norm(norm, axis=1)*.5
    def box(x0, x1, y0, y1, feather):
        dist = np.maximum.reduce([x0-x, x-x1, y0-y, y-y1])
        return np.clip(1.-dist/feather, 0, 1)
    priority = np.maximum(box(-38,-6,-23,6,6), box(0,39,-35,5,6))
    density = 6*box(-70,58,-42,21,8) + 91*priority
    indices = np.repeat(np.arange(len(t)), rng.poisson(area*density))
    a, b, c = t[indices].transpose(1,0,2)
    u = rng.uniform(0, 1, (len(a), 2))
    u[u.sum(axis=1) > 1] = 1.-u[u.sum(axis=1) > 1]
    pos = a + (b-a)*u[:, 0:1] + (c-a)*u[:, 1:2]
    uv = ((pos[:, :2]-ORIGIN)*RES).astype('i')
    edge = mask[uv[:,1].clip(0,SIZE[1]-1), uv[:,0].clip(0,SIZE[0]-1)] / 255.
    a,b=pos[:,0],pos[:,1]
    broken=.105*np.sin(8.3*b+1.8*np.sin(3*a))+.087*np.sin(6.6*a+2*np.cos(7*b))
    keep=(edge < .785+broken)&(rng.random(len(edge))>edge*.37)
    pos, edge = pos[keep], edge[keep]
    n = norm[indices[keep]]
    n[n[:, 2] < 0] *= -1
    n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], .00001)
    yaw = rng.random(len(n))*np.pi*2
    local_x = n[:, 0]*np.cos(yaw) + n[:, 1]*np.sin(yaw)
    local_y = n[:, 1]*np.cos(yaw) - n[:, 0]*np.sin(yaw)
    rot = np.column_stack((-np.arcsin(np.clip(local_y,-1,1)), np.arctan2(local_x, n[:,2]), yaw))
    x, y = pos[:,0], pos[:,1]
    patch = 1. + .095*np.sin(6*x+np.cos(y*7)) + .10*np.cos(3*y+.9*x)
    height = rng.uniform(.73, 1.22, len(n))*patch*(1.-.63*edge)
    width = rng.uniform(.86, 1.20, len(n))*(1.-.62*edge)
    # The wear mask is patchy. The actual stone edge stays fixed. Keep entire
    # tiller roots inside it and allow only the tips to overhang the hardscape.
    ix,iy = uv[keep].T
    proximity = perimeter[iy.clip(0,SIZE[1]-1), ix.clip(0,SIZE[0]-1)] / 255.
    radius = .30*(1.-proximity)-.023
    width = np.minimum(width, radius/.144)
    use = width>.15
    return pos[use], rot[use], np.column_stack((width, width, height))[use]


def _instances(col, nursery, pos, rotation, scale):
    mesh = bpy.data.meshes.new('Lawn | Root positions')
    mesh.vertices.add(len(pos))
    mesh.vertices.foreach_set('co', pos.astype('f').ravel())
    for name, values in [('Blade scale', scale), ('Surface tilt', rotation)]:
        attr = mesh.attributes.new(name=name, type='FLOAT_VECTOR', domain='POINT')
        attr.data.foreach_set('vector', values.astype('f').ravel())
    mesh.update()
    obj = bpy.data.objects.new('Lawn | Mown fescue', mesh)
    col.objects.link(obj)
    group = bpy.data.node_groups.new('Lawn | Follow graded surface', 'GeometryNodeTree')
    group.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    group.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    def node(kind,x,y):
        item = group.nodes.new(kind)
        item.location = x,y
        return item
    source = node('NodeGroupInput', -550, 330)
    target = node('NodeGroupOutput', 200, 330)
    info = node('GeometryNodeObjectInfo', -540, 150)
    info.inputs['Object'].default_value = nursery
    inst = node('GeometryNodeInstanceOnPoints', -80, 330)
    link = group.links.new
    link(source.outputs[0], inst.inputs['Points'])
    link(info.outputs['Geometry'], inst.inputs['Instance'])
    for name, socket, y in [('Blade scale','Scale',-375),('Surface tilt','Rotation',-190)]:
        field = node('GeometryNodeInputNamedAttribute', -310, y)
        field.data_type = 'FLOAT_VECTOR'
        field.inputs['Name'].default_value = name
        link(field.outputs['Attribute'], inst.inputs[socket])
    link(inst.outputs['Instances'], target.inputs[0])
    obj.modifiers.new('Surface grass',type='NODES').node_group = group
    obj['blade_count'] = len(nursery.data.vertices)//5 * len(pos)


def _fringe(col, vertices, faces, mask, rng, material):
    """Separate short stems break up the receding grass line on hard edges."""
    t = vertices[faces]
    x, y = t.mean(axis=1)[:, :2].T
    t = t[(x > -43) & (x < 42) & (y > -38) & (y < 9)]
    a, b, c = t.transpose(1,0,2)
    area = .5*np.linalg.norm(np.cross(b-a, c-a), axis=1)
    # Ignore interior triangles to bound memory during sampling.
    probe = np.concatenate([t[:, :, :2], t[:, :, :2]*.5 + np.roll(t[:, :, :2], 1, axis=1)*.5],axis=1)
    uv = ((probe-ORIGIN)*RES).astype('i')
    near = mask[uv[:,:,1].clip(0,SIZE[1]-1), uv[:,:,0].clip(0,SIZE[0]-1)].max(axis=1) > 0
    indices = np.repeat(np.arange(len(t)), rng.poisson(area*near*4150))
    uv = rng.random((len(indices), 2), dtype='f')
    uv[uv.sum(axis=1) > 1] = 1.-uv[uv.sum(axis=1) > 1]
    pos = a[indices] + (b-a)[indices]*uv[:,0:1] + (c-a)[indices]*uv[:,1:2]
    xy = ((pos[:,:2]-ORIGIN)*RES).astype('i')
    edge = mask[xy[:,1].clip(0,SIZE[1]-1),xy[:,0].clip(0,SIZE[0]-1)] / 255.
    x, y = pos[:,:2].T
    coverage = .94 - .79*edge + .21*np.sin(15*x + 2*np.cos(10*y)) + .18*np.cos(23*y+12*x)
    keep = (edge > .03) & (rng.random(len(edge)) < coverage)
    pos, edge = pos[keep], edge[keep]
    n = len(edge)
    pos[:,2] -= .003
    yaw = rng.uniform(0, 2*np.pi, n)
    width = rng.uniform(.00095,.00215,n)
    up = rng.uniform(.018,.052,n)*(1.-.64*edge)
    slant = rng.uniform(.28,1.18,n)*up
    bend = np.column_stack((np.cos(yaw)*slant, np.sin(yaw)*slant, up))
    yaw += rng.normal(0, .63, n)
    side = np.column_stack((-np.sin(yaw)*width, np.cos(yaw)*width, np.zeros(n)))
    coords = np.stack((pos-side, pos+side, pos+bend), axis=1)
    me = bpy.data.meshes.new('Lawn | Short blades at margin')
    me.vertices.add(n*3)
    me.vertices.foreach_set('co',coords.astype('f').ravel())
    me.loops.add(n*3)
    me.loops.foreach_set('vertex_index',np.arange(n*3,dtype='i'))
    me.polygons.add(n)
    me.polygons.foreach_set('loop_start',np.arange(0,3*n,3,dtype='i'))
    me.update(calc_edges=True)
    rgba = np.ones((n,3,4),'f')
    pigment = np.array([[.114,.191,.051]]) + np.column_stack((.082*edge,-.038*edge,.014*edge))
    pigment *= rng.uniform(.57,1.33,(n,1))
    rgba[:,:,:3] = pigment[:,None,:]*np.array([.41,.41,1.34])[None,:,None]
    attr = me.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
    attr.data.foreach_set('color',rgba.ravel())
    me.materials.append(material)
    ob = bpy.data.objects.new(me.name,me)
    col.objects.link(ob)
    return n


def build(col, path=None):
    """Add unparented grass objects. Return the material for the original turf slot."""
    source = BASE/'Build'/'Garden'/'Terrain.npz' if path is None else Path(path)
    if not source.is_absolute() and not source.is_file():
        source = BASE/source
    with np.load(source) as d:
        vertices, faces = d['xyz'], d['tri'][d['mat']==5]
    mask = _distance(vertices, faces)
    perimeter = mask.copy()
    # The trimmer leaves alternating regrowth and exposed earth at the joint.
    # Vary the physical fringe, root density and soil marks together, in metres.
    row, col_id = np.nonzero(mask)
    x, y = col_id/RES+ORIGIN[0], row/RES+ORIGIN[1]
    damp = (.80+.17*np.sin(5.3*x+1.9*np.sin(6.2*y))+.21*np.cos(7.5*y-2.9*x)+
            .12*np.sin(22.1*x+9.9*y)+.055*np.cos(37.1*y-23*x))
    mask[row,col_id] = np.clip(mask[row,col_id]*np.clip(damp,.43,1.14),0,255)
    material = _ground(mask)
    rng = np.random.default_rng(63107)
    nursery = _tuft(col, rng)
    pos, rot, scale = _scatter(vertices, faces, mask, perimeter, rng)
    _instances(col, nursery, pos, rot, scale)
    short = _fringe(col, vertices, faces, mask, rng, nursery.data.materials[0])
    print('Library Garden lawn:', len(pos), 'patches,', len(nursery.data.vertices)//5*len(pos),
          'instanced blades,', short, 'short stems', flush=True)
    return material

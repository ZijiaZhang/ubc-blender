"""Optional Cycles facade courses for the v071 exterior variant.

Call apply(scene) after Window_Parallax.apply. The same local shader
group fits all five editable tones. No changes to UVs, driver targets,
images, glass reflection, material slots, or library-linked assets.
"""
import bpy

GROUP = 'Window | Continuous posts and header light'
KEY = 'ubc_window_courses'
VERSION = 1


def _courses():
    shared = next((g for g in bpy.data.node_groups
                   if g.library is None and g.bl_idname == 'ShaderNodeTree'
                   and g.get(KEY) == VERSION), None)
    if shared is not None:
        return shared
    tree = bpy.data.node_groups.new(GROUP, 'ShaderNodeTree')
    for direction, name, kind in (
            ('INPUT', 'Room shade', 'Float'),
            ('INPUT', 'Room light', 'Vector'),
            ('INPUT', 'Screened lamp', 'Float'),
            ('INPUT', 'Strength', 'Float'),
            ('OUTPUT', 'Room tone', 'Float'),
            ('OUTPUT', 'Filtered light', 'Vector')):
        socket = tree.interface.new_socket(name=name, in_out=direction,
                                           socket_type='NodeSocket' + kind)
        if name == 'Strength':
            socket.min_value = 0.
            socket.max_value = 1.
            socket.default_value = 1.

    rows = {}

    def node(kind, col, title=''):
        n = tree.nodes.new(kind)
        n.location = ((col - 11) * 226, rows.get(col, 0))
        n.width = 184
        n.label = title
        rows[col] = n.location.y - (461 if kind in (
            'ShaderNodeMapRange', 'ShaderNodeNewGeometry') else 317)
        return n

    def feed(slot, value):
        if isinstance(value, bpy.types.NodeSocket):
            tree.links.new(value, slot)
        else:
            slot.default_value = value

    def scalar(op, col, a, b=None, c=None, title=''):
        n = node('ShaderNodeMath', col, title)
        n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is not None:
                feed(n.inputs[i], v)
        return n.outputs[0]

    def vec(op, col, a, b, title=''):
        n = node('ShaderNodeVectorMath', col, title)
        n.operation = op
        feed(n.inputs[0], a)
        feed(n.inputs[1], b)
        return n.outputs[1 if op == 'DOT_PRODUCT' else 0]

    def separate(col, value):
        n = node('ShaderNodeSeparateXYZ', col)
        feed(n.inputs[0], value)
        return n.outputs

    def ramp(col, value, low, high, bottom, top, title):
        n = node('ShaderNodeMapRange', col, title)
        n.clamp = True
        n.interpolation_type = 'SMOOTHSTEP'
        for i, v in enumerate((value, low, high, bottom, top)):
            feed(n.inputs[i], v)
        return n.outputs[0]

    def mul(col, a, b):
        return scalar('MULTIPLY', col, a, b)

    def sub(col, a, b):
        return scalar('SUBTRACT', col, a, b)

    # Metric packs quarter-cell integers and a 12 pixel margin inside a
    # 256 pixel tile. Do not use the individual tile number to phase a row.
    uv = node('ShaderNodeUVMap', 0, 'Packed aperture')
    uv.uv_map = 'Metric'
    raw = separate(1, uv.outputs[0])
    u = scalar('FRACT', 2, raw[0])
    v = scalar('FRACT', 2, raw[1])
    low = scalar('MINIMUM', 3, u, v)
    aperture = scalar('GREATER_THAN', 4, low, .01, title='Exclude guard texel')
    layers = scalar('FLOOR', 3, mul(2, raw[1], .25))
    height = mul(4, layers, .125)
    use = ramp(5, height, .90, 1.38, 0., 1., 'Fade short transoms')
    band = sub(5, scalar('FLOOR', 4, raw[1]), mul(4, layers, 4.))
    home = scalar('GREATER_THAN', 6, band, 1.5)
    span = scalar('MULTIPLY_ADD', 7, home, -1.8, 5.4, 'Repeat distance in metres')
    # head = Position.z + gap. Projecting from the same surface point
    # cancels Position.z exactly. Keep the small difference in metres.
    gap = mul(5, sub(3, 244./256., v), mul(4, height, 256./232.))
    geometry = node('ShaderNodeNewGeometry', 0, 'World space')
    normal = geometry.outputs['True Normal']
    eye = geometry.outputs['Incoming']
    up = (0., 0., 1.)
    right = vec('CROSS_PRODUCT', 1, up, normal, 'Horizontal tangent')
    x = vec('DOT_PRODUCT', 2, geometry.outputs['Position'], right, 'Along the facade')
    incidence = scalar('MAXIMUM', 2, vec('DOT_PRODUCT', 1, normal, eye), .26)
    dx = scalar('DIVIDE', 3, vec('DOT_PRODUCT', 2, eye, right), incidence)
    dz = scalar('DIVIDE', 3, vec('DOT_PRODUCT', 2, eye, up), incidence)
    upright = scalar('LESS_THAN', 4, scalar('ABSOLUTE', 3,
                     vec('DOT_PRODUCT', 2, normal, up)), .076)
    inputs = node('NodeGroupInput', 6).outputs
    gate = mul(8, mul(7, aperture, use), mul(7, upright, inputs['Strength']))

    # World x is on a single continuous run for coplanar panes. The
    # near post and deeper lamp follow separate rays behind the glass.
    def phase(distance, label):
        projected = scalar('MULTIPLY_ADD', 6, dx, -distance, x, label)
        return scalar('FRACT', 9, scalar('DIVIDE', 8, projected, span))

    p = phase(.78, 'Post plane 780 mm')
    edge = mul(12, span, scalar('MINIMUM', 11, p, sub(10, 1., p)))
    post = ramp(13, edge, .043, .083, .76, 0., '126 mm post with soft edge')
    visibility = sub(15, 1., mul(14, gate, post))
    q = phase(1.8, 'Light plane 1800 mm')
    lateral = scalar('ABSOLUTE', 11, sub(10, q, .5))
    length = ramp(12, lateral, .304, .316, 1., 0., '19 to 81 percent of span')
    below = scalar('MULTIPLY_ADD', 7, dz, 1.8, gap, 'Below head at lamp plane')
    dy = scalar('ABSOLUTE', 9, sub(8, below, .22))
    core = ramp(10, dy, .018, .042, 1., 0., '60 mm strip')
    halo = ramp(10, dy, .018, .14, .14, 0., 'Soft falloff')
    profile = scalar('ADD', 11, core, halo)
    gain = scalar('MULTIPLY_ADD', 12, home, -.40, .48, 'Subdued in residences')
    lamp = mul(15, mul(14, gate, mul(13, profile, length)),
               mul(14, inputs['Screened lamp'], gain))
    warm = vec('MULTIPLY', 16, (1., .791, .538), lamp, 'Warm light')
    radiance = vec('ADD', 17, inputs['Room light'], warm)
    out = node('NodeGroupOutput', 19)
    feed(out.inputs['Room tone'], mul(18, inputs['Room shade'], visibility))
    feed(out.inputs['Filtered light'], vec('MULTIPLY', 18, radiance, visibility))
    tree[KEY] = VERSION
    return tree


def _source(slot):
    return slot.links[0].from_socket if slot.is_linked else None


def _input(slot, expected_type, operation, index=0):
    source = _source(slot)
    if source is None:
        return None
    n = source.node
    if n.bl_idname != expected_type or n.operation != operation:
        return None
    return n.inputs[index]


def _ports(tree):
    """Recognise the driven Window_Parallax.finish graph structurally.

    Shade enters before the existing blind and veil mixes. The other
    splice is on the light contribution before the sky wash. These two
    paths are independent, so the group has no feedback connection.
    """
    shader = next((n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if shader is None or tree.nodes.get('Window night') is None:
        return None
    daylight = shader.inputs['Base Color']
    for kind in ('ShaderNodeVectorMath', 'ShaderNodeMath', 'ShaderNodeMath'):
        for operation in ('ADD', 'MULTIPLY'):
            daylight = _input(daylight, kind, operation)
            if daylight is None:
                return None
    # Emission = radiance + sky. Radiance includes photo * energy *
    # weight. Reuse the screened energy BEFORE the far-wall weight. The
    # new light is on a shallower plane, controlled by the same dimmer.
    light = _input(shader.inputs['Emission Color'], 'ShaderNodeVectorMath', 'ADD')
    if light is None:
        return None
    photo_term = _input(light, 'ShaderNodeVectorMath', 'ADD')
    if photo_term is None:
        return None
    energy = _input(photo_term, 'ShaderNodeVectorMath', 'MULTIPLY', 1)
    if energy is None:
        return None
    screened = _input(energy, 'ShaderNodeMath', 'MULTIPLY')
    if screened is None or not all(slot.is_linked for slot in (daylight, light, screened)):
        return None
    return daylight, light, _source(screened), shader


def apply(scene):
    """Install one reusable group on the five local production finishes.

    The scene's existing night driver supplies the phase. Setting Strength
    to zero restores the original room shade and radiance on a material.
    """
    report = dict(installed=0, existing=0, skipped=[], status='pending testing')
    for i in range(5):
        label = 'Parallax | Window ' + str(i)
        mat = bpy.data.materials.get(label)
        if mat is None or mat.library is not None or not mat.users or not mat.use_nodes:
            report['skipped'].append(label)
            continue
        tree = mat.node_tree
        if (tree is None or tree.library is not None or
                not getattr(mat, 'is_editable', True) or not getattr(tree, 'is_editable', True)):
            report['skipped'].append(label)
            continue
        if any(n.type == 'GROUP' and n.node_tree and n.node_tree.get(KEY) == VERSION
               for n in tree.nodes):
            report['existing'] += 1
            continue
        ports = _ports(tree)
        if ports is None:
            report['skipped'].append(label)
            continue
        day, light, phase, shader = ports
        group = tree.nodes.new('ShaderNodeGroup')
        group.node_tree = _courses()
        group.name = 'Window courses'
        group.label = 'World-aligned posts and header light'
        group.width = 253
        group.location = (shader.location.x - 837, shader.location.y - 1779)
        for socket, prev in (('Room shade', _source(day)),
                             ('Room light', _source(light)),
                             ('Screened lamp', phase)):
            tree.links.new(prev, group.inputs[socket])
        tree.links.new(group.outputs['Room tone'], day)
        tree.links.new(group.outputs['Filtered light'], light)
        report['installed'] += 1
    return report

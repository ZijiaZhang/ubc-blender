"""Save a material-only complement to v071, with all mesh libraries left in place.

blender -b Blender/UBC_Phase2_v071.blend --python-exit-code 1 -P Scripts/Build_UltraFinishes.py
"""
from pathlib import Path
import json
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Window_Courses

ROOT = HERE.parent
SOURCE = ROOT / 'Blender/UBC_Phase2_v071.blend'
TARGET = SOURCE.with_name(SOURCE.stem + '_Ultra.blend')
FAMILIES = ROOT / 'Godot/World/Street/FinishFamilies.json'
RECORD = ROOT / 'Documentation/Previews/v071/UltraFinishes.json'
RAIN = 'Exterior rain'
# World frequencies in cycles per metre, bump distance (m), dry variation,
# maximum reduction in roughness and maximum diffuse darkening when damp.
FINISH = {
    'zinc':     ((96, 96, 64),     .00026, .135, .14, .037),
    'paving':   ((64, 64, 64),     .00187, .185, .50, .334),
    'alloy':    ((23, 23, 238),    .00009, .096, .10, .020),
    'paint':    ((268, 268, 268),  .00011, .071, .18, .038),
    'stone':    ((57, 57, 46),     .00141, .168, .32, .244),
    'concrete': ((102, 102, 102),  .00093, .157, .39, .292),
}


def group_for(family, scene):
    scale, height, variance, gloss, stain = FINISH[family]
    tree = bpy.data.node_groups.new('Street finish | ' + family.title(), 'ShaderNodeTree')
    for direction in ('INPUT', 'OUTPUT'):
        for name, kind in (('Base Color', 'Color'), ('Roughness', 'Float'), ('Normal', 'Vector')):
            tree.interface.new_socket(name=name, in_out=direction, socket_type='NodeSocket' + kind)
    link = tree.links.new

    def node(kind, x, y, label):
        n = tree.nodes.new(kind)
        n.location = (x, y)
        n.label = label
        return n

    def math(op, x, y, args, label):
        n = node('ShaderNodeMath', x, y, label)
        n.operation = op
        for sock, v in zip(n.inputs, args):
            if isinstance(v, bpy.types.NodeSocket):
                link(v, sock)
            else:
                sock.default_value = v
        return n.outputs[0]

    src = node('NodeGroupInput', -300, 550, 'Existing finish').outputs
    out = node('NodeGroupOutput', 900, 350, 'Exposed finish').inputs
    point = node('ShaderNodeNewGeometry', -1100, 80, 'Site metres')
    freq = node('ShaderNodeVectorMath', -875, 80, 'Grain axis')
    freq.operation = 'MULTIPLY'
    link(point.outputs['Position'], freq.inputs[0])
    freq.inputs[1].default_value = scale
    grain = node('ShaderNodeTexNoise', -660, 80, 'Microrelief')
    grain.inputs['Scale'].default_value = 1.
    grain.inputs['Detail'].default_value = 2.
    link(freq.outputs[0], grain.inputs['Vector'])
    fac = grain.outputs['Fac']
    relief = node('ShaderNodeBump', 567, -360, 'Face texture')
    relief.inputs['Strength'].default_value = .26
    relief.inputs['Distance'].default_value = height
    link(fac, relief.inputs['Height'])
    link(src['Normal'], relief.inputs['Normal'])
    link(relief.outputs[0], out['Normal'])

    # One scene binding per shared finish, independent of object count.
    rain = node('ShaderNodeValue', -639, -421, RAIN).outputs[0]
    d = rain.driver_add('default_value').driver
    d.type = 'AVERAGE'
    variable = d.variables.new()
    variable.name = 'rain'
    variable.type = 'SINGLE_PROP'
    target = variable.targets[0]
    target.id_type = 'SCENE'
    target.id = scene
    target.data_path = '["' + RAIN + '"]'
    pore = math('MULTIPLY_ADD', -380, -172, (fac, -.38, 1.), 'Pore retention')
    damp = math('MULTIPLY', -133, -172, (pore, rain), 'Moisture')
    dry = math('MULTIPLY_ADD', -380, 104, (fac, variance, -.5 * variance), 'Dry variation')
    shift = math('MULTIPLY_ADD', 92, 79, (damp, -gloss, dry), 'Water film')
    rough = math('ADD', 320, 179, (src['Roughness'], shift), 'Roughness')
    floor = math('MAXIMUM', 573, 179, (rough, .098), 'Limit glints')
    floor.node.use_clamp = True
    link(floor, out['Roughness'])
    color = node('ShaderNodeMixRGB', 558, 507, 'Wet pigment')
    color.blend_type = 'MULTIPLY'
    link(damp, color.inputs[0])
    link(src['Base Color'], color.inputs[1])
    color.inputs[2].default_value = (1. - stain, 1. - .93 * stain, 1. - .83 * stain, 1.)
    link(color.outputs[0], out['Base Color'])
    return tree


def coat(material, family, scene, groups):
    tree = material.node_tree
    if not material.use_nodes or not tree or tree.library or not tree.is_editable:
        return False
    shaders = [n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED']
    if len(shaders) != 1:
        return False
    shader = shaders[0]
    if family not in groups:
        groups[family] = group_for(family, scene)
    g = tree.nodes.new('ShaderNodeGroup')
    g.node_tree = groups[family]
    g.width = 210
    g.location = (shader.location.x - 334, shader.location.y - 620)
    for name in ('Base Color', 'Roughness', 'Normal'):
        slot = shader.inputs[name]
        if slot.is_linked:
            tree.links.new(slot.links[0].from_socket, g.inputs[name])
        elif name == 'Normal':
            geo = tree.nodes.new('ShaderNodeNewGeometry')
            geo.location = (g.location.x - 217, g.location.y - 95)
            tree.links.new(geo.outputs['Normal'], g.inputs[name])
        else:
            g.inputs[name].default_value = slot.default_value
        tree.links.new(g.outputs[name], slot)
    return True


def build():
    if Path(bpy.data.filepath).resolve() != SOURCE.resolve():
        raise RuntimeError('Load ' + SOURCE.name + ' as the source')
    if TARGET.exists():
        raise FileExistsError(TARGET)
    scene = bpy.context.scene
    names = json.loads(FAMILIES.read_text(encoding='utf8'))
    roles = {name: family for family in FINISH for name in names[family]}
    report = dict(source=SOURCE.name, saved=TARGET.name, windows=Window_Courses.apply(scene),
                  finishes={k: [] for k in FINISH}, skipped=[], status='Pending user testing')
    if not (report['windows']['installed'] or report['windows']['existing']):
        raise RuntimeError('Cannot locate editable parallax windows. ' + str(report['windows']))
    if RAIN not in scene:
        scene[RAIN] = 0.
        scene.id_properties_ui(RAIN).update(min=0., max=1., default=0.,
            description='Moisture on selected paving, masonry, metal and coated street furniture')
    groups = {}
    for m in list(bpy.data.materials):
        if m.library or not m.users or m.name not in roles:
            continue
        family = roles[m.name]
        if m.is_editable and coat(m, family, scene, groups):
            report['finishes'][family].append(m.name)
        else:
            report['skipped'].append(m.name)
    scene['Ultra finishes'] = 'v071 | Window courses and exterior microrelief'
    scene['Testing'] = report['status']
    for station in ('SauderGlass', 'BarberEastGlass', 'BarberEntryClose'):
        camera = scene.objects.get(station)
        if camera and camera.type == 'CAMERA':
            scene.camera = camera
            break
    report['camera'] = scene.camera.name if scene.camera else None
    print('Window courses', report['windows'], flush=True)
    print('Finishes', {k: len(v) for k,v in report['finishes'].items()}, flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET), compress=True, relative_remap=True)
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


if __name__ == '__main__':
    build()


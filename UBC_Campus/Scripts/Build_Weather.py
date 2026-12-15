"""Optional v071 Cycles edition with continuous HDR sky control.

Run on UBC_Phase2_v071_Ultra.blend. All new values are stored in the
separate Weather file. No persistent Python handler is required.
"""
from pathlib import Path
import json
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Exterior_Light

ROOT = HERE.parent
SOURCE = ROOT / 'Blender/UBC_Phase2_v071_Ultra.blend'
TARGET = ROOT / 'Blender/UBC_Phase2_v071_Weather.blend'
CLOUD = 'Exterior cloud'
SUN = 'kloofendal_48d_partly_cloudy_puresky'


def install(scene):
    weather = json.loads((ROOT / 'Documentation/Previews/v009/Build.json').read_text(encoding='utf8'))['weather']
    if not scene.world or 'Exterior night' not in scene or 'Exterior rain' not in scene:
        raise RuntimeError('Select the v071 Ultra source scene with the driven evening sky.')
    if scene.world.library:
        scene.world = scene.world.copy()
    world = scene.world
    tree = world.node_tree
    existing = next((n for n in tree.nodes if n.type == 'TEX_ENVIRONMENT' and n.image
                     and 'overcast' in n.image.name.lower() and n.outputs['Color'].is_linked), None)
    if existing is None:
        raise RuntimeError('The source no longer has the expected Summer cloud environment')
    destinations = [link.to_socket for link in existing.outputs['Color'].links]
    world.name = 'Point Grey | Sun, cloud and evening'
    scene[CLOUD] = 1.
    scene.id_properties_ui(CLOUD).update(min=0., max=1., soft_min=0., soft_max=1., default=1.,
        description='Daytime sky. 0 direct sunlight, 0.5 broken cloud, 1 original overcast')
    source = ROOT / 'Textures/Garden' / SUN / (SUN + '.hdr')
    image = bpy.data.images.load(str(source), check_existing=True)
    if not image.packed_file:
        image.pack()

    link = tree.links.new
    def create(kind, name, x, y):
        node = tree.nodes.new(kind)
        node.label = name
        node.location = (x, y)
        return node

    # Match the same coordinate mapping as the existing overcast HDR. Both
    # historical day studies share a rotation of 84 degrees around Z.
    x, y = existing.location
    sky = create('ShaderNodeTexEnvironment', 'Daylight | 48 degrees', x, y - 340)
    sky.image = image
    sky.projection = existing.projection
    sky.interpolation = existing.interpolation
    vector = existing.inputs['Vector']
    if vector.is_linked:
        link(vector.links[0].from_socket, sky.inputs['Vector'])
    else:
        sky.inputs['Vector'].default_value = vector.default_value
    # Transfer v009 exposure compensation to the daylight radiance only.
    # The saved camera, overcast world, wet surfaces and lamps stay fixed.
    gain = create('ShaderNodeVectorMath', 'Summer sun exposure', x + 320, y - 340)
    gain.operation = 'SCALE'
    gain.inputs['Scale'].default_value = 2. ** (float(weather['ev']) - scene.view_settings.exposure)
    link(sky.outputs['Color'], gain.inputs[0])
    clouds = create('ShaderNodeValue', CLOUD, x - 530, y - 790)
    d = clouds.outputs[0].driver_add('default_value').driver
    d.type = 'AVERAGE'
    var = d.variables.new()
    var.name = 'cloud'
    var.type = 'SINGLE_PROP'
    target = var.targets[0]
    target.id_type = 'SCENE'
    target.id = scene
    target.data_path = '["' + CLOUD + '"]'
    clear = create('ShaderNodeMath', 'Direct daylight fraction', x - 309, y - 790)
    clear.operation = 'SUBTRACT'
    clear.inputs[0].default_value = 1.
    link(clouds.outputs[0], clear.inputs[1])
    evening = create('ShaderNodeValue', 'Exterior night', x - 530, y - 1030)
    Exterior_Light.bind(evening.outputs[0], scene)
    fade = create('ShaderNodeMapRange', 'Return to evening sky', x - 309, y - 1060)
    fade.interpolation_type = 'SMOOTHSTEP'
    fade.clamp = True
    for socket, value in zip(list(fade.inputs)[1:5], (.28, .66, 1., 0.)):
        socket.default_value = value
    link(evening.outputs[0], fade.inputs[0])
    fraction = create('ShaderNodeMath', 'Daylight after dusk fade', x, y - 790)
    fraction.operation = 'MULTIPLY'
    fraction.use_clamp = True
    link(clear.outputs[0], fraction.inputs[0])
    link(fade.outputs[0], fraction.inputs[1])
    mix = create('ShaderNodeMixRGB', 'Exterior cloud | HDR sky', x + 572, y - 400)
    mix.blend_type = 'MIX'
    mix.use_clamp = False
    link(fraction.outputs[0], mix.inputs[0])
    link(existing.outputs['Color'], mix.inputs[1])
    link(gain.outputs[0], mix.inputs[2])
    for dest in destinations:
        link(mix.outputs[0], dest)
    # Only move the existing output chain in the node editor, never its
    # values or its night drivers.
    for node in tree.nodes:
        if node.type in {'BACKGROUND', 'OUTPUT_WORLD'} or node in [s.node for s in destinations]:
            node.location.x += 1040
    print('Weather:', existing.image.name, image.name, 'sky gain', gain.inputs['Scale'].default_value,
          'scene', scene.name, 'exposure', scene.view_settings.exposure, flush=True)


if __name__ == '__main__':
    if Path(bpy.data.filepath).resolve() != SOURCE.resolve():
        raise RuntimeError('Load ' + SOURCE.name)
    if TARGET.exists():
        raise FileExistsError(TARGET)
    install(bpy.context.scene)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'PROPERTIES' and not area.spaces.active.pin_id:
                area.spaces.active.context = 'SCENE'
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET), compress=True, relative_remap=True)


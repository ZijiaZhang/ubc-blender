"""July sunset rig for UBC_Phase2_v071_Weather.blend, Blender 4.5.

Run the file in Blender's Text Editor, or launch Blender with
    blender UBC_Phase2_v071_Weather.blend --python Evening_Light.py
Add -- --reset to restore a scene with an installed rig. In Python call
install(bpy.context.scene) or reset(bpy.context.scene). No file is saved.

Sun position at 49.2668508422 N, 123.2537973918 W, 15 July 2026,
20:15 Vancouver time (UTC-07). NOAA/Meeus solar position with standard
refraction. True azimuth 294.30970 degrees minus EPSG:32610 meridian
convergence -0.192317 gives grid azimuth 294.50202 degrees. Apparent
elevation 7.54718 degrees. The vector is in Blender world axes already.
Colour, extinction and lamp strength are artistic choices.
"""
import argparse
import math
import sys

import bpy
from mathutils import Vector


TO_SUN = Vector((-0.90206380, 0.41113263, 0.13134252)).normalized()
WEATHER = ('Exterior cloud', 'Exterior night', 'Exterior rain')
SOURCE = '_ubc_evening_source'
STATE = '_ubc_evening_weather'
SKY = '_ubc_evening_sky'
SUN = '_ubc_evening_sun'


def tint_sky(world):
    """Keep the cloud texture and its native night falloff on a private copy."""
    tree = world.node_tree
    nodes = tree.nodes
    link = tree.links.new
    background = next(n for n in nodes if n.type == 'BACKGROUND')
    base = background.inputs['Color'].links[0].from_socket
    x, y = background.location

    def node(kind, label, dx, dy):
        n = nodes.new('ShaderNode' + kind)
        n.label = label
        n.location = (x + dx, y + dy)
        return n

    # Scene cloud = 1 selects the overcast HDR and excludes the noon sun.
    # The low sun below supplies all directional light. No second solar disc.
    ray = node('TexCoord', 'Unrotated world direction', -1020, -1100)
    height = node('SeparateXYZ', 'Elevation sine', -820, -1100)
    link(ray.outputs['Generated'], height.inputs[0])
    sky = node('ValToRGB', 'Horizon haze to blue zenith', -605, -1100)
    link(height.outputs['Z'], sky.inputs['Fac'])
    ramp = sky.color_ramp
    ramp.interpolation = 'EASE'
    ramp.elements[0].color = (2.65, 1.58, 1.05, 1.)
    ramp.elements.new(.18).color = (1.25, 1.26, 1.38, 1.)
    ramp.elements.new(.55).color = (.51, .80, 1.33, 1.)
    ramp.elements[-1].color = (.34, .60, 1.11, 1.)

    angle = node('VectorMath', 'Toward the setting sun', -808, -1385)
    angle.operation = 'DOT_PRODUCT'
    angle.inputs[1].default_value = TO_SUN
    link(ray.outputs['Generated'], angle.inputs[0])
    mask = node('Math', 'Sunward hemisphere', -603, -1385)
    mask.operation = 'MAXIMUM'
    mask.inputs[1].default_value = 0.
    link(angle.outputs['Value'], mask.inputs[0])
    glow = node('Math', 'Broad sky scattering', -421, -1385)
    glow.operation = 'POWER'
    glow.inputs[1].default_value = 7.
    link(mask.outputs[0], glow.inputs[0])
    tint = node('MixRGB', 'Sunward haze', -208, -1110)
    tint.blend_type = 'ADD'
    link(glow.outputs[0], tint.inputs[0])
    link(sky.outputs[0], tint.inputs[1])
    tint.inputs[2].default_value = (1.28, .50, .12, 1.)
    colour = node('MixRGB', 'Evening cloud colour', 0, -510)
    colour.blend_type = 'MULTIPLY'
    colour.inputs[0].default_value = 1.
    link(base, colour.inputs[1])
    link(tint.outputs[0], colour.inputs[2])
    link(colour.outputs[0], background.inputs['Color'])
    for n in nodes:
        if n.type in {'BACKGROUND', 'OUTPUT_WORLD'}:
            n.location.x += 250


def reset(scene):
    """Restore this scene's previous weather and unlink only this rig."""
    source = scene.get(SOURCE)
    if source is None:
        return
    sky, sun = scene.get(SKY), scene.get(SUN)
    if scene.world == sky:
        scene.world = source
    for name, value in zip(WEATHER, scene[STATE]):
        scene[name] = float(value)
    for key in (SKY, SUN, STATE, SOURCE):
        if key in scene:
            del scene[key]
    if sun is not None and scene.collection.objects.get(sun.name) == sun:
        scene.collection.objects.unlink(sun)
        if not sun.users:
            lamp = sun.data
            bpy.data.objects.remove(sun)
            if not lamp.users:
                bpy.data.lights.remove(lamp)
    if sky is not None and not sky.users:
        bpy.data.worlds.remove(sky)
    scene.update_tag()


def install(scene):
    """Apply one reversible rig. Reapplying never accumulates suns or sky nodes."""
    if not scene.world or any(name not in scene for name in WEATHER):
        raise ValueError('Open the UBC v071 Weather scene first.')
    reset(scene)
    scene[STATE] = [float(scene[key]) for key in WEATHER]
    scene[SOURCE] = scene.world
    try:
        sky = scene.world.copy()
        sky.use_fake_user = False
        sky.name = 'Point Grey | July evening'
        scene[SKY] = sky
        tint_sky(sky)
        scene.world = sky
        scene['Exterior cloud'] = 1.
        scene['Exterior night'] = .53
        scene['Exterior rain'] = 0.
        lamp = bpy.data.lights.new('Point Grey | 20.15 PDT', 'SUN')
        sun = bpy.data.objects.new('Point Grey | Sunset', lamp)
        scene[SUN] = sun
        scene.collection.objects.link(sun)
        sun.rotation_euler = (-TO_SUN).to_track_quat('-Z', 'Y').to_euler()
        lamp.angle = math.radians(.53)
        lamp.energy = 3.1
        lamp.color = (1., .484, .172)
        scene.update_tag()
        return sun
    except Exception:
        reset(scene)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reset', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    scene = bpy.context.scene
    if args.reset:
        reset(scene)
    else:
        install(scene)
    bpy.context.view_layer.update()


if __name__ == '__main__':
    main()

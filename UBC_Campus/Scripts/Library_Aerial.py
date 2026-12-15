"""A summer evening over the academic core. Use Blender 4.5 with v071 Ultra.

Run in background using --python Scripts/Library_Aerial.py. The temporary
scene shares the authored geometry. No .blend or device preferences are saved.
"""
from pathlib import Path
import math
import sys
from types import SimpleNamespace

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import Evening_Light
import Garden_Render

OUTPUT = HERE.parent / "Build/Post/Aerial"
SHOT = dict(name="21_LibraryEveningAerial", eye=(-245, 158, 252), target=(19, -18, 94),
            lens=45.3, w=4800, h=3200, ev=.86, energy=7.4, sky=.297,
            color=(1., .51, .217), samples=128, final=True)


def evening_hands(ob):
    """Pose only the two hand boxes from Real_CLCK on a private render copy."""
    clone = ob.copy()
    clone.data = ob.data.copy()
    verts = clone.data.vertices
    # The first 48-sided spindle follows the two 8-vertex hand boxes.
    pivot = sum((verts[i].co for i in range(16, 112)), Vector()) / 96
    axis = (verts[64].co - verts[16].co).normalized()
    for base, old, new in ((0, 1.003, -math.tau * 8.25/12), (8, -.948, -math.pi/2)):
        rotation = Matrix.Rotation(new - old, 3, axis)
        for i in range(base, base+8):
            v = verts[i]
            v.co = pivot + rotation @ (v.co - pivot)
    clone.data.update()
    return clone


def prepare(focus_world=None, radius=495.):
    source = bpy.context.scene
    frame = source.objects["EPSG 32610 · Garden frame"].matrix_world.copy()
    source["Exterior rain"] = 0.
    source["Exterior cloud"] = 1.
    source["Exterior night"] = .61
    source.update_tag()
    scene = bpy.data.scenes.new("Above Library Garden")
    opt = SimpleNamespace(cpu=False, samples=8, width=1024,
                          sky="kloofendal_overcast_puresky", rot=84., ev=.5)
    Garden_Render.setup(scene, opt)
    if scene.cycles.device != 'GPU':
        raise RuntimeError("Enable an OptiX render device first")
    Garden_Render.lighting(scene, opt)
    Evening_Light.tint_sky(scene.world)
    for key in Evening_Light.WEATHER:
        scene[key] = source[key]
    scene.cycles.use_light_tree = False
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.seed = 137
    scene.cycles.max_bounces = 7
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.render.use_persistent_data = True
    scene.render.image_settings.color_depth = '8'
    scene.render.image_settings.compression = 20
    for prop in ('use_stamp_filename','use_stamp_date','use_stamp_time','use_stamp_frame',
                 'use_stamp_render_time','use_stamp_memory'):
        setattr(scene.render, prop, False)
    # Keep the original collection visibility, including every terrain surface.
    visible = {}
    def walk(layer):
        if layer.exclude or layer.collection.hide_render:
            return
        for ob in layer.collection.objects:
            if not ob.hide_render and ob.type in {'MESH','CURVE','FONT','SURFACE'}:
                visible[ob.as_pointer()] = ob
        for child in layer.children:
            walk(child)
    walk(source.view_layers[0].layer_collection)
    centre = Vector(focus_world) if focus_world is not None else frame @ Vector((15., -30., 92.))
    keep = []
    for ob in visible.values():
        world = ob.matrix_world
        corners = [world @ Vector(v) for v in ob.bound_box]
        if any(max(p[i] for p in corners) < centre[i]-radius or
               min(p[i] for p in corners) > centre[i]+radius for i in (0,1)):
            continue
        if ob.name.startswith("CLCK | ") and ob.name.endswith(" | Hands"):
            ob = evening_hands(ob)
            print("20:15", ob.name, flush=True)
        if any(m.type == 'NODES' for m in ob.modifiers):
            # Only the garden needs to resolve individual blades at this height.
            if ob.name.startswith(('Leaf litter |','Margins | Campus','Lawn | Short blades')):
                continue
            ob = ob.copy()
            for modifier in ob.modifiers:
                if modifier.type != 'NODES':
                    continue
                tree = modifier.node_group.copy()
                modifier.node_group = tree
                for node in list(tree.nodes):
                    if node.bl_idname != 'GeometryNodeInstanceOnPoints':
                        continue
                    sel = node.inputs['Selection']
                    dist = tree.nodes.new('ShaderNodeVectorMath')
                    dist.operation = 'DISTANCE'
                    pos = tree.nodes.new('GeometryNodeInputPosition')
                    tree.links.new(pos.outputs[0], dist.inputs[0])
                    dist.inputs[1].default_value = world.inverted() @ centre
                    near = tree.nodes.new('ShaderNodeMath')
                    near.operation = 'LESS_THAN'
                    near.inputs[1].default_value = 112. if 'Shrub' in ob.name else 65.
                    tree.links.new(dist.outputs['Value'], near.inputs[0])
                    both = tree.nodes.new('FunctionNodeBooleanMath')
                    both.operation = 'AND'
                    if sel.links:
                        tree.links.new(sel.links[0].from_socket, both.inputs[0])
                    else:
                        both.inputs[0].default_value = sel.default_value
                    tree.links.new(near.outputs[0], both.inputs[1])
                    tree.links.new(both.outputs[0], sel)
        keep.append(ob)
    print("Aerial subset",len(keep),len(visible),flush=True)
    for ob in keep:
        scene.collection.objects.link(ob)
    light = bpy.data.lights.new('July 15 · 20.15 PDT', 'SUN')
    light.angle = math.radians(.534)
    sun = bpy.data.objects.new(light.name,light)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (-Evening_Light.TO_SUN).to_track_quat('-Z','Y').to_euler()
    c = bpy.data.cameras.new('Library core')
    c.sensor_fit = 'HORIZONTAL'
    c.clip_start, c.clip_end = .25, 1800.
    scene.camera = bpy.data.objects.new(c.name,c)
    scene.collection.objects.link(scene.camera)
    return scene, frame, light


def render(scene, frame, sun, out, name, eye, target, lens, w=1040, h=780,
           shift=0., ev=.55, energy=5.25, sky=.172, color=(1.,.542,.258), samples=8, final=False):
    out.mkdir(parents=True, exist_ok=True)
    cam = scene.camera
    cam.location = frame @ Vector(eye)
    cam.rotation_euler = ((frame @ Vector(target))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens, cam.data.shift_y = lens, shift
    scene.view_settings.exposure = ev
    sun.energy, sun.color = energy, color
    bg = next(n for n in scene.world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Strength'].default_value = sky
    scene.render.resolution_x, scene.render.resolution_y = w,h
    scene.render.filter_size = 1.18
    scene.cycles.samples = samples
    scene.cycles.adaptive_threshold = .008 if final else .034
    scene.cycles.adaptive_min_samples = 16 if final else 4
    scene.cycles.denoiser = 'OPENIMAGEDENOISE' if final else 'OPTIX'
    scene.cycles.denoising_prefilter = 'ACCURATE'
    if hasattr(scene.cycles,'denoising_use_gpu'):
        scene.cycles.denoising_use_gpu = False
    scene.render.filepath = str(out/(name+'.png'))
    print('Aerial render',name,scene.cycles.device,w,h,eye,target,lens,flush=True)
    bpy.ops.render.render(write_still=True, scene=scene.name)
    print('Finished aerial',name,flush=True)


if __name__ == "__main__":
    render(*prepare(), OUTPUT, **SHOT)

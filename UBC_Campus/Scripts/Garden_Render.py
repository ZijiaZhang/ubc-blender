"""Reproducible Blender Cycles previews. Can render directly from a reopened v003 file."""
import bpy, argparse,sys,math
from pathlib import Path
from mathutils import Vector
BASE=Path(__file__).resolve().parents[1]
def args():
    p=argparse.ArgumentParser()
    p.add_argument('--views',default='Mall')
    p.add_argument('--width',type=int,default=1120)
    p.add_argument('--samples',type=int,default=12)
    p.add_argument('--dir',default='Build/Garden')
    p.add_argument('--save',action='store_true')
    p.add_argument('--sky',default='kloofendal_48d_partly_cloudy_puresky')
    p.add_argument('--rot',type=float,default=84.)
    p.add_argument('--ev',type=float,default=-.6)
    p.add_argument('--quick',action='store_true')
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--before',action='store_true',help='Bypass weathering layers only, in memory')
    p.add_argument('--override-light',action='store_true',help='Replace the saved environment in memory')
    p.add_argument('--rough',action='store_true')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
def lighting(scene,opt):
    scene.world=bpy.data.worlds.new('Point Grey | Daylight')
    w=scene.world;w.use_nodes=True;tree=w.node_tree;link=tree.links.new
    bg=tree.nodes.get('Background')
    coord=tree.nodes.new('ShaderNodeTexCoord');coord.location=(-940,300)
    mapping=tree.nodes.new('ShaderNodeMapping');mapping.location=(-710,300)
    env=tree.nodes.new('ShaderNodeTexEnvironment');env.location=(-430,300)
    env.image=bpy.data.images.load(str(BASE/'Textures'/'Garden'/opt.sky/(opt.sky+'.hdr')))
    mapping.inputs['Rotation'].default_value.z=math.radians(opt.rot)
    link(coord.outputs['Generated'],mapping.inputs[0]);link(mapping.outputs[0],env.inputs['Vector'])
    link(env.outputs[0],bg.inputs[0])
    w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=2048
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=opt.ev
def setup(scene,opt):
    scene.render.engine='CYCLES'
    cyc=scene.cycles;cyc.device='CPU'
    if not opt.cpu:
        try:
            pref=bpy.context.preferences.addons['cycles'].preferences
            pref.compute_device_type='OPTIX';pref.get_devices()
            for device in pref.devices:device.use=device.type=='OPTIX'
            if any(dev.use for dev in pref.devices):cyc.device='GPU'
        except (RuntimeError,TypeError):pass
    print('Device',cyc.device,flush=True)
    cyc.use_denoising=True
    cyc.denoiser='OPTIX' if opt.samples<30 and cyc.device=='GPU' else 'OPENIMAGEDENOISE'
    cyc.denoising_input_passes='RGB_ALBEDO_NORMAL'
    cyc.samples=opt.samples;cyc.adaptive_threshold=.035 if opt.samples<30 else .009
    cyc.max_bounces=7;cyc.diffuse_bounces=3;cyc.glossy_bounces=4
    cyc.transparent_max_bounces=24;cyc.transmission_bounces=5
    cyc.sample_clamp_indirect=5.;cyc.use_light_tree=True
    scene.render.resolution_x=opt.width;scene.render.resolution_y=int(opt.width*.625);scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='16' if opt.samples>=30 else '8'
    scene.render.film_transparent=False
def views(col,d):
    def cam(name,p,q,lens,shift):
        c=bpy.data.cameras.new(name);c.lens=lens;c.clip_end=700;c.shift_y=shift;c.clip_start=.08
        o=bpy.data.objects.new(name,c);col.objects.link(o);o.location=p
        o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        c.dof.focus_distance=(Vector(q)-Vector(p)).length
        c.dof.aperture_fstop=8.;c.dof.use_dof=True
    def eye(name,n,x,y,lens,sh):
        a,b,z=d['cameras'][n]
        cam(name,(a,b,z+1.65),(x,y,z+1.65),lens,sh)
    eye('Mall',0,16,-11.3,33.5,.143)
    eye('West',1,16,-9.8,33,.142)
    eye('Oak',2,20,-12,35,.154)
    eye('Water',13,14,-11,22,.244)
    eye('Lawn',4,15,-14,18,.282)
    eye('Library',7,40,-16.8,36,.204)
    eye('Glade',8,11,-10.7,26,.199)
    eye('Pool',9,10,-9,26,.199)
    eye('Axis',12,20,-13,35,.165)
    cam('Tower',(-39,-21,88.4),(0,0,113.9),71.,.012)
    cam('Canopy',(-79,-2,91.1),(16,-13,91.1),31.,.093)
    cam('Boughs',(-81,-4.4,91.2),(16,-13,91.2),33.,.103)
    cam('South',(-80,-30,91.06),(16,-7,91.06),31.,.112)
    cam('Terrace',(-74,-10,91.1),(14,-11.3,91.1),29.,.083)
    cam('Reference',(-70.85,-30.93,91.14),(16,-11.5,91.14),34.8,.140)
    cam('Summer',(-70.75,-29.89,91.19),(14,-10,91.19),35.,.131)
    cam('Aerial',(-59,-33,102),(14,-13,96),31.,.078)
    cam('Drive',(-73,-29.8,91.1),(13,-8.8,91.1),30.,.102)
    cam('Garden',(-72,-22.35,91.1),(16,-10.1,91.1),33.,.12)
    cam('Fountain',(1,-23.7,88.29),(38,-16,88.29),29.,.158)
    cam('Approach',(19,-25.9,88.03),(39,-16,88.03),20.,.216)
    cam('Stone',(-6,-26,88.19),(1,0,88.19),17.,.293)
    cam('Plan',(-69,4,123),(-8,-16,86),29.,.007)
def render(scene,opt):
    out=BASE/opt.dir;out.mkdir(parents=True,exist_ok=True)
    original=scene.camera
    if opt.before:
        changed=[]
        for m in bpy.data.materials:
            if not m.use_nodes:continue
            t=m.node_tree
            for n in t.nodes:
                if n.label in ('Weathered finish','Loss of colour'):
                    for link in list(n.outputs[0].links):t.links.new(n.inputs[1].links[0].from_socket,link.to_socket)
                    changed.append(m.name)
                if n.label=='Loss of polish':
                    for link in list(n.outputs[0].links):t.links.remove(link)
                if n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('IBLC | Rain'):
                    for link in list(n.outputs[0].links):t.links.new(n.inputs['Stone'].links[0].from_socket,link.to_socket)
                    changed.append(m.name)
        print('Bypassed weathering only:',changed,flush=True)
        assert len(changed)>=10
    scene.render.use_persistent_data=True
    for view in opt.views.split(','):
        if not view:continue
        name=(('Before' if view=='Reference' else view+'Before') if opt.before else view)
        scene.camera=bpy.data.objects[view];scene.render.filepath=str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)
    scene.camera=original;scene.render.use_persistent_data=False
if __name__=='__main__':
    opt=args();scene=bpy.context.scene;setup(scene,opt)
    if opt.override_light:lighting(scene,opt)
    render(scene,opt)

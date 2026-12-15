def key(a,k,f,v):
 setattr(a,k,v)
 a.keyframe_insert(data_path=k,frame=f)
rig=bpy.data.collections.new('Garden Light | Solar arc')
data=bpy.data.lights.new('Vancouver | Direct sun','SUN')
sun=bpy.data.objects.new('Vancouver | East to west',data)
rig.objects.link(sun)
sun.location=(0,0,160)
data.angle=math.radians(1.1)
world=bpy.data.worlds.new('Point Grey | Animated sky')
world.use_nodes=True
nt=world.node_tree
bg=nt.nodes.get('Background')
def node(k,x,y,name):
 n=nt.nodes.new('ShaderNode'+k);n.location=x,y;n.label=name;return n
tc=node('TexCoord',-1460,330,'World direction')
mapping=node('Mapping',-1210,330,'Cloud bearing')
mapping.inputs['Rotation'].default_value[2]=1.12
tex=node('TexEnvironment',-935,330,'Broken cloud')
tex.image=bpy.data.images.load(str(ROOT/'Textures/Garden/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky.hdr'),check_existing=True)
lim=node('VectorMath',-575,330,'Limit HDR disc')
lim.operation='MINIMUM';lim.inputs[1].default_value=(6,6,6)
tint=node('VectorMath',-340,330,'Sky colour')
tint.operation='MULTIPLY'
bg.location=(0,320)
nt.nodes.get('World Output').location=(285,320)
for a,b in [(tc.outputs['Generated'],mapping.inputs[0]),(mapping.outputs[0],tex.inputs[0]),(tex.outputs[0],lim.inputs[0]),(lim.outputs[0],tint.inputs[0]),(tint.outputs[0],bg.inputs[0])]:nt.links.new(a,b)
# frame, solar azimuth clockwise from grid north, altitude, strength, direct RGB, sky RGB, sky level, EV
states=[(1,74,14,6.3,(1,.73,.48),(.88,1,1.17),.55,.15),
 (141,80,18,6.7,(1,.77,.54),(.90,1,1.14),.56,.12),
 (253,169,61,9.6,(1,.95,.86),(.88,.98,1.13),.68,-.23),
 (301,188,61,9.6,(1,.95,.86),(.88,.98,1.13),.68,-.23),
 (410,278,18,7.7,(1,.61,.34),(1.19,.97,.92),.47,.25),
 (496,288,11,7.4,(1,.52,.24),(1.35,.96,.81),.42,.38),
 (576,290,10,7.2,(1,.51,.23),(1.36,.95,.81),.42,.39)]
for f,az,alt,power,col,shade,strength,ev in states:
 key(sun,'rotation_euler',f,(math.radians(90-alt),0,math.radians(180-az)))
 key(data,'energy',f,power);key(data,'color',f,col)
 key(tint.inputs[1],'default_value',f,shade)
 key(bg.inputs[1],'default_value',f,strength)
def configure(sc):
 sc.render.engine='BLENDER_EEVEE_NEXT'
 sc.world=world
 sc.collection.children.link(rig)
 sc.render.fps=24;sc.render.fps_base=1
 sc.frame_start=1;sc.frame_end=576
 sc.camera=master.camera
 sc.render.use_compositing=False;sc.render.use_sequencer=False
 sc.render.film_transparent=False
 sc.view_settings.view_transform='AgX'
 sc.view_settings.look='AgX - Medium High Contrast'
 for f,*_,ev in states:key(sc.view_settings,'exposure',f,ev)
 sc.render.resolution_x=704;sc.render.resolution_y=396;sc.render.resolution_percentage=100
 sc.render.use_persistent_data=True
 sc.eevee.taa_render_samples=3
 sc.eevee.shadow_pool_size='512'
 sc.eevee.shadow_ray_count=1;sc.eevee.shadow_step_count=3
 sc.render.image_settings.file_format='PNG'
 sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=8
 sc.render.use_simplify=True;sc.render.simplify_subdivision_render=1
 sc.cycles.texture_limit_render='1024'
 sc.render.filepath='//Frames/GardenLight/####'

"""Non-destructive night adaptation and paired window sightlines in Cycles."""
from pathlib import Path
import bpy,sys,runpy,json
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Export_Mall_South import camera
s=bpy.context.scene
assert s.get('ground_version')=='v019'
target=Vector((490.999,-860.446,99.088))
normal=Vector((-.883,-.469,0.)).normalized()
right=Vector((0.,0.,1.)).cross(normal)
angles={}
for name,shift in [('WindowFace',0.),('WindowOblique',-3.75)]:
    lens=bpy.data.cameras.new(name)
    lens.clip_end=16000.
    lens.lens=48.
    o=bpy.data.objects.new(name,lens)
    s.collection.objects.link(o)
    o.location=target+normal*6.3+right*shift+Vector((0.,0.,-.85))
    o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    angles[name]=camera(o)
folder=HERE.parent/'Documentation/Previews/v019'
folder.mkdir(exist_ok=True,parents=True)
(folder/'GlassViews.json').write_text(json.dumps(angles,indent=2)+'\n',encoding='utf8')
if not any(a.endswith('/CyclesNight') for a in sys.argv):
    from Window_Parallax import enrich
    enrich()
if not any(a.endswith('/CyclesDay') for a in sys.argv):
    strength=.016 if any(a.endswith('/CyclesNight') for a in sys.argv) else .052
    s.world=s.world.copy()
    tree=s.world.node_tree
    for n in list(tree.nodes):
        if n.type!='BACKGROUND':continue
        socket=n.inputs['Strength']
        if socket.links:
            factor=tree.nodes.new('ShaderNodeMath')
            factor.operation='MULTIPLY'
            tree.links.new(socket.links[0].from_socket,factor.inputs[0])
            factor.inputs[1].default_value=strength
            tree.links.new(factor.outputs[0],socket)
        else:socket.default_value*=strength
        colour=n.inputs['Color']
        if colour.links:
            filt=tree.nodes.new('ShaderNodeVectorMath')
            filt.operation='MULTIPLY'
            tree.links.new(colour.links[0].from_socket,filt.inputs[0])
            filt.inputs[1].default_value=(.46,.68,1.)
            tree.links.new(filt.outputs[0],colour)
    for o in s.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':o.hide_render=True
    glass=[m for m in bpy.data.materials if m.name.startswith('Parallax | Window ')]
    assert len(glass)==5
    for m in glass:m.node_tree.nodes['Window night'].outputs[0].default_value=1.
runpy.run_path(str(HERE/'Preview_Overcast.py'),run_name='__main__')

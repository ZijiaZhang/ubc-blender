"""Matching overcast material studies in the existing UTM campus frame."""
from pathlib import Path
import bpy, sys, json
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Street_Views import BASE, args, prepare, render

# Centres are offsets from the surveyed tree positions, in world metres.
SHOTS={
    'OakBark':('1575',(-1.39,-1.14,1.46),(.13,-.15,1.19),38.),
    'OakBase':('2026',(-2.88,1.1,1.02),(.02,.35,.76),36.),
    'OakFork':('2026',(-3.32,-2.63,1.67),(-.13,.28,3.13),29.)
}
def cameras(s):
    group=bpy.data.collections.new('28 | Overcast material studies')
    s.collection.children.link(group)
    poses={}
    for k,(iid,offset,aim,focal) in SHOTS.items():
        trunk=next(o for o in s.objects if str(o.get('tree_id',''))==iid)
        centre=trunk.matrix_world.translation
        assert k not in bpy.data.objects
        cam=bpy.data.cameras.new(k)
        o=bpy.data.objects.new(k,cam)
        group.objects.link(o)
        o.location=centre+Vector(offset)
        direction=(Vector(aim)-Vector(offset)).normalized()
        o.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
        cam.lens=focal
        cam.clip_start=.04
        cam.clip_end=16000
        def gd(v):return [v.x,v.z,-v.y]
        poses[k]=[gd(o.location),gd(direction),focal]
    folder=BASE/'Exports/Central/v008'
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'Cameras.json').write_text(json.dumps(poses,indent=2))
    bpy.context.view_layer.update()
if __name__=='__main__':
    s=bpy.context.scene
    opt=args()
    if 'OakBark' not in s.objects:cameras(s)
    prepare(s,opt)
    render(s,opt)

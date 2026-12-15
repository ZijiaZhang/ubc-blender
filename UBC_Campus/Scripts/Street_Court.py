"""Buck Fountain court in the v005 garden coordinate frame, exterior only."""
import bpy,math
import Plaza_Paving as paving
from Maquette import Form
import Garden_Materials as gm

def build(scene):
    old=next(obj for obj in scene.objects if obj.name.startswith('Paving | Plaza'))
    # Keep the previous mesh as an unlinked backup in this file as well.
    updated,=paving.build(old.users_collection[0],('Plaza',),paving.ROOT/'Build'/'StreetCourt',list(old.data.materials))
    assert abs(old['surface_m2']-updated['surface_m2'])<.001
    old.data.name='Archive | v005 Plaza · square stone'
    old.data.use_fake_user=True
    old.data=updated.data
    old.data.name=old.name
    for k in updated.keys():old[k]=updated[k]
    old['module_m']=[.116,.232]
    old['joint_width_m']=.0037
    bpy.data.objects.remove(updated,do_unlink=True)
    print('Rebedded stone',old['field_units'],old['border_units'],old['surface_m2'],flush=True)
    frame=bpy.data.objects['EPSG 32610 · Garden frame']
    seat=bpy.data.objects['Seat 04 | cedar and stone']
    seat.hide_render=True
    seat.hide_viewport=True
    group=bpy.data.collections.new('24 | Buck Fountain · garden wall')
    scene.collection.children.link(group)
    # Two surveyed shrub beds with a pre-existing recess 3.02 m wide.
    # Open in the direction of the water. Each side follows the slight skew of the planting.
    x0,y0,z0=18.352,-17.68,86.414
    # Remove clumps emerging through the masonry, leaving foliage behind the seat.
    for c in scene.collection.children_recursive:
        if not c.name.startswith(('06 |','06b |')):continue
        for plant in c.objects:
            if plant.parent!=frame:continue
            dx=plant.location.x-x0;dy=plant.location.y-y0
            if -1<dx<(.95 if abs(dy)>1.97 else 1.92) and abs(dy)<6.15:
                plant.hide_render=plant.hide_viewport=True
    f=Form()
    def box(x,y,z,a,b,c,m):
        f.box((x0+x,y0+y,z0+z),(a,b,c),m)
    def wall(x,y,w,d,height,blocks):
        box(x,y,(height-.212)/2,w-.054,d-.022,height-.036,'Cast riser')
        for i in range(blocks):
            u=y-d*.5+(i+.5)*d/blocks
            box(x,u,height-.056,w+.022,d/blocks-.005,.112,'Tread')
            box(x-w*.5+.012,u,(height-.142)*.5,.036,d/blocks-.006,height-.115,'Aggregate')
    wall(.888,0,.227,3.09,.937,3)
    box(.496,0,.179,.582,2.94,.41,'Cast riser')
    box(.476,0,.358,.656,2.94,.031,'Graphite')
    for j in (-1,0,1):
        box(.46,.973*j,.423,.694,.967,.116,'Tread')
    for side in [-1,1]:
        y=side*1.554
        wall(.351,y,1.28,.222,.772,1)
        wall(-.156,side*3.724,.253,4.12,.772,4)
        wall(.421,side*5.895,1.391,.22,.772,1)
        box(-.14,y,.574,.343,.262,.063,'Aggregate')
    ob=gm.asset(group,'Buck Fountain | Stone garden seat and wing walls',f,.004,(x0,y0,z0))
    ob.parent=frame
    ob.rotation_euler.z=.0198
    ob['method']='Measured plant-bed outline, wall profiles estimated from 2019 and 2021 panoramas'

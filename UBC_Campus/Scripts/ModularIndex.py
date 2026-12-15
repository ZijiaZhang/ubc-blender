"""Build a geometry-only index from the individual files. Run with --factory-startup."""
from pathlib import Path
import bpy,sys,json
from mathutils import Matrix,Vector
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from ModularCampus import DEST, digest
def frame_view(scene,centre,radius):
    scene.display.shading.color_type='MATERIAL'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            v=area.spaces.active
            v.clip_start=.05
            v.clip_end=10000
            v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL'
            r=v.region_3d
            r.view_location=Vector(centre)
            r.view_distance=radius
            r.view_rotation=Vector((.67,.97,-.85)).to_track_quat('-Z','Y')
            r.view_perspective='PERSP'

def assemble(filename,output):
    items=json.loads((DEST/filename).read_bytes())
    target=DEST/output
    if target.exists():raise FileExistsError(target)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='UBC | Modular architecture' if filename=='Buildings.json' else 'UBC | Site geometry'
    scene.unit_settings.system='METRIC'
    scene['guide']='Edit the linked Mesh in its own file. Keep mesh names and material slot order unchanged.'
    seen=set()
    for i,row in enumerate(items):
        file=DEST/row['path']
        with bpy.data.libraries.load(str(file),link=True) as (_,dst):
            dst.meshes=[a['mesh'] for a in row['items']]
        for a,m in zip(row['items'],dst.meshes):
            assert m and not m.is_missing and a['source'] not in seen,a
            seen.add(a['source'])
            assert len(m.materials)==a['slots']
            if '--verify-original' in sys.argv:
                assert digest(m)==a['checksum'],row['path']
            ob=bpy.data.objects.new(row.get('object',a['mesh']),m)
            scene.collection.objects.link(ob)
            ob['source_mesh']=a['source']
            if 'uid' in row:
                ob['uid']=row['uid']
                ob['code']=row['code']
                ob['building_name']=row['name']
                ob.matrix_world=Matrix(row['transform'])
            elif 'transform' in a:ob.matrix_world=Matrix(a['transform'])
        if i%50==0:print('Linked',i+1,flush=True)
    for lib in bpy.data.libraries:
        assert not lib.is_missing
        lib.filepath=bpy.path.relpath(lib.filepath,start=str(DEST))
    frame_view(scene,(52,-152,89),575)
    bpy.context.view_layer.update()
    assert len(scene.objects)==len(seen)
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    print('Checked',target,len(seen),sum(len(o.data.polygons) for o in scene.objects),flush=True)
if __name__=='__main__':
    if '--site' in sys.argv:assemble('Site.json','Site.blend')
    else:assemble('Buildings.json','Architecture.blend')

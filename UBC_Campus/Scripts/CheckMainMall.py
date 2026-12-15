"""Run with either linked MainMall entry open to verify library resolution, without rendering."""
import bpy
from pathlib import Path
s=bpy.context.scene
obs={ob.name:ob for ob in s.objects}
libs=list(bpy.data.libraries)
print(s.name,len(s.objects),'libraries',len(libs),flush=True)
missing=[l.filepath for l in libs if l.is_missing]
assert not missing,(len(missing),missing[:5])
assert all(l.filepath.startswith('//') for l in libs if not l.parent)
assert len([o for o in s.objects if o.get('main_mall_walk')])==s['main_mall_walk']==84
assert len([o for o in s.objects if o.get('transit_walk')])==s['transit_walk']
assert len(s.objects)==44926+(3 if s.name.startswith('Garden Light') else 0)
for label in ['BOOK | VBL10065','Bookstore | Folding terrace furniture']:
    changed=[o for o in s.objects if o.name==label]
    assert len(changed)==1 and 'flight_bounds' in changed[0],label
    expected='BOOK_VBL10065' if s.get('modular_campus') and label.startswith('BOOK |') else 'BookstoreSurvey'
    assert changed[0].data.library.name.startswith(expected)
    assert all(m.material and not m.material.is_missing for m in changed[0].material_slots)
if s.get('modular_campus'):
    assert not any('UBC_Phase2_' in lib.filepath for lib in libs)
    assert not any(mat.is_missing for mat in bpy.data.materials)
    root=Path(bpy.data.filepath).resolve().parent
    root=(root.parent if s.name.startswith('Garden Light') else root.parents[1])/'Textures'
    external=set()
    for image in bpy.data.images:
        if image.source not in {'FILE','TILED','MOVIE','SEQUENCE'}:continue
        assert not image.packed_file and image.filepath.startswith('//'),image.name
        path=Path(bpy.path.abspath(image.filepath,library=image.library)).resolve()
        assert path.is_relative_to(root) and path.is_file(),path
        external.add(path)
    print('External texture files',len(external),flush=True)
    blocks=[o for o in s.objects if o.type=='MESH' and o.data.library and o.data.name.startswith('Shell VBL')]
    assert len(blocks)==len({o['uid'] for o in blocks})==434
    assert not any(o.is_missing or (o.data and o.data.is_missing) for o in s.objects)
    assert all(slot.link=='OBJECT' for o in blocks for slot in o.material_slots)
    print('Modular architecture',len(blocks),'site instances',
          sum(o.type=='MESH' and o.data.name.startswith('Site ') for o in s.objects),flush=True)
if s.name.startswith('Garden Light'):
    assert s.camera and s.frame_end==576 and s.render.fps==24
    assert len(s.timeline_markers)>=10
    assert Path(bpy.path.abspath(s.sequence_editor.strips[0].sound.filepath)).is_file()
    for frame in (1,217,361,576):
        s.frame_set(frame)
        print('Animation',frame,s.camera.matrix_world.translation[:],s.view_settings.exposure,flush=True)
print('MAINMALL CHECK OK',flush=True)

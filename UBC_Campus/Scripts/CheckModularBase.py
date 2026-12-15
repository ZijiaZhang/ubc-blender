"""Blender 4.5 background check for the production geometry base. No rendering."""
from pathlib import Path
from collections import Counter
import json
import bpy

base=Path(__file__).resolve().parents[1]/'Blender'
s=bpy.data.scenes['UBC Vancouver | Street Props']
b=bpy.data.scenes['UBC | Buildings']
assert s['modular_campus'] and len(s.objects)==44735
assert len(b.objects)==434 and set(b.objects)<=set(s.objects)
libs=list(bpy.data.libraries)
assert all(not l.is_missing for l in libs)
assert not any(o.is_missing or (o.data and o.data.is_missing) for o in s.objects)
assert all(l.filepath.startswith('//') for l in libs if not l.parent)
assert all(Path(bpy.path.abspath(l.filepath)).name!='UBC_Buildings.blend' for l in libs)
rows=json.loads((base/'Modular/Buildings.json').read_bytes())
by_uid={o['uid']:o for o in b.objects}
for row in rows:
    o=by_uid[row['uid']]
    assert o.data.library.name==Path(row['path']).name and o.data.name==row['items'][0]['mesh']
    assert all(slot.link=='OBJECT' for slot in o.material_slots)
    assert not any(slot.material and slot.material.is_missing for slot in o.material_slots)
assert len(by_uid['VBL10065'].material_slots)==39
placements=Counter(o.data.name for o in s.objects if o.type=='MESH' and o.data.library and o.data.name.startswith('Site '))
for group in json.loads((base/'Modular/Site.json').read_bytes()):
    for row in group['items']:
        assert placements[row['mesh']]==row['instances'],row['source']
print('Verified campus',len(libs),len(b.objects),len(placements),sum(placements.values()),flush=True)

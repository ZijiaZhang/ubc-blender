"""One-time update of the new v009 Sedgewick roof only. Not needed for fresh v009 builds."""
import sys,json,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Garden_Terrace,Export_Mall_South
from Street_Views import BASE
s=bpy.context.scene
assert s['ground_version']=='v009' and not s.get('roof_reviewed')
result=Garden_Terrace.patch(s)
s['roof_reviewed']=True
file=BASE/'Documentation/Previews/v009/Build.json'
info=json.loads(file.read_text())
info['Garden_Terrace'].update({k:v for k,v in result.items() if k!='cleared_instances'})
bpy.context.preferences.filepaths.save_version=1
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
file.write_text(json.dumps(info,indent=2))
Export_Mall_South.export_module('Sedgewick',s.collection.children[Garden_Terrace.NAME],bpy.context.evaluated_depsgraph_get())
print(result)

"""Extract the previous survey and transit additions once from UBC_Buildings_Transit.blend."""
import bpy,json
from pathlib import Path
def extract(out):
    out.mkdir(exist_ok=True)
    s=bpy.context.scene
    def write(name,ids):
        dest=out/(name+'.blend')
        if dest.exists():raise FileExistsError(dest)
        bpy.data.libraries.write(str(dest),set(ids),compress=True,path_remap='RELATIVE_ALL',fake_user=True)
        if dest.stat().st_size>50_000_000:raise RuntimeError('Unexpected scene dependency in '+name)
        print('library',dest,dest.stat().st_size,flush=True)
    changes=bpy.data.collections['Flight survey | East Mall to Library Garden']
    patch={}
    for label in ['BOOK | VBL10065','Bookstore | Folding terrace furniture']:
        ob=s.objects[label]
        patch[label]=[ob.data.name,list(ob['flight_bounds'])]
    # Scene drivers on existing glazing pull the entire campus into a library.
    # Keep the polygon slot order and reconnect these materials from the linked base.
    temporary=[]
    sources={}
    for label in patch:
        me=s.objects[label].data.copy()
        patch[label][0]=me.name
        temporary.append(me)
        for i,material in enumerate(list(me.materials)):
            if material and label=='BOOK | VBL10065' and not material.name.startswith('Flight | '):
                sources.setdefault(label,{})[i]=material.name
                me.materials[i]=None
    (out/'Replacements.json').write_text(json.dumps(dict(objects=patch,materials=sources),indent=2)+'\n')
    local={}
    reset=[]
    for mesh in temporary+[o.data for o in changes.all_objects]:
        for i,mat in enumerate(list(mesh.materials)):
            if mat and mat.library:
                if mat not in local:local[mat]=mat.copy()
                reset.append((mesh,i,mat))
                mesh.materials[i]=local[mat]
    try:write('BookstoreSurvey',[changes]+temporary)
    finally:
        for mesh,i,mat in reset:mesh.materials[i]=mat
    for me in temporary:bpy.data.meshes.remove(me)
    if (out/'TransitWalk.blend').exists():return
    write('TransitWalk',[bpy.data.collections['Transit walk | Bookstore to Exchange']])
if __name__=='__main__':
    extract(Path(__file__).resolve().parents[1]/'Blender/Modules')

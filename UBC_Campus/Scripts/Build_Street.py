"""Assemble over the saved v005 Blender, in memory. Never write to the source."""
import sys, bpy, json, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Street_Views import BASE,prepare,render,args,add,sky
import Street_Paving,Street_Grass,Street_Trees

def main():
    scene=bpy.context.scene
    opts=args()
    assert Path(bpy.data.filepath).name=='UBC_Phase2_v005.blend'
    start=time.time()
    def stamp(tag):print('Street',tag,round(time.time()-start,1),flush=True)
    def collate():
        scene['ground_version']='v006'
        scene.name='UBC Vancouver | Library approach and summer lawns'
        scene['Read me']='Documentation/Phase2_Street.md · Reconstructed details from UBC Studios July 2019 and campus ground records.'
        scene.camera=bpy.data.objects['StreetNorth']
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    space=area.spaces.active;space.region_3d.view_perspective='CAMERA'
                    space.shading.type='SOLID';space.shading.color_type='MATERIAL'
                    space.region_3d.view_location=(-60,46,88)
                    space.region_3d.view_distance=45.
        bpy.context.view_layer.update()
    add(scene);sky(scene,opts)
    Street_Paving.build(scene);stamp('Paving')
    if not opts.rough:
        import Street_Furniture,Street_Planters,Street_Backdrop
        Street_Furniture.build(scene);stamp('Furniture')
        Street_Backdrop.build(scene);stamp('Backdrop')
        import Street_Court
        Street_Court.build(scene);stamp('Court')
        Street_Planters.build(scene);stamp('Planters')
    trees=Street_Trees.build(scene);stamp('Trees')
    stats=Street_Grass.build(scene);stamp('Grass')
    collate()
    if opts.save:
        assert not opts.rough
        out=BASE/'Blender/UBC_Phase2_v006.blend'
        if out.exists():raise FileExistsError(out)
        scene.render.filepath='//../Documentation/Previews/v006/'
        prepare(scene,opts)
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
        stamp('Saved')
        (BASE/'Build/Street_Lawns.json').write_text(json.dumps(stats,indent=1))
    if opts.views:
        prepare(scene,opts)
        render(scene,opts)
if __name__=='__main__':main()

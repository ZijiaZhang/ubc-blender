"""One keyframeable exterior night value for daylight, dusk and night.

No Python callbacks, script auto-execution or new camera exposure necessary.
The source world, its HDR, and all linked library data remain unchanged.
"""
import bpy

KEY="Exterior night"


def bind(slot,scene):
    # An AVERAGE driver with one input is an identity link. Changes to a
    # scene property propagate even with trusted Python scripts disabled.
    curve=slot.driver_add("default_value")
    driver=curve.driver
    driver.type="AVERAGE"
    var=driver.variables.new()
    var.type="SINGLE_PROP"
    var.name="night"
    target=var.targets[0]
    target.id_type="SCENE"
    target.id=scene
    target.data_path='["'+KEY+'"]'


def install(scene,finishes):
    if KEY in scene:return
    scene[KEY]=0.0
    scene.id_properties_ui(KEY).update(min=0.,max=1.,soft_min=0.,soft_max=1.,
        default=0.,description="0 daylight | 0.6 blue hour | 1 night. Drives sky and exterior glazing.")
    for mat in finishes:
        control=mat.node_tree.nodes["Window night"]
        control.label="Scene Properties / Exterior night"
        bind(control.outputs[0],scene)

    sky=scene.world.copy()
    sky.name="Point Grey | Evening and overcast"
    scene.world=sky
    tree=sky.node_tree
    nodes=tree.nodes
    link=tree.links.new
    def insertion(kind,caption,x,y):
        out=nodes.new("ShaderNode"+kind)
        out.location=(x,y)
        out.label=caption
        return out
    def preserve(original,slot):
        if original.links:link(original.links[0].from_socket,slot)
        else:slot.default_value=original.default_value
    for bg in [n for n in nodes if n.type=="BACKGROUND"]:
        x,y=bg.location
        phase=insertion("Value","Exterior night",x-560,y-360)
        bind(phase.outputs[0],scene)
        # Multiply sampled radiance in linear space. At zero the HDR passes
        # through unchanged, at one the luminance follows the blue-hour study.
        tint=insertion("MixRGB","Night sky chromaticity",x-185,y-100)
        tint.blend_type="MULTIPLY"
        preserve(bg.inputs["Color"],tint.inputs[1])
        tint.inputs[2].default_value=(.46,.68,1.,1.)
        link(phase.outputs[0],tint.inputs[0])
        link(tint.outputs[0],bg.inputs["Color"])
        gain=insertion("Math","Logarithmic light falloff",x-360,y-475)
        gain.operation="POWER"
        gain.inputs[0].default_value=.052
        link(phase.outputs[0],gain.inputs[1])
        control=insertion("Math","Preserve the saved sky strength",x-130,y-475)
        control.operation="MULTIPLY"
        preserve(bg.inputs["Strength"],control.inputs[0])
        link(gain.outputs[0],control.inputs[1])
        link(control.outputs[0],bg.inputs["Strength"])
        bg.location.x+=112
        for output in nodes:
            if output.type=="OUTPUT_WORLD":output.location.x=max(output.location.x,x+418)


def diffuse_glass(scene,group,paper):
    """Do not project furnishing onto a shoji or a parking stair screen."""
    name="Exterior | "+("Shoji" if paper else "Stair screen")
    mat=bpy.data.materials.get(name)
    if mat is None:
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        shader=mat.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value=(.254,.220,.159,1.) if paper else (.026,.041,.058,1.)
        shader.inputs["Roughness"].default_value=.46 if paper else .134
        shader.inputs["Emission Color"].default_value=(.042,.022,.009,1.) if paper else (.014,.018,.020,1.)
        bind(shader.inputs["Emission Strength"],scene)
    for obj in group.all_objects:
        if obj.type!="MESH" or obj.data.library:continue
        for i,original in enumerate(obj.data.materials):
            if original and original.name.startswith(("Parallax | Window ","Street | Reflected daylight ")):
                obj.data.materials[i]=mat

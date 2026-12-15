"""Non-destructive wear on pedestrian stone, cast walks and recessed joints.

One shared Blender node group works in metres in the original Garden axes.
The Godot counterpart is World/Street/WalkAge.gdshaderinc. Keep the existing
material scan, UVs, procedural seam mask, normal and bump chains intact.
"""
import bpy
from collections import defaultdict

GROUP = 'Main Mall | Traffic, rain and joint deposits'
UNITS = 'Library Garden | Weathered plaza units'
SAND = 'Library Garden | Washed joint sand'


def _group(frame):
    g = bpy.data.node_groups.new(GROUP, 'ShaderNodeTree')
    for key, typ in [('Stone','Color'), ('Finish','Float'), ('Joint','Float'), ('Verge','Float')]:
        g.interface.new_socket(name=key, in_out='INPUT', socket_type='NodeSocket'+typ)
    for key, typ in [('Pigment','Color'), ('Roughness','Float')]:
        g.interface.new_socket(name=key, in_out='OUTPUT', socket_type='NodeSocket'+typ)
    source = g.nodes.new('NodeGroupInput')
    out = g.nodes.new('NodeGroupOutput')
    color, rough, seam, verge = source.outputs[:4]

    def put(dst, value):
        if isinstance(value, bpy.types.NodeSocket):
            g.links.new(value,dst)
        else:
            dst.default_value = value

    def node(typ, label):
        n = g.nodes.new('ShaderNode'+typ)
        n.label = label
        return n

    def op(mode, a, b=0., label=''):
        n = node('Math', label)
        n.operation = mode
        put(n.inputs[0],a)
        put(n.inputs[1],b)
        return n.outputs[0]

    def mul(a,b): return op('MULTIPLY',a,b)
    def add(a,b): return op('ADD',a,b)
    def sub(a,b): return op('SUBTRACT',a,b)

    def fade(x,a,b,tag):
        n = node('MapRange',tag)
        n.interpolation_type='SMOOTHSTEP'
        n.clamp = True
        for slot,value in zip(n.inputs,[x,a,b,0.,1.]):
            put(slot,value)
        return n.outputs[0]

    def tint(base, rgb, fac, label):
        n = node('MixRGB',label)
        n.blend_type = 'MULTIPLY'
        for slot,value in zip(n.inputs,[fac,base,rgb]):
            put(slot,value)
        return n.outputs[0]

    coord=node('TexCoord','Garden frame in metres')
    coord.object=frame
    axes=node('SeparateXYZ','Across and along Main Mall')
    put(axes.inputs[0],coord.outputs['Object'])
    x,y=axes.outputs[:2]

    def noise(scale,detail,tag):
        n=node('TexNoise',tag)
        n.noise_dimensions='2D'
        put(n.inputs['Vector'],coord.outputs['Object'])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.63
        n.inputs['Distortion'].default_value=.18
        return n.outputs['Fac']

    # Broad continuous tonal changes and local mineral deposits at distinct scales.
    broad=noise(.313,4.,'Delayed drying under the canopy')
    middle=noise(2.91,3.5,'Uneven exposure of aggregate')
    fine=noise(41.57,2.,'Mottling in the binder')
    pin=noise(115.3,1.,'Isolated dark pores')
    axis=op('ABSOLUTE',add(x,79.63))
    split=fade(y,73.,92.,'Approach to the divided walk')
    path=add(mul(axis,sub(1.,split)),mul(op('ABSOLUTE',sub(axis,9.96)),split))
    mask=mul(fade(y,-119.,-94.,'South falloff'),sub(1.,fade(y,209.,220.,'North falloff')))
    swept=mul(mask,sub(1.,fade(add(path,mul(.42,sub(broad,.5))),.4,2.54,'Worn path centre')))
    bank=op('MAXIMUM',verge,mul(mul(mask,split),sub(1.,fade(op('ABSOLUTE',sub(path,2.96)),.03,.73,'Oak walk edges'))))
    rain=fade(add(broad,add(mul(.31,sub(middle,.5)),mul(.125,sub(fine,.5)))),.491,.662,'Patchy leaf tannin and run-off')
    lime=fade(add(sub(1.,broad),mul(.26,sub(fine,.5))),.585,.712,'Pale mineral bloom')
    dirt=op('MINIMUM',1.,add(mul(rain,sub(1.,mul(.47,swept))),mul(bank,add(.12,mul(.43,middle)))))
    base=tint(color,(.612,.594,.557,1.),dirt,'Aged aggregate')
    base=tint(base,add(.97,add(mul(.144,lime),mul(.048,swept))),1.,'Worn and bleached shoulders')
    crust=fade(add(middle,add(mul(.19,sub(fine,.5)),mul(.065,bank))),.575,.681,'Low-traffic colonies')
    joint=mul(seam,add(add(.13,mul(.46,rain)),add(mul(.31,crust),mul(.13,bank))))
    base=tint(base,(.375,.34,.26,1.),joint,'Run-off held by recessed joints')
    moss=mul(mul(mul(seam,seam),crust),fade(fine,.36,.64,'Small gaps in the moss'))
    base=tint(base,(.39,.64,.18,1.),moss,'Olive growth only in crevices')
    freckles=mul(fade(pin,.684,.806,'Isolated carbon specks'),add(.12,mul(.88,crust)))
    mineral=mul(fade(add(fine,mul(.1,sub(pin,.5))),.633,.74,'Lichen flecks'),crust)
    base=tint(base,add(sub(1.,mul(.59,freckles)),mul(.264,mineral)),1.,'Scattered mineral deposits')
    polish=mul(mul(swept,sub(1.,seam)),add(.052,mul(.08,middle)))
    finish=add(sub(rough,add(polish,mul(.09,dirt))),add(mul(.041,joint),mul(.076,mineral)))
    put(out.inputs[0],base)
    put(out.inputs[1],op('MINIMUM',.96,op('MAXIMUM',.28,finish)))

    # Arrange by dependency so the shared treatment stays editable.
    parents=defaultdict(list)
    for link in g.links:
        parents[link.to_node].append(link.from_node)
    columns={}
    def column(n):
        if n not in columns:
            columns[n]=max((column(parent) for parent in parents[n]),default=-1)+1
        return columns[n]
    heights=defaultdict(int)
    for n in g.nodes:
        c=column(n)
        n.location=(c*268-2050,-heights[c]+900)
        n.width=212
        n.hide=n.type=='MATH' and not n.label
        heights[c]+=95 if n.hide else 590 if n.type=='TEX_NOISE' else 385
    return g


def _apply(mat, group):
    t=mat.node_tree
    bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    effect=t.nodes.new('ShaderNodeGroup')
    effect.node_tree=group
    effect.label='Walking wear and rain patina'
    effect.width=268
    effect.location=(bs.location.x, bs.location.y)
    for n in [bs]+[other for other in t.nodes if other.type=='OUTPUT_MATERIAL']:
        n.location.x+=390.
    for index,slot in enumerate([bs.inputs['Base Color'],bs.inputs['Roughness']]):
        if slot.is_linked:
            t.links.new(slot.links[0].from_socket,effect.inputs[index])
        else:
            effect.inputs[index].default_value=slot.default_value
        t.links.new(effect.outputs[index],slot)
    labels={n.label:n for n in t.nodes if n.label}
    if mat.get('surface_index') in (12,16,17):
        t.links.new(labels['Moisture held in joints'].outputs[0],effect.inputs[2])
        t.links.new(labels['Planted verge'].outputs['Fac'],effect.inputs[3])
    elif mat.name==UNITS:
        t.links.new(labels['Joint moisture'].outputs[0],effect.inputs[2])
        if 'Damp verge' in labels:
            t.links.new(labels['Damp verge'].outputs[0],effect.inputs[3])
    elif mat.name==SAND:
        effect.inputs[2].default_value=1.
    mat['walk_patina']=GROUP


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    group=bpy.data.node_groups.get(GROUP) or _group(frame)
    materials=set()
    sectors=set()
    stones=set()
    north=0
    for o in scene.objects:
        if o.type!='MESH':continue
        for m in o.data.materials:
            if not m: continue
            if 'sector_id' in o and m.get('surface_index') in (12,16,17,20):
                sectors.add(o['sector_id'])
            elif m.name==UNITS:
                stones.add(o.name)
                north+=o.get('north_field_units',0)+o.get('north_border_units',0)
            elif m.name not in {SAND,'Garden | Riser 0','Garden | Riser 1','Garden | Riser 2',
                               'Garden | Riser 3','Garden | Side stone','Street | Tread'}:
                continue
            materials.add(m)
    assert len(stones)==7 and north==35096 and len(sectors)>90,(len(stones),north,len(sectors))
    for m in sorted(materials,key=lambda item:item.name):
        if not m.get('walk_patina'):_apply(m,group)
    stats=dict(materials=len(materials),walk_sectors=len(sectors),paver_meshes=len(stones),north_units=north)
    print('Walk surfaces',stats,flush=True)
    return stats

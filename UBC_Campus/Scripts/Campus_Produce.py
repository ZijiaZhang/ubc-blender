"""Vegetable rows on UBC's mapped Crop and Community Garden parcels.
Run Site_GIS.py once in the project venv before build(scene) in Blender.
All rows and species are interpretations. No tenancy or actual crop data.
"""
from pathlib import Path
from math import sin, cos, tau, hypot, pi, atan2
import random, json
import bpy, numpy as np
from mathutils import Vector, Matrix
from Campus_Access import Grade, group, camera, DATA
from Maquette import Form
import Garden_Materials as gm


def _leaves():
    # One chlorophyll shader for all models. Point colours encode veins,
    # changing leaf age and a brighter green in the central emerging whorl.
    m=bpy.data.materials.new('Produce | Leaf tissue')
    m.use_nodes=True
    m.diffuse_color=(.046,.185,.041,1.)
    tree=m.node_tree
    bs=tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.66
    bs.inputs['Specular IOR Level'].default_value=.26
    color=tree.nodes.new('ShaderNodeVertexColor')
    color.layer_name='Leaf'
    color.location=(-540,350)
    tree.links.new(color.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Subsurface Weight'].default_value=.036
    bs.inputs['Subsurface Scale'].default_value=.0008
    return m


def _rosette(bank,mat,rng,k,far):
    colours=[(.044,.162,.020),(.106,.258,.029),(.029,.102,.039),(.084,.184,.063),
             (.132,.248,.061),(.156,.026,.026),(.064,.176,.043),(.077,.169,.079)]
    col=np.array(colours[k])
    v=[];faces=[];tones=[]
    upright=k in (2,4,6,7)
    blade=k in (6,7)
    leaves=7 if far else (18 if blade else 14)
    steps=2 if far else 7
    for i in range(leaves):
        age=1.-i/leaves
        a=i*2.39996+rng.uniform(-.17,.17)
        radius=(.063+age*.174)*rng.uniform(.88,1.12)*(.73 if upright else 1.)
        rise=(.175+.124*(1-age))*rng.uniform(.78,1.19)*(1.49 if upright else .92)
        width=(.013 if blade else .069)*(.32+.68*age)*rng.uniform(.87,1.19)
        start=len(v)
        spin=rng.uniform(-.32,.32)
        pigment=col*(1.57-age*.70)*rng.uniform(.81,1.16)
        for j in range(steps+1):
            t=j/steps
            theta=a+t*spin
            u=radius*(.16*t+.84*t*t)
            h=rise*t*(1.+.95*age*(1.-t))-.076*age**3*t**4
            r=.0018+width*(sin(pi*t)**.67 if blade else sin(pi*t**1.35)**.65)
            for side in (-1,0,1):
                side_width=side*r
                v.append((u*cos(theta)-side_width*sin(theta),u*sin(theta)+side_width*cos(theta),
                          h+abs(side_width)*(.34+.17*sin(4.8*j+a))-.012*side*t*t))
                tone=pigment*(.4+.62*t)*(1.47 if side==0 else 1.)
                tones.append((*tone,1.))
            if j:
                for offset in (0,1):
                    b=start+(j-1)*3+offset
                    faces.append((b,b+3,b+4,b+1))
    name='Produce | '+('Distant' if far else 'Near')+' leaf %02d'%k
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(v,[],faces)
    mesh.materials.append(mat)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    attr=mesh.color_attributes.new('Leaf','FLOAT_COLOR','POINT')
    attr.data.foreach_set('color',np.asarray(tones,'f').ravel())
    mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    bank.objects.link(ob)


def _plants(col,roots):
    mat=_leaves()
    bank=bpy.data.collections.new('Produce | Eight leafy crops and eight far profiles')
    rng=random.Random(17019)
    for far in (False,True):
        for k in range(8):_rosette(bank,mat,rng,k,far)
    me=bpy.data.meshes.new('Produce | Planted centres')
    data=np.asarray(roots,'f')
    me.vertices.add(len(data))
    me.vertices.foreach_set('co',np.ascontiguousarray(data[:,:3]).ravel())
    for key,kind,values in [('Type','INT',data[:,3].astype('i')),('Heading','FLOAT_VECTOR',data[:,4:7]),
                            ('Size','FLOAT_VECTOR',data[:,7:10])]:
        attr=me.attributes.new(key,kind,'POINT')
        attr.data.foreach_set('value' if kind=='INT' else 'vector',np.ascontiguousarray(values).ravel())
    me.update()
    ob=bpy.data.objects.new(me.name,me)
    col.objects.link(ob)
    tree=bpy.data.node_groups.new('Produce | Camera ranges 54 and 220 m','GeometryNodeTree')
    tree.interface.new_socket(name='Root positions',in_out='INPUT',socket_type='NodeSocketGeometry')
    tree.interface.new_socket(name='Crops',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(kind,x,y):
        n=tree.nodes.new(kind);n.location=(x,y)
        return n
    link=tree.links.new
    cam=node('GeometryNodeInputActiveCamera',-1380,650)
    info=node('GeometryNodeObjectInfo',-1160,650)
    info.transform_space='RELATIVE'
    link(cam.outputs[0],info.inputs['Object'])
    pos=node('GeometryNodeInputPosition',-1150,311)
    dist=node('ShaderNodeVectorMath',-914,580)
    dist.operation='DISTANCE'
    link(pos.outputs[0],dist.inputs[0])
    link(info.outputs['Location'],dist.inputs[1])
    def test(op,val,y):
        n=node('ShaderNodeMath',-665,y)
        n.operation=op
        n.inputs[1].default_value=val
        link(dist.outputs['Value'],n.inputs[0])
        return n.outputs[0]
    src=node('NodeGroupInput',-476,907)
    lib=node('GeometryNodeCollectionInfo',-490,220)
    lib.inputs['Collection'].default_value=bank
    lib.inputs['Separate Children'].default_value=True
    lib.inputs['Reset Children'].default_value=True
    inst=node('GeometryNodeInstanceOnPoints',291,652)
    inst.inputs['Pick Instance'].default_value=True
    link(src.outputs[0],inst.inputs['Points'])
    link(test('LESS_THAN',220,595),inst.inputs['Selection'])
    link(lib.outputs['Instances'],inst.inputs['Instance'])
    def field(name,y):
        n=node('GeometryNodeInputNamedAttribute',-480,y)
        n.data_type='INT' if name=='Type' else 'FLOAT_VECTOR'
        n.inputs['Name'].default_value=name
        return n.outputs['Attribute']
    far=node('ShaderNodeMath',-283,404)
    far.operation='MULTIPLY'
    far.inputs[1].default_value=8.
    link(test('GREATER_THAN',54,378),far.inputs[0])
    index=node('ShaderNodeMath',-66,242)
    index.operation='ADD'
    link(field('Type',-28),index.inputs[0])
    link(far.outputs[0],index.inputs[1])
    link(index.outputs[0],inst.inputs['Instance Index'])
    link(field('Heading',-229),inst.inputs['Rotation'])
    link(field('Size',-438),inst.inputs['Scale'])
    link(inst.outputs[0],node('NodeGroupOutput',541,645).inputs[0])
    ob.modifiers.new('Leafy crop instances','NODES').node_group=tree
    assert all(l.is_valid for l in tree.links)
    return ob


def _plant(roots,rng,x,y,z,k,scale):
    size=scale*rng.uniform(.81,1.22)
    roots.append((x,y,z-.012,k,rng.uniform(-.1,.1),rng.uniform(-.1,.1),rng.uniform(-pi,pi),
                  size,size*rng.uniform(.9,1.1),size*rng.uniform(.84,1.21)))


def _ridge(a,b,grade,f,rng,roots,k,scale):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy)
    dx,dy=dx/length,dy/length
    count=round(length/rng.uniform(.38,.49))
    double=rng.random()<.52
    plant=rng.random()<.96
    # The two crown lanes coincide with row vertices. Keep an irregular,
    # lower boundary just inside the GIS clearance at each side.
    for i in range(count+1):
        u=i/count
        wiggle=rng.uniform(-.017,.017)
        x=a[0]+u*length*dx
        y=a[1]+u*length*dy
        j0=len(f.v)
        for j,offset in enumerate([-.441,-.335,-.199,0.,.199,.335,.441]):
            v=offset+wiggle*.44
            px=x-dy*v
            py=y+dx*v
            relief=[-.029,.073,.141,.162,.141,.073,-.029][j]
            z=grade(px,py)+(relief+rng.uniform(-.014,.014) if 0<i<count else -.028)
            f.v.append((px,py,z))
            if i and j:
                q=j0+j
                f.f.append((q-8,q-1,q,q-7))
                f.m.append('Earth')
            if plant and 0<i<count and (j in (2,4) if double else j==3) and rng.random()>.067:
                _plant(roots,rng,px,py,z,k,scale*(.87 if double else 1.05))
    return length


def _planter(a,b,grade,f,rng,roots):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy)
    angle=atan2(dy,dx)
    direction=Matrix.Rotation(angle,3,'Z')
    def p(u,v,z):
        return Vector((a[0],a[1],z))+direction@Vector((u,v,0.))
    samples=[grade(*p(u,v,0.)[:2]) for u in (0.,length*.5,length) for v in (-.51,0.,.51)]
    high=max(samples)+rng.uniform(.175,.259)
    low=min(samples)-.046
    # Horizontal timber cap and side boards. The lower board follows the
    # deepest corner, leaving no suspended ends on the sloping garden sites.
    f.box(p(length*.5,0.,(low+high)*.5),(length-.075,1.032,high-low),'Earth',direction)
    for sign in (-1,1):
        for z0,z1 in [(low,high-.111),(high-.108,high+.052)]:
            f.box(p(length*.5,.536*sign,(z0+z1)*.5),(length,.047,z1-z0),'Cedar',direction)
            f.box(p(.021 if sign<0 else length-.021,0.,(z0+z1)*.5),(.044,1.024,z1-z0),'Cedar',direction)
        for u in (.087,length*.5,length-.087):
            top=high+rng.uniform(.071,.097)
            f.box(p(u,.47*sign,(top+low)*.5),(.074,.072,top-low),'Cedar',direction)
            for h in (high+.017,high-.147):
                f.stem(p(u,.553*sign,h),p(u,.566*sign,h),.009,.009,'Pewter',7)
    for k,y in enumerate([-.274,.0,.274]):
        kind=rng.randrange(8)
        size=rng.uniform(.55,.95)
        for u in np.linspace(.225,length-.225,round(length/.34)):
            if rng.random()<.08:continue
            pt=p(u+rng.uniform(-.036,.036),y+rng.uniform(-.028,.028),high)
            _plant(roots,rng,*pt,kind,size)
    if rng.random()<.45:
        for u in (.175,length-.18):
            f.stem(p(u,.38,high-.025),p(u,.38,high+1.09),.021,.013,'Cedar',7)
        for h in (.42,.78,1.01):
            f.stem(p(.175,.38,high+h),p(length-.18,.38,high+h),.004,.004,'Pewter',5)


def build(s):
    areas=json.loads((DATA/'Crops.json').read_text(encoding='utf8'))
    assert len(areas)==42 and sum(row['garden'] for row in areas)==9
    layer=group(s,'35 | Produce · Farm and community gardens')
    grade=Grade(s)
    for key in ('Cedar','Earth','Pewter'):
        gm.materials[key]=m=bpy.data.materials['Garden | '+key]
        gm.meters[key]=m.get('metres_per_tile',1.51)
    roots=[]
    beds=ridges=0
    run=0.
    for parcel in areas:
        garden=parcel['garden']
        ref=parcel['id']
        rows=parcel['rows']
        if ref==3661:
            # Acadia has detailed planting bed polygons as well as the outer
            # boundary. Follow those islands to keep its mapped paths open.
            rows=json.loads((DATA/'Acadia.json').read_text())
        rng=random.Random(18127+ref)
        f=Form()
        start=len(roots)
        for i,(a,b) in enumerate(rows):
            if garden:
                _planter(a,b,grade,f,rng,roots)
                beds+=1
            else:
                if i%3==0:
                    k=rng.choice([0,1,2,3,4,5,6,7])
                    scale=rng.uniform(.74,1.21)
                run+=_ridge(a,b,grade,f,rng,roots,k,scale)
                ridges+=1
        x,y=parcel['centre']
        ob=gm.asset(layer,('Planters' if garden else 'Ridges')+' | '+str(ref),f,
                    .003 if garden else 0.,(x,y,grade(x,y)))
        if not garden:
            ob.data.polygons.foreach_set('use_smooth',np.ones(len(f.f),bool))
        ob['produce_parcel']=ref
        ob['plant_count']=len(roots)-start
        ob['source']='ubcv_landscape_soft · '+str(ref)
        ob['estimated']='Rows and planting are illustrative'
        if ref in (5485,3661):
            a,b=rows[0]
            dx,dy=b[0]-a[0],b[1]-a[1]
            span=hypot(dx,dy)
            dx,dy=dx/span,dy/span
            def loc(u,v,h):
                xx,yy=x+u*dx-v*dy,y+u*dy+v*dx
                return (xx,yy,grade(xx,yy)+h)
            if garden:
                camera(layer,'AcadiaGarden',loc(-6.36,-.1,1.51),loc(.05,1.71,.71),23.)
            else:
                camera(layer,'FarmRows',loc(-22.,5.34,1.29),loc(-8.,1.23,.47),23.)
    source=_plants(layer,roots)
    bpy.context.view_layer.update()
    report=dict(crop_parcels=33,community_parcels=9,raised_beds=beds,rows=ridges,
                row_metres=round(run,2),rosettes=len(roots),models=16,
                cameras=['FarmRows','AcadiaGarden'])
    assert len(source.data.vertices)==len(roots)>60000
    print('Produce',report,flush=True)
    return report

"""Main Mall sections 3 and 4. Build into a v008-derived exterior scene.

GIS plan from SEC_004_012 and SEC_005_012, in metre-local Garden axes.
The Great Trek Cairn is centred on the mapped octagonal concrete island.
Its elevation profile, commemorative panel, fixtures and courses are visual
studies, not measured historic fabric or a transcription of the inscription.
"""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from Mall_North import _read, _lay, _camera
from Maquette import Form
import Garden_Materials as gm

RUNS = (
    (-260.35,-176.502,-91.978,-86.31,-91.978,-86.31),
    (-260.35,-176.502,-72.38,-66.74,-72.38,-66.74),
    (-176.50,-106.70,-92.002,-86.501,-92.002,-86.501),
    (-176.50,-106.70,-72.49,-66.947,-72.49,-66.947),
)
CENTRE=(-79.226318,-161.479674)
CAMERAS={
    'SouthAllee':(-87.65,-112.28,1.55,176.0,-3.2,24.),
    'SouthCrossing':(-71.82,-164.78,1.51,293.7,-2.1,28.),
}


def _grade(scene,frame):
    """Use the evaluated walk and island triangles, including the X=0 sector seam."""
    dg=bpy.context.evaluated_depsgraph_get()
    parts={16:[],17:[]}
    for code in ('004_012','005_012'):
        obj=scene.objects['ENV_SEC_'+code+'_Ground'].evaluated_get(dg)
        me=obj.data
        xf=np.asarray(frame.matrix_world.inverted()@obj.matrix_world)
        xyz=_read(me.vertices,'co',3,'f')@xf[:3,:3].T+xf[:3,3]
        tri=_read(me.loops,'vertex_index',1,'i').reshape(-1,3)
        mat=np.array([m.get('surface_index',-1) for m in me.materials])[
            _read(me.polygons,'material_index',1,'i').ravel()]
        near=(xyz[:,0]>-105)&(xyz[:,0]<-54)&(xyz[:,1]>-275)&(xyz[:,1]<-88)
        selected=near[tri].any(axis=1)
        for cls in parts:
            parts[cls].append(xyz[tri[(mat==cls)&selected]])
    surfaces={}
    for cls,groups in parts.items():
        pts=np.concatenate(groups).reshape(-1,3)
        ids=np.arange(len(pts)).reshape(-1,3)
        surfaces[cls]=BVHTree.FromPolygons(pts.tolist(),ids.tolist(),all_triangles=True)
    def grade(cls,xy):
        cast=surfaces[cls].ray_cast
        def hits():
            for x,y in xy.reshape(-1,2):
                p=cast((x,y,103.),(0.,0.,-1.),25.)[0]
                if p is None:
                    raise ValueError(('Not on mapped surface',cls,float(x),float(y)))
                yield p.z
        return np.fromiter(hits(),dtype='f',count=xy.size//2).reshape(xy.shape[:-1])
    return grade


def _blocks(rng):
    """Clip a jittered two-dimensional Voronoi field into individual stone faces."""
    seeds=np.array([(x+rng.uniform(-.081,.081),y+rng.uniform(-.07,.07))
                    for x in np.linspace(-.78,.78,8) for y in np.linspace(.31,2.035,11)])
    for i,q in enumerate(seeds):
        poly=[np.array(p) for p in [(-.87,.23),(.87,.23),(.87,2.11),(-.87,2.11)]]
        for j in np.argsort(np.sum((seeds-q)**2,axis=1))[1:17]:
            delta=seeds[j]-q
            mid=(seeds[j]+q)*.5
            result=[]
            for a,b in zip(poly,poly[1:]+poly[:1]):
                d,e=(a-mid)@delta,(b-mid)@delta
                if d<=0:result.append(a)
                if (d<=0)!=(e<=0):result.append(a+(b-a)*(d/(d-e)))
            poly=result
        if len(poly)<3:continue
        p=np.array(poly)
        # Short corner returns soften the shape without dissolving the mortar gap.
        a=.82*p+.18*np.roll(p,1,axis=0)
        b=.82*p+.18*np.roll(p,-1,axis=0)
        rim=np.stack([a,b],axis=1).reshape(-1,2)
        yield p.mean(axis=0),rim


def _cairn(col,frame,grade,rng):
    for k in ('Coping','Joint','Bronze','GreenPatina','Slate','Pewter'):
        m=bpy.data.materials['Garden | '+k]
        gm.materials[k]=m
        gm.meters[k]=m.get('metres_per_tile',1.)
    # Reuse the existing packed coping scan, with mineral variation per stone.
    mat=gm.materials['Coping'].copy()
    mat.name='S Mall | Fieldstone'
    gm.materials['Fieldstone']=mat
    gm.meters['Fieldstone']=1.43
    tree=mat.node_tree
    bs=tree.nodes.get('Principled BSDF')
    slot=bs.inputs['Base Color']
    color=tree.nodes.new('ShaderNodeVertexColor')
    color.layer_name='Patina'
    mix=tree.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1.
    mix.location=bs.location-Vector((242.,-358.))
    color.location=mix.location-Vector((244.,0.))
    tree.links.new(slot.links[0].from_socket,mix.inputs[1])
    tree.links.new(color.outputs['Color'],mix.inputs[2])
    tree.links.new(mix.outputs[0],slot)

    f=Form()
    f.box((0,0,.043),(2.34,2.34,.235),'Coping')
    f.box((0,0,.186),(2.07,2.07,.089),'Joint')
    f.box((0,0,.212),(2.02,2.02,.107),'Coping')
    f.box((0,0,2.146),(1.28,1.28,.096),'Coping')
    f.box((0,0,2.204),(1.16,1.16,.047),'Joint')
    f.box((0,0,2.235),(1.155,1.155,.062),'Coping')
    def half(z):return .878-.151*(z-.23)
    pts=[(u*half(z),v*half(z),z) for z in (.23,2.12)
         for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    f.add(pts,[(0,3,2,1),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)],'Joint')
    colours=[(1.,1.,1.)]*len(f.v)
    palette=np.array([[.52,.436,.36],[.38,.392,.405],[.635,.6,.52],
                      [.33,.29,.265],[.605,.432,.317],[.32,.346,.352],[.73,.68,.597]])
    count=0
    for side in range(4):
        rot=Matrix.Rotation(math.pi*.5*side,3,'Z')
        for centre,rim in _blocks(rng):
            n=len(rim)
            points=[]
            tones=[]
            shade=palette[int(rng.integers(0,len(palette)))]*rng.uniform(.79,1.13)
            h=rng.uniform(.033,.055)
            for size,depth,gain in [(.965,-.013,.30),(.915,h*.65,.76),(.766,h,1.)]:
                for u,z in centre+(rim-centre)*size:
                    w=half(z)
                    points.append(rot@Vector((w+depth+rng.uniform(-.004,.004),u*w/.87,z)))
                    tones.append(shade*gain*rng.uniform(.94,1.06))
            u,z=centre
            points.append(rot@Vector((half(z)+h+.008,u*half(z)/.87,z)))
            tones.append(shade*1.065)
            facets=[]
            for j in range(n):
                k=(j+1)%n
                for base in (0,n):
                    facets.append((base+j,base+k,base+k+n,base+j+n))
                facets.append((2*n+j,2*n+k,3*n))
            f.add(points,facets,'Fieldstone')
            colours.extend(tones)
            count+=1
    # Tilt the bronze relief along the east face. The short raised title and
    # year identify the landmark without guessing the full historic wording.
    angle=-math.atan(.151)
    plate=Matrix.Rotation(angle,3,'Y')
    origin=Vector((half(1.27)+.082,0.,1.27))
    def place(x,y,z):return origin+plate@Vector((x,y,z))
    for x,w,h,d,material in [(0.,.889,.658,.054,'Slate'),(.026,.875,.645,.025,'Bronze'),
                             (.041,.821,.592,.008,'GreenPatina')]:
        f.box(place(x,0,0),(d,w,h),material,plate)
    for y in (-.375,.375):
        for z in (-.258,.258):
            f.stem(place(.043,y,z),place(.055,y,z),.014,.012,'Bronze',12)
    for z in (-.062,.073):
        f.box(place(.048,0.,z),(.004,.54,.006),'Bronze',plate)
    for text,z,width in [('GREAT TREK',.151,.635),('1922',-.154,.321)]:
        font=bpy.data.curves.new('Cairn inscription','FONT')
        font.body=text
        font.align_x='CENTER'
        font.align_y='CENTER'
        font.resolution_u=4
        font.extrude=.015
        ob=bpy.data.objects.new('Cairn lettering',font)
        col.objects.link(ob)
        bpy.context.view_layer.update()
        scale=width/ob.dimensions.x
        mesh=ob.to_mesh()
        f.add([place(.051+v.co.z*scale,v.co.x*scale,z+v.co.y*scale) for v in mesh.vertices],
              [tuple(face.vertices) for face in mesh.polygons],'Bronze')
        ob.to_mesh_clear()
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(font)
    colours.extend([(1.,1.,1.)]*(len(f.v)-len(colours)))
    unit=gm.asset(col,'S Mall | Great Trek Cairn',f,0.)
    attr=unit.data.color_attributes.new('Patina','FLOAT_COLOR','POINT')
    attr.data.foreach_set('color',np.ascontiguousarray(np.c_[colours,np.ones(len(colours))],'f').ravel())
    unit.data.update()
    unit.parent=frame
    unit.location=(*CENTRE,float(grade(16,np.array([CENTRE]))[0]))
    unit['stones']=count
    unit['reference']='UBC Main Mall sections 3 and 4. UBC Legacies plaque and UBC Campus Photo Walk.'
    unit['method']='Class 16 polygon centroid. Profile, east-facing plaque and relief title interpreted.'
    return count


def build(scene):
    if 'SouthAllee' in scene.objects:raise ValueError('South Main Mall already present')
    frame=scene.objects['EPSG 32610 · Garden frame']
    col=bpy.data.collections.new('29 | Main Mall · Agricultural Road and Great Trek Cairn')
    scene.collection.children.link(col)
    grade=_grade(scene,frame)
    rng=np.random.default_rng(19221028)
    total=0
    for run,key in zip(RUNS,('W1','E1','W2','E2')):
        total+=_lay(col,frame,run,'South '+key,grade,rng)
        ob=col.objects['N Mall | Walk South '+key]
        ob.name='S Mall | Walk '+key
        ob.data.name=ob.name
        ob['south_field_units']=ob['north_field_units']
        ob['south_border_units']=ob['north_border_units']
        del ob['north_field_units'],ob['north_border_units']
        ob['ground_source']='UBC class 17 SEC_004_012 and SEC_005_012. Raycast to evaluated mesh.'
    # Four paired lighting stations. Seats face across the walk and stay clear
    # of the diagonal cross paths and every registered oak trunk.
    for side,x in [('W',-91.41),('E',-67.55)]:
        for name,ys in [('Pedestrian light',(-114.68,-152.27,-197.58,-248.12)),
                        ('Slatted seat',(-133.14,-186.34,-241.11))]:
            for k,y in enumerate(ys,1):
                template=scene.objects['N Mall | '+name+' '+side+'1']
                ob=template.copy()
                ob.name='S Mall | '+name+' '+side+str(k)
                ob.location=(x,y,float(grade(17,np.array([[x,y]]))[0])+.005)
                ob['method']='Illustrative, along outer shoulders of mapped walks'
                col.objects.link(ob)
    stones=_cairn(col,frame,grade,rng)
    for name,params in CAMERAS.items():_camera(col,frame,name,params,grade)
    bpy.context.view_layer.update()
    for ob in col.objects:
        x,y,z=ob.matrix_world.translation
        assert max(abs(x),abs(y))<256 and 85<z<99,(ob.name,x,y,z)
    return dict(pavers=total,lights=8,benches=6,cairn_stones=stones,cairn_centre=list(CENTRE),
                paving_area_m2=round(sum(o.get('horizontal_area_m2',0) for o in col.objects),2),
                cameras=list(CAMERAS))

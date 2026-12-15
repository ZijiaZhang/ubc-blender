"""Physically modelled oak furrows, split UVs and lichen detail for the Main Mall."""
from pathlib import Path
import bpy, sys, json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Street_Trees import _Tree
from Export_Street_Details import array, Stream
ROOT=Path(__file__).resolve().parents[1]
SCAN='jolcham_oak_bark_01'
MAPS=ROOT/'Textures'/'Vegetation'/'Trees'/SCAN
OUT=ROOT/'Exports'/'Central'/'v008'
NATIVE=['fir_tree_01_bark','fir_tree_01_trunk_a','fir_tree_01_trunk_b','tree_small_02_trunk','jacaranda_tree_trunk','fir_sapling_medium_branches']

def maps():
    textures={}
    for role in ('diff','disp','nor_gl','rough','ao'):
        f=MAPS/(SCAN+'_'+role+'_2k.jpg')
        im=bpy.data.images.load(str(f),check_existing=True)
        im.colorspace_settings.name='sRGB' if role=='diff' else 'Non-Color'
        if not im.packed_file:im.pack()
        textures[role]=im
    h=textures['disp']
    x,y=h.size[:]
    px=np.empty(x*y*4,'f')
    h.pixels.foreach_get(px)
    # A small filtered height field for the geometric relief; the finer
    # frequencies survive in the tangent normal and high resolution bump.
    hm=px.reshape(y//16,16,x//16,16,4)[:,:,:,:,0].mean((1,3))
    return textures,np.clip((hm-np.median(hm))/max(.025,hm.std()),-2.8,2.8)

def unit(a):
    return a/np.maximum(1.e-8,np.linalg.norm(a,axis=-1,keepdims=True))

def sample(p,u,v):
    h,w=p.shape
    u=u*w-.5; v=v*h-.5
    i=np.floor(u).astype('i');j=np.floor(v).astype('i')
    a=u-i;b=v-j
    def row(k):
        return p[k%h,i%w]*(1.-a)+p[k%h,(i+1)%w]*a
    return row(j)*(1.-b)+row(j+1)*b

def rows(x,t,cycle):
    # Cardinal spline around each closed section. Endpoints along limbs clamp.
    k=t.astype('i')
    f=(t-k).reshape((-1,)+(1,)*(x.ndim-1))
    a,b,c,d=[x[(k+i)%len(x) if cycle else np.clip(k+i,0,len(x)-1)] for i in (-1,0,1,2)]
    return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(-a+3*b-3*c+d)))

class Oak(_Tree):
    def __init__(self,index,relief):
        super().__init__(index)
        self.relief=relief
        self.rings=[]
        self.total=0
        self.depth=0.
    def tube(self,path,radii,sides):
        first=len(self.verts);face=len(self.faces)
        super().tube(path,radii,sides)
        # Reuse the original growth path and RNG. No leaf or tree moves.
        vertices=np.array(self.verts[first:]).reshape(-1,sides,3)
        coords=np.array(self.uv[first:]).reshape(-1,sides,2)
        n=len(vertices)
        step=coords[0,1,0]-coords[0,0,0]
        around=sides*step
        if sides<9:
            self.rings.append((face,n-1,sides,around))
            return
        del self.verts[first:];del self.uv[first:];del self.faces[face:]
        main=sides==29
        root=sides==9
        repeat=max(1,round(around*(.72 if main else .88)))
        # A fine mesh at pedestrian height transitions to wider rings above the fork.
        count=sides*(9 if main else 3 if root else 2)
        zsteps=np.clip(np.ceil(np.diff(coords[:,0,1])*1.34/(.024 if main else .092)),1,26).astype(int)
        if main:zsteps[21:]=np.maximum(1,zsteps[21:]//4)
        vsteps=np.r_[np.concatenate([np.arange(t)/t+i for i,t in enumerate(zsteps)]),n-1.]
        m=len(vsteps)
        angular=np.arange(count)*sides/count
        p=rows(rows(vertices.swapaxes(0,1),angular,True).swapaxes(0,1),vsteps,False)
        centre=p.mean(axis=1,keepdims=True)
        axis=unit(p-centre)
        v=np.interp(vsteps,np.arange(n),coords[:,0,1])[:,None]*.685
        t=np.arange(count)[None,:]*2*np.pi/count
        # Slight grain twist and weather interruptions avoid continuous straight grooves.
        theta=t+.031*np.sin(8*v+np.sin(t*5))+.018*np.cos(19*v+np.sin(t*6))
        u=coords[0,0,0]+theta*(repeat/(np.pi*2))
        uv=np.stack(np.broadcast_arrays(u,v),axis=-1)
        h=sample(self.relief,u,v)
        ridges=(.5+.5*np.cos(theta*(35 if main else 18)+1.7*np.sin(theta*6+4*v)))**3
        knurl=np.sin(theta*13+3*v)*np.cos(theta*22-7*v)
        relief=.0047*h-.0125*ridges*(.8+.2*np.cos(13*v+theta*7))+.0034*knurl
        size=np.linalg.norm(p-centre,axis=2)
        relief*=np.clip(size/.235,.08,1.)
        p+=axis*relief[:,:,None]
        self.depth=max(self.depth,float(np.abs(relief).max()))
        indices=np.arange(m*count,dtype='i').reshape(m,count)+first
        right=np.roll(indices,-1,1)
        quad=np.stack([indices[:-1],right[:-1],right[1:],indices[1:]],axis=-1)
        self.verts.extend(p.reshape(-1,3).tolist())
        self.uv.extend(uv.reshape(-1,2).tolist())
        self.faces.extend(quad.reshape(-1,4).tolist())
        self.rings.append((face,m-1,count,repeat))
        self.total+=len(quad)*count
    def fix(self,mesh):
        # Original point UVs fold the closing segment back across the tube.
        # Split just the two loops on each closing quad in Blender and at export.
        layer=mesh.uv_layers.active
        uv=array(layer.data,'uv',2)
        cuts=0
        for start,n,count,repeat in self.rings:
            ids=(start+np.arange(1,n+1)*count-1)*4
            uv[ids+1,0]+=repeat
            uv[ids+2,0]+=repeat
            cuts+=n
        layer.data.foreach_set('uv',uv.ravel())
        mesh.update()
        return cuts

def trunk(mat,images=None):
    tree=mat.node_tree
    bs=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not bs or not bs.inputs['Base Color'].is_linked:
        print('Skipping',mat.name)
        return False
    link=tree.links.new
    hero=images is not None
    if hero:
        for n in list(tree.nodes):
            if n.type not in ['BSDF_PRINCIPLED','OUTPUT_MATERIAL']:tree.nodes.remove(n)
    x=bs.location.x
    y=bs.location.y
    def node(typ,s,t,label):
        obj=tree.nodes.new('ShaderNode'+typ)
        obj.label=label;obj.location=x+s,y+t
        return obj
    def put(value,slot):
        if hasattr(value,'is_output'):link(value,slot)
        else:slot.default_value=value
    def mix(c,tint,fac,px,py,label,mode='MULTIPLY'):
        n=node('MixRGB',px,py,label)
        n.blend_type=mode
        for inp,v in zip(n.inputs,[fac,c,tint]):put(v,inp)
        return n.outputs[0]
    def math(op,a,b,s,t):
        n=node('Math',s,t,op)
        n.operation=op
        put(a,n.inputs[0]);put(b,n.inputs[1])
        return n.outputs[0]
    def ramp(v,lo,hi,a,b,s,t,label):
        n=node('MapRange',s,t,label)
        n.interpolation_type='SMOOTHSTEP'
        for i,w in enumerate((v,lo,hi,a,b)):put(w,n.inputs[i])
        return n.outputs[0]
    if hero:
        tex={}
        for i,role in enumerate(['diff','ao','rough','nor_gl','disp']):
            im=node('TexImage',-1980,250-i*325,'Oak '+role)
            im.image=images[role]
            tex[role]=im.outputs[0]
        col=mix(tex['diff'],tex['ao'],.48,-1610,300,'Fissure contact')
        # Grey-brown, chalky plates. Preserve lichen detail from the scan.
        h=node('HueSaturation',-1360,300,'Silvered oak plates')
        h.inputs['Saturation'].default_value=.66
        h.inputs['Value'].default_value=1.32
        link(col,h.inputs['Color'])
        col=h.outputs[0]
        normal=node('NormalMap',-1420,-650,'Split grain')
        put(1.1,normal.inputs['Strength']);link(tex['nor_gl'],normal.inputs['Color'])
        bump=node('Bump',-850,-755,'Fine raised flakes')
        put(.45,bump.inputs['Strength']);put(.013,bump.inputs['Distance'])
        link(tex['disp'],bump.inputs['Height']);link(normal.outputs[0],bump.inputs['Normal'])
        link(bump.outputs[0],bs.inputs['Normal'])
        rough=ramp(tex['rough'],.21,.88,.50,.93,-1220,-460,'Weathered bark roughness')
        link(rough,bs.inputs['Roughness'])
        bs.inputs['Specular IOR Level'].default_value=.29
    else:
        col=bs.inputs['Base Color'].links[0].from_socket
    tc=node('TexCoord',-1940,1020,'Anchor to the tree')
    split=node('SeparateXYZ',-1610,760,'Ground height')
    link(tc.outputs['Object'],split.inputs[0])
    scale=node('VectorMath',-1680,1260,'Follow grain')
    scale.operation='MULTIPLY'
    link(tc.outputs['Object'],scale.inputs[0])
    scale.inputs[1].default_value=(1.8,1.8,.65)
    noise=node('TexNoise',-1390,1270,'Rain and growth')
    noise.noise_dimensions='4D'
    no=node('ObjectInfo',-1690,1580,'Instance')
    link(no.outputs['Random'],noise.inputs['W'])
    link(scale.outputs[0],noise.inputs['Vector'])
    for name,v in [('Scale',4.1),('Detail',5.),('Roughness',.68),('Distortion',.33)]:noise.inputs[name].default_value=v
    patch=noise.outputs['Fac']
    rise=math('ADD',split.outputs['Z'],math('MULTIPLY',patch,-1.32,-1100,1060),-935,860)
    root=ramp(rise,-.62,.32,1.,0.,-720,905,'Damp foot')
    blotch=ramp(patch,.27,.70,.60,1.31,-930,520,'Growth variation')
    col=mix(col,blotch,1. if hero else .82,-655,325,'Dry and wet plates')
    col=mix(col,(.43,.60,.33,1.),root,-438,305,'Moss-stained collar')
    spots=ramp(patch,.60,.749,0.,.32,-500,630,'Mineral flecks')
    col=mix(col,(.258,.256,.178,1.),spots,-214,288,'Pale lichen','MIX')
    link(col,bs.inputs['Base Color'])
    mat['oak_pass']='v008'
    return True

def export(mesh,stream):
    # Export split corner UVs while preserving the smooth normals of a
    # continuous stem. Foliage comes from the existing, already baked meshes.
    mesh.calc_loop_triangles()
    ids=array(mesh.loop_triangles,'material_index',1,'i').ravel()
    q=array(mesh.loop_triangles,'vertices',3,'i')
    loops=array(mesh.loop_triangles,'loops',3,'i')
    n=q[ids==1].min()
    bark=q[ids==0]
    uvs=array(mesh.uv_layers.active.data,'uv',2)[loops[ids==0]].reshape(-1,2)
    p=array(mesh.vertices,'co',3)
    norm=array(mesh.vertices,'normal',3)
    v=bark.ravel()
    # No bit casting. The two sides of a seam may share a vertex but not U.
    key=np.column_stack([v.astype('d'),uvs])
    _,ix,rev=np.unique(key,axis=0,return_index=True,return_inverse=True)
    sel=v[ix]
    assert len(sel)>n
    return stream.surface(mesh.materials[0],p[sel],norm[sel],rev.reshape(-1,3),uvs[ix])

def build(scene):
    OUT.mkdir(exist_ok=True,parents=True)
    images,hm=maps()
    trees=[o for o in scene.objects if 'tree_id' in o]
    old=[bpy.data.meshes['Mall | Oak '+str(i)] for i in range(1,4)]
    wood=bpy.data.materials['Mall | Fissured oak bark']
    assert trunk(wood,images)
    matlist=[name for name in NATIVE if name in bpy.data.materials and trunk(bpy.data.materials[name])]
    manifest={'wood':{},'variants':{},'other_materials':matlist}
    with (OUT/'Oak.bin').open('wb') as f:
        stream=Stream(f)
        for i,mesh in enumerate(old):
            label=mesh.name
            oak=Oak(i,hm)
            fresh=oak.mesh(wood,mesh.materials[1])
            cuts=oak.fix(fresh)
            oldco=array(mesh.vertices,'co',3)
            newco=array(fresh.vertices,'co',3)
            # Seven vertices per leaf. Exact preservation across the three variants.
            leaves=98000*7
            assert np.array_equal(oldco[-leaves:],newco[-leaves:]),label
            objs=[o for o in trees if o.data==mesh]
            for o in objs:o.data=fresh
            mesh.name='Retired '+label
            fresh.name=label
            manifest['variants'][label]=dict(instances=len(objs),max_relief_m=round(oak.depth,5),
                    detailed_quads=oak.total,seam_quads=cuts,unchanged_leaves=leaves//7)
            manifest['wood'][label]=export(fresh,stream)
            print(label,manifest['variants'][label],flush=True)
        manifest['bytes']=f.tell()
    assert sum(i['instances'] for i in manifest['variants'].values())==29
    (OUT/'Oak.json').write_text(json.dumps(manifest,indent=2))
    return {k:v for k,v in manifest.items() if k!='wood'}

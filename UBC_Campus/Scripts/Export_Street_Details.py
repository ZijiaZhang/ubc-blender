"""Static and instanced Street details for Godot. Run in Blender over the saved v006."""
from pathlib import Path
import json,sys
import numpy as np
if '--bake-oaks' not in sys.argv:
    import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Street_Exclusions import superseded

BASE = Path(__file__).resolve().parents[1]
DEST = BASE / 'Exports/Central/v006/Details'
CHANGE = np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]],'f')

# Reuse the same scans as the previous game export. Values are scene-linear.
SCANS={
    'Wells | Worn exposed aggregate': ('Architecture/concrete_wall_007_base.jpg', [.567,.566,.632]),
    'Wells | Rain-darkened retaining concrete': ('Architecture/concrete_wall_008_base.jpg', [.838,.827,.873]),
    'Street | Tread': ('Architecture/concrete_wall_007_base.jpg', [.742,.752,.883]),
    'Street | Aggregate': ('Architecture/gravel_concrete_02_base.jpg', [.684,.677,.727]),
    'Garden | Earth': ('Ground/yellow_flower_mulch_Diffuse.jpg', [.49,.55,.55]),
    'Mall | Fissured oak bark': ('Trees/fir_tree_01_bark_diff.png', [.65,.68,.66]),
    'Mall | Lime green oak': ('Trees/tree_small_02_leaves_diff.png', [1.24,1.31,.94]),
    'Mall | Summer oak': ('Trees/tree_small_02_leaves_diff.png', [.94,1.03,.93])
}


def array(coll, attr, n, dtype='f'):
    a=np.empty((len(coll),n),dtype)
    coll.foreach_get(attr,a.ravel())
    return a


def axis(a):
    return a[:,[0,2,1]] * np.array([1.,1.,-1.],'f')


def xform(o):
    return (CHANGE @ np.array(o.matrix_world,'f') @ CHANGE.T)[:3].reshape(-1).tolist()


def profile(mat):
    tag=mat.name
    tree=mat.node_tree
    bs=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    rough=bs.inputs['Roughness'].default_value if bs else .68
    metal=bs.inputs['Metallic'].default_value if bs else 0.
    tex,color=SCANS.get(tag,('',list(mat.diffuse_color[:3])))
    leafy=' oak' in tag or 'Summer foliage' in tag or 'Verge ' in tag
    if tag.startswith(('Wells | Summer','Wells | Spent','Wells | Dark')):
        color=[1.,1.,1.]
    if 'Fissured' in tag:
        leafy=False
    return dict(label=tag,tex=tex,tint=color,rough=round(rough,4),metal=round(metal,4),leaf=leafy)


class Stream:
    def __init__(self,file):
        self.file=file
        self.materials={}

    def append(self, values, dtype='f'):
        a=np.ascontiguousarray(values,dtype=dtype)
        assert np.isfinite(a).all()
        offset=self.file.tell()
        self.file.write(a.tobytes())
        return (offset,a.nbytes)

    def surface(self, mat, xyz, norm, tri, uv=None, color=None):
        assert tri.min()>=0 and tri.max()<len(xyz)
        assert len(norm)==len(xyz)
        self.materials[mat.name]=profile(mat)
        ret=dict(mat=mat.name,xyz=self.append(axis(xyz)),normal=self.append(axis(norm)),
                 index=self.append(tri[:,[0,2,1]],'i'),triangles=len(tri))
        if uv is not None:
            assert len(uv)==len(xyz)
            uv=uv.copy()
            uv[:,1]=1.-uv[:,1]
            ret['uv']=self.append(uv)
        if color is not None:
            assert len(color)==len(xyz)
            # Godot stores vertex colours in 8-bit linear channels. Normalize expansive tints.
            peak=max(1.,float(color.max()))
            ret['gain']=round(peak,5)
            ret['color']=self.append(np.column_stack((color/peak,np.ones(len(color),'f'))))
        return ret

    def regular(self,m):
        # Keep hard edges and corner UVs on the built fabric. Organics share point data.
        m.calc_loop_triangles()
        p=array(m.vertices,'co',3)
        vi=array(m.loop_triangles,'vertices',3,'i')
        slots=array(m.loop_triangles,'material_index',1,'i')[:,0]
        color=m.color_attributes.get('Patina')
        rgb=array(color.data,'color',4)[:,:3] if color else None
        if len(m.materials)==1 and not m.uv_layers.active:
            return [self.surface(m.materials[0],p,array(m.vertices,'normal',3),vi,color=rgb)]
        corner=array(m.corner_normals,'vector',3)
        li=array(m.loop_triangles,'loops',3,'i')
        loop_v=array(m.loops,'vertex_index',1,'i')[:,0]
        uv=array(m.uv_layers.active.data,'uv',2) if m.uv_layers.active else None
        rows=[]
        for i,mat in enumerate(m.materials):
            mask=slots==i
            if not mask.any():continue
            ids,rev=np.unique(li[mask],return_inverse=True)
            v=loop_v[ids]
            rows.append(self.surface(mat,p[v],corner[ids],rev.reshape(-1,3),
                                uv[ids] if uv is not None else None,rgb[v] if rgb is not None else None))
        return rows

    def crowns(self,m):
        # Seven points per folded oak leaf and seven leaves per twig in Street_Trees.
        # Share the same geometry for every tree with the same growth habit.
        m.calc_loop_triangles()
        xyz=array(m.vertices,'co',3)
        norm=array(m.vertices,'normal',3)
        tris=array(m.loop_triangles,'vertices',3,'i')
        loops=array(m.loop_triangles,'loops',3,'i')
        ids=array(m.loop_triangles,'material_index',1,'i')[:,0]
        uv=array(m.uv_layers.active.data,'uv',2)
        chlor=array(m.attributes['Chlorophyll'].data,'value',1)
        atlas=np.zeros((len(xyz),2),'f')
        atlas[tris.ravel()]=uv[loops.ravel()]
        bark=tris[ids==0]
        leaf0=tris[ids==1].min()
        assert bark.max()<leaf0 and (len(xyz)-leaf0)%49==0
        base=xyz[leaf0:].reshape(-1,7,3)
        count=len(base)
        out=[]
        # Full close geometry. Reduce leaf count and broaden blades at larger distances.
        # Keep the exact exterior ring of solid branches in all three models.
        trunk_end=leaf0-count//7*4
        branches=bark[(bark<trunk_end).all(axis=1)]
        fullwood=self.surface(m.materials[0],xyz[:leaf0],norm[:leaf0],bark,atlas[:leaf0])
        midwood=self.surface(m.materials[0],xyz[:trunk_end],norm[:trunk_end],branches,atlas[:trunk_end])
        tint=np.broadcast_to(chlor[leaf0:],(len(base)*7,3)).reshape(-1,7,3)
        uv7=atlas[leaf0:].reshape(-1,7,2)
        n7=norm[leaf0:].reshape(-1,7,3)
        fullleaf=self.surface(m.materials[1],xyz[leaf0:],norm[leaf0:],tris[ids==1]-leaf0,
                              atlas[leaf0:],tint.reshape(-1,3))
        out.append([fullwood,fullleaf])
        rng=np.random.default_rng(14223)
        rank=rng.random(count)
        for fraction,scale in [(.55,1.53),(.145,2.96)]:
            selected=np.flatnonzero(rank<fraction)
            # Diamond with long axis on the original midrib.
            t=base[selected]
            w=(t[:,2]-t[:,4]+t[:,1]-t[:,5])*.254
            tri=np.array([[0,2,1],[0,3,2]],'i')[None,:,:]+4*np.arange(len(selected))[:,None,None]
            axis0=(t[:,3]-t[:,0])*.5
            centre=t[:,6]
            points=np.stack([centre-axis0*scale,centre+w*scale,centre+axis0*scale,centre-w*scale],1)
            take=[0,2,3,4]
            leaf=self.surface(m.materials[1],points.reshape(-1,3),n7[selected][:,take].reshape(-1,3),
                       tri.reshape(-1,3),uv7[selected][:,take].reshape(-1,2),tint[selected][:,take].reshape(-1,3))
            out.append([midwood,leaf])
        return out


def oak_visibility(blades):
    """Cosine-weighted sky transmittance through projected leaf area in Godot axes.

    Each point is the folded midrib of one actual leaf. Orthographic depth bins
    provide an approximation of the intervening leaf area along each direction.
    Count half of the remaining area in the receiver bin, excluding its own
    contribution. Rotate the grid with the light to avoid axis-aligned banding.
    """
    centers=blades[:,6].copy()
    centers-=centers.mean(0)
    area_vec=np.cross(blades[:,3]-blades[:,0],blades[:,2]-blades[:,4])*.62
    area=np.linalg.norm(area_vec,axis=1)
    tally=np.zeros(len(centers))
    total=0.
    rays=48
    pitch=.236
    for i in range(rays):
        h=(i+.5)/rays
        radius=np.sqrt(1.-h*h)
        angle=i*np.pi*(3.-np.sqrt(5.))
        co,si=np.cos(angle),np.sin(angle)
        light=np.array([co*radius,h,si*radius],'f')
        tangent=np.array([-si,0.,co],'f')
        bitan=np.cross(tangent,light)
        uvw=np.stack([tangent,bitan,-light])
        cells=np.einsum('kj,ij->ki',centers,uvw)/pitch
        cells=(cells-cells.min(0)).astype('i')
        shape=tuple(cells.max(0)+1)
        k=np.ravel_multi_index(cells.T,shape)
        projected=np.abs(np.einsum('ij,j->i',area_vec,light))
        density=(.94*projected+.06*area)/(pitch*pitch)
        bins=np.bincount(k,weights=density,minlength=int(np.prod(shape)))
        ahead=np.cumsum(bins.reshape(shape),axis=2).ravel()[k]-.5*(bins[k]+density)
        # Overcast sky, some wrap from low angles and transmission through laminae.
        weight=.23+.77*h
        tally+=weight*np.exp(-.86*np.maximum(ahead,0.))
        total+=weight
    return np.clip(tally/total,0.,1.).astype('f')


def bake_oaks(data):
    """Store incoming skylight per leaf in the spare alpha channel of the opaque material."""
    stream=np.memmap(DEST/'Street.bin',mode='r+',dtype='u1')
    assert stream.nbytes==data['size']
    def view(ref,n):
        offset,length=ref
        return stream[offset:offset+length].view('<f4').reshape(-1,n)
    stats={}
    for key,models in data['oak_models'].items():
        blades=view(models[0][1]['xyz'],3).reshape(-1,7,3)
        exposure=oak_visibility(blades)
        q=np.quantile(exposure,[0,.1,.25,.5,.75,.9,.99,1])
        stats[key]=dict(leaves=len(exposure),visibility_quantiles=q.tolist())
        print('Oak skylight',key,q.round(3),flush=True)
        # Use the same subset as the game LOD builder, avoiding changes in shade
        # when switching models. The RGB chlorophyll values remain untouched.
        rank=np.random.default_rng(14223).random(len(exposure))
        for tier,ratio in enumerate([1.,.55,.145]):
            color=view(models[tier][1]['color'],4)
            value=exposure[rank<ratio]
            assert len(color)==len(value)*(7 if tier==0 else 4)
            color.reshape(len(value),-1,4)[:,:,3]=value[:,None]
    stream.flush()
    (DEST/'CanopyLight.json').write_text(json.dumps(dict(
        directions=48,voxel_pitch_m=.236,quantiles=[0,.1,.25,.5,.75,.9,.99,1],oak_models=stats),
        indent=2),encoding='utf8')


def run():
    scene=bpy.context.scene
    assert scene.get('ground_version')=='v006'
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    DEST.mkdir(exist_ok=True,parents=True)
    objects=[]
    trees=[]
    species={}
    suppress=superseded()
    hidden=0
    with (DEST/'Street.bin').open('wb') as raw:
        stream=Stream(raw)
        for coll in scene.collection.children_recursive:
            if coll.name.startswith(('06 |','06b |')):
                for o in coll.objects:
                    if o.hide_render and o.type=='MESH' and 'tree_id' not in o:
                        hidden+=1
            if not coll.name.startswith(('21 |','22 |','23 |','24 |')): continue
            for o in coll.objects:
                if o.hide_render or o.type!='MESH':continue
                if coll.name.startswith('23 |') and not o.name.startswith('RSCU |'):continue
                source=o.evaluated_get(dg)
                layers=stream.regular(source.data)
                name=o.name
                thin=any(k in name for k in ('fragments','Volunteer grass','Leaf litter','volunteer grass'))
                leaf='Folded evergreen' in name
                collision=any(key in name for key in ('casting','drum','Raised loam','four stone','handrail','Stone garden seat','bollard','Disc luminaire'))
                objects.append(dict(label=name,xform=xform(o),layers=layers,collision=collision,
                                    far=26 if thin else 55 if leaf else 0,small=thin,foliage=leaf or 'canopy shade' in name))
        for o in scene.objects:
            if 'mall_growth' not in o:continue
            key=o.data.name
            if key not in species:
                species[key]=stream.crowns(o.data)
                print(key,'triangles by LOD',[sum(s['triangles'] for s in tier) for tier in species[key]],flush=True)
            trees.append(dict(key=key,xform=xform(o),id=str(o['tree_id'])))
        assert len(trees)==17 and len(species)==3
        assert sum('bollard' in row['label'] for row in objects)==34
        assert sum('casting' in row['label'] for row in objects)==8
        assert len(suppress)==hidden
        data=dict(geometry=objects,oak_models=species,trees=trees,exclude=suppress,materials=stream.materials,
                  size=raw.tell(),source=Path(bpy.data.filepath).name)
    bake_oaks(data)
    (DEST/'Street.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
    print('Street export',len(objects),'details,',len(trees),'trees,',len(suppress),'hidden plants,',
          sum(s['triangles'] for row in objects for s in row['layers']),'detail triangles,',data['size'],'bytes')

if __name__=='__main__':
    if '--bake-oaks' in sys.argv:
        bake_oaks(json.loads((DEST/'Street.json').read_text('utf8')))
    else:run()

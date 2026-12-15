"""Blender v006 Main Mall oaks. Procedural growth at v005's existing survey roots."""
from math import sin, cos, pi, tau
import math
import random
import numpy as np
import bpy
from mathutils import Vector

# IDs of surveyed trunks in the eight planters, grouped by photos' growth habits.
# Centreline +Y in the garden points north along Main Mall.
PLANTERS = {'725': 0, '5254': 1, '605': 0, '596': 1, '3780': 0, '595': 1, '74': 2, '845': 0}
SOIL = {'725': 89.80, '5254': 89.80, '605': 89.75, '596': 89.78,
        '3780': 89.73, '595': 89.80, '74': 89.88, '845': 89.79}
NORTH = math.radians(118.)
Z = Vector((0., 0., 1.))


def _node(t,kind,x,y):
    n=t.nodes.new('ShaderNode'+kind)
    n.location=(x,y)
    return n


def _wood():
    m=bpy.data.materials.new('Mall | Fissured oak bark')
    m.use_nodes=True
    m.diffuse_color=(.044,.035,.024,1.)
    t=m.node_tree
    link=t.links.new
    bs=t.nodes.get('Principled BSDF')
    color=_node(t,'TexImage',-850,360)
    color.image=bpy.data.images['fir_tree_01_bark_diff.png']
    tint=_node(t,'MixRGB',-420,355)
    tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=1.
    tint.inputs[2].default_value=(.65,.68,.66,1.)
    link(color.outputs[0],tint.inputs[1])
    link(tint.outputs[0],bs.inputs['Base Color'])
    normal=_node(t,'TexImage',-850,0)
    normal.image=bpy.data.images['fir_tree_01_bark_nor_gl.png']
    bump=_node(t,'NormalMap',-390,0)
    bump.inputs['Strength'].default_value=.82
    link(normal.outputs[0],bump.inputs['Color'])
    link(bump.outputs[0],bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value=.86
    bs.inputs['Specular IOR Level'].default_value=.23
    return m


def _leaf(sunny):
    m=bpy.data.materials.new('Mall | Lime green oak' if sunny else 'Mall | Summer oak')
    m.use_nodes=True
    m.diffuse_color=(.063,.104,.029,1.)
    t=m.node_tree
    t.nodes.clear()
    link=t.links.new
    tex=_node(t,'TexImage',-870,290)
    tex.image=bpy.data.images['tree_small_02_leaves_diff.png']
    # The UVs use a single veined leaf inside the original sheet. Lobes
    # and the folded midrib are mesh geometry with opaque shadow rays.
    attr=_node(t,'Attribute',-830,-90)
    attr.attribute_name='Chlorophyll'
    mix=_node(t,'MixRGB',-490,290)
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1.
    link(tex.outputs[0],mix.inputs[1])
    link(attr.outputs['Fac'],mix.inputs[2])
    tint=_node(t,'MixRGB',-300,290)
    tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=1.
    tint.inputs[2].default_value=(1.24,1.31,.94,1.) if sunny else (.94,1.03,.93,1.)
    link(mix.outputs[0],tint.inputs[1])
    surface=_node(t,'BsdfDiffuse',-60,330)
    surface.inputs['Roughness'].default_value=.55
    through=_node(t,'BsdfTranslucent',-60,130)
    for n in [surface,through]:
        link(tint.outputs[0],n.inputs['Color'])
    blend=_node(t,'MixShader',205,280)
    blend.inputs[0].default_value=.27
    link(surface.outputs[0],blend.inputs[1])
    link(through.outputs[0],blend.inputs[2])
    out=_node(t,'OutputMaterial',440,280)
    link(blend.outputs[0],out.inputs[0])
    return m


def _polar(angle,radius,z=0.):
    return Vector((cos(angle)*radius,sin(angle)*radius,z))


class _Tree:
    def __init__(self,habit):
        self.kind=habit
        self.rng=random.Random([354,1723,91][habit])
        self.seed=380154+habit
        self.verts=[]
        self.uv=[]
        self.faces=[]
        self.tips=[]

    def tube(self,path,radii,sides):
        """Parallel transported rings with a tapered, fluted surface and bark UVs."""
        if sides>=9:
            # Interpolate the large knees while preserving every fork position.
            controls=[path[0],*path,path[-1]]
            smooth=[]
            widths=[]
            for i in range(len(path)-1):
                a,b,c,d=controls[i:i+4]
                smooth.extend((b,((b+c)*9.-(a+d))*.0625))
                widths.extend((radii[i],(radii[i]+radii[i+1])*.5))
            path=smooth+[path[-1]]
            radii=widths+[radii[-1]]
        if self.kind==1 and sides>=9:
            # Broad crowns need a narrower stem in proportion to the spread.
            radii=[r*.76 for r in radii]
        first=len(self.verts)
        around=tau*radii[0]/1.04
        s0=self.rng.random()
        v=self.rng.random()
        prev=None
        axis=Vector((1.,0.,0.))
        for j,p in enumerate(path):
            a=path[max(j-1,0)]
            b=path[min(j+1,len(path)-1)]
            tangent=(b-a).normalized()
            if prev is None:
                axis=tangent.orthogonal().normalized()
            else:
                axis=prev.rotation_difference(tangent)@axis
                v+=(p-path[j-1]).length/1.34
            side=tangent.cross(axis)
            prev=tangent
            for k in range(sides):
                phi=k*tau/sides
                groove=1+.047*sin(4*phi+.23*j)+.027*sin(7*phi-.18*j)+.019*cos(13*phi+.12*j)
                if sides>18 and p.z<.7:
                    groove+=.14*cos(6*phi)*(1.-min(1.,max(0.,p.z/.7)))
                self.verts.append(tuple(p+radii[j]*groove*(axis*cos(phi)+side*sin(phi))))
                self.uv.append((s0+around*k/sides,v))
                if j:
                    lo=first+(j-1)*sides
                    x=lo+k
                    y=lo+(k+1)%sides
                    self.faces.append((x,y,y+sides,x+sides))

    def limb(self,start,end,r0,r1,steps,sides,angle,elbow):
        lateral=_polar(angle+pi*.5,1.)
        length=(end-start).length
        wobble=self.rng.uniform(-.14,.14)*length
        path=[]
        radii=[]
        for j in range(steps+1):
            u=j/steps
            q=start.lerp(end,u)
            if 0<j<steps:
                q+=sin(pi*u)*(lateral*wobble+Z*elbow)
                q+=_polar(self.rng.random()*tau,length*self.rng.uniform(.005,.032),
                          length*self.rng.uniform(-.019,.019))
            path.append(q)
            radii.append((r0*(1.-u)+r1*u)*(1.17 if not j else self.rng.uniform(.93,1.05)))
        self.tube(path,radii,sides)
        return path

    def structure(self):
        r=self.rng
        # A tall, open fork north of the clock, a low spreading fork, and a
        # compact high-trunk form for the south-east planter.
        floor=(3.35,2.12,5.05)[self.kind]
        trunk=(.448,.513,.415)[self.kind]
        main=[-.39,-.075,.18,.55,1.16,1.92]
        main.extend(np.linspace(max(2.28,floor-.35),12.65,19).tolist())
        trunk_path=[]
        trunk_r=[]
        for z in main:
            bend=max(0,z)/11.
            trunk_path.append(Vector((.031*z+.25*bend*sin(z*.9),-.061*z+.21*bend*cos(z*1.3),z)))
            trunk_r.append(trunk*(1.+max(0.,.59-z)*.55)*(1.-.87*max(0.,(z-1.45)/11.7)))
        self.tube(trunk_path,trunk_r,29)
        for k in range(9):
            phi=k*tau/9+r.uniform(-.13,.13)
            end=_polar(phi,r.uniform(.74,1.12),-.165)
            first=_polar(phi,.158,r.uniform(.18,.65))
            self.limb(first,end,.194,.026,5,9,phi,-.055)
        for j in range(14):
            phi=j*2.39996 + r.uniform(-.24,.24)
            height=floor+(10.9-floor)*j/13
            u=height/11.
            start=Vector((.031*height+.25*u*sin(height*.9),-.061*height+.21*u*cos(height*1.3),height))
            spread=(1.-.56*(j/13)**2)*r.uniform(4.42,5.49)
            # In the first planter's photo the north-facing lower canopy
            # opens towards the clock tower. Preserve that sightline.
            gap=self.kind==0 and cos(phi)>.33 and j<7
            if gap:
                spread*=.69
            end=start+_polar(phi,spread,r.uniform(2.6,4.8)*(1.25 if gap else 1.))
            elbow=r.uniform(-.88,.46)
            if j==0 and self.kind==1:
                elbow=-1.16
                end=start+_polar(phi,5.81,4.34)
            major=self.limb(start,end,(.28-.15*j/13)*r.uniform(.92,1.09),.042,10,11,phi,elbow)
            for k in range(5):
                root=major[3+k*1+(k>1)+(k>2)+(k>3)]
                side=(-1 if k%2 else 1)*r.uniform(.41,1.48)
                direction=phi+side
                reach=1.08 if gap else r.uniform(1.05,2.08)
                tip=root+_polar(direction,reach,r.uniform(.92,2.87))
                second=self.limb(root,tip,.092-.011*k,.018,6,7,direction,r.uniform(-.47,.36))
                for q in range(5):
                    branch=direction+(-1 if q%2 else 1)*r.uniform(.41,1.95)
                    end=second[q+2]+_polar(branch,r.uniform(.56,1.23),r.uniform(-.45,1.24))
                    twigs=self.limb(second[q+2],end,.027,.009,4,5,branch,-.062)
                    for f in range(5):
                        base=twigs[min(f+1,4)]
                        bearing=branch+r.uniform(-2.2,2.2)
                        target=base+_polar(bearing,r.uniform(.34,.81),r.uniform(-.36,.81))
                        self.limb(base,target,.010,.004,2,4,bearing,.04)
                        self.tips.append((tuple(base),tuple(target)))

    def canopy(self):
        """Small sprays follow the last woody branch and carry folded blades."""
        rng=np.random.default_rng(self.seed)
        twigs=np.array(self.tips,dtype='f')
        count=len(twigs)*8
        origin,tip=np.repeat(twigs,8,axis=0).transpose(1,0,2)
        axis=tip-origin
        azimuth=rng.uniform(0,tau,count)
        horiz=rng.uniform(.23,.67,count)
        direction=np.column_stack((horiz*np.cos(azimuth),horiz*np.sin(azimuth),rng.uniform(-.38,.62,count)))
        stem=origin+axis*rng.uniform(.32,1.,(count,1))
        delta=direction+axis*.24
        side=np.column_stack((-np.sin(azimuth),np.cos(azimuth),np.zeros(count)))
        width=side*rng.uniform(.0017,.0041,(count,1))
        stems=np.stack((stem-width,stem+width,stem+delta+width*.23,stem+delta-width*.23),axis=1)
        # Independent pigment variation and drooping ends. Each leaf stays
        # attached at a point on the same woody spray.
        leaf_count=7
        n=count*leaf_count
        dist=np.tile(np.linspace(.17,1,leaf_count),count)+rng.uniform(-.031,.031,n)
        base=np.repeat(stem,leaf_count,axis=0)+np.repeat(delta,leaf_count,axis=0)*dist[:,None]
        a=np.repeat(azimuth,leaf_count)+np.tile(np.arange(leaf_count)*2.4,count)+rng.uniform(-.3,.3,n)
        length=rng.uniform(.121,.214,n)
        wide=length*rng.uniform(.184,.316,n)
        along=np.column_stack((np.cos(a),np.sin(a),rng.normal(.021,.392,n)))*length[:,None]
        cross=np.column_stack((-np.sin(a),np.cos(a),rng.normal(0,.46,n)))*wide[:,None]
        rib=base+along*.49
        rib[:,2]+=.009
        leaf=np.stack((base,base+.31*along+cross*.72,base+.69*along+cross,
                       base+along,base+.69*along-cross,base+.31*along-cross*.72,rib),axis=1)
        layout=np.array([[396,470],[357,440],[304,431],[252,451],[298,483],[355,495],[321,465]],'f')
        layout[:,1]=1024-layout[:,1]
        layout/=1024.
        index=np.array([[0,1,6],[1,2,6],[2,3,6],[3,4,6],[4,5,6],[5,0,6]],'i')[:,::-1]
        faces=(np.arange(n,dtype='i')[:,None,None]*7+index[None,:,:]).reshape(-1,3)
        uv=layout[index.ravel()]
        pigment=rng.uniform(.68,1.41,n)*(1.+.31*(base[:,2]/16.-.5))
        return stems, leaf, faces, uv, pigment

    def mesh(self,wood,leaves):
        self.structure()
        stems,leaf,tri,uv,pigment=self.canopy()
        v0=len(self.verts)
        v1=v0+stems.size//3
        xyz=np.vstack([np.array(self.verts),stems.reshape(-1,3),leaf.reshape(-1,3)]).astype('f')
        branches=np.array(self.faces,'i')
        twigs=np.arange(v0,v1,dtype='i').reshape(-1,4)
        quads=np.vstack([branches,twigs])
        loops=np.concatenate([quads.ravel(),tri.ravel()+v1])
        starts=np.concatenate([np.arange(0,quads.size,4,dtype='i'),np.arange(quads.size,len(loops),3,dtype='i')])
        m=bpy.data.meshes.new('Mall | Oak '+str(self.kind+1))
        m.vertices.add(len(xyz))
        m.vertices.foreach_set('co',xyz.ravel())
        m.loops.add(len(loops))
        m.loops.foreach_set('vertex_index',loops)
        m.polygons.add(len(starts))
        m.polygons.foreach_set('loop_start',starts)
        m.materials.append(wood)
        m.materials.append(leaves)
        m.polygons.foreach_set('material_index',(np.arange(len(starts))>=len(quads)).astype('i'))
        m.polygons.foreach_set('use_smooth',np.ones(len(starts),dtype=bool))
        m.update(calc_edges=True)
        uv_data=np.empty((len(loops),2),'f')
        uv_data[:branches.size]=np.asarray(self.uv,'f')[branches.ravel()]
        uv_data[branches.size:quads.size]=np.tile([[0.,0.],[.015,0.],[.015,.43],[0.,.43]],(len(stems),1))
        uv_data[quads.size:]=np.tile(uv,(len(leaf),1))
        layer=m.uv_layers.new(name='Bark and leaf')
        layer.data.foreach_set('uv',uv_data.ravel())
        attr=m.attributes.new('Chlorophyll',type='FLOAT',domain='POINT')
        attr.data.foreach_set('value',np.concatenate([np.ones(v1,'f'),np.repeat(pigment.astype('f'),7)]))
        m['tree_width']=float(np.ptp(xyz[:,:2],axis=0).mean())
        m['tree_height']=float(xyz[:,2].max())
        return m


def build(scene):
    """Replace mature oak proxies, retaining surveyed XY and fitting planter soil."""
    candidates=[]
    for ob in scene.objects:
        if 'tree_id' not in ob or not ob.get('taxa','').startswith('Quercus'):
            continue
        x,y,z=ob.matrix_world.translation
        if not (-125<=x<30 and -45<=y<135) or ob.get('mall_growth') is not None:
            continue
        if ob.data.get('tree_height',0.)*ob.scale.z<8:
            continue
        candidates.append(ob)
    if not candidates:
        return []
    wood=_wood()
    green=_leaf(False)
    bright=_leaf(True)
    meshes=[_Tree(i).mesh(wood,bright if i==2 else green) for i in range(3)]
    for ob in candidates:
        tree_id=str(ob['tree_id'])
        habit=1 if tree_id=='2026' else PLANTERS.get(tree_id,int(tree_id)%2)
        old=ob.data
        height=old['tree_height']*ob.scale.z
        width=old['tree_width']*ob.scale.x
        ob['survey_height']=height
        ob['survey_width']=width
        ob['mall_growth']=habit
        if tree_id in SOIL:
            ob['survey_base_z']=float(ob.matrix_world.translation.z)
            ob.location.z+=SOIL[tree_id]-.075-ob.matrix_world.translation.z
        if tree_id=='74':
            height,width=9.7,11.5
        elif tree_id=='725':
            height=14.15
            ob.rotation_euler.z+=NORTH-ob.matrix_world.to_euler().z
        elif tree_id=='2026':
            ob.rotation_euler.z+=(NORTH-pi)-ob.matrix_world.to_euler().z
        mesh=meshes[habit]
        ob.data=mesh
        ob.scale=(width/mesh['tree_width'],width/mesh['tree_width'],height/mesh['tree_height'])
        ob['visual_proxy']='Branching street oak'
    print('Main Mall mature oaks',len(candidates),'unique triangles',sum(len(m.loop_triangles) for m in meshes),flush=True)
    return candidates

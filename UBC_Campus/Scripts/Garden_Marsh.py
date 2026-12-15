"""Lower Library Garden, VWF10072. 2019/21 water and rushes above a stone bed.
Hide Marsh | Surface to inspect the substrate. Plant masses and individual
granite erratics are inferred from street photography, not surveyed features.
"""
import bpy
import bmesh
import numpy as np

LEVEL=80.493
X0,X1,Y0,Y1=-46.62,-38.17,-20.28,-11.46


def material(name, color=None, rough=.76, grain=None):
    m=bpy.data.materials.new('Marsh | '+name)
    m.use_nodes=True
    m.diffuse_color=(*(color or (1,1,1)),1)
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Base Color'].default_value=m.diffuse_color
    if not color:
        a=nt.nodes.new('ShaderNodeAttribute')
        a.attribute_name='Patina'
        a.location=(-400,390)
        nt.links.new(a.outputs['Color'],bs.inputs['Base Color'])
    if grain:
        scale,strength,depth=grain
        g=nt.nodes.new('ShaderNodeNewGeometry')
        g.location=(-1000,-80)
        n=nt.nodes.new('ShaderNodeTexNoise')
        n.location=(-750,-80)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=4
        nt.links.new(g.outputs['Position'],n.inputs['Vector'])
        b=nt.nodes.new('ShaderNodeBump')
        b.location=(-375,-100)
        b.inputs['Strength'].default_value=strength
        b.inputs['Distance'].default_value=depth
        nt.links.new(n.outputs['Fac'],b.inputs['Height'])
        nt.links.new(b.outputs['Normal'],bs.inputs['Normal'])
    return m


def replace(s,frame):
    ob=s.objects['Lower garden | water mirror and western terrace']
    if len(ob.data.vertices)==56:
        ob.data=ob.data.copy()
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.delete(bm,geom=list(bm.verts)[:40],context='VERTS')
        bm.to_mesh(ob.data)
        bm.free()
    assert len(ob.data.vertices)==16
    inv=frame.matrix_world.inverted()
    hidden=0
    for ob in s.objects:
        if ob.name.startswith('Planting | '):
            x,y,z=(inv@ob.matrix_world).translation
            if -46.75<=x<=-38.05 and -20.42<=y<=-11.33:
                ob.hide_render=ob.hide_viewport=True
                hidden+=1
    return hidden


def build(s):
    frame=s.objects['EPSG 32610 · Garden frame']
    if any(c.get('godot_module')=='Marsh' for c in s.collection.children):
        return
    hidden=replace(s,frame)
    col=bpy.data.collections.new('38 | Lower garden · Marsh')
    col['godot_module']='Marsh'
    s.collection.children.link(col)
    rng=np.random.default_rng(10072)
    u=rng.uniform

    def mesh(tag,material,p,tri,c=None):
        p=np.asarray(p).reshape(-1,3)
        centre=p.mean(axis=0)
        data=bpy.data.meshes.new('Marsh | '+tag)
        data.from_pydata((p-centre).tolist(),[],np.asarray(tri).reshape(-1,3).tolist())
        data.materials.append(material)
        if c is not None:
            data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),bool))
            a=data.color_attributes.new('Patina','FLOAT_COLOR','POINT')
            rgba=np.column_stack([np.asarray(c).reshape(-1,3),np.ones(len(p))])
            a.data.foreach_set('color',rgba.astype('f').ravel())
        data.update()
        ob=bpy.data.objects.new(data.name,data)
        col.objects.link(ob)
        ob.parent=frame
        ob.location=centre
        return ob

    def sheet(tag,m,x0,x1,y0,y1,z):
        return mesh(tag,m,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2),(0,2,3)])

    wet=material('Olive water',(.016,.026,.007),.195,(3.1,.27,.018))
    bs=wet.node_tree.nodes.get('Principled BSDF')
    bs.inputs['IOR'].default_value=1.333
    bs.inputs['Specular IOR Level'].default_value=.34
    sheet('Surface',wet,X0-.015,X1+.015,Y0-.015,Y1+.015,LEVEL)['season']='Street View 2019'
    bed=material('Wet gravel',(.049,.043,.033),.89,(49,.56,.017))
    sheet('Shingle base',bed,X0-.025,X1+.025,Y0-.025,Y1+.025,LEVEL-.046)
    rim=material('Rain washed sill',(.101,.097,.088),.8,(54,.4,.007))
    for j,rect in enumerate([(X0-.106,X1+.085,Y0-.12,Y0),
                              (X0-.106,X1+.085,Y1,Y1+.08),
                              (X0-.106,X0,Y0,Y1),(X1,X1+.085,Y0,Y1)]):
        sheet('Sill '+str(j+1),rim,*rect,LEVEL+.005)

    # Rounded glacial beach gravel. Only the shallows break the water line.
    def rocks(tag,origin,radii,palette,refine):
        bm=bmesh.new()
        bmesh.ops.create_icosphere(bm,subdivisions=refine,radius=1.)
        bm.verts.index_update()
        v=np.asarray([tuple(x.co) for x in bm.verts])
        tri=np.asarray([[p.index for p in t.verts] for t in bm.faces])
        bm.free()
        n,k=len(origin),len(v)
        v=np.sign(v)*np.abs(v)**(.79 if refine>1 else .94)
        xyz=v[None]*radii[:,None,:]*u(.91,1.095,(n,k,1))
        angle=u(0,6.28,(n,1))
        a,b=np.cos(angle),np.sin(angle)
        x,y=xyz[:,:,0],xyz[:,:,1]
        xyz[:,:,0],xyz[:,:,1]=x*a-y*b,y*a+x*b
        xyz+=origin[:,None,:]
        brightness=np.clip(.48+(xyz[:,:,2]-LEVEL)*2.75,.32,1.) if refine>1 else .86+.26*v[None,:,2]
        color=palette[:,None,:]*(brightness*u(.75,1.16,(n,k)))[:,:,None]
        return mesh(tag,material(tag,grain=(65,.58,.012)),xyz,
                    tri[None]+k*np.arange(n)[:,None,None],color)

    xy=np.mgrid[X0+.056:X1-.03:.101,Y0+.054:Y1-.04:.091].reshape(2,-1).T
    n=len(xy)
    xy+=u(-.024,.024,(n,2))
    x,y=xy.T
    dist=np.minimum.reduce([x-X0,X1-x,y-Y0,Y1-y])
    edge=np.clip(1-dist/(.27+.12*np.sin(x*4+y*2)),0,1)
    pos=np.column_stack((xy,LEVEL-.048+edge*.051+u(-.006,.006,n)))
    r=u(.032,.071,(n,1))*u([1,.74,.4],[1.25,.98,.57],(n,3))
    palette=np.array([[.23,.226,.21],[.066,.063,.062],[.146,.116,.099],[.089,.102,.11],[.205,.18,.148]])
    rocks('Beach pebbles',pos,r,palette[rng.integers(len(palette),size=n)],1)
    rocks('Granite',np.array([[-40.47,-14.94,LEVEL-.045],[-44.16,-15.58,LEVEL-.05]]),
          np.array([[.71,.53,.58],[.49,.36,.38]]),
          np.array([[.54,.50,.435],[.45,.425,.38]]),4)['collider']='mesh'

    # Interleaved fans share roots but not azimuths. Shorter, sparser
    # transition into open water, tall flowering panicles along the rear.
    x=u(X0+.10,X1-.10,2650)
    y=u(Y0+.15,Y1-.08,len(x))
    bank=np.maximum(y+14.08+.46*np.sin(x*1.8)+.29*np.sin(x*3.1),
                    (-44.62-x)-.12*(y+14.2)**2+.27*np.sin(y*2.3))
    keep=bank>u(-.33,.22,len(x))
    x,y,bank=x[keep],y[keep],bank[keep]
    n=len(x)
    root=np.column_stack((x,y,np.full(n,LEVEL-.045)))
    h=(1.07+.19*np.sin(x*2.5+y)+.17*np.sin(y*3.4)+u(-.24,.26,n))*np.clip(.77+bank*.24,.63,1.21)

    def ribbons(tag,base,height,lean,width,tone,profile):
        n=len(base)
        t=u(0,6.283,n)
        d=np.stack((np.cos(t),np.sin(t),np.zeros(n)),axis=1)
        side=np.stack((-np.sin(t),np.cos(t),np.zeros(n)),axis=1)
        verts=[]
        cols=[]
        for rise,bend,taper,shade in profile:
            mid=base+d*(lean*bend)[:,None]
            mid[:,2]+=height*rise
            w=side*(width*taper)[:,None]
            verts.extend([mid-w,mid+w])
            cols.extend([tone*shade,tone*shade])
        k=len(verts)
        tri=np.array([[0,1,2],[1,3,2]])[None]+2*np.arange(k//2-1)[:,None,None]
        indices=tri.reshape(1,-1,3)+np.arange(n)[:,None,None]*k
        return mesh(tag,material(tag),np.stack(verts,axis=1),indices,np.stack(cols,axis=1))

    count=10*n
    tones=np.array([[.102,.132,.022],[.144,.159,.028],[.222,.192,.042],[.066,.091,.018],
                    [.29,.197,.063],[.125,.157,.029],[.085,.105,.016]])
    fan=np.repeat(root,10,axis=0)+u([-.072,-.072,0],[.072,.072,0],(count,3))
    ribbons('Sedge fans',fan,np.repeat(h,10)*u(.38,.89,count),u(.06,.44,count),
            u(.005,.014,count),tones[rng.integers(len(tones),size=count)]*u(.64,1.22,(count,1)),
            [(0,0,.62,.13),(.46,.11,1,.56),(.83,.42,.73,.99),(1,.77,.35,1.05),(.99,1,.014,1.3)])
    count=n*3
    stem=np.repeat(root,3,axis=0)+u([-.046,-.046,0],[.046,.046,0],(count,3))
    straw=u([.19,.113,.032],[.345,.231,.079],(count,3))
    ribbons('Seed stalks',stem,np.repeat(h,3)*u(.81,1.14,count),u(.02,.27,count),
            u(.003,.006,count),straw,[(0,0,1,.24),(.63,.42,.88,.8),(.86,.74,.54,1),
                         (.89,.79,2,.68),(.92,.84,1.27,.91),(.95,.90,1.72,1.1),(1,1,.035,1.4)])
    bpy.context.view_layer.update()
    print('Marsh:',n,'fans',count,'stalks',len(pos),'pebbles',hidden,'superseded',len(col.objects),'objects')
    return dict(sedges=int(n),seed_stalks=int(count),pebbles=len(pos),cleared=int(hidden),meshes=len(col.objects),cameras=[])


if __name__=='__main__':
    build(bpy.context.scene)


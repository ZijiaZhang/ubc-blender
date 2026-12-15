"""Garden stair and the compacted aggregate trail. Build inside packed v003."""
from Garden_Materials import Form,asset,materials,meters,basic
from mathutils import Vector
import bpy,numpy as np,random

def use_original():
    for name,repeat in [('Earth',1.9),('Turf',2.28),('Walk',2.75),('Grit',2.6),
                        ('Slate',1),('Pond',1),('Chip',1.22),('Coping',2.18),('Joint',1)]:
        materials[name]=bpy.data.materials['Garden | '+name]
        meters[name]=repeat

def surface(key,src,tile,tint,edge=False):
    m=materials[src].copy();m.name='Garden | '+key
    materials[key]=m;meters[key]=tile;m['metres_per_tile']=tile
    t=m.node_tree;link=t.links.new
    bs=t.nodes.get('Principled BSDF')
    color=bs.inputs['Base Color'].links[0].from_socket
    def new(kind,x,y,label):
        n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);n.label=label;return n
    def multiply(x,y,a,b,label):
        op=new('MixRGB',x,y,label);op.blend_type='MULTIPLY';op.inputs[0].default_value=1
        link(a,op.inputs[1])
        if isinstance(b,tuple):op.inputs[2].default_value=(*b,1.)
        else:link(b,op.inputs[2])
        return op.outputs[0]
    tex=new('TexCoord',-104,1320,'Ground origin')
    def noise(x,y,k,label):
        n=new('TexNoise',x,y,label);n.inputs['Scale'].default_value=k;n.inputs['Detail'].default_value=5
        n.inputs['Roughness'].default_value=.67
        link(tex.outputs['Object'],n.inputs[0])
        return n.outputs[0]
    freckle=noise(175,1250,67. if edge else 21.,'Grain and mineral variation')
    range_=new('MapRange',397,1260,'Mineral contrast')
    for i,x in enumerate([.25,.73,.51,1.36],1):range_.inputs[i].default_value=x
    link(freckle,range_.inputs[0])
    color=multiply(557,722,color,tint,'Stone tint')
    color=multiply(758,718,color,range_.outputs[0],'Fine tonal variation')
    if edge:
        # The single-channel wear map is packed in the file and shared with the turf.
        n=new('TexImage',402,1766,'Walking line')
        n.image=bpy.data.images['Garden | Walking margins']
        n.extension='CLIP'
        scale=new('VectorMath',159,1687,'Local metres to lawn extent')
        scale.operation='MULTIPLY_ADD'
        from Lawn import ORIGIN,SIZE,RES
        ratios=RES/np.asarray(SIZE);scale.inputs[1].default_value=(*ratios,0)
        scale.inputs[2].default_value=(*(-ORIGIN*ratios),0)
        link(tex.outputs['Object'],scale.inputs[0]);link(scale.outputs[0],n.inputs[0])
        macro=noise(424,2362,5.25,'Wet edge breakup')
        mix=new('Math',778,1687,'Feathered margin');mix.operation='MULTIPLY'
        link(n.outputs[0],mix.inputs[0]);link(macro,mix.inputs[1])
        soil=new('MixRGB',1012,835,'Deposited fines');soil.blend_type='MULTIPLY'
        link(mix.outputs[0],soil.inputs[0]);link(color,soil.inputs[1])
        soil.inputs[2].default_value=(.16,.107,.07,1)
        color=soil.outputs[0]
    bs.location=(1470,421);t.nodes.get('Material Output').location=(1810,421)
    link(color,bs.inputs['Base Color'])
    old=bs.inputs['Normal'].links[0].from_socket
    b=new('Bump',1114,173,'Small-scale relief')
    b.inputs['Distance'].default_value=.003 if edge else .0017
    b.inputs['Strength'].default_value=.45 if edge else .26
    link(old,b.inputs['Normal']);link(freckle,b.inputs['Height']);link(b.outputs[0],bs.inputs['Normal'])
    bs.inputs['Specular IOR Level'].default_value=.25
    return m

def build(col,d):
    rng=random.Random(384)
    import Lawn
    mask=Lawn._distance(d['xyz'],d['tri'][d['mat']==10])
    width,height=Lawn.SIZE
    img=bpy.data.images.new('Garden | Walking margins',width=width,height=height,alpha=False)
    img.colorspace_settings.name='Non-Color'
    rgba=np.ones((height,width,4),'f');rgba[:,:,:3]=(mask[:,:,None]/255.)**1.31
    img.pixels.foreach_set(rgba.ravel());img.update();img.pack()
    surface('Compacted granite','Grit',1.51,(.74,.71,.667),True)
    materials['Chip']=materials['Compacted granite'];meters['Chip']=1.51
    for i,tint in enumerate([(.84,.85,.885),(.92,.94,.99),(.81,.829,.88),(.96,.958,.955)]):
        surface('Riser '+str(i),'Grit',1.03+i*.112,tint)
    surface('Side stone','Coping',1.92,(.67,.698,.729))
    surface('Hand-dressed nosing','Coping',1.73,(.95,.97,.965))
    surface('Retaining base','Coping',2.54,(.323,.335,.328))
    # Each flight consists of individually cut wedge-shaped stone units, following
    # the local tangent. Backing under the joints is closed even at the turn.
    def prism(f,p0,n0,p1,n1,u,v,top,depth,m,ends=(.002,.002)):
        a=p0+n0*u;b=p0+n0*v;c=p1+n1*v;e=p1+n1*u
        def inset(a,b,r):return a+(b-a)*min(.29,r/np.linalg.norm(b-a))
        corners=[inset(a,e,ends[0]),inset(e,a,ends[1]),inset(c,b,ends[1]),inset(b,c,ends[0])]
        f.add([(*xy,z) for z in [top-depth,top] for xy in corners],
              [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    for run in range(4):
        stairs=Form();cheeks=Form();back=Form()
        idx=np.where(d['steps'][:,3]==run)[0]
        for k,j in enumerate(idx):
            s0,s1,top,_=d['steps'][j]
            (p0,n0),(p1,n1)=d['cross'][j]
            args=(p0,n0,p1,n1)
            # Recessed bed, chamfered tread and riser face. A worn nose projects at the front.
            prism(back,*args,-.898,.898,top-.018,.39,'Retaining base',(.019,.002))
            boundaries=[-.818,.818] if k%3==0 else [-.818,rng.uniform(-.26,.26),.818]
            for a,b in zip(boundaries,boundaries[1:]):
                label='Riser '+str(rng.randrange(4))
                prism(stairs,*args,a+.002,b-.002,top-.046,.241,'Side stone',(.004,.001))
                prism(stairs,*args,a+.002,b-.002,top+rng.uniform(-.0007,.0007),.048,label,(-.012,.001))
            for sign in [-1,1]:
                a,b=sorted([.824*sign,.961*sign])
                # The shoulder is deliberately stepped to carry the bank without a sawtooth gap.
                prism(cheeks,*args,a,b,top+.049,.336,'Hand-dressed nosing',(.002,.002))
        name='Flight %02d | '%(run+1)
        pivot=(*d['cross'][idx[0],0,0],float(d['steps'][idx[0],2]))
        a=asset(col,name+'Cut stone',stairs,.006,pivot);a['riser_count']=len(idx)
        asset(col,name+'Cheek blocks',cheeks,.007,pivot)
        asset(col,name+'Dark mortar bed',back,0,pivot)

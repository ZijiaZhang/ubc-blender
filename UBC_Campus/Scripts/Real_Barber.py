"""Reconstructed west elevation. Site frame coordinates, metre units, absolute elevations."""
import bpy
from math import pi, sin, cos, sqrt
from mathutils import Vector
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1] / 'Textures' / 'Architecture' / 'Barber'
Y=-17.08
Z=87.56

def weathering():
    """Meter-based rain run-off, mineral deposits and ground splash across objects."""
    g=bpy.data.node_groups.new('IBLC | Rain and mineral patina','ShaderNodeTree')
    for name,way,kind in [('Stone','INPUT','Color'),('Exposure','INPUT','Float'),('Patina','OUTPUT','Color')]:
        g.interface.new_socket(name=name,in_out=way,socket_type='NodeSocket'+kind)
    def node(kind,x,y,label=''):
        n=g.nodes.new(kind);n.location=(x,y);n.label=label
        return n
    def put(socket,val):
        if isinstance(val,bpy.types.NodeSocket):g.links.new(val,socket)
        else:socket.default_value=val
    def math(op,a,b,x,y,clamp=False):
        n=node('ShaderNodeMath',x,y)
        n.operation=op;n.use_clamp=clamp
        put(n.inputs[0],a);put(n.inputs[1],b)
        return n.outputs[0]
    coord=node('ShaderNodeTexCoord',-1820,260).outputs['Object']
    inp=node('NodeGroupInput',-42,865)
    def field(scales,detail,contrast,center,y,label):
        v=node('ShaderNodeVectorMath',-1480,y)
        v.operation='MULTIPLY'
        put(v.inputs[0],coord);put(v.inputs[1],scales)
        n=node('ShaderNodeTexNoise',-1260,y,label)
        put(n.inputs[0],v.outputs[0]);n.inputs['Scale'].default_value=1.
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.68
        n.inputs['Distortion'].default_value=.115
        centered=math('SUBTRACT',n.outputs['Fac'],center,-1050,y)
        return math('MULTIPLY',centered,contrast,-880,y,True)
    coarse=field((.38,.38,.52),6.3,3.7,.39,510,'Mineral variation')
    drip=field((5.8,5.8,.67),4.7,5.4,.439,76,'Vertical run-off')
    fleck=field((16.,16.,10.),3.3,4.8,.39,-344,'Fine pitting')
    axis=node('ShaderNodeSeparateXYZ',-1480,985)
    put(axis.inputs[0],coord)
    elevation=math('DIVIDE',axis.outputs['Z'],28.,-1265,985,True)
    # The locations follow the projecting sills, gallery, string courses and copings.
    profile=node('ShaderNodeValToRGB',-715,978,'Sheltered courses and sill run-off')
    profile.color_ramp.interpolation='EASE'
    knots=[(0,.49)]
    for z,h in ((1.19,.81),(5.35,1.31),(6.05,.6),(7.11,.81),(10.42,1.12),
                (11.68,.95),(13.56,1.48),(14.54,.79),(19.07,1.52),
                (20.89,1.36),(22.76,1.34),(24.07,1.06),(26.57,1.93)):
        knots += [(z-h,.085),(z-.06,.94)]
    knots.append((28,.05))
    ramp=profile.color_ramp.elements
    for k,(z,weight) in enumerate(knots):
        e=ramp[k] if k==0 else ramp[1] if k==1 else ramp.new(z/28.)
        e.position=z/28.;e.color=(weight,weight,weight,1.)
    put(profile.inputs[0],elevation)
    damp=math('SUBTRACT',1.,axis.outputs['Z'],-1030,1232,True)
    splash=math('MULTIPLY',damp,math('ADD',coarse,.49,-615,1290),-410,1290,True)
    streak=math('MULTIPLY',drip,profile.outputs[0],-355,360)
    body=math('MULTIPLY',coarse,.33,-344,585)
    spray=math('MULTIPLY',fleck,.146,-346,-105)
    fine=math('ADD',body,spray,-126,560)
    wash=math('MULTIPLY',streak,.82,-128,276)
    grime=math('ADD',wash,fine,72,482)
    power=math('MULTIPLY',grime,inp.outputs['Exposure'],282,486,True)
    def adjust(color,factor,tint,x,y,title):
        n=node('ShaderNodeMixRGB',x,y,title);n.blend_type='MULTIPLY'
        put(n.inputs[0],factor);put(n.inputs[1],color);put(n.inputs[2],(*tint,1))
        return n.outputs[0]
    affected=adjust(inp.outputs['Stone'],power,(.523,.462,.388),489,678,'Warm-grey mineral grime')
    finish=adjust(affected,splash,(.61,.63,.52),747,785,'Damp splash zone')
    out=node('NodeGroupOutput',987,783)
    put(out.inputs[0],finish)
    return g

def glazing(material):
    """Slight unevenness in large sealed glass units catches different parts of the sky."""
    tree=material.node_tree
    b=tree.nodes.get('Principled BSDF')
    coord=tree.nodes.new('ShaderNodeTexCoord');coord.location=(-1020,56)
    waviness=tree.nodes.new('ShaderNodeTexNoise');waviness.location=(-795,121)
    waviness.inputs['Scale'].default_value=1.08
    waviness.inputs['Detail'].default_value=2.06
    waviness.inputs['Roughness'].default_value=.46
    tree.links.new(coord.outputs['Object'],waviness.inputs[0])
    bump=tree.nodes.new('ShaderNodeBump');bump.location=(-447,55)
    bump.inputs['Strength'].default_value=.27
    bump.inputs['Distance'].default_value=.029
    tree.links.new(waviness.outputs['Fac'],bump.inputs['Height'])
    tree.links.new(bump.outputs[0],b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=.38
    b.inputs['Coat Roughness'].default_value=.082
    b.inputs['Emission Color'].default_value=(.055,.043,.032,1)
    b.inputs['Emission Strength'].default_value=.135

def build(collection):
    wear=weathering()
    materials={}
    sizes={}
    rng=Random(1925)
    parts=[]
    def mat(name,col,rough=.65,metal=0,tex=None,scale=1,sat=1,value=1):
        m=bpy.data.materials.new('IBLC | '+name)
        m.use_nodes=True
        m.diffuse_color=(*col,1)
        tree=m.node_tree
        b=tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value=(*col,1)
        b.inputs['Metallic'].default_value=metal
        b.inputs['Roughness'].default_value=rough
        materials[name]=m
        sizes[name]=scale
        if not tex:return
        for i,k in enumerate(('diff','rough','nor_gl')):
            texture=tree.nodes.new('ShaderNodeTexImage')
            texture.location=(-900,330-i*350)
            im=bpy.data.images.load(str(next(ROOT.glob(tex+'_'+k+'_*.jpg'))),check_existing=True)
            texture.image=im
            out=texture.outputs[0]
            if i:im.colorspace_settings.name='Non-Color'
            if i!=1:
                n=tree.nodes.new('ShaderNodeHueSaturation' if i==0 else 'ShaderNodeNormalMap')
                n.location=(-560,300-i*360)
                if i==0:
                    n.inputs['Saturation'].default_value=sat
                    n.inputs['Value'].default_value=value
                else:n.inputs['Strength'].default_value=.68
                tree.links.new(out,n.inputs['Color'])
                out=n.outputs[0]
            if i==0:
                age=tree.nodes.new('ShaderNodeGroup');age.node_tree=wear
                age.location=(-309,356);age.width=185
                age.inputs['Exposure'].default_value={'Stone':1.12,'Granite':.98,'Cast':.79}.get(name,.89)
                tree.links.new(out,age.inputs['Stone'])
                out=age.outputs[0]
            tree.links.new(out,b.inputs[('Base Color','Roughness','Normal')[i]])
    mat('Ashlar',(.2,.2,.198),tex='stone_brick_wall_001',scale=2.34,sat=.058,value=2.10)
    mat('Granite',(.31,.30,.29),tex='granite_wall',scale=2.13,sat=.16,value=1.12)
    mat('Stone',(.47,.45,.4),tex='concrete_wall_004',scale=1.82,sat=.29,value=1.94)
    mat('Cast',(.32,.34,.35),tex='concrete_wall_004',scale=3.68,sat=.18,value=1.35)
    mat('Oak',(.128,.053,.024),.418)
    mat('Brass',(.38,.202,.08),.346,.73)
    mat('Lead',(.038,.043,.047),.33,.5)
    mat('Pewter',(.19,.22,.225),.31,.55)
    mat('Shadow',(.009,.011,.014))
    mat('Slate',(.065,.074,.077),.68)
    mat('Zinc',(.325,.331,.316),.34,.49)
    mat('Blind',(.128,.146,.142),.165,.46)
    mat('Spandrel',(.051,.073,.085),.133,.57)
    mat('Porcelain',(.61,.609,.578),tex='concrete_wall_004',scale=2.85,sat=.115,value=3.18)
    mat('Nickel',(.232,.224,.196),.292,.68)
    mat('Paver',(.35,.34,.32),tex='concrete_wall_004',scale=2.6,sat=.59,value=1.79)
    mat('Glow',(.455,.305,.145),.27)
    mat('Sconce',(.82,.684,.46),.21)
    for tag,power in [('Glow',.51),('Sconce',1.25)]:
        shader=materials[tag].node_tree.nodes.get('Principled BSDF')
        shader.inputs['Emission Color'].default_value=(1.,.622,.297,1.)
        shader.inputs['Emission Strength'].default_value=power
    for i,c in enumerate(((.034,.048,.057),(.047,.065,.082),(.066,.086,.101),(.036,.041,.043))):
        mat('Glass'+str(i),c,.078,.644)
    for name in ('Glass0','Glass1','Glass2','Glass3','Blind','Spandrel'):
        glazing(materials[name])
    class Batch:
        def __init__(self,name,bevel=.0,base=(0,0,0)):
            self.v=[]; self.f=[]; self.m=[]
            self.name=name; self.bevel=bevel; self.base=base
        def prism(self,x,yz,d,m):
            # Constant-depth extrusions, CCW in the local YZ plane.
            n=len(yz); k=len(self.v)
            if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(yz,yz[1:]+yz[:1]))<0: yz=yz[::-1]
            self.v.extend((u,v,w) for u in (x,x+d) for v,w in yz)
            self.f.extend((list(range(k+n-1,k-1,-1)),list(range(k+n,k+n*2))))
            for i in range(n):
                a=k+i;b=k+(i+1)%n
                self.f.append((a,b,b+n,a+n))
            self.m.extend([m]*(n+2))
        def box(self,x,y,z,d,w,h,m):
            if w<=0 or h<=0 or d<=0:return
            self.prism(x,[(y-w/2,z),(y+w/2,z),(y+w/2,z+h),(y-w/2,z+h)],d,m)
        def rail(self,x,a,b,d,w,m):
            dy=b[0]-a[0];dz=b[1]-a[1]; s=.5*w/max(1e-5,sqrt(dy*dy+dz*dz))
            self.prism(x,[(y+j*dz*s,z-j*dy*s) for (y,z),j in ((a,1),(b,1),(b,-1),(a,-1))],d,m)
        def cross(self,y,xz,width,m):
            k,n=len(self.v),len(self.f)
            self.prism(y,xz,width,m)
            self.v[k:]=[(b,a,c) for a,b,c in self.v[k:]]
            self.f[n:]=[f[::-1] for f in self.f[n:]]
        def tube(self,a,b,r,m,r2=None,n=10):
            a,b=Vector(a),Vector(b)
            w=(b-a).normalized()
            u=w.orthogonal().normalized()
            v=w.cross(u)
            k=len(self.v)
            for end,radius in ((a,r),(b,r if r2 is None else r2)):
                for j in range(n):
                    h=2*pi*j/n
                    self.v.append(tuple(end+radius*(u*cos(h)+v*sin(h))))
            self.f.extend((list(range(k+n-1,k-1,-1)),list(range(k+n,k+2*n))))
            for j in range(n):
                i=k+j; nxt=k+(j+1)%n
                self.f.append((i,nxt,nxt+n,i+n))
            self.m.extend([m]*(n+2))
        def flush(self):
            if not self.v:return
            name='IBLC | '+self.name
            mesh=bpy.data.meshes.new(name)
            bx,by,bz=self.base
            mesh.from_pydata([(x-bx,y-by,z-bz) for x,y,z in self.v],[],self.f)
            mesh.update()
            names=list(dict.fromkeys(self.m))
            for m in names:mesh.materials.append(materials[m])
            uv=mesh.uv_layers.new(name='UVMap')
            for f,m in zip(mesh.polygons,self.m):
                f.material_index=names.index(m)
                if sizes[m]==1:continue
                u,v,w=f.normal
                scale=sizes[m]
                for j in f.loop_indices:
                    a,b,c=self.v[mesh.loops[j].vertex_index]
                    if abs(w)>.71:r,t=a,b if w>0 else -b
                    elif abs(u)>=abs(v):r,t=b if u>0 else -b,c
                    else:r,t=a if v<0 else -a,c
                    uv.data[j].uv=(r/scale,t/scale)
            ob=bpy.data.objects.new(name,mesh); collection.objects.link(ob)
            ob.location=(bx,Y+by,Z+bz)
            ob['campus_code']='IBLC'
            if self.bevel:
                mod=ob.modifiers.new('Edge wear','BEVEL')
                mod.width=self.bevel;mod.segments=2;mod.harden_normals=True
            parts.append(ob)

    wall=Batch('1925 • coursed masonry',.019)
    trim=Batch('Cut-stone courses and buttresses',.015)
    fen=Batch('Stone window surrounds',.009)
    lead=Batch('Leaded lights')
    pane=Batch('Historic glazing')
    carv=Batch('Tracery and archivolts',.006)
    w=wall.box;t=trim.box;f=fen.box;l=lead.box
    def rect(x,y,z,W,H,nx=2,ny=2,div=3):
        # X is the stone face. Glass sits behind the quirk and stepped reveal.
        pane.box(x+.16,y,z,.04,W,H,rng.choice(['Glass0','Glass1','Glass3']))
        for s in [-1,1]:
            f(x-.11,y+s*(W/2+.078),z-.12,.42,.175,H+.27,'Stone')
            f(x-.046,y+s*(W/2-.023),z,.24,.075,H,'Granite')
        f(x-.21,y,z-.21,.53,W+.6,.17,'Stone')
        f(x-.105,y,z+H,.39,W+.41,.15,'Stone')
        for i in range(1,nx*div):
            g=i%div==0
            (f if g else l)(x-.08 if g else x+.101,y+W*(i/(nx*div)-.5),z,.28 if g else .065,.122 if g else .028,H,'Stone' if g else 'Lead')
        for i in range(ny*3+1):
            g=i%3==0
            (f if g else l)(x-.084 if g else x+.10,y,z+H*i/(ny*3)-(.055 if g else .011),.278 if g else .065,W,.11 if g else .022,'Stone' if g else 'Lead')
    def arc(x,y,z,W,H,n):
        R=W/2; spring=z+H-R*1.14
        def top(a):
            return spring+sqrt(max(0,(1.15*R)**2-(abs(a)+.15*R)**2))
        pts=[(y+a,top(a)) for a in (R*(i/20-1) for i in range(41))]
        pane.prism(x+.175,[(y-R,z),(y+R,z)]+pts[::-1],.05,'Glass3')
        for j in (-1,1):
            f(x-.22,y+j*(R+.108),z,.56,.22,spring-z,'Stone')
            f(x-.095,y+j*(R-.02),z,.32,.09,spring-z,'Granite')
        for a,b in zip(pts,pts[1:]):
            for depth,thick,kind in [(-.11,.44,'Granite'),(-.21,.29,'Stone'),(-.246,.108,'Stone')]:
                carv.rail(x+depth,a,b,.38,thick,kind)
        f(x-.23,y,z-.16,.56,W+.58,.16,'Stone')
        h=spring-z
        for i in range(1,n*3):
            a=W*(i/(n*3)-.5)
            g=i%3==0
            (f if g else l)(x-.09 if g else x+.124,y+a,z,.31 if g else .066,.11 if g else .022,top(a)-z,'Stone' if g else 'Lead')
        for i in range(1,10):
            g=i%3==0
            (f if g else l)(x-.088 if g else x+.127,y,z+i*h/9,.31 if g else .066,W,.093 if g else .018,'Stone' if g else 'Lead')
        for i in range(n):
            c=y+W*((i+.5)/n-.5);r=W/(2*n)
            for s in (-1,1):
                verts=[(c+s*r*(1-k/8),spring-.28*r+1.77*r*sqrt(1-(1-k/8)**1.45)) for k in range(9)]
                for a,b in zip(verts,verts[1:]):carv.rail(x-.143,a,b,.28,.077,'Stone')
        for i in (-1,1):
            carv.rail(x-.114,(y,spring+.41),(y+i*1.42,spring+1.81),.32,.112,'Stone')
            for k in range(1,4):
                yy=y+i*k*.415
                h=top(yy-y)-spring-.39
                f(x-.086,yy,spring+.31,.28,.065,h,'Stone')
    def roundel(x,y,z,r,N):
        points=[]
        for i in range(49):
            theta=pi*i/24
            a=r*(.83+.17*cos(theta*N))
            points.append((y+a*cos(theta),z+a*sin(theta)))
        carv.prism(x,points[:-1],.075,'Shadow')
        for a,b in zip(points,points[1:]):carv.rail(x-.084,a,b,.17,r*.135,'Stone')

    # The central entrance sits in front of a deeply set-back fanlight.
    # Stone facets are kept off the same plane to avoid flicker in distant views.
    def checkers(x,y,z,width):
        size=width/12
        for i in range(12):
            for k in range(3):
                t(x-.04,y+(i-5.5)*size,z+k*size,.2,size-.008,size-.008,
                  'Stone' if (i+k)%2 else 'Slate')
        t(x-.12,y,z-.095,.42,width+.29,.11,'Stone')
        t(x-.11,y,z+size*3,.42,width+.22,.09,'Stone')
    def crest(x,y,z,r):
        pts=[(-.44,.5),(.44,.5),(.44,-.13),(.26,-.39),(0,-.52),(-.26,-.39),(-.44,-.13)]
        carv.prism(x,[(y+i*r,z+k*r) for i,k in pts],.24,'Stone')
        carv.prism(x-.031,[(y+i*r*.79,z+k*r*.79) for i,k in pts],.06,'Granite')
    def port(x,y,z,W,H,rise,depth,glass):
        # Depressed Tudor arch and tapered stone jambs.
        spring=z+H-rise
        def top(a):return z+H-rise*(.58*abs(a)+.42*a*a)
        points=[(y+W*i/28,top(i/14)) for i in range(-14,15)]
        pane.prism(x+depth,[(y-W/2,z),(y+W/2,z)]+points[::-1],.078,glass)
        for a,b in zip(points,points[1:]):
            for off,tube,d in ((.055,.398,'Granite'),(-.074,.221,'Stone'),(-.122,.072,'Stone')):
                carv.rail(x+off,a,b,depth+.117,tube,d)
        for j in (-1,1):
            f(x+.05,y+j*(W*.5+.072),z,depth+.13,.21,spring-z,'Granite')
            f(x-.097,y+j*(W*.5+.044),z,depth+.091,.119,spring-z,'Stone')
        return top
    def ashlar_Joints(x,y,z,W,H):
        # Dark recessed pointing and proud headers interrupt the continuous stone.
        for i in range(int(W*H*.61)):
            cy=y+rng.uniform(-W*.5+.24,W*.5-.24)
            cz=z+.285*rng.randrange(0,max(1,int(H/.285)))
            ww=rng.uniform(.145,.44)
            t(x-rng.uniform(.008,.036),cy,cz,.082,ww,.084 if i%5==0 else .14,
              rng.choice(['Granite','Ashlar','Ashlar','Stone']))
    w(49.93,0,-1.2,3.32,13.54,14.61,'Ashlar')
    t(49.64,0,13.37,2,13.57,.196,'Stone')
    top=port(49.64,0,5.26,5.12,5.83,.93,.235,'Glass3')
    for i in range(-5,6):
        y=i*.412
        f(49.58,y,5.26,.39,.106,top(y/2.56)-5.26,'Stone')
        if abs(i)<5:
            for sign in (-1,1):
                carv.rail(49.574,(y,10.1),(y+.206*sign,9.85),.36,.097,'Stone')
    for i in (7.04,8.88,9.97):f(49.57,0,i,.41,5.12,.14,'Stone')
    for j in (-1,1):
        y=10.15*j
        # Bay returns pierced by paired windows on the side elevations.
        w(38.96,10.91*j,-2.75,13.61,9.76,16.28,'Ashlar')
        w(36.814,y,-2.75,2.38,5.18,14.62,'Ashlar')
        for side in (-1,1):
            cy=(10.91+side*4.88)*j
            for k in range(3):
                xx=40.1+k*3.62
                for z,h in [(1.66,2.51),(6.25,4.03)]:
                    pane.box(xx,cy,z,2.69,.048,h,'Glass0')
                    for a in range(5):
                        f(xx+.661*a,cy,z,.098,.316,h,'Stone')
                    for zz in [z-.16,z+h*.5,z+h]:
                        f(xx-.13,cy,zz,2.99,.45,.156,'Stone')
        rect(36.61,y,1.34,4.2,2.18,6,1,2)
        rect(36.61,y,6.22,4.25,3.92,6,2,2)
        rect(38.75,14.1*j,1.56,1.47,2.74,2,2,2)
        for zz,dz in [(0,.32),(5.79,.172),(10.34,.14),(11.67,.182)]:
            t(36.41,y,zz,2.67,5.62,dz,'Stone')
        t(36.21,y,10.49,2.89,5.67,.175,'Pewter')
        t(36.16,y,10.61,2.96,5.76,.066,'Lead')
        t(36.68,y,10.73,.53,5.55,.91,'Ashlar')
        for side in (-1,1):
            t(36.47,y+side*2.35,-1,.62,.446,11.31,'Granite')
            t(36.36,y+side*2.35,10.35,.86,.68,.31,'Stone')
        for a in (6.49,15.22):
            t(38.24,j*a,-1.2,.89,1.01,13.57,'Ashlar')
            t(38.063,j*a,10.93,1.31,1.32,.18,'Stone')
            checkers(38.17,j*a,11.15,1.15)
            t(38.09,j*a,11.54,1.32,1.3,.19,'Stone')
            t(38.21,j*a,11.75,1.16,1.09,.84,'Granite')
            t(38.14,j*a,12.53,1.34,1.21,.18,'Stone')
            trim.prism(38.24,[(a*j-.52,12.68),(a*j+.52,12.68),(a*j,13.43)],1.12,'Stone')
            for zz in (.21,5.68):
                t(38.14,j*a,zz,1.19,1.21,.173,'Stone')
        t(38.69,j*10.91,5.58,.74,9.99,.22,'Stone')
        t(38.62,j*10.91,13.51,1.34,10.07,.19,'Stone')
        t(38.71,j*10.91,13.64,.82,.627,.28,'Stone')
        t(38.68,j*10.91,13.84,.91,.74,.18,'Granite')
        ashlar_Joints(38.956,j*14.1,4.65,1.58,6.15)
        ashlar_Joints(38.954,j*10.6,12.1,5.31,1.41)
        ashlar_Joints(36.81,y,3.83,4.11,2.15)

    # Porch and paired doors, with a fanlight, divided side panels and brass pulls.
    w(39.074,0,-1.7,10.99,12.27,7.12,'Ashlar')
    for j in (-1,1):
        w(38.61,4.72*j,-1.86,1.14,2.83,7.18,'Ashlar')
        t(38.39,4.72*j,5.26,1.62,3.12,.196,'Stone')
        ashlar_Joints(38.606,j*4.71,.52,2.66,4.59)
        pane.box(38.553,j*3.72,1.46,.08,.234,1.36,'Shadow')
        for sign in (-1,1):t(38.449,j*3.72+.15*sign,1.46,.17,.062,1.36,'Stone')
    top=port(38.39,0,.44,3.64,3.78,.71,.628,'Glass3')
    for i in range(-5,6):
        y=.30*i
        l(38.857,y,2.86,.165,.054,top(y/1.82)-2.86,'Oak')
    t(38.73,0,2.91,.28,3.646,.215,'Oak')
    for i in (-1,1):
        l(38.85,i*1.414,.44,.168,.777,2.53,'Oak')
        l(38.776,i*1.414,.78,.105,.553,2.01,'Glass3')
        l(38.743,i*1.414,.77,.056,.046,2.03,'Oak')
        for k in range(1,5):l(38.731,i*1.414,.77+.408*k,.088,.596,.044,'Oak')
        door=Batch('West doors • '+('N' if i>0 else 'S'),.006,(38.78,i*1.002,.44))
        d=door.box
        d(38.78,i*.502,.44,.125,.996,2.49,'Oak')
        d(38.734,i*.502,.921,.07,.786,1.805,'Glass3')
        for k in (-1,1):d(38.685,i*.502+k*.134,.915,.068,.046,1.816,'Oak')
        for k in range(5):d(38.684,i*.502,.916+.452*k,.075,.829,.043,'Oak')
        d(38.708,i*.502,.44,.09,.882,.126,'Brass')
        d(38.604,i*.112,1.34,.136,.054,.53,'Brass')
        door.flush()
    # Library Garden landing. The plaza datum and door threshold are independent.
    # Nine shallow risers lie between the fountain court and the raised forecourt.
    stair=Batch('West terrace • fan stair and paving',.008)
    metal=Batch('West terrace • rails and lanterns')
    paving=stair.box
    pipe=metal.tube
    court=86.40-Z
    landing=88.00-Z
    rise=(landing-court)/9
    for k in range(9):
        x=26.+.5*k; half=8.26-.25*k
        h=court+(k+1)*rise
        paving(x,0,court-.113,.515,2*half,h-court+.039,'Granite')
        count=round(half*2/1.27)
        width=2*half/count
        for j in range(count):
            paving(x-.027,(j+.5)*width-half,h-.079,.527,width-.007,.079,'Paver')
        metal.box(x-.016,0,h-.084,.019,2*half-.092,.014,'Lead')
    paving(30.465,0,court-.13,8.57,12.04,landing-court+.055,'Ashlar')
    for k in range(8):
        for j in range(10):
            paving(30.502+k*1.037,1.2*(j-4.5),landing-.085,1.03,1.193,.084,'Paver')
    for j in (-1,1):
        # Tubular bronze rails follow the flare at each side and split the broad flight.
        for outer in (False,True):
            def railpos(u,h):
                span=(8.047-u*.25) if outer else 2.11
                return (26.+u*.5,span*j,court+rise*(1.+u)+h)
            for step in range(0,9,2):
                a=railpos(step+.075,-.025); b=railpos(step+.075,.899)
                pipe(a,b,.029,'Nickel')
                pipe(a,(a[0],a[1],a[2]+.076),.071,'Pewter')
            for height in ([.379,.898] if outer else [.898]):
                first,last=railpos(0.,height),railpos(8.,height)
                pipe(first,last,.031,'Nickel')
                pipe((25.69,first[1],first[2]),first,.031,'Nickel')
                pipe(last,(30.47,last[1],last[2]),.031,'Nickel')
            for x,point in [(25.69,first),(30.47,last)]:
                pipe((x,point[1],point[2]-.176),(x,point[1],point[2]),.03,'Nickel')
        paving(30.56,j*5.86,landing-.04,7.89,.319,.18,'Granite')
        for k in range(8):
            x=30.73+k*1.073
            pipe((x,j*5.866,landing),(x,j*5.866,landing+1.01),.033,'Pewter')
        for z in (.38,.696,1.01):
            pipe((30.67,j*5.866,landing+z),(38.36,j*5.866,landing+z),.028,'Nickel')
        for x,y in [(30.815,5.776),(36.98,3.391)]:
            y*=j
            paving(x-.229,y,landing,.458,.458,.381,'Granite')
            for z,r1,r2,h,m in [(.38,.155,.105,.209,'Lead'),(.589,.083,.069,1.423,'Lead'),
                    (2.01,.085,.23,.158,'Pewter'),(2.168,.208,.241,.441,'Sconce'),
                    (2.609,.29,.044,.217,'Lead'),(2.826,.047,.019,.113,'Pewter')]:
                pipe((x,y,landing+z),(x,y,landing+z+h),r1,m,r2,8)
            for k in range(4):
                dx,dy=.218*sin(k*pi/2),.218*cos(k*pi/2)
                pipe((x+dx,y+dy,landing+2.15),(x+dx,y+dy,landing+2.644),.019,'Lead')
        # Low basement openings follow the lower plaza grade.
        for k in range(4):
            yy=j*(8.74+.94*k)
            pane.box(36.765,yy,court+.206,.086,.671,.714,'Glass0')
            f(36.673,yy,court+.19,.143,.059,.759,'Pewter')
    pipe((38.51,0,3.53),(38.51,0,3.816),.136,'Sconce',.166,8)
    pipe((38.51,0,3.816),(38.51,0,3.943),.219,'Lead',.032,8)
    stair.flush()
    metal.flush()
    t(38.51,0,5.31,1.37,7.36,.183,'Stone')
    t(38.66,0,5.45,.48,4.68,1.71,'Ashlar')
    trim.prism(38.658,[(-2.34,7.14),(0,7.55),(2.34,7.14)],.5,'Ashlar')
    for j in (-1,1):
        trim.rail(38.46,(0,7.57),(3.03*j,7.125),.76,.193,'Stone')
        t(38.48,j*3.85,6.94,.66,2.07,.169,'Stone')
        t(38.59,j*4.74,5.38,.61,.417,1.61,'Stone')
        for k in range(4):
            yy=(2.51+.54*k)*j
            t(38.54,yy,5.46,.34,.128,1.53,'Stone')
            if k<3:
                for u in (-1,1):
                    trim.rail(38.51,(yy,6.48-u*.40),(yy+j*.54,6.48+u*.40),.37,.097,'Stone')
        for k in range(4):roundel(38.43,j*(.61+.18*sin(k)),5.92+.26*k,.16,5)
    crest(38.31,0,6.45,1.18)
    t(38.14,0,7.04,.934,1.23,.154,'Stone')

    # Collegiate Gothic reading room. Narrow slates rise behind scoped copings.
    w(51.202,0,13.26,22.34,31.46,10.89,'Ashlar')
    wall.prism(51.202,[(-4.93,24.145),(4.93,24.145),(0,26.7)],22.31,'Ashlar')
    arc(50.98,0,13.89,4.14,7.36,5)
    for j in (-1,1):
        rect(51,j*3.876,13.78,1.41,5.34,2,3,2)
        rect(51,j*10.36,14.7,1.39,4.13,2,2,2)
        for a in (7.89,12.87):crest(51.031,j*a,18.89,.54)
        for off in (.0,.49):
            trim.rail(50.73,(0,26.78-off),(j*4.95,24.13-off),1.05,.198,'Stone')
        trim.rail(50.998,(0,25.45),(j*4.95,22.86),.72,.348,'Stone')
        for a in (4.92,15.29):
            t(50.774,j*a,14.01,.71,.47,10.22,'Granite')
            t(50.58,j*a,23.95,1.12,.83,.32,'Stone')
        for a in (2.46,5.44):
            t(50.374,j*a,13.58,.89,.554,4.28,'Granite')
            t(50.227,j*a,17.17,1.14,.796,.22,'Stone')
            t(50.26,j*a,17.79,1.13,.71,.14,'Stone')
            trim.prism(50.38,[(a*j-.26,17.93),(a*j+.26,17.93),(a*j,18.68)],.87,'Stone')
        t(50.86,j*10.37,23.99,1.11,10.89,.246,'Stone')
        for k in (7.19,13.52):t(50.924,k*j,20.87,.85,4.43,.217,'Stone')
        checkers(51.121,j*10.36,22.81,3.88)
        ashlar_Joints(51.196,j*10.51,21.32,9.63,1.288)
        ashlar_Joints(51.196,j*7.21,14.13,3.22,6.61)
        ashlar_Joints(51.196,j*13.24,14.14,3.12,6.58)
    # Pitched roof and raised copings continue across the side gables.
    roof=[(51.62,24.14),(73.58,24.14),(62.68,26.82)]
    trim.cross(-15.69,roof,31.38,'Slate')
    for j in (-1,1):
        trim.cross(j*15.4-.25,[(51.29,24.14),(73.58,24.14),(62.53,27.13)],.5,'Ashlar')
        trim.cross(j*15.4-.318,[(51.27,24.31),(62.53,27.29),(73.6,24.31),
                    (73.6,24.1),(62.53,27.08),(51.27,24.10)],.636,'Stone')
    t(50.43,0,24.85,1.21,.87,2.21,'Stone')
    t(50.252,0,24.73,1.43,1.18,.19,'Stone')
    t(50.192,0,26.85,1.41,1.14,.19,'Granite')
    trim.prism(50.4,[(-.531,27.032),(.531,27.032),(0,27.553)],1.123,'Stone')
    for i in (-1,0,1):t(50.371,i*.224,26.21,.135,.075,.302,'Slate')
    # Sloping stone hood extends across the gallery.
    wall.prism(51.64,[(-4.89,24.16),(0,26.65),(4.89,24.16)],21.75,'Slate')

    wing=Batch('Learning Centre • envelope')
    grid=Batch('Unitised curtain wall')
    film=Batch('Low-e glass and blinds')
    q=wing.box;g=grid.box
    q(52.67,6.9,-4.19,43.64,124.19,20.03,'Cast')
    q(62.94,73.44,-4.31,28.11,8.13,20.18,'Cast')
    q(52.48,6.9,15.81,43.97,124.52,.36,'Slate')
    q(62.88,73.39,15.81,28.27,8.49,.36,'Slate')
    for a,b,x in [(-71.7,-62.6,97.4),(-58,-45,98.3),(-44.1,-31.3,97.87),
            (-24.1,-9,99.19),(-8.4,-1.4,97.78),(6.8,13,97.42),(16,22.3,97.46),
            (25,31.4,97.41),(34.4,40.5,97.14),(43.3,49.6,97.12)]:
        q(96.14,(a+b)*.5-Y,-4.3,x-96.14,b-a,20.487,'Spandrel')
    q(73.54,0,16.12,14.38,27.67,6.58,'Granite')
    q(73.48,0,22.68,14.58,27.81,.31,'Slate')
    q(52.69,0,-.6,8.12,32.18,14.85,'Ashlar')
    # Site survey breaklines. The stepped reveals continue into the returns.
    runs=[(-71,-59,49.4),(-58.6,-39.45,47.8),(-38.97,-32.94,50.04),(-1.18,5.91,50.08),(6.25,13.17,47.54),(15.47,22.2,47.55),(24.57,31.53,47.2),(33.78,40.78,46.9),(40.9,52.2,48.55)]
    for lo,hi,x in runs:
        y=(lo+hi)/2-Y;W=hi-lo; n=round(W/1.37); pitch=W/n
        if lo in (-71,40.9):
            # End pavilions are opaque. Deep slot windows interrupt the white panels.
            q(x+.28,y,-2.42,54.16-x,W,17.63,'Porcelain')
            q(x+.036,y,15.17,5.42,W+.21,.19,'Stone')
            for j in (-1,0,1):
                cy=y+W*j*.265
                for k in range(3):
                    z=.52+k*4.53
                    film.box(x+.169,cy,z,.259,.873,3.16,'Glass3')
                    g(x+.09,cy,z-.079,.469,1.055,.11,'Stone')
                    for s in (-1,1):g(x+.104,cy+.46*s,z,.42,.066,3.14,'Pewter')
                    if (j+k)%3==1:film.box(x+.138,cy,z+2.69,.053,.754,.052,'Glow')
            for k in range(8):
                g(x+.265,y,k*1.891,.054,W,.017,'Pewter')
            continue
        q(x+.34,y,-2.35,53.93-x,W,18.97,'Spandrel')
        q(x-.32,y,16.53,54.4-x,W+.19,.21,'Zinc')
        q(x+.042,y,-2.34,.37,W,2.38,'Cast')
        for i in range(n):
            cy=y-W/2+pitch*(i+.5)
            for a in range(4):
                z=.08+4.1*a
                c=rng.choice(['Glass1','Glass2','Glass2','Glass0'])
                film.box(x+.066,cy,z,.35,pitch-.021,3.23,c)
                # Hints of the warm linear fixtures reflected through the top lights.
                if (a==3 or (a==2 and (i*3+n)%7 in (0,1))) and (i+round(lo))%8!=2:
                    offset=.164*(i%4)
                    film.rail(x+.053,(cy-pitch*.405,z+2.34+offset),
                            (cy+pitch*.378,z+2.52+offset),.026,.048,'Glow')
                if rng.random()<.24:
                    shade=rng.choice([.7,1,1.3,2.2,2.75])
                    film.box(x+.045,cy,z+3.23-shade,.036,pitch-.05,shade,'Blind')
                    g(x+.023,cy,z+3.23-shade,.06,pitch-.05,.035,'Pewter')
                film.box(x+.068,cy,z+3.239,.35,pitch-.021,.84,'Spandrel')
        for i in range(n+1):g(x-.112,y-W/2+pitch*i,-.4,.26,.078,16.98,'Zinc')
        for a in range(4):
            for dz in (0,1.37,3.23):g(x-.091,y,.08+4.1*a+dz,.243,W+.1,.074,'Zinc')
        for j in (-1,1):
            cy=y+j*W/2
            g(x-.14,cy,-.52,.54,.179,17.08,'Zinc')
            for a in range(1,4):g(x+.97*a,cy,-.35,.078,.12,16.9,'Pewter')
            for a in range(4):
                for zz in (.08,1.45,3.31):
                    g(x+.1,cy,4.1*a+zz,53.05-x,.125,.089,'Pewter')
    for a,b in zip(runs,runs[1:]):
        lo=a[1];hi=b[0]
        if hi-lo<9:
            x=max(a[2],b[2])+1.14
            q(x,(lo+hi)/2-Y,-2.48,53.31-x,hi-lo+.41,19.39,'Porcelain')
            for k in range(12):
                q(x-.01,(lo+hi)*.5-Y,k*1.36,.076,hi-lo,.033,'Pewter')
    # Constrain the stone gable to the inventory envelope while retaining the
    # raised threshold, landing, doors and ground-level storey dimensions.
    old_top=max(p[2] for a in (wall,trim,fen,lead,pane,carv) for p in a.v)
    scale=(85.312+26.87-Z-4.9)/(old_top-4.9)
    for a in (wall,trim,fen,lead,pane,carv):
        a.v=[(x,y,min(z,4.9)+max(0.,z-4.9)*scale) for x,y,z in a.v]
    for batch in (wall,trim,fen,lead,pane,carv,wing,grid,film):batch.flush()
    return parts

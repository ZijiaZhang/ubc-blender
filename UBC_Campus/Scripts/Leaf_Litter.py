"""Sparse, curled autumn litter. Build once in the unparented plaza frame."""
from math import cos, sin, radians, tau
from pathlib import Path
from random import Random
from collections import defaultdict

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

TERRAIN = Path(__file__).resolve().parents[1] / "Build" / "Garden" / "Terrain.npz"


def _sites(rng, data):
    """Follow the terrain triangles and gather small windswept groups at joins."""
    xyz, tri, ids = data['xyz'], data['tri'], data['mat']
    x,y,_ = xyz[tri].mean(axis=1).T
    keep = (x>-87)&(x<40)&(y>-38)&(y<8)
    tri, ids = tri[keep], ids[keep]
    tree = BVHTree.FromPolygons(xyz.tolist(),tri.tolist(),all_triangles=True)
    joins = defaultdict(set)
    for (a,b,c),i in zip(tri,ids):
        for p,q in ((a,b),(b,c),(c,a)):
            joins[min(p,q),max(p,q)].add(i)

    def zone(x,y):
        if -7<x<33 and -34<y<5:
            return 'Plaza'
        if -79<x<-67 and -32<y<-3:
            return 'Main Mall'
        if -38<x<-7 and -21<y<-5:
            return 'Garden'

    result = defaultdict(list)
    paving = {k:next((o for o in bpy.data.objects if o.name.startswith('Paving | '+name+' ')),None)
              for k,name in [('Plaza','Plaza'),('Main Mall','Mall')]}
    def group(x,y,number,edge=False):
        direction = rng.uniform(0,tau)
        for i in range(number):
            px = x + (rng.gauss(0,.195) if i else 0.)
            py = y + (rng.gauss(0,.094) if i else 0.)
            name = zone(px,py)
            if not name or (8<px<16.4 and -24.15<py<-11.72):
                continue
            hit,n,idx,_ = tree.ray_cast((px,py,121.),(0.,0.,-1.))
            if hit is None or n.z<.85 or ids[idx] not in (5,17):
                continue
            if ids[idx]==17 and name=='Garden':
                continue
            # Keep some open pavement between the scattered groups.
            if any((a-px)**2+(b-py)**2<.0048 for a,b,*_ in result[name]):
                continue
            grass = ids[idx]==5
            z = hit.z + (rng.uniform(.008,.019) if grass else .0171)
            if not grass and paving[name] is not None:
                # Paving meshes are in the same plaza-local coordinates. Sample
                # several positions so a narrow recessed joint cannot swallow a blade.
                for ox,oy in ((0,0),(.019,.013),(-.018,-.017)):
                    ok,p,_,_=paving[name].ray_cast((px+ox,py+oy,hit.z+.15),(0,0,-1),distance=.23)
                    if ok and p.z-hit.z > .009:
                        z=p.z+(ox*n.x+oy*n.y)/n.z
                        break
            yaw = direction + rng.gauss(0,1.02 if edge else 1.68)
            result[name].append((px,py,z,-n.x/n.z,-n.y/n.z,yaw))

    for (a,b),mats in joins.items():
        if not ((17 in mats and (5 in mats or 6 in mats)) or
                (5 in mats and 10 in mats)):
            continue
        start,end = xyz[a,:2],xyz[b,:2]
        if not zone(*((start+end)*.5)):
            continue
        count = int(np.linalg.norm(end-start)*.75+rng.random())
        for _ in range(count):
            x,y = start+(end-start)*rng.random()
            group(x+rng.gauss(0,.126),y+rng.gauss(0,.126),rng.randint(2,6),True)
    for bounds, count in [((-7,33,-34,5),101),((-79,-67,-32,-3),46),
                          ((-38,-7,-21,-5),43)]:
        a,b,c,d = bounds
        for _ in range(count):
            group(rng.uniform(a,b),rng.uniform(c,d),rng.choice((1,1,1,2,3)))
    # Small wind pockets at the return course, planting beds and guard.
    for x,y,k in [(3.58,-18.87,6),(3.71,-16.43,3),(3.41,-22.76,5),
                  (3.46,-11.98,5),(4.17,-18.01,2),(-68.68,-6.96,3),
                  (-68.2,-7.87,3),(-67.1,-7.63,4),(-68.06,-9.1,2)]:
        group(x,y,k,True)
    return result


def _pigment():
    m = bpy.data.materials.new("Leaf litter | dry autumn pigment")
    m.use_nodes = True
    m.diffuse_color = (.295,.117,.026,1)
    nodes, link = m.node_tree.nodes,m.node_tree.links.new
    bs = nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value = .72
    bs.inputs['Specular IOR Level'].default_value = .29
    def node(kind,x,y):
        n=nodes.new('ShaderNode'+kind)
        n.location=x,y
        return n
    attr = node('VertexColor',-594,480)
    attr.layer_name='Colour'
    coords = node('TexCoord',-1190,175)
    noise = node('TexNoise',-965,175)
    noise.inputs['Scale'].default_value=157.
    noise.inputs['Detail'].default_value=4.
    noise.inputs['Roughness'].default_value=.72
    link(coords.outputs['Object'],noise.inputs[0])
    ramp = node('ValToRGB',-711,166)
    low,high=ramp.color_ramp.elements
    low.position=.265
    low.color=(.28,.165,.088,1.)
    high.position=.674
    high.color=(1.32,1.32,1.23,1.)
    link(noise.outputs[0],ramp.inputs[0])
    mix=node('MixRGB',-315,346)
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.86
    link(attr.outputs[0],mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    bump=node('Bump',-324,62)
    bump.inputs['Strength'].default_value=.23
    bump.inputs['Distance'].default_value=.00031
    link(noise.outputs[0],bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return m


class _Blade:
    def __init__(self,rng):
        self.rng=rng
        self.points,self.colours,self.faces=[],[],[]
        self.cup=rng.uniform(.045,.206)
        self.roll=rng.uniform(-.127,.127)
        self.arc=rng.uniform(-.024,.104)
        self.twist=rng.uniform(-.074,.074)
        self.phase=rng.random()*tau
        self.tint=rng.choice(((.384,.144,.026),(.305,.127,.032),(.403,.193,.042),
                              (.514,.294,.063),(.209,.087,.023),(.29,.158,.053),
                              (.19,.064,.021),(.36,.08,.018),(.252,.188,.051)))

    def point(self,x,y,tone=1.,height=None):
        z=(self.cup*4*x*x+self.roll*x+self.arc*y*y+self.twist*x*y+
           .021*sin(14*y+7*x+self.phase)+self.rng.uniform(-.006,.006))
        self.points.append((x,y,z if height is None else height))
        self.colours.append(tuple(k*tone for k in self.tint)+(1.,))
        return len(self.points)-1

    def rib(self,a,b,w=.006,pale=1.48,tip=.0018):
        # A shallow tapered ribbon lies on an existing edge of the curled lamina.
        x,y,z=self.points[a]
        u,v,h=self.points[b] if isinstance(b,int) else b
        t=((u-x)**2+(v-y)**2)**.5
        dx,dy=(v-y)/t,(x-u)/t
        i=self.point(x+w*dx,y+w*dy,pale,z+.0012)
        j=self.point(u+tip*dx,v+tip*dy,pale,h+.0012)
        k=self.point(u-tip*dx,v-tip*dy,pale,h+.0012)
        l=self.point(x-w*dx,y-w*dy,pale,z+.0012)
        self.faces.extend(((i,j,k),(i,k,l)))

    def stem(self,root):
        x,y,z=self.points[root]
        end=(x+self.rng.uniform(-.085,.085),y-self.rng.uniform(.13,.31),
             z+self.rng.uniform(.003,.068))
        self.rib(root,end,.009,.87,.005)

    def maple(self):
        # Five uneven lobes. Radii are measured from the petiole junction.
        base=self.point(0,0,.84)
        ring=[]
        for angle,r in [(-124,.285),(-62,.488),(0,.67),(62,.488),(124,.285)]:
            r*=self.rng.uniform(.85,1.07)
            for j,(d,b) in enumerate(((-27,.45),(-22,.79),(-12,.72),(0,1),
                                      (10,.76),(19,.84),(27,.45))):
                a=radians(angle+d+self.rng.uniform(-1.6,1.6))
                t=r*b*self.rng.uniform(.94,1.06)
                x,y=sin(a)*t,cos(a)*t
                inner=self.point(x*.48,y*.48,self.rng.uniform(.88,1.16))
                edge=self.point(x,y,self.rng.uniform(.47,.99))
                if j==3:
                    self.rib(base,inner,.006,1.61,.004)
                    self.rib(inner,edge,.004,1.34)
                ring.append((inner,edge))
        for (a,b),(c,d) in zip(ring,ring[1:]):
            self.faces.extend(((base,c,a),(a,c,d),(a,d,b)))
        self.stem(base)

    def oak(self):
        lobes=[.03,.089,.15,.128,.076,.185,.217,.155,.097,.214,.226,.182,
               .124,.216,.184,.111,.082,.136,.109,.012]
        prev=None
        sway=self.rng.uniform(-.076,.076)
        for i,r in enumerate(lobes):
            y=i/(len(lobes)-1)
            x=y*y*sway
            spread=self.rng.uniform(.85,1.15)
            l=self.point(x-r*spread,y+self.rng.uniform(-.016,.016),.67)
            mid=self.point(x,y,1.11)
            h=self.point(x+r*self.rng.uniform(.85,1.12),y+self.rng.uniform(-.017,.017),.68)
            if prev:
                a,b,c=prev
                self.faces.extend(((a,b,l),(l,b,mid),(b,c,mid),(mid,c,h)))
                self.rib(b,mid,.006,1.54,.005)
                if i in (2,6,10,13,17):
                    self.rib(b,h,.004,1.35)
                    self.rib(b,l,.004,1.35)
            else:
                self.stem(mid)
            prev=l,mid,h


def build(col):
    """Return three unparented local meshes. Leave all prior scene data intact."""
    rng=Random(100406)
    with np.load(TERRAIN) as data:
        groups=_sites(rng,data)
    pigment=_pigment()
    out=[]
    for area,plants in groups.items():
        verts,faces,colours,uv=[],[],[],[]
        origin=plants[0][:3]
        for x,y,z,dx,dy,angle in plants:
            blade=_Blade(rng)
            if rng.random()<.61:
                blade.maple()
                size=rng.uniform(.064,.134)
            else:
                blade.oak()
                size=rng.uniform(.056,.12)
            u,v=cos(angle)*size,sin(angle)*size
            offset=len(verts)
            bottom=min(p[2] for p in blade.points)
            for a,b,c in blade.points:
                i,j=u*a-v*b,v*a+u*b
                verts.append((x+i-origin[0],y+j-origin[1],z+.00027+(c-bottom)*size+
                              i*dx+j*dy-origin[2]))
                uv.append((a*.91+.5,b*.62+.34))
            faces.extend(tuple(offset+q for q in f) for f in blade.faces)
            colours.extend(blade.colours)
        me=bpy.data.meshes.new("Leaf litter | "+area)
        me.from_pydata(verts,[],faces)
        me.materials.append(pigment)
        me.update()
        colour=me.color_attributes.new(name='Colour',type='FLOAT_COLOR',domain='POINT')
        colour.data.foreach_set('color',np.asarray(colours,dtype='f').ravel())
        coords=me.uv_layers.new(name='Blade')
        coords.data.foreach_set('uv',np.asarray(uv,dtype='f')[np.asarray(faces)].ravel())
        me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
        me.update()
        obj=bpy.data.objects.new(me.name,me)
        obj.location=origin
        obj['leaf_count']=len(plants)
        col.objects.link(obj)
        out.append(obj)
    return out

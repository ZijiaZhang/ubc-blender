"""UBC outdoor basketball and tennis surfaces in the registered campus frame.

Call build(scene) after running Courts_GIS.py. The mapped concrete polygons
and local grade set the contact surface. Fixtures and markings are estimates
from local photography and reporting, not a cadastral survey of equipment.
"""
from pathlib import Path
from math import atan2, cos, sin, pi, tau
import json
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import Garden_Materials as gm
from Maquette import Form

ROOT=Path(__file__).resolve().parents[1]


def _palette():
    for name,col,rough,metal in [
        ('Chalk',(.671,.65,.562),.83,0.),('Old stripe',(.384,.371,.298),.87,0.),
        ('Rim',(.58,.073,.016),.48,.26),('Enamel',(.712,.724,.665),.51,.09),
        ('Cords',(.48,.461,.411),.83,0.),('Mesh',(.017,.026,.023),.79,0.),
        ('Tape',(.59,.59,.555),.68,0.),('Graphite',(.052,.079,.078),.55,.51),
        ('Key',(.032,.044,.044),.67,.03),('Iron',(.188,.197,.184),.49,.69),
        ('Oxide',(.18,.079,.035),.69,.46),('Seal',(.068,.062,.049),.86,0.),
    ]:
        gm.basic('Rec '+name,col,rough,metal,'Court | '+name)
    # The same existing packed aggregate field supports the different play
    # surfaces. Broad wear is sampled in true court coordinates, independent of UV.
    m=bpy.data.materials['Garden | Grit'].copy()
    m.name='Court | Asphalt'
    t=m.node_tree
    dest=t.nodes['Principled BSDF'].inputs['Base Color']
    paint=t.nodes.new('ShaderNodeVertexColor')
    paint.layer_name='Patina'
    mix=t.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1.
    mix.location=(-380,910)
    paint.location=(-634,1012)
    t.links.new(dest.links[0].from_socket,mix.inputs[1])
    t.links.new(paint.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],dest)
    gm.materials['Rec Asphalt']=m
    gm.meters['Rec Asphalt']=3.53


class Pad:
    def __init__(self,rec,col):
        self.rec=rec
        self.col=col
        self.i=rec['id']
        self.tag='Play %03d | '%self.i
        self.origin=Vector((*rec['centre'],0.))
        self.az=atan2(rec['xy'][0][1],rec['xy'][0][0])
        self.hw,self.hl=np.array(rec['size'])/2
        self.rng=np.random.default_rng(248000+self.i)
        v=np.array(rec['vertices'])
        self.origin.z=float(v[:,2].mean())
        v[:,2]-=self.origin.z
        tri=np.array(rec['triangles'])
        self.tin=BVHTree.FromPolygons(v.tolist(),tri.tolist(),all_triangles=True)
        # Raise only the visual overlay 4 mm. Original TIN collision stays active.
        v[:,2]+=.004
        form=Form()
        form.add(v.tolist(),tri.tolist(),'Rec Asphalt')
        surface=self.asset('Playing surface',form)
        surface['gis_name']=rec['site']
        surface['survey_area_m2']=rec['area']
        surface['class_16_difference_m2']=rec['difference']
        x,y=v[:,:2].T
        side=np.minimum(self.hw-abs(x),self.hl-abs(y))
        # A pale, unpainted slab at the Nest, oxidised blue-green acrylic
        # inside the tennis rectangles and darker apron surrounds.
        colour={
            850:(.89,1.005,1.125),848:(.44,.523,.58),836:(.282,.345,.438),
            839:(.32,.387,.451),837:(.36,.408,.444),961:(.254,.386,.39),
            962:(.177,.422,.466),963:(.26,.354,.324),965:(.196,.431,.52),
            966:(.23,.45,.56),967:(.177,.372,.51),968:(.25,.356,.355)
        }[self.i]
        runoff=np.exp(-np.maximum(0.,side)*1.8)
        wear=np.exp(-(x/2.14)**2-((np.abs(y)-self.hl+2.43)/1.64)**2)
        tone=self.rng.uniform(.92,1.079,len(v))*(1.+.065*np.sin(x+.2*y)-.165*runoff)
        tone*=1.+(-.228 if self.i==850 else .171)*wear
        rgba=np.c_[tone[:,None]*colour,np.ones(len(v))]
        attr=surface.data.color_attributes.new('Patina','FLOAT_COLOR','POINT')
        attr.data.foreach_set('color',np.ascontiguousarray(rgba,'f').ravel())
        surface.data.update()
        self.mark=Form()

    def place(self,ob,position=(0.,0.,0.)):
        ob.rotation_euler.z=self.az
        ob.location=self.origin+ob.rotation_euler.to_matrix()@Vector(position)
        ob['ubc_court_id']=self.i
        ob['source_sector']=self.rec['sector']
        return ob

    def asset(self,key,form):
        return self.place(gm.asset(self.col,self.tag+key,form))

    def z(self,x,y):
        hit=self.tin.ray_cast((x,y,4.),(0.,0.,-1.),8.)[0]
        if hit is None:
            hit,_,_,dist=self.tin.find_nearest((x,y,0.))
            if math_hypot(hit.x-x,hit.y-y)>.245:
                raise ValueError((self.i,'outside play area',x,y,hit[:]))
        return float(hit.z)

    def stripe(self,a,b,width=.052,key='Chalk',level=.007):
        # Short ribbons settle onto the local grade. The rough paint breaks
        # into less reflective patches particularly at heavily used baselines.
        x0,y0=a
        dx,dy=b[0]-x0,b[1]-y0
        length=math_hypot(dx,dy)
        if length<.0001:return
        n=max(1,int(np.ceil(length/.109)))
        pts=[]
        for k in range(n+1):
            x=x0+dx*k/n
            y=y0+dy*k/n
            w=.5*width*self.rng.uniform(.908,1.03)/length
            for side in (1,-1):
                a,b=x-side*dy*w,y+side*dx*w
                pts.append((a,b,self.z(a,b)+level))
        start=len(self.mark.v)
        self.mark.v.extend(pts)
        for k in range(n):
            j=start+2*k
            self.mark.f.append((j,j+1,j+3,j+2))
            aged=(key=='Chalk' and self.rng.random()<.114)
            self.mark.m.append('Rec '+('Old stripe' if aged else key))

    def arc(self,cy,r,start=0.,end=tau):
        n=max(18,int((end-start)*r/.14))
        points=[(r*cos(t),cy+r*sin(t)) for t in np.linspace(start,end,n+1)]
        for a,b in zip(points,points[1:]):
            self.stripe(a,b,.052,'Chalk',.009)

    def basketball_paint(self):
        if self.i==848:return  # unmarked residential slab
        if self.i==850:
            # Narrow sealed concrete joints only. The student square is open
            # on both sides and retains its existing half-metre grade change.
            for x in (-1.864,1.858):self.stripe((x,-15.21),(x,15.21),.012,'Seal')
            for y in np.linspace(-11.49,11.49,7):
                self.stripe((-5.51,y),(5.51,y),.014,'Seal',.0075)
            return
        a,b=self.hw-.215,self.hl-.53
        if self.i!=961:
            self.stripe((-a,0),(a,0))
            self.arc(0,1.78)
        for sign in (-1,1):
            if self.i!=961:
                self.stripe((sign*a,-b),(sign*a,b))
                self.stripe((-a,sign*b),(a,sign*b))
            for x in (-2.25,2.25):self.stripe((x,sign*b),(x,sign*(b-5.69)))
            self.stripe((-2.25,sign*(b-5.69)),(2.25,sign*(b-5.69)))
            self.arc(sign*(b-5.69),1.79)
            self.arc(sign*(b-1.55),min(6.5,a-.18),pi if sign==1 else 0,tau if sign==1 else pi)

    def hoop(self,sign):
        f=Form()
        y=sign*(self.hl-.308)
        z=self.z(0,y)
        h=3.05
        if self.i==839 and sign<0:h=2.77
        if self.i==848 and sign>0:h=1.91
        def p(x,u,t):return (x,y-sign*u,z+t)
        def box(x,u,t,sx,sy,sz,mat):
            f.box(p(x,u,t),(sx,sy,sz),'Rec '+mat)
        def rod(a,b,r,mat,n=10):
            f.stem(p(*a),p(*b),r,r,'Rec '+mat,n)
        box(0,0,.018,.364,.378,.035,'Graphite')
        for a in (-.133,.133):
            for b in (-.133,.133):rod((a,b,.032),(a,b,.065),.018,'Iron',6)
        rod((0,0,.023),(0,0,h+.397),.084,'Graphite',24)
        rod((0,0,.037),(0,0,.174),.098,'Iron',24)
        rod((0,0,h+.302),(0,1.44,h+.302),.066,'Graphite',18)
        rod((0,0,h-.49),(0,1.16,h+.292),.043,'Iron',12)
        for x in (-.539,.539):
            rod((0,.11,h+.31),(x,1.422,h+.724),.03,'Graphite')
            box(x,1.436,h+.317,.052,.057,.93,'Iron')
        box(0,1.49,h+.292,1.804,.068,1.102,'Enamel')
        for x in (-.872,.872):box(x,1.526,h+.292,.046,.006,1.084,'Key')
        for ht in (h-.228,h+.815):box(0,1.526,ht,1.775,.006,.042,'Key')
        for x in (-.278,.278):box(x,1.528,h+.211,.04,.008,.45,'Key')
        for ht in (h+.007,h+.414):box(0,1.528,ht,.59,.008,.037,'Key')
        box(0,1.56,h-.071,.19,.082,.17,'Rim')
        box(0,1.657,h-.014,.168,.172,.029,'Rim')
        for x in (-.054,.054):
            rod((x,1.589,h-.131),(x,1.83,h-.006),.012,'Oxide')
        def ring(a,k=0):
            r=(.227,.192,.133,.129)[k]
            return r*cos(a),1.956+r*sin(a),h-(0.,.115,.245,.38)[k]
        for i in range(48):
            rod(ring(i*tau/48),ring((i+1)*tau/48),.0116,'Rim' if i%17 else 'Oxide',8)
        if self.i in (961,848):
            for row in range(3):
                for i in range(12):
                    a=(i+.5*row)*tau/12
                    for direction in (-1.,1.):
                        rod(ring(a,row),ring(a+direction*pi/12,row+1),.0034,'Cords',5)
        elif self.i==850:
            for k in (2,5,6,9,10):
                a=k*tau/12
                x,u,t=ring(a)
                rod((x,u,t),(x-.008,u+.009,t-.015*(1+k%4)),.0037,'Oxide',6)
        suffix='North' if sign>0 else 'South'
        obj=self.asset(suffix+' standard',f)
        obj['rim_above_local_base_m']=h
        if self.rec['central']:
            ob=bpy.data.objects.new(self.tag+suffix+' post collision',None)
            self.col.objects.link(ob)
            self.place(ob,(0.,y,z+(h+.397)/2))
            ob.empty_display_size=.07
            ob['collider']='box'
            ob['size_m']=[.174,.174,h+.397]

    def tennis_paint(self,old=False):
        key='Old stripe' if old else 'Chalk'
        a,b=min(5.385,self.hw-.128),min(11.87,self.hl-.184)
        for sign in (-1,1):
            for x in (a,4.045):self.stripe((sign*x,-b),(sign*x,b),.051,key)
            self.stripe((-a,sign*b),(a,sign*b),.079,key)
            self.stripe((-4.045,sign*6.39),(4.045,sign*6.39),.053,key)
            self.stripe((0,sign*b),(0,sign*(b-.146)),.052,key)
        self.stripe((0,-6.39),(0,6.39),.05,key)

    def tennis_net(self):
        f=Form()
        half=self.hw-.132
        for x in (-half,half):
            z=self.z(x,0)
            f.stem((x,0,z-.01),(x,0,z+1.113),.050,.05,'Rec Graphite',16)
            f.stem((x,0,z+1.111),(x,0,z+1.138),.056,.044,'Rec Iron',16)
            f.stem((x,0,z+.92),(x,.087,z+.92),.021,.022,'Rec Iron')
        # Double-sided dark net ribbons hang from a sagging white headband.
        # Vary both tape and mesh relative to the actual local slope.
        xvalues=np.linspace(-half,half,212)
        def line(x,t):
            return (x,0.,self.z(x,0.)+.039+t*(.875+.156*(x/half)**2))
        for x in xvalues:
            low=line(x,0.)
            top=line(x,1.)
            w=.00194 if abs(x)>.035 else .022
            f.add([(x-w,0,low[2]),(x+w,0,low[2]),(x+w,0,top[2]),(x-w,0,top[2])],
                  [(0,1,2,3)],'Rec Mesh' if w<.01 else 'Rec Tape')
        for t in np.linspace(.005,1.,20):
            pts=[]
            for x in np.linspace(-half,half,48):
                z=line(x,t)[2]
                pts.extend([(x,0,z-(.052 if t>.99 else .0031)),(x,0,z)])
            f.add(pts,[(j,j+2,j+3,j+1) for j in range(0,len(pts)-2,2)],
                  'Rec Tape' if t>.99 else 'Rec Mesh')
        net=self.asset('Sagging match net',f)
        net['centre_tape_m']=.914

    def camera(self,name,eye,target,lens):
        data=bpy.data.cameras.new(name)
        ob=bpy.data.objects.new(name,data)
        self.col.objects.link(ob)
        self.place(ob,(*eye[:2],self.z(*eye[:2])+eye[2]))
        aim=self.origin+ob.rotation_euler.to_matrix()@Vector((*target[:2],self.z(*target[:2])+target[2]))
        ob.rotation_euler=(aim-ob.location).to_track_quat('-Z','Y').to_euler()
        data.lens=lens
        data.clip_start=.045
        data.clip_end=16000.
        return ob


from math import hypot as math_hypot


def build(scene):
    if 'SurveyCourt' in scene.objects:raise ValueError('Courts already built')
    records=json.loads((ROOT/'Build'/'CourtSurvey.json').read_text(encoding='utf8'))
    _palette()
    core=bpy.data.collections.new('32 | University Square · Basketball')
    core['godot_module']='Courts'
    outside=bpy.data.collections.new('33 | Outdoor courts · residences')
    scene.collection.children.link(core)
    scene.collection.children.link(outside)
    hoops=0
    nets=0
    for rec in records:
        pad=Pad(rec,core if rec['central'] else outside)
        # The eastern Vanier pad retains old tennis markings under basketball.
        if rec['kind']=='tennis':
            pad.tennis_paint(old=pad.i==961)
            if pad.i!=961:
                pad.tennis_net()
                nets+=1
        if rec['kind']=='basketball' or pad.i==961:
            pad.basketball_paint()
            for sign in (-1,1):pad.hoop(sign)
            hoops+=2
        if pad.mark.f:pad.asset('Court markings',pad.mark)
        if pad.i==850:
            pad.camera('SurveyCourt',(-4.42,4.91,1.49),(.045,13.4,1.85),24.5)
        if pad.i==962:
            pad.camera('TennisCourt',(-4.79,-10.78,1.65),(.55,2.24,1.04),23.)
    bpy.context.view_layer.update()
    stats=dict(pads=9,aprons=3,hoops=hoops,tennis_nets=nets,
               area_m2=round(sum(r['area'] for r in records),2),
               mapping_difference_m2=round(sum(r['difference'] for r in records),4),
               ids=[r['id'] for r in records],central_id=850,
               cameras=['SurveyCourt','TennisCourt'])
    print('Recreation',stats,flush=True)
    return stats

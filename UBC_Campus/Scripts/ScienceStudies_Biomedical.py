"""Biomedical Research Centre. VBL10084, 2222 Health Sciences Mall.

See Documentation/Research/ScienceStudies_Biomedical.md. The east link
ends at the adjoining Koerner Pavilion, which retains its own shell.
"""
from math import atan2, cos, hypot, pi, sin
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Ocean import Face
import Garden_Materials as gm


UID='VBL10084'
MODULE='BiomedicalMall'
VIEWS=('BiomedicalFront','BiomedicalCourt')
TINTS={'Light pink':(1.752,1.358,1.303),'Salmon cast':(1.428,1.036,.953),
       'Rain wash':(.937,.732,.695),'Retaining concrete':(1.026,1.039,1.062),
       'Dark joint':(.437,.363,.355)}
SCANS={**ESB_SCANS,**{'BRC | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((266.537,-533.145),(266.526,-525.061),(222.630,-525.122),
      (222.641,-533.428),(221.788,-533.430),(221.796,-539.913),
      (224.800,-539.909),(224.790,-545.755),(221.993,-546.944),
      (221.999,-551.114),(223.897,-551.111),(223.900,-554.155),
      (246.437,-554.123),(246.433,-551.272),(249.454,-551.267),
      (249.456,-552.804),(264.735,-552.784),(264.720,-542.028),
      (270.790,-542.015),(270.791,-539.620),(267.743,-539.622),
      (267.733,-533.143))


class Exterior:
    """Small reusable set of survey, mesh and material helpers."""
    def __init__(self,scene,code,uid,index,module):
        self.scene=scene
        self.code=code
        self.uid=uid
        self.frame=scene.objects['EPSG 32610 · Garden frame']
        self.world=self.frame.matrix_world.copy()
        self.tin=Grade(scene)
        self.col=group(scene,index,module)
        self.col['source_uid']=uid
        self.stats=dict(uid=uid,doors={},windows=0,pavers=0)
        self.rng=random.Random(int(uid[3:]))

    def ground(self,x,y):
        return self.tin(*(self.world@Vector((x,y,0))).xy)

    def survey(self,controls):
        o=next(obj for obj in self.scene.objects if obj.name.startswith('BLD_'+self.code+'_')
               and obj['uid']==self.uid)
        local=self.world.inverted()@o.matrix_world
        pts=[local@v.co for v in o.data.vertices]
        z=max(p.z for p in pts)
        top=[p for p in pts if abs(p.z-z)<.01]
        return [tuple(min(top,key=lambda p:hypot(p.x-x,p.y-y)).xy) for x,y in controls],z

    def label(self,suffix):
        return self.code+' | '+suffix

    def use(self,name,step=1.):
        key=self.code.lower()+'_'+name
        gm.materials[key]=bpy.data.materials[name]
        gm.meters[key]=step
        return key

    def scan(self,name,tint):
        m=bpy.data.materials['Garden | Coping'].copy()
        m.name=self.label(name)
        n=next(k for k in m.node_tree.nodes if k.type=='MIX_RGB' and
               k.blend_type=='MULTIPLY' and not k.inputs[2].is_linked)
        n.inputs[2].default_value=(*tint,1.)
        return self.use(m.name,3.561)

    def paint(self,name,colour,rough=.397,metal=.171):
        key=self.code.lower()+'_'+name
        gm.basic(key,colour,rough,metal,self.label(name))
        return key

    def asset(self,name,f,edge=0.,solid=False):
        obj=gm.asset(self.col,self.label(name),f,edge,np.mean(f.v,axis=0))
        obj.parent=self.frame
        if edge:
            obj.modifiers[0].segments=2
        if solid:
            obj['collider']='mesh'
        return obj

    def collider(self,name,p,d,angle=0.,axis='Z'):
        obj=bpy.data.objects.new(self.label(name),None)
        self.col.objects.link(obj)
        obj.parent=self.frame
        obj.location=p
        obj.rotation_euler=Matrix.Rotation(angle,3,axis).to_euler()
        obj['collider']='box'
        obj['size_m']=list(d)
        obj.empty_display_size=.028
        return obj

    @staticmethod
    def body(f,pts,lo,hi,finish,top,under):
        n=len(pts)
        f.add([(x,y,z) for z in (lo,hi) for x,y in pts],
              [(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],finish)
        f.add([(x,y,hi) for x,y in pts],[tuple(range(n))],top)
        f.add([(x,y,lo) for x,y in pts],[tuple(reversed(range(n)))],under)

    def text(self,words,x,y,z,span,k,angle=pi):
        font=bpy.data.curves.new(self.code+' interim','FONT')
        font.body=words
        font.align_x=font.align_y='CENTER'
        font.resolution_u=3
        font.extrude=.018
        obj=bpy.data.objects.new(font.name,font)
        self.col.objects.link(obj)
        try:
            mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(font)
        s=span/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        verts=[(v.co.z*s,v.co.x*s,v.co.y*s) for v in mesh.vertices]
        mesh.calc_loop_triangles()
        triangles=[tuple(t.vertices) for t in mesh.loop_triangles if t.area>1e-10]
        mesh.clear_geometry()
        mesh.from_pydata(verts,[],triangles)
        mesh.update()
        mesh.materials.append(gm.materials[k])
        mesh.name=self.label(words)
        obj=bpy.data.objects.new(mesh.name,mesh)
        self.col.objects.link(obj)
        obj.location=(x,y,z)
        obj.rotation_euler.z=angle
        obj.parent=self.frame

    def paving(self,f,a,b,c,d,nx,ny,tone,sample=None,offset=.015):
        z=sample if sample else self.ground
        for i in range(nx):
            x0=a+i*(b-a)/nx+.005
            x1=a+(i+1)*(b-a)/nx-.005
            for j in range(ny):
                y0=c+j*(d-c)/ny+.005
                y1=c+(j+1)*(d-c)/ny-.005
                v=[(x,y,z(x,y)+offset) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
                walls=[(k+4,(k+1)%4+4,(k+1)%4,k) for k in range(4)]
                f.add(v+[(x,y,h-.062) for x,y,h in v],[(0,1,2),(2,3,0)]+walls,
                      self.rng.choice(tone))
                self.stats['pavers']+=1

    def finish(self,views,**extra):
        for name,x,y,target,lens in views:
            camera(self.col,name,(x,y,self.ground(x,y)+1.642),target,lens).parent=self.frame
        bpy.context.view_layer.update()
        return dict(**self.stats,views=[r[0] for r in views],
                    meshes=sum(o.type=='MESH' for o in self.col.objects),
                    colliders=sum('collider' in o for o in self.col.objects),**extra)


def build(scene):
    e=Exterior(scene,'BRC',UID,'144 | Health Sciences Mall · Biomedical Research Centre',MODULE)
    e.col['sources']='UBC Facilities, BME north completion photo, brc.ubc.ca, 2022 FBIC A002 and UBC GIS'
    xy,peak=e.survey(RING)
    pale,salmon,drip,grey,joint=[e.scan(k,v) for k,v in TINTS.items()]
    broom=e.use('Earth | Broom finish',3.33)
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    steel=e.paint('Silver anodized frames',(.446,.474,.486),.327,.612)
    blue=e.paint('Light blue rail',(.249,.416,.479),.413,.436)
    enamel=e.paint('Blue enamel',(.009,.036,.134),.349,.204)
    vision=e.paint('Blue green spandrel',(.051,.113,.146),.179,.41)
    plant=e.paint('Plant screens',(.268,.247,.229),.539,.224)

    # A projecting three-storey north bar shelters the lower service doors.
    # The two re-entrant corners are fixed by the UBC door group positions.
    shell,roof,caps,vents=Form(),Form(),Form(),Form()
    core_z,north_z,west_z,east_z=111.102,107.184,104.029,107.325
    lower=xy[:1]+[(266.536,-532.742),(261.597,-532.743),(261.588,-526.832),
        (259.971,-526.834),(259.965,-525.069),(252.226,-525.082),
        (252.228,-525.569),(249.916,-525.575),(249.914,-525.083)]+xy[2:7]+[
        (227.344,-539.904),(227.341,-545.751)]+xy[7:]
    e.body(shell,lower,88.216,94.709,salmon,drip,grey)
    # The main entry is in the upper ground floor, 4.4 m over the yard.
    upper=xy[:7]+[(227.344,-539.904),(227.341,-545.751)]+xy[7:]
    e.body(shell,upper,94.704,west_z,salmon,drip,grey)
    e.body(roof,xy[:4],west_z-.021,north_z,pale,grey,salmon)
    core=[xy[4],xy[5],(267.743,-539.791),xy[21]]
    e.body(roof,core,west_z-.018,core_z,salmon,grey,salmon)
    east=xy[14:18]+[(264.715,-539.842),(249.447,-539.845)]
    e.body(roof,east,west_z-.018,east_z,pale,grey,salmon)
    # South link into Koerner Pavilion. Its overall extent follows the
    # narrow arm of VBL10084, no change to the adjoining KPAV body.
    roof.box((267.697,-540.831,105.466),(6.104,2.296,3.079),salmon)
    roof.box((245.199,-534.195,107.644),(43.124,2.709,.352),grey)
    # A glazed roof falls south from the higher service spine. White
    # rafters separate fourteen turquoise panels above the west terrace.
    slope=atan2(5.166,5.981)
    length=hypot(5.166,5.981)
    for j in range(14):
        x=224.623+(j+.5)*1.539
        roof.box((x,-542.984,106.989),(1.488,length,.083),vision,
                 Matrix.Rotation(slope,3,'X'))
        caps.box((x-.769,-542.984,107.071),(.087,length+.167,.188),white,
                 Matrix.Rotation(slope,3,'X'))
    caps.box((246.169,-542.984,107.071),(.089,length+.166,.186),white,
             Matrix.Rotation(slope,3,'X'))
    for i in range(4):
        caps.box((235.397,-545.974+i*1.9937,104.491+i*1.722),(21.634,.078,.091),alu)
    for x in (231.524,255.917):
        roof.box((x,-536.611,(core_z+peak)/2),(4.773,4.931,peak-core_z-.114),plant)
        roof.box((x,-536.611,peak-.067),(4.869,5.017,.134),zinc)
        for i in range(14):
            vents.box((x-2.211+i*.337,-534.131,(peak+core_z)/2),(.037,.053,peak-core_z-.183),drip)
    for pts,z in ((xy[:4],north_z),(core,core_z),(east,east_z),(xy[7:14],west_z)):
        for p,q in zip(pts,pts[1:]+pts[:1]):
            w=Face(p,q)
            w.box(caps,w.length/2,.02,z+.019,w.length+.037,.232,.063,zinc)
            w.box(caps,w.length/2,.013,z-.11,w.length,.156,.209,pale)
    e.asset('Split grade shell, entry and recessed service court',shell,solid=True)
    e.asset('Upper offices and central plant',roof)
    e.asset('Coping and parapet drip',caps)


    panes,bars,pilasters,weather=Form(),Form(),Form(),Form()
    def ribbon(w,a,b,n,lo,hi,mid=True):
        pitch=(b-a)/n
        for j in range(n):
            u=a+(j+.5)*pitch
            w.box(panes,u,.064,(lo+hi)*.5,pitch-.024,.076,hi-lo-.04,glass[(j//3+int(lo))%5])
            w.box(bars,u-pitch*.5,.131,(lo+hi)*.5,.052,.117,hi-lo,steel)
            e.stats['windows']+=1
        w.box(bars,b,.131,(lo+hi)*.5,.047,.113,hi-lo,steel)
        for z in (lo,hi):
            w.box(bars,(a+b)/2,.117,z,b-a,.173,.061,steel)
        if mid:
            w.box(bars,(a+b)/2,.117,lo+.854,b-a,.154,.052,steel)

    def grid(w,count,z0,rows,corner=False):
        pitch=w.length/count
        for i in range(count):
            l=i*pitch+(.074 if i==0 and corner else .731)
            h=(i+1)*pitch-(.074 if i==count-1 and corner else .731)
            for j in range(rows):
                z=z0+j*3.997
                ribbon(w,l,h,4,z,z+2.389)
                w.box(pilasters,(l+h)/2,.163,z-.129,h-l,.397,.232,pale)
                w.box(weather,(l+h)/2,.371,z-.204,h-l,.057,.041,drip)
                if i<count-1:
                    w.box(pilasters,(i+1)*pitch,.124,z+1.012,1.414,.339,4.002,pale)
            for z in (z0-.6,z0+7.387):
                for d in (-.442,.442):
                    w.post(weather,(i+.5)*pitch+d,.174,z,z+.045,.03,joint,6)
        for j in range(rows):
            z=z0-1.584+j*3.997
            w.box(pilasters,w.length*.5,.192,z+.698,w.length,.479,1.41,pale)
            w.box(weather,w.length*.5,.437,z+.141,w.length,.038,.034,drip)
            for k in range(count*3):
                w.box(weather,k*w.length/(count*3),.438,z+.71,.013,.028,1.397,drip)
        w.box(pilasters,w.length*.5,.137,z0+4*(rows-1)+2.993,w.length,.435,1.157,pale)
    north=Face(xy[1],xy[2])
    grid(north,7,95.517,3,True)
    for i in (0,2):
        w=Face(xy[i],xy[i+1])
        for j in range(3):
            z=95.517+j*3.997
            ribbon(w,.063,w.length-.067,6,z,z+2.389)
            w.box(pilasters,w.length/2,.183,z-.786,w.length,.426,1.431,pale)
            w.box(weather,w.length/2,.412,z-.168,w.length,.056,.046,drip)
        w.box(pilasters,w.length/2,.167,106.502,w.length,.392,1.131,pale)
    # Rear service level visible below the three north-facing window bands.
    for x,width in [(232.6,3.112),(238.253,2.014),(255.362,3.115)]:
        z=e.ground(x,-524.967)
        pilasters.box((x,-525.006,(z+94.385)/2),(width,.166,94.385-z),plant)
        for i in range(18):
            vents.box((x,-524.902,z+(94.34-z)*(i+.5)/18),(width-.048,.126,.047),zinc)
    for x in (235.319,240.441,245.55,254.657):
        vents.box((x,-532.969,109.256),(2.381,.142,1.496),plant)
        for i in range(11):
            vents.box((x,-532.878,108.591+.131*i),(2.309,.114,.041),grey)
    for z in (95.871,96.314,99.868,100.311,103.865,104.308):
        north.box(bars,north.length/2,.217,z,north.length-.147,.041,.031,steel)
    pilasters.box((233.051,-524.143,94.528),(19.617,1.988,.653),salmon)
    pilasters.box((233.119,-522.926,92.112),(19.522,.296,1.617),pale)
    e.collider('North terrace edge',(233.119,-522.926,92.112),(19.522,.296,1.617))
    for j in range(28):
        vents.box((267.831,-535.662,91.419+j*.106),(.164,1.883,.046),steel)
    pilasters.box((267.885,-536.272,94.993),(.142,4.861,.756),white)
    e.text('BRC',267.972,-536.268,94.988,1.039,enamel,0.)
    # The rear side is less exposed. Lower bands step down across the
    # south lawn and return to the Koerner intersection.
    grid(Face(xy[11],xy[12]),4,96.914,2)
    grid(Face(xy[15],xy[16]),3,96.087,3)
    grid(Face(xy[16],xy[17]),2,96.087,3)
    west=Face(xy[4],xy[5])
    for k in (4,8,20):
        w=Face(xy[k],xy[k+1])
        end=111.012 if k!=8 else 103.988
        for h in np.arange(94.799,end,2.265):
            w.box(weather,w.length/2,.011,h,w.length,.027,.029,joint)
            for i in range(3):
                u=(i+.5)*w.length/3
                for dh in (.268,1.927):
                    if h+dh>end:continue
                    weather.stem(w.pt(u,-.002,h+dh),w.pt(u,.009,h+dh),.021,.017,joint,7)
        for i in (1,2):
            w.box(weather,w.length*i/3,.007,(end+94.747)/2,.014,.029,end-94.747,drip)
    # Deeply recessed entrance glass and upper atrium screen. Broad
    # concrete returns are intentional. The name is on a separate beam.
    entrance=Face((227.211,-539.951),(227.216,-545.722))
    for a,b,n in [(.056,1.498,2),(3.817,5.667,2)]:
        ribbon(entrance,a,b,n,95.226,97.787)
    ribbon(entrance,.038,5.71,6,97.768,98.168,False)
    beam=Face((224.683,-539.933),(224.676,-545.733))
    for k in range(3):
        ribbon(beam,.069,5.744,6,99.426+k*1.502,100.932+k*1.502,False)
    pilasters.box((225.912,-542.831,98.188),(2.815,5.846,.222),grey)
    pilasters.box((224.577,-542.83,98.744),(.484,5.824,1.047),salmon)
    bars.box((224.556,-542.83,99.335),(.537,5.899,.139),alu)
    for y in (-541.326,-542.811,-544.327):
        bars.stem((225.746,y,98.037),(225.746,y,98.086),.104,.104,zinc,16)
        bars.stem((225.746,y,98.021),(225.746,y,98.041),.082,.082,opal,16)
    e.text('THE BIOMEDICAL RESEARCH CENTRE',224.313,-542.819,98.721,5.169,white)
    e.asset('Office ribbons and entrance screen',panes)
    e.asset('Silver caps, spandrel stops and downlights',bars)
    e.asset('Facade piers, returning slabs and entry sign beam',pilasters)
    e.asset('Concrete joints and tie holes',weather)
    e.asset('Penthouse louvers and yard grilles',vents)

    doors,hardware,lights=Form(),Form(),Form()
    def door(ref,x,y,angle,z=None,pair=False):
        level=e.ground(x,y)+.031 if z is None else z
        w=Face((x,y),(x-sin(angle),y+cos(angle)))
        width=2.102 if pair else 1.051
        w.box(doors,0.,.011,level+1.24,width+.171,.186,2.511,steel)
        for d in ([-.526,.526] if pair else [0.]):
            w.box(doors,d,.109,level+1.196,.948,.055,2.291,glass[1] if pair else plant)
            for h in (.106,.993,1.459,2.326):
                w.box(hardware,d,.161,level+h,.948,.128,.069 if h>.2 else .191,alu)
            for v in (-.487,.487):
                w.box(hardware,d+v,.142,level+1.22,.091,.181,2.426,steel)
            pull=d+(.41 if d<0 else -.41)
            w.post(hardware,pull,.298,level+.856,level+1.252,.018,zinc,10)
            for h in (.876,1.221):
                hardware.stem(w.pt(pull,.177,level+h),w.pt(pull,.303,level+h),.014,.014,alu,8)
        w.box(hardware,0.,.107,level+.01,width+.219,.341,.043,zinc)
        if pair:
            w.box(hardware,-width/2-.259,.104,level+1.152,.168,.139,.281,zinc)
            w.box(hardware,-width/2-.259,.179,level+1.152,.102,.026,.146,opal)
        e.collider('Door '+ref,w.pt(0.,.081,level+1.24),(.218,width+.163,2.515),angle)
        e.stats['doors'][ref]=[x,y,round(level,4)]

    porch_z=95.221
    door('431',227.2267,-542.6436,pi,porch_z,True)
    door('1047',221.746,-538.8788,pi)
    door('1048',251.0072,-525.4284,pi/2)
    door('1049',261.7377,-528.4198,0.)
    door('1050',261.3423,-526.7502,pi/2)
    door('1051',261.8534,-532.0323,0.)
    door('1052',267.921,-537.3114,0.)
    # Extra narrow grey leaf on the landing return in the UBC BME image.
    door('landing',223.151,-539.962,-pi/2,porch_z)
    for x,y in [(259.92,-527.674),(261.236,-531.287)]:
        lights.box((x,y,92.457),(1.134,1.933,4.448),salmon)
    # Numbered plaque and paired cylindrical exterior wall lights.
    lights.box((221.721,-538.366,97.558),(.061,.578,.641),slate)
    e.text('2222',221.681,-538.366,97.728,.467,white)
    e.text('Health',221.681,-538.366,97.507,.411,white)
    e.text('Sci. Mall',221.681,-538.366,97.36,.444,white)
    for x,y in [(221.548,-538.381),(223.566,-540.145)]:
        lights.box((x+.116,y+.089,98.136),(.278,.177,.142),alu)
        lights.stem((x,y,97.97),(x,y,98.274),.088,.088,steel,16)
        lights.stem((x,y,97.955),(x,y,97.979),.072,.072,opal,16)
    e.asset('Glazed pair and lower exits',doors)
    e.asset('Push rails and pulls',hardware,.002)
    e.asset('Return walls and numbered plaque',lights)


    # Route 567 reaches a forecourt over a metre above the street edge.
    # Keep the incline continuous below the stair treads and retain the
    # exposed sides where the grade falls toward the loading yard.
    stairs,rails,slabs,landing=Form(),Form(),Form(),Form()
    low_x,high_x=218.648,221.675
    lo,hi=-544.641,-540.729
    z0=94.146
    rise=(porch_z-z0)/8
    run=(high_x-low_x)/8
    mid=(lo+hi)*.5
    for j in range(8):
        x=low_x+(j+.5)*run
        z=z0+(j+1)*rise
        stairs.box((x,mid,z-.627),(run,hi-lo,1.26),broom)
        stairs.box((x-run*.5+.031,mid,z+.009),(.061,hi-lo-.025,.015),drip)
        stairs.box((x-run*.5,mid,z-.089),(.011,hi-lo-.036,.088),joint)
    a=atan2(rise,run)
    e.collider('Main stair incline',((low_x+high_x)/2+.062*sin(a),mid,(z0+porch_z)/2-.062*cos(a)),
               (hypot(high_x-low_x,porch_z-z0),hi-lo,.124),-a,'Y')
    landing.box(((high_x+227.219)/2,-542.832,porch_z-.872),
                (227.219-high_x,5.651,1.744),grey)
    e.asset('Threshold platform',landing,solid=True)
    e.paving(slabs,high_x,227.219,-545.659,-540.011,8,8,[broom]*5+[grey],lambda x,y:porch_z)
    e.paving(slabs,216.914,low_x,lo,hi,3,5,[broom,grey,broom])
    e.paving(slabs,218.107,221.743,-540.719,-535.142,5,7,[broom,grey,broom])
    e.paving(slabs,251.512,265.609,-524.955,-520.263,14,5,[grey,broom])
    e.paving(slabs,261.981,266.509,-532.381,-525.001,6,10,[grey,broom])
    for y in (lo+.074,hi-.074):
        for x,z in ((low_x,z0),(high_x,porch_z)):
            rails.stem((x,y,z-.123),(x,y,z+.935),.027,.027,blue,12)
            rails.stem((x,y,z-.041),(x,y,z+.061),.061,.061,zinc,12)
        for h in (.503,.913):
            rails.stem((low_x,y,z0+h),(high_x,y,porch_z+h),.028,.028,blue,12)
            rails.stem((low_x-.292,y,z0+h),(low_x,y,z0+h),.028,.028,blue,12)
            rails.stem((high_x,y,porch_z+h),(high_x+.296,y,porch_z+h),.028,.028,blue,12)
        e.collider('Sloping handrail',((low_x+high_x)/2,y,z0+.916),(high_x-low_x,.093,1.956))
    for x,y in [(221.347,-545.613),(222.381,-545.616),(223.449,-545.617),(224.453,-545.618)]:
        rails.stem((x,y,porch_z-.083),(x,y,porch_z+1.062),.022,.022,steel,10)
    for h in (.239,.452,.662,.873,1.063):
        r=.026 if h>1. else .011
        rails.stem((221.347,-545.613,porch_z+h),(224.527,-545.618,porch_z+h),r,r,blue,8)
    e.collider('Landing railing',(222.949,-545.618,porch_z+.528),(3.311,.066,1.082))
    e.asset('Washed concrete steps',stairs)
    e.asset('Enamel railings and stainless balusters',rails)
    e.asset('Health Sciences Mall and service approach paving',slabs)
    # A narrow ivy trail recalls the earlier doorway photograph. Limit it
    # to the sides because the later UBC BME photograph shows bare concrete.
    shrubs,leaves,marker=Form(),Form(),Form()
    x,y=219.092,-539.392
    z=e.ground(x,y)
    for d in (-.741,.741):
        marker.box((x,y+d,z+.768),(.107,.108,1.687),steel)
    marker.box((x,y,z+1.163),(.093,1.399,.783),enamel)
    e.text('Biomedical',x-.057,y+.047,z+1.377,1.019,white)
    e.text('Research Centre',x-.057,y,z+1.167,1.223,white)
    e.text('2222 Health Sciences Mall',x-.057,y,z+.899,1.169,white)
    e.collider('West directory',(x,y,z+.779),(.123,1.576,1.653))
    green=[e.paint('Ivy '+str(i),v,.717,0.) for i,v in enumerate([
        (.028,.055,.012),(.037,.093,.022),(.084,.156,.049),(.156,.187,.061),
        (.226,.188,.054),(.361,.067,.027)])]
    for u,v,count in [((220.129,-534.527),(220.168,-527.838),22),
                      ((220.074,-527.142),(222.064,-520.738),17),
                      ((222.626,-521.502),(238.514,-520.148),42),
                      ((224.241,-524.014),(245.857,-524.335),58),
                      ((226.276,-555.316),(245.221,-555.567),49)]:
        for j in range(count):
            t=(j+.5)/count
            x=u[0]+t*(v[0]-u[0])+e.rng.uniform(-.122,.122)
            y=u[1]+t*(v[1]-u[1])+e.rng.uniform(-.124,.124)
            z=e.ground(x,y)
            h=e.rng.uniform(.396,.714)
            shrubs.crown((x,y,z+h*.401),(.416,.456,h*.61),e.rng.choice(green[:2]),e.rng,1)
            for k in range(17):
                theta=e.rng.random()*2*pi
                d=e.rng.uniform(.071,.355)
                p=Vector((x+d*cos(theta),y+d*sin(theta),z+h*(1.079-.507*d)))
                turn=Matrix.Rotation(theta,3,'Z')
                q=e.rng.uniform(.069,.151)
                poly=[p+turn@Vector(b) for b in ((-.081,0.,-.123),(.027,-.037,.019),
                    (q,0.,.028),(.027,.037,.019),(.037,0.,.058))]
                leaves.add(poly,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],
                           e.rng.choices(green,[3,3,4,3,2,1])[0])
    for j in range(14):
        x=221.919
        y=-547.046-e.rng.random()*1.495
        height=e.rng.uniform(1.053,3.191)
        points=[Vector((x,y+.168*sin(j+t*.382),95.007+t*height/15)) for t in range(16)]
        for i,(a,b) in enumerate(zip(points,points[1:])):
            shrubs.stem(a,b,.009,.006,green[0],5)
            h=.144 if i%2 else -.134
            poly=[b+Vector(p) for p in ((0.,0.,0.),(-.042,h*.464,.035),
                 (-.073,h,-.095),(-.027,h*.331,-.069),(-.073,h*.532,-.015))]
            leaves.add(poly,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],e.rng.choice(green))
    for j in range(4):
        x=249.067+j*2.549
        y=-524.322
        z=e.ground(x,y)
        marker.stem((x,y,z-.112),(x,y,z+.949),.072,.072,zinc,12)
        marker.stem((x,y,z+.832),(x,y,z+.898),.074,.074,white,12)
        e.collider('Service bollard',(x,y,z+.461),(.151,.151,.971))
    e.asset('Shrub masses and ivy stems',shrubs)
    e.asset('Ivy and seasonal leaves',leaves)
    e.asset('Service apron posts',marker)
    return e.finish([
        ('BiomedicalFront',217.923,-544.034,(224.681,-542.688,97.722),15.763),
        ('BiomedicalCourt',254.039,-506.839,(246.937,-525.119,98.264),17.813)],
        roof_m=[north_z,core_z,west_z,east_z],peak_m=round(peak,4))

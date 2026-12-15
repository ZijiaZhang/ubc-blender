"""Walter C Koerner Library, Library Garden elevation above the planted sill.

References and remaining estimates in ThunderbirdHomes_KoernerCrown.md.
The source of the end stations is the same UBC edge as Koerner_Glass.
"""
from math import cos, sin, pi, ceil
import json
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group, camera, Grade
import Garden_Materials as gm

MODULE = 'KoernerCrown'
VIEWS = ('KoernerCrownEast','KoernerProfile')
UIDS = ('VBL10154',)
GLASS = 'kc_glass'
ZINC,STEEL,SEAL,GREEN = 'kc_zinc','kc_steel','kc_seal','kc_edge'
SHADE,WHITE,SATIN = 'kc_shade','kc_white','kc_satin'


def palette():
    gm.materials[GLASS] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters[GLASS] = 1.
    for key,label,color,rough,metal in (
        (ZINC,'Weathered zinc',(.281,.299,.301),.396,.577),
        (STEEL,'Upright',(.125,.164,.168),.311,.701),
        (SEAL,'Pressure gasket',(.012,.024,.021),.494,.073),
        (GREEN,'Laminated edge',(.044,.193,.156),.188,.384),
        (SHADE,'Grey underside',(.118,.134,.141),.511,.492),
        (WHITE,'Roof arch',(.711,.714,.659),.274,.402),
        (SATIN,'Satin shoe',(.483,.507,.511),.256,.759)):
        gm.basic(key,color,rough,metal,'Koerner crown | '+label)


class East:
    def __init__(self,scene,frame,col):
        # Retain the survey edge even if the source block has been archived.
        lib = next((o for o in scene.objects if o.name.startswith('BLD_KLIB_')),None)
        inv = frame.matrix_world.inverted()
        if lib is not None:
            local = inv @ lib.matrix_world
            a,b = [local @ lib.data.vertices[k].co for k in (120,121)]
            base = float(lib['grade_m'])
        else:
            path = Path(__file__).resolve().parents[1]/'Build/Phase1/buildings.json'
            rec = next(r for r in json.loads(path.read_text(encoding='utf8')) if r['code']=='KLIB')
            a,b = [inv @ Vector(rec['vertices'][k]) for k in (120,121)]
            base = float(rec['attributes']['grade_m'])
        self.origin = (a+b)*.5
        self.crown = self.origin.z
        self.origin.z = 0.
        self.along = (b-a).normalized()
        self.out = Vector((self.along.y,-self.along.x,0.))
        self.ledge = base+20.
        self.eave = self.ledge+3.3
        self.col,self.frame = col,frame
        self.fins,self.hood,self.zinc,self.glass = Form(),Form(),Form(),Form()

    def p(self,x,y,z):
        return self.origin+self.along*x+self.out*y+Vector((0.,0.,z))

    def member(self,f,a,b,width,height,m):
        p,q = self.p(*a),self.p(*b)
        axis = (q-p).normalized()
        cross = Vector((0.,0.,1.)).cross(axis)
        if cross.length<.000001:
            cross = self.along.copy()
        cross.normalize()
        up = axis.cross(cross).normalized()
        f.box((p+q)*.5,((p-q).length,width,height),m,
              Matrix((axis,cross,up)).transposed())

    def strip(self,f,x,y,z,length,depth,height,m):
        self.member(f,(x-length/2,y,z),(x+length/2,y,z),depth,height,m)

    def rod(self,f,p,q,r,m):
        f.stem(self.p(*p),self.p(*q),r,r,m,10)

    def glass_sheet(self,pts):
        # Clear panel with a distinct front, back and four narrow cut edges.
        p = [self.p(*a) for a in pts]
        n = (p[1]-p[0]).cross(p[2]-p[0]).normalized()*.009
        self.glass.add([a+n for a in p]+[a-n for a in p],
                       [(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)],GLASS)

    def hood_profile(self,x):
        return self.crown+1.04-3.67*(x/8.45)**2

    def hood_frame(self):
        # Two rows of clear panels cantilever from the existing barrel.
        # Three rolled box arches and eleven fore-and-aft rectangular ribs.
        stations = [-8.449+i*1.6898 for i in range(11)]
        depths = (6.054,7.387,8.701)
        def pt(x,y,h=0.):
            return x,y,self.hood_profile(x)+h
        for j,y in enumerate(depths):
            for k in range(40):
                a,b = -8.449+16.898*k/40,-8.449+16.898*(k+1)/40
                self.member(self.hood,pt(a,y),pt(b,y),.149,.211 if j==2 else .164,WHITE)
                self.member(self.hood,pt(a,y,.106),pt(b,y,.106),.087,.026,SATIN)
                if j==2:
                    self.member(self.hood,pt(a,y-.032,-.118),pt(b,y-.032,-.118),.129,.025,SHADE)
        for k,x in enumerate(stations):
            z = self.hood_profile(x)
            self.member(self.hood,(x,5.848,z-.026),(x,8.731,z-.026),.132,.166,WHITE)
            self.member(self.hood,(x,6.097,z+.071),(x,8.673,z+.071),.062,.026,SEAL)
            self.strip(self.hood,x,6.069,z-.141,.184,.264,.081,STEEL)
            if k==len(stations)-1:
                continue
            for ya,yb in zip(depths,depths[1:]):
                # The bay has four subdivisions following the arch.
                for d in range(4):
                    a = x+1.6898*d/4+(.053 if d==0 else .0009)
                    b = x+1.6898*(d+1)/4-(.053 if d==3 else .0009)
                    self.glass_sheet([pt(a,ya+.043,.057),pt(a,yb-.043,.057),
                                      pt(b,yb-.043,.057),pt(b,ya+.043,.057)])
        # Forks pick up the front curve at the two edges of the central
        # section. The existing radial fan and inner glazing remain visible.
        for s in (-1,1):
            node = (s*3.711,5.878,self.eave+.534)
            self.rod(self.hood,(s*3.711,5.812,self.eave-.57),node,.109,WHITE)
            for k in (1,3,4):
                x = s*1.6898*k
                self.rod(self.hood,node,(x,5.976,self.hood_profile(x)-.179),.062,WHITE)
            self.rod(self.hood,(s*3.711,5.729,node[2]),(s*3.711,6.037,node[2]),.163,SATIN)

    def blade(self,x,front):
        # Outrigger tips carry the exposed glass perpendicular to the
        # curtain wall on the upper two tiers. Existing roots stop at .9 m.
        y = front+max(0.,17.-abs(x))**2*.028
        start,tip = y+.821,y+1.953
        for k in range(3):
            z = self.ledge-.183-k*5.10
            self.strip(self.fins,x,(tip+start)*.5,z,.289,tip-start+.172,.143,SATIN)
            self.strip(self.fins,x,(tip+start)*.5,z-.092,.198,tip-start+.141,.054,SHADE)
            self.strip(self.fins,x,tip+.089,z,.307,.038,.155,WHITE)
            for s in (-1,1):
                u = x+s*.103
                self.rod(self.fins,(u,tip+.106,z),(u,tip+.129,z),.026,STEEL)
            if k==2:
                continue
            top,bottom = z-.137,z-4.999
            self.glass_sheet([(x,start,bottom),(x,tip,bottom),(x,tip,top),(x,start,top)])
            for v in (start,tip):
                self.strip(self.fins,x,v,(top+bottom)*.5,.048,.032,top-bottom,GREEN)
            for h in (bottom+.509,top-.537):
                self.strip(self.fins,x,(start+tip)/2,h,.048,tip-start,.044,STEEL)
                for v in (start+.127,tip-.124):
                    self.strip(self.fins,x,v,h,.091,.089,.103,SATIN)
                    self.rod(self.fins,(x-.056,v,h),(x+.056,v,h),.023,STEEL)
            for h in (top-.064,bottom+.067):
                self.strip(self.fins,x,(start+tip)/2,h,.087,tip-start,.098,GREEN)

    def eaves(self,side,end):
        a,b = sorted((side*4.092,side*(end+.095)))
        mid,span = (a+b)/2,b-a
        # Continuous semicircular folded fascia in front of the flat
        # blocking of the earlier model. Segment backs return to the edge.
        mid_z = self.eave-.123
        curve = [(2.665+.318*sin(pi*k/12),mid_z+.318*cos(pi*k/12)) for k in range(13)]
        for (y,z),(v,h) in zip(curve,curve[1:]):
            self.zinc.add([self.p(a,y,z),self.p(a,v,h),self.p(b,v,h),self.p(b,y,z)],
                          [(0,1,2,3)],ZINC)
        for s,x in ((1,b),(-1,a)):
            self.zinc.add([self.p(x,y,z) for y,z in curve],
                          [tuple(range(13)) if s==1 else tuple(reversed(range(13)))],ZINC)
        self.strip(self.zinc,mid,2.511,mid_z-.335,span,.316,.043,SHADE)
        self.strip(self.zinc,mid,2.677,mid_z-.343,span,.052,.073,STEEL)
        self.strip(self.zinc,mid,2.703,mid_z-.353,span,.032,.027,SATIN)
        for k in range(1,10):
            x = a+span*k/10
            for (y,z),(v,h) in zip(curve,curve[1:]):
                self.rod(self.zinc,(x,y,z),(x,v,h),.013,STEEL)
        # The zinc plane rises westward from the rounded eave, tapering at
        # the outer ends. Leave the projecting atrium barrel exposed.
        x0,x1 = side*8.679,side*(end+.039)
        n = ceil(abs(x1-x0)/.399)
        for i in range(n):
            def edge(k,back):
                x = x0+(x1-x0)*(k/n)
                if back:
                    return x-side*min(1.088,abs(x-x0)*.196),-.747,self.eave+1.134
                return x,2.675,self.eave+.241
            p,q,r,s = edge(i,0),edge(i+1,0),edge(i+1,1),edge(i,1)
            self.zinc.add([self.p(*v) for v in (p,q,r,s)],
                          [(0,1,2,3) if side>0 else (3,2,1,0)],ZINC)
            self.member(self.zinc,p,s,.032,.078,SATIN)
            if i==0 or i==n-1:
                u,v = (p,s) if i==0 else (q,r)
                core = (v[0],v[1],self.eave+.143)
                self.zinc.add([self.p(*j) for j in (u,v,core)],[(0,1,2)],SHADE)
                self.member(self.zinc,u,v,.102,.119,ZINC)
        self.member(self.zinc,edge(0,1),edge(n,1),.136,.129,ZINC)
        self.member(self.zinc,edge(0,0),edge(n,0),.084,.069,SATIN)
        # Under the setback the soffit seams align to the original 14 lights.
        for i in range(15):
            x = side*(4.+(end-4.)*i/14)
            self.member(self.zinc,(x,1.557,self.eave-.451),(x,2.631,self.eave-.451),
                        .049,.045,STEEL)
        self.strip(self.zinc,mid,1.681,self.eave-.464,span,.084,.071,SEAL)

    def curtain(self,side,end,front):
        pitch = (end-6.2)/8
        for i in range(5):
            self.blade(side*(6.2+i*pitch*2),front)
        # Gaskets and parapet clips follow the curved curtain-wall grid.
        for i in range(8):
            x = side*(6.2+pitch*(i+.5))
            for row in range(3):
                h = self.ledge-5.10*(row+1)
                for dz in (.593,2.966,4.542):
                    def p(k):
                        t = x+side*pitch*k
                        y = front+.316+max(0.,17.-abs(t))**2*.028
                        return t,y,h+dz
                    self.member(self.fins,p(-.466),p(.466),.037,.032,SEAL)
            for j in range(2):
                u = x+(j-.5)*pitch*.5
                self.strip(self.fins,u,front+.137,self.ledge+.198,.105,.071,.191,STEEL)
                self.strip(self.fins,u,front+.178,self.ledge+.207,.071,.023,.076,SATIN)

    def publish(self):
        for f,title in ((self.hood,'Projected arch and forks'),(self.zinc,'Zinc folds and soffits'),
                        (self.glass,'Hood and projecting glass blades'),
                        (self.fins,'Fin shoes and pressure caps')):
            ob = gm.asset(self.col,'KLIB | '+title,f,0.,(*self.origin.xy,self.ledge))
            ob.parent = self.frame
            ob['uid_source'] = UIDS[0]
            ob['status'] = 'Exterior detail. Pending user testing.'


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene,'607 | Library Garden · Koerner roof and glass fins',MODULE)
    col['sources'] = ('VBL10154, Library Garden Street View CIHM0ogKEICAgIDun_j3Kw, '
                      'UBC Library and Research Commons, Terri Meyer Boake gallery.')
    palette()
    work = East(scene,frame,col)
    work.hood_frame()
    for side,end,front,edge in ((-1,35.54,2.98,30.),(1,30.48,2.85,29.)):
        work.curtain(side,end,front)
        work.eaves(side,edge)
    work.publish()
    # East station follows the reported panorama pin. The oblique favours
    # legibility of the individual outriggers looking along their ends.
    for name,eye,target,lens in (
        (VIEWS[0],(-86.693,-18.682),work.p(0.,5.94,104.631),20.434),
        (VIEWS[1],(-102.997,18.836),work.p(12.332,3.802,104.526),23.615)):
        ground = grade(*(frame.matrix_world @ Vector((*eye,0.))).xy)
        camera(col,name,(*eye,ground+1.642),tuple(target),lens).parent = frame
    bpy.context.view_layer.update()
    return dict(cameras=list(VIEWS),uid=UIDS[0],walks=[],arched_bays=10,
                overhang_rows=2,glass_wings=2,blade_stations=10,meshes=4,
                ledge_m=round(work.ledge,4),crown_m=round(work.hood_profile(0.),4))

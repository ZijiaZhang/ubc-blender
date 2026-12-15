"""Main Mall glass shrouds and north-west entry at Biological Sciences.

Garden geometry follows the retained Mall_Biology stations. Additive only.
See ThunderbirdHomes_BiologyDetail.md for the dated imagery and limits.
"""
from math import cos, pi, sin, tau
from random import Random
import bpy
from mathutils import Vector
from Campus_Access import Grade, camera, group
from Mall_Residence import Wall
from Maquette import Form
import Garden_Materials as gm
import Exterior_Light


MODULE = 'BiologyDetail'
VIEWS = ('BiologyStreet','BiologyScreen')
UIDS = ('VBL10409',)
SHROUDS = (
    ((-50.724,-340.445),(-52.225,-341.379),(-52.206,-342.456),(-50.87,-343.424)),
    ((-50.973,-376.807),(-52.333,-377.907),(-52.316,-378.935),(-50.842,-380.113)),
    ((-50.942,-413.861),(-52.19,-414.545),(-52.174,-415.529),(-50.816,-416.888)))
SILVER,AGG,CHARCOAL,ALU,BLACK = 'bd_steel','bd_agg','bd_slate','bd_alu','bd_gasket'
IVORY,PARTIAL,GLAZE,ETCH,EDGE = 'bd_ivory','bd_warm','bd_glass','bd_silk','bd_edge'
OXIDIZED,WARM,PLATE = 'bd_dull','bd_light','bd_charcoal'


def palette(scene):
    for k,label in ((SILVER,'Biology | Anodized'),(AGG,'Biology | Silicate'),
                    (CHARCOAL,'Garden | Slate'),(ALU,'Garden | Aluminium'),
                    (BLACK,'IBLC | Shadow')):
        gm.materials[k] = bpy.data.materials[label]
        gm.meters[k] = 3.15 if k==AGG else 1.
    for k,label,c,r,m in (
        (IVORY,'Ivory etching',(.616,.581,.492),.24,.14),
        (PARTIAL,'Silver transfer',(.226,.249,.244),.321,.258),
        (GLAZE,'Shroud reflection',(.041,.055,.073),.132,.373),
        (ETCH,'Dot screen',(.681,.732,.738),.318,.136),
        (EDGE,'Edge transfer',(.371,.449,.483),.241,.274),
        (OXIDIZED,'Return panel',(.105,.126,.14),.463,.525),
        (WARM,'Window blade',(.629,.604,.531),.416,.342),
        (PLATE,'Joint cover',(.036,.045,.061),.38,.589)):
        gm.basic(k,c,r,m,'BIOL | '+label)
    bs = gm.materials[IVORY].node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = (.181,.104,.037,1.)
    Exterior_Light.bind(bs.inputs['Emission Strength'],scene)


class Glass:
    def __init__(self):
        self.cast = Form()
        self.sheets = Form()
        self.ink = Form()
        self.dots = Form()
        self.frame = Form()
        self.rng = Random(10409627)

    def petal(self,w,d,t,z,a,b,angle,k):
        # Elliptical and spindle-shaped elements in the screen plane.
        c,s = cos(angle),sin(angle)
        pts = []
        for i in range(8):
            h = tau*i/8.
            u,v = a*cos(h),b*sin(h)
            pts.append(w.p(d,t+c*u-s*v,z+s*u+c*v))
        self.ink.add(pts,[tuple(range(8))],k)

    def arc(self,w,d,t,z,rise,reach,arc,width,k,n=9):
        verts,faces = [],[]
        for i in range(n+1):
            p = i/n
            u = t+reach*p
            v = z+rise*p+4.*arc*p*(1.-p)
            half = width*(.19+.31*sin(pi*p))
            verts.extend([w.p(d,u,v-half),w.p(d,u,v+half)])
            j = i*2
            if i:
                faces.append((j-2,j,j+1,j-1))
        self.ink.add(verts,faces,k)

    def graphic(self,w,index,side):
        # Original botanical and cellular abstractions in a recurring
        # printed field. Warm strokes are driven by Exterior night.
        length = w.w
        r = self.rng
        for j in range(20):
            lo = 90.041+1.162*j
            if index==0:
                for k in range(2):
                    v = lo+.537*k
                    self.arc(w,.539+.004*k,.053*length,v,.196,.896*length,
                             .196 if k^side else -.116,.081,IVORY)
                    t = length*(.326 if k^side else .673)
                    phase = .55 if k^side else -.55
                    self.petal(w,.532,t,v+.288,.318,.129,phase+pi/2,PARTIAL)
                    self.petal(w,.537,t,v+.277,.257,.062,phase+pi/2,IVORY)
                self.arc(w,.534,.098*length,lo+.208,.749,.793*length,-.181,.046,PARTIAL)
            elif index==1:
                for k in range(3):
                    u = length*(.226+.277*k)
                    v = lo+.345+.476*((j+k+side)%2)
                    self.petal(w,.532,u,v,.174,.233,.692,IVORY)
                    self.petal(w,.535,u,v,.125,.18,.692,GLAZE)
                    self.petal(w,.538,u+.037,v,.063,.095,.692,PARTIAL)
                    self.arc(w,.543,u-.125,v-.044,.03,.249,.074,.041,IVORY,5)
                self.arc(w,.539,.081*length,lo+.083,.913,.835*length,.215,.044,IVORY)
            else:
                for k in range(3):
                    u = length*(.233+.265*k)
                    v = lo+.191+.279*k
                    self.petal(w,.532,u,v,.254,.118,.416,PARTIAL)
                    self.petal(w,.536,u,v,.191,.064,.412,IVORY)
                    self.arc(w,.538+.002*k,.069*length,v+.013,-.135,.852*length,
                             .146,.068,IVORY,7)
            # Broken, light-catching flecks concentrated about the stems.
            for k in range(14):
                p = r.uniform(.067,.931)
                v = lo+.167+.798*p+r.uniform(-.103,.128)
                self.petal(w,.552+k*.00052,length*p,v,r.uniform(.011,.032),
                           r.uniform(.012,.046),r.uniform(-1.,1.),r.choice((IVORY,PARTIAL)))

    def buttress(self,index,points):
        a,b,c,d = points
        # Two glazed returns, separated by a pale vertical concrete nose.
        front = Wall(b,c)
        z0,z1 = 89.812,113.69
        h = z1-z0
        mid = (z0+z1)*.5
        front.box(self.cast,.524,front.w*.5,101.112,.211,front.w-.048,25.187,AGG)
        front.box(self.cast,.637,front.w*.5,101.097,.017,.015,25.17,OXIDIZED)
        for u in (.081,front.w-.081):
            front.box(self.cast,.635,u,101.12,.018,.027,25.126,SILVER)
        for side,w in enumerate((Wall(a,b),Wall(c,d))):
            L = w.w
            w.box(self.sheets,.479,L*.5,mid,.042,L-.012,h,PLATE)
            for u in (.019,L-.019):
                w.box(self.sheets,.506,u,mid,.044,.028,h,OXIDIZED)
            for k in range(8):
                z = z0+(k+.5)*h/8.
                w.box(self.sheets,.511,L*.5,z,.018,L-.063,h/8.-.014,GLAZE)
                for u in (.076,L-.076):
                    for sig in (-1,1):
                        v = z+sig*(h/16.-.124)
                        w.rod(self.frame,.523,u,v,.565,u,v,.031,SILVER,8)
                        w.rod(self.frame,.564,u,v,.572,u,v,.013,PLATE,6)
            for z in (z0,z1):
                w.box(self.sheets,.522,L*.5,z,.051,L-.034,.027,ALU)
            self.graphic(w,index,side)

    def bubble(self,w,u,z,radius,gap,k):
        # The unprinted opening is real negative space. The retained panel
        # is visible through it, even in the denser part of the mask.
        outer,inner = [],[]
        for j in range(8):
            a = tau*(j+.5)/8.
            x,y = cos(a),sin(a)
            outer.append(w.p(1.857,u+x*radius,z+y*radius))
            inner.append(w.p(1.857,u+x*gap,z+y*gap))
        faces = [(j,(j+1)%8,8+(j+1)%8,8+j) for j in range(8)]
        self.dots.add(outer+inner,faces,k)

    def bridge(self,w,west):
        a,b = (-1.836,w.w+.132) if west else (-.132,w.w+1.836)
        step = (b-a)/14.
        r = self.rng
        for j in range(14):
            c = a+(j+.5)*step
            has_fin = (west and j>=7) or (not west and j<7)
            # Open cells thin out at the edge of each transfer. A small
            # phase shift avoids a repeated stamp across panel junctions.
            cell = (step-.088)/6.
            for bottom in (True,False):
                for row in range(13 if bottom and west else 8):
                    sign = 1. if bottom else -1.
                    z = (97.735 if bottom else 110.407)+sign*row*cell
                    offset = .065*sin(1.1*j+.36*row)
                    for col in range(6-row%2):
                        u = c+(col-2.5+.5*(row%2)+offset)*cell
                        radius = cell*r.uniform(.442,.499)
                        fraction = (.419+(.032 if bottom else .055)*row+r.uniform(-.131,.134)
                                    +.042*sin(u*1.28+z*.67))
                        if row>=7 and fraction>.865:
                            continue
                        self.bubble(w,u,z,radius,radius*min(.922,fraction),
                                    ETCH if row<(9 if bottom else 5) else EDGE)
            # A segmented lip on the silver fins and the thin dark gasket
            # underneath bring out the projection against the bright mask.
            if has_fin:
                for lo,hi in ((97.864,101.934),(101.934,106.204),(106.204,110.517)):
                    w.box(self.frame,2.401,c,(lo+hi)*.5,.031,.083,hi-lo-.035,ALU)
                    for s in (-1,1):
                        w.box(self.frame,2.332,c+s*.034,(lo+hi)*.5,
                              .089,.012,hi-lo-.044,WARM)
                for h in (97.918,101.934,106.204,110.433):
                    w.box(self.frame,2.074,c,h,.449,.141,.093,OXIDIZED)
                    w.rod(self.frame,2.289,c-.096,h,2.289,c+.096,h,.026,ALU,8)
            for z in (97.636,110.514):
                w.box(self.frame,1.953,c,z,.289,step-.013,.071,SILVER)
                w.box(self.frame,2.113,c,z,.052,step-.012,.037,ALU)
            # Return panel slopes inward from soffit to screen. Tuck the
            # two meeting panels behind the corner's bisecting line.
            left,right = c-.5*step+.009,c+.5*step-.009
            if (west and j>0) or (not west and j<13):
                self.frame.add([w.p(3.186,left,96.447),w.p(3.186,right,96.447),
                                w.p(2.046,right,97.594),w.p(2.046,left,97.594)],
                               [(0,1,2,3)],PLATE)
                w.rod(self.frame,3.191,left,96.455,2.052,left,97.602,.012,OXIDIZED,6)
            else:
                # Split the mitre at the top corner of the original
                # two projecting cheeks. Move only the new soffit skin.
                toe = Vector((-49.144,-308.973,96.447))
                head = Vector((-48.004,-310.122,97.594))
                far = right if west else left
                p,q = w.p(3.186,far,96.447),w.p(2.046,far,97.594)
                edge = [toe,p,q,head] if west else [p,toe,head,q]
                self.frame.add(edge,[(0,1,2),(0,2,3)],PLATE)
                if west:
                    self.frame.stem(toe,head,.027,.027,SILVER,8)
                    self.frame.box((-48.478,-309.648,96.351),
                                   (1.34,1.36,.116),OXIDIZED)
                    self.frame.box((-49.14,-309.657,96.384),(.063,1.41,.142),PLATE)
                    self.frame.box((-48.478,-308.967,96.384),(1.38,.064,.142),PLATE)
            w.box(self.frame,3.194,c,96.293,.034,step-.016,.038,SILVER)
            w.box(self.frame,2.683,c,110.938,.026,step-.019,.09,OXIDIZED)
        # End panel lines remain clear of the central meeting corner.
        end = b if west else a
        for j in range(10):
            w.box(self.frame,1.918,end,98.173+j*1.266,.054,.162,1.248,OXIDIZED)
        # Diagonal members visible through the clear middle strip are
        # suggested by soft reflections one plane behind the cellular band.
        for i in range(3):
            u = a+step*(1.+i) if west else b-step*(2.+i)
            z = 99.911+1.391*i if west else 102.693-1.391*i
            w.rod(self.sheets,1.843,u+.024,z,1.843,u+step-.024,
                  z+(1.391 if west else -1.391),.043,EDGE,8)

    def west_bays(self):
        pairs = (((-50.849,-329.471),SHROUDS[0][0]),
                 (SHROUDS[0][-1],SHROUDS[1][0]),
                 (SHROUDS[1][-1],SHROUDS[2][0]),
                 (SHROUDS[2][-1],(-50.854,-427.201)))
        for a,b in pairs:
            w = Wall(a,b)
            count = round(w.w/3.594)
            pitch = w.w/count
            for i in range(count-1):
                u = (i+1)*pitch
                w.box(self.cast,.611,u,99.19,.147,.146,18.922,WARM)
                w.box(self.cast,.693,u,99.19,.028,.151,18.891,AGG)
                for s in (-1,1):
                    t = u+s*.297
                    for z in (91.171,95.884,100.597,105.31):
                        w.box(self.frame,.409,t,z,.053,.466,.028,WARM)
                    # Bright central star and dark rosette confined to
                    # existing spandrels below the clear lights.
                    for row in range(4):
                        z = 90.447+4.713*row
                        self.petal(w,.367,t,z,.187,.182,0.,GLAZE)
                        for j in range(5):
                            ang = tau*j/5.+pi*.5
                            self.petal(w,.376+.0005*j,t+.086*cos(ang),z+.086*sin(ang),
                                       .097,.028,ang,PARTIAL if row%2 else ETCH)
                        self.petal(w,.384,t,z,.036,.036,0.,WARM)

    def number(self,col):
        # Black digits on the outermost north-facing concrete support.
        w = Wall((-29.384,-312.266),(-45.957,-312.176))
        cv = bpy.data.curves.new('Biology pier number','FONT')
        cv.body = '6270'
        cv.align_x = 'CENTER'
        cv.align_y = 'CENTER'
        cv.size = .229
        cv.extrude = .0041
        cv.resolution_u = 4
        ob = bpy.data.objects.new('Biology address layout',cv)
        col.objects.link(ob)
        try:
            obj = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            mesh = obj.to_mesh()
            try:
                pts = [w.p(2.722+v.co.z,3.743+v.co.x,94.376+v.co.y)
                       for v in mesh.vertices]
                self.frame.add(pts,[tuple(f.vertices) for f in mesh.polygons
                                    if f.area>1.e-10],BLACK)
            finally:
                obj.to_mesh_clear()
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(cv)

    def publish(self,col,frame):
        for f,title in ((self.cast,'Pale noses and window blades'),
                        (self.sheets,'Glazed shrouds'),(self.ink,'Botanical glass print'),
                        (self.dots,'Cellular corner masks'),(self.frame,'Shroud and entry fittings')):
            ob = gm.asset(col,'BIOL | '+title,f,0.,(-48.061,-348.287,99.56))
            ob.parent = frame
            ob['uid_source'] = UIDS[0]
            ob['status'] = 'Exterior finish. Pending user testing.'


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene,'627 | Biological Sciences · illuminated glass and entry screens',MODULE)
    col['sources'] = ('VBL10409, UBC Facilities, Acton Ostry, HDR, The Ubyssey, '
                      'July 2019 and June 2022 Street View.')
    palette(scene)
    work = Glass()
    for index,points in enumerate(SHROUDS):
        work.buttress(index,points)
    work.west_bays()
    work.bridge(Wall((-45.957,-312.176),(-45.958,-329.482)),True)
    work.bridge(Wall((-29.384,-312.266),(-45.957,-312.176)),False)
    work.number(col)
    work.publish(col,frame)
    for name,eye,aim,lens in (
        (VIEWS[0],(-76.938,-348.581),(-52.134,-342.199,99.871),22.045),
        (VIEWS[1],(-67.219,-319.191),(-47.522,-319.026,99.836),23.465)):
        ground = grade(*(frame.matrix_world @ Vector((*eye,0.))).xy)
        camera(col,name,(*eye,ground+1.642),aim,lens).parent = frame
    bpy.context.view_layer.update()
    return dict(cameras=list(VIEWS),uid=UIDS[0],walks=[],angled_returns=6,
                laminated_sheets=48,entry_bays=28,meshes=5)

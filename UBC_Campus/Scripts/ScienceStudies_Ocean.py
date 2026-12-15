"""Earth and Ocean Sciences, 6339 Stores Road. Exterior work in Garden metres.

VBL10001 combines the Geological Sciences Centre, its south office addition
and a link. Preserve the surveyed outline but split their roof elevations.
See Documentation/Research/ScienceStudies_Ocean.md. Archive BLD_EOS_* and
EOS | Campus envelope when adding this collection to a campus assembly.
"""
from math import atan2, cos, hypot, pi, sin
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
import Garden_Materials as gm


UID = 'VBL10001'
MODULE = 'OceanMall'
VIEWS = ('OceanFront','OceanSouth')
SCANS = {
    **ESB_SCANS,
    'EOS | Chalk white': ('Architecture/concrete_wall_007_base.jpg',[2.078,2.031,1.89]),
    'EOS | Mineral grey': ('Architecture/concrete_wall_007_base.jpg',[1.123,1.114,1.097]),
    'EOS | Wet aggregate': ('Architecture/concrete_wall_007_base.jpg',[.522,.523,.491]),
    'EOS | Drip edge': ('Architecture/concrete_wall_007_base.jpg',[.811,.784,.749]),
}
RING = (
    (-150.435,-514.878),(-150.442,-501.052),(-148.974,-499.780),(-147.388,-499.770),
    (-147.383,-494.636),(-150.454,-494.630),(-150.444,-481.480),(-196.594,-481.582),
    (-196.586,-487.902),(-200.330,-487.894),(-200.339,-493.002),(-209.384,-492.984),
    (-209.378,-506.694),(-200.309,-506.703),(-200.296,-530.265),(-196.435,-530.283),
    (-196.434,-536.831),(-186.556,-536.813),(-186.561,-539.979),(-181.050,-539.951),
    (-181.064,-550.613),(-196.679,-550.678),(-196.646,-568.864),(-174.145,-568.887),
    (-174.143,-550.469),(-178.209,-550.461),(-178.211,-536.567),(-165.589,-536.610),
    (-165.592,-521.134),(-162.922,-518.410),(-162.916,-514.878))


class Face:
    """Local outward distance and along-wall station on a CCW edge."""
    def __init__(self,a,b):
        self.origin = Vector((*a,0.))
        self.length = hypot(b[0]-a[0],b[1]-a[1])
        self.angle = atan2(a[0]-b[0],b[1]-a[1])
        self.R = Matrix.Rotation(self.angle,3,'Z')

    def pt(self,u,d,z):
        return self.origin+self.R@Vector((d,u,z))

    def box(self,f,u,d,z,w,t,h,k):
        assert min(w,t,h)>0
        f.box(self.pt(u,d,z),(t,w,h),k,self.R)

    def post(self,f,u,d,bottom,top,radius,k,segments=12):
        f.stem(self.pt(u,d,bottom),self.pt(u,d,top),radius,radius,k,segments)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    survey = next(o for o in scene.objects if o.name.startswith('BLD_EOS_'))
    assert survey['uid'] == UID and abs(scene.unit_settings.scale_length-1.) < 1e-6
    local = world.inverted() @ survey.matrix_world
    crown = [local @ v.co for v in survey.data.vertices if (local @ v.co).z > 110.]
    assert len(crown) == len(RING)
    ring = [min(crown,key=lambda p:hypot(p.x-x,p.y-y)) for x,y in RING]
    error = max(hypot(p.x-x,p.y-y) for p,(x,y) in zip(ring,RING))
    assert error < .002 and abs(ring[0].z-113.8944)<.003, error
    xy = [tuple(p.xy) for p in ring]
    col = group(scene,'96 | Stores Road · Earth and Ocean Sciences',MODULE)
    col['source_uid'] = UID
    col['sources'] = 'UBC EOS Main 10186 + South 10188, PME 10275, ESB south, Fairview Commons, NRCan DSM'
    rng = random.Random(10001)
    stats = dict(uid=UID,views=VIEWS,gis_error_m=round(error,5),panes=0,doors={},pavers=0)

    def hit(x,y):
        return tin.hit(*(world@Vector((x,y,0))).xy)

    def ground(x,y):
        return hit(x,y)[0]

    def asset(name,f,edge=0.,solid=False):
        o = gm.asset(col,'EOS | '+name,f,edge,np.mean(f.v,axis=0))
        o.parent = frame
        if edge:
            o.modifiers[0].segments=2
        if solid:
            o['collider']='mesh'
        return o

    def box_collider(name,center,size,rot=0.,axis='Z'):
        o = bpy.data.objects.new('EOS | '+name,None)
        col.objects.link(o)
        o.parent = frame
        o.location = center
        o.rotation_euler = Matrix.Rotation(rot,3,axis).to_euler()
        o.empty_display_size = .028
        o['collider'] = 'box'
        o['size_m'] = list(size)

    def use(label,meters=1.):
        key = 'eos_'+label
        gm.materials[key] = bpy.data.materials[label]
        gm.meters[key] = meters
        return key

    def concrete(name):
        label = 'EOS | '+name
        m = bpy.data.materials['Garden | Coping'].copy()
        m.name = label
        tint = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        tint.inputs[2].default_value = (*SCANS[label][1],1.)
        return use(label,3.87)

    def paint(name,color,rough=.428,metal=.218):
        key='eos_'+name
        gm.basic(key,color,rough,metal,'EOS | '+name)
        return key

    chalk,grey,wet,drip = [concrete(k) for k in ('Chalk white','Mineral grey','Wet aggregate','Drip edge')]
    pearl = use('Earth | Pearl',2.91)
    walk = use('Earth | Broom finish',3.33)
    glulam = use('Earth | Glulam',2.54)
    honey = use('Earth | Honey',2.54)
    wood = use('Earth | Rain wash',2.54)
    zinc = use('Garden | Pewter')
    alu = use('Garden | Aluminium')
    white = use('IBLC | Porcelain')
    opal = use('Barber | Opal')
    dark = use('Garden | Slate')
    rubber = use('Street | Black gasket')
    gap = use('IBLC | Shadow')
    soil = use('Garden | Earth',1.163)
    panes = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    bronze = paint('Dark bronze frames',(.043,.057,.064),.319,.557)
    blue = paint('Pale blue ducts',(.156,.407,.586))
    orange = paint('Ochre ducts',(.817,.317,.033),.415,.316)
    oxide = paint('Oxide red',(.514,.053,.028))
    mint = paint('Sea green spandrel',(.026,.084,.073),.199,.418)
    enamel = paint('Museum sign',(.006,.032,.122),.356)

    # The 2 m DSM resolves distinct upper plateaus over the main building,
    # office wing, link and loading apron. Retain the high datum on a flue.
    shell,flash,topwork,screen = Form(),Form(),Form(),Form()
    peak = ring[0].z
    def extrude(points,lo,hi,finish):
        n = len(points)
        assert sum(x*q-y*p for (x,y),(p,q) in zip(points,points[1:]+points[:1]))>0
        shell.add([(x,y,z) for z in (lo,hi) for x,y in points],
                  [(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],finish)
        shell.add([(x,y,hi) for x,y in points],[tuple(range(n))],drip)
        shell.add([(x,y,lo) for x,y in points],[tuple(reversed(range(n)))],wet)
        for a,b in zip(points,points[1:]+points[:1]):
            wall = Face(a,b)
            w = wall.length
            wall.box(flash,w/2,.034,hi+.058,w+.04,.273,.135,zinc)
            wall.box(flash,w/2,.116,hi-.066,w+.027,.133,.103,drip)

    # Door 492 and the south office entry 377 are inset from the eaves.
    main = xy[:11]+xy[13:20]+[(-181.059,-536.563)]+xy[26:29]+[
        (-164.19,-519.706),(-164.19,-516.265),(-162.918,-516.265),xy[30]]
    south = xy[20:23]+[(-191.525,-568.869),(-191.525,-567.903),
                       (-189.179,-567.903),(-189.179,-568.870)]+xy[23:26]
    bridge = [xy[19],xy[20],xy[25],xy[26],(-181.059,-536.563)]
    extrude(main,87.12,106.66,grey)
    extrude(south,88.26,103.162,grey)
    extrude(bridge,89.14,101.132,dark)
    extrude(xy[10:14],87.87,90.15,wet)
    mass = asset('Surveyed main wing, recessed entries, link, south office and dock',shell,solid=True)
    mass['replaces_uid'] = UID
    asset('Sheet metal edge profiles',flash)
    for x,y,w,d,h in [(-179.893,-504.007,7.491,9.205,110.951),
                      (-181.918,-487.209,4.371,5.325,110.456),
                      (-187.617,-558.519,4.281,7.218,104.281)]:
        base=103.16 if y<-550 else 106.66
        topwork.box((x,y,(base+h)/2),(w,d,h-base),grey)
        topwork.box((x,y,h+.023),(w+.126,d+.126,.116),zinc)
        for sign in (-1,1):
            screen.box((x,y+sign*d/2,h-.726),(w-.462,.059,1.188),rubber)
            for j in range(11):
                screen.box((x,y+sign*(d/2+.046),h-1.253+j*.109),(w-.491,.137,.046),zinc)
    asset('Measured roof step estimates',topwork)
    asset('Plant screen and louvres',screen)

    # Painted cylindrical risers distinguish the 1971 laboratory from the
    # 1974 office block. Diameters, clamp levels and terminations are estimates.
    ducts,clips = Form(),Form()
    def riser(x,y,r,base,top,color):
        ducts.stem((x,y,base),(x,y,top-.172),r,r,color,32)
        ducts.stem((x,y,top-.172),(x,y,top-.041),r+.033,r+.033,zinc,32)
        ducts.stem((x,y,top-.041),(x,y,top),r*.95,r*.95,gap,32)
        for j in range(1,1+int((top-base-.61)/2.832)):
            z = base+j*2.832
            clips.stem((x,y,z),(x,y,z+.056),r+.013,r+.013,color if j%2 else zinc,24)
        box_collider('Riser',(x,y,(base+top)/2),(r*1.87,r*1.87,top-base))
    for i,x in enumerate((-195.34,-192.606,-189.879,-187.164,-184.446,-177.811,-175.087)):
        riser(x,-481.009,.415,89.133,peak-[1.18,1.18,.32,.32,0.,1.19,1.19][i],oxide if i==4 else blue)
        for z in (94.12,98.25,102.446,106.263):
            clips.box((x,-481.372,z),(.276,.61,.22),zinc)
    for x,y in [(-183.918,-569.501),(-181.84,-569.5),(-197.271,-560.917),(-197.274,-558.786)]:
        riser(x,y,.52,89.719,104.696,orange)
        ox,oy = (.78,0.) if x<-196 else (0.,.78)
        for z in (93.487,97.337,100.621,103.933):
            clips.box((x+ox/2,y+oy/2,z),(.18+ox,.18+oy,.217),zinc)
        ducts.stem((x,y,104.06),(x+2*ox,y+2*oy,104.06),.331,.331,zinc,18)
    asset('Blue, red and ochre risers',ducts)
    asset('Galvanized bands and riser shoes',clips)

    panels,returns,lights,frames,vent = Form(),Form(),Form(),Form(),Form()
    def pane(wall,u,d,z,w,h,k):
        wall.box(lights,u,d,z,w,.065,h,k)
        stats['panes']+=1

    # North and west are largely blank. On the museum frontage, alternate
    # full-height groups with off-white precast plates rather than ribbon glass.
    for i in [0,3,5,6,7,9,13,15,16,18,26,27,30]:
        wall=Face(xy[i],xy[(i+1)%len(xy)])
        w=wall.length
        n=max(2,round(w/1.428))
        pitch=w/n
        for level in range(4):
            z0=89.762+level*4.224
            z1=z0+4.224
            wall.box(returns,w/2,.083,z0+.056,w+.024,.191,.213,bronze)
            wall.box(returns,w/2,.172,z0+.171,w+.002,.097,.044,zinc)
            for j in range(n):
                u=(j+.5)*pitch
                show=False
                if i in (0,5,27,26,30):
                    show=(j+(0,2,5,1)[level])%11 in (2,3,4,5)
                    if i==27:
                        show=(level==3 and 2<=j<=6) or (level==2 and (j<2 or j>=n-2)) or level==1 and j>=n-4
                    if i==30 and level==1: show=j in (3,4,5)
                elif i in (6,13):
                    show=j in (3,n//2,n-4) and level>0
                elif i in (7,15,16):
                    show=j==1 and level>0
                if show:
                    pane(wall,u,.061,z0+2.14,pitch-.067,3.922,panes[(level+j//4)%4])
                    for d in (-.5,0.,.5):
                        wall.box(frames,u+d*pitch,.119,z0+2.142,.047,.122,3.978,bronze)
                    if (level+j)%3==0:
                        wall.box(frames,u,.115,z0+3.55,pitch,.105,.061,zinc)
                else:
                    k=rng.choice([chalk,chalk,chalk,pearl]) if level else grey
                    wall.box(panels,u,.076,z0+2.148,pitch-.016,.153,3.925,k)
                    wall.box(returns,u,.085,z0+.24,pitch-.019,.159,.105,drip if not level else pearl)
                    if i in (6,13) and (j*7+level)%17==3:
                        wall.box(vent,u,.163,z0+3.251,pitch-.347,.042,.91,dark)
                        for a in range(8):
                            wall.box(vent,u,.226,z0+2.866+a*.104,pitch-.383,.096,.036,zinc)
        wall.box(returns,w/2,.121,106.558,w+.09,.154,.217,bronze)
    asset('Chalk white precast cladding',panels)
    asset('Floor bands and drip lines',returns)
    asset('Mechanical wall grilles',vent)

    # South office has broad green ribbons, closely spaced mullions and
    # irregular opening lights. The lowest tier disappears into sloping grade.
    for i in (20,21,22,23,24):
        wall=Face(xy[i],xy[i+1])
        w=wall.length
        n=max(2,round(w/1.379))
        pitch=w/n
        for level in range(4):
            base=89.975+level*3.29
            for j in range(n):
                u=(j+.5)*pitch
                if i==22 and level<2 and abs(wall.pt(u,0.,0.).x+190.378)<1.655:
                    continue
                pane(wall,u,.086,base+1.974,pitch-.05,2.326,panes[(j//4+level)%4])
                wall.box(frames,u,.072,base+.395,pitch-.037,.136,.754,mint)
                wall.box(frames,u-pitch*.5,.159,base+1.639,.057,.167,3.302,bronze)
                wall.box(frames,u,.15,base+.813,pitch,.189,.085,alu)
                wall.box(frames,u,.155,base+3.215,pitch,.213,.152,zinc)
                if (j+level*3)%5 in (0,3):
                    wall.box(frames,u,.168,base+1.429,pitch-.069,.111,.092,bronze)
                    wall.box(frames,u,.199,base+.901,pitch-.14,.106,.051,zinc)
    for i in (19,25):
        wall=Face(xy[i],xy[i+1])
        w=wall.length
        for j in range(9):
            u=(j+.5)*w/9
            for level in range(3):
                z=92.476+level*3.35
                pane(wall,u,.045,z,w/9-.063,2.912,panes[level])
                wall.box(frames,u,.073,z-1.616,w/9,.148,.402,bronze)
            wall.box(frames,u-w/18,.118,95.866,.069,.119,10.467,bronze)
    asset('Lab slots and south office ribbon glazing',lights)
    asset('Dark reveals, transoms and operable sashes',frames)

    # Datum changes at the loading side and in front of the museum. Measure
    # each sill against the evaluated campus terrain rather than a floor count.
    doors,hardware,sill,signs = Form(),Form(),Form(),Form()
    def letters(text,x,y,z,span,angle=0.):
        font=bpy.data.curves.new('EOS temporary','FONT')
        font.body=text
        font.align_x=font.align_y='CENTER'
        font.resolution_u=3
        font.extrude=.018
        obj=bpy.data.objects.new(font.name,font)
        col.objects.link(obj)
        try:
            mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(font)
        factor=span/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        vertices=[(v.co.z*factor,v.co.x*factor,v.co.y*factor) for v in mesh.vertices]
        mesh.calc_loop_triangles()
        faces=[tuple(t.vertices) for t in mesh.loop_triangles if t.area>1e-10]
        mesh.clear_geometry()
        mesh.from_pydata(vertices,[],faces)
        mesh.update()
        mesh.materials.append(gm.materials[white])
        mesh.name='EOS | '+text
        obj=bpy.data.objects.new(mesh.name,mesh)
        col.objects.link(obj)
        obj.location=(x,y,z)
        obj.parent=frame
        obj.rotation_euler.z=angle

    def door(ref,x,y,angle,count=1,public=False):
        wall=Face((x,y),(x-sin(angle),y+cos(angle)))
        z=ground(x,y)+.027
        if ref=='377':
            z=ground(x,-569.05)+.112
        width=count*1.091
        wall.box(doors,0,-.028,z+1.244,width+.183,.186,2.524,bronze)
        wall.box(sill,0,.028,z+.002,width+.216,.327,.041,alu)
        for i in range(count):
            u=(i-(count-1)*.5)*1.091
            wall.box(doors,u,.077,z+1.223,1.034,.052,2.353,
                     panes[(i+2)%5] if public else grey)
            for d in (-.512,.512):
                wall.box(hardware,u+d,.107,z+1.228,.069,.095,2.392,alu)
            for h,l in ((.112,.207),(2.346,.107)):
                wall.box(hardware,u,.097,z+h,.964,.104,l,zinc if not public else alu)
            if public:
                wall.box(hardware,u,.093,z+.965,.974,.099,.082,alu)
                wall.box(hardware,u,.137,z+1.532,.124,.015,.124,enamel)
            handle=u+(.413 if i==0 else -.413)
            wall.post(hardware,handle,.261,z+.827,z+1.314,.022,alu)
            for h in (.851,1.286):
                hardware.stem(wall.pt(handle,.114,z+h),wall.pt(handle,.261,z+h),.017,.017,alu)
        wall.box(doors,0,.092,z+2.468,width+.181,.221,.144,alu)
        if public:
            wall.box(hardware,-width*.5-.213,.126,z+1.043,.141,.133,.247,bronze)
            wall.box(hardware,-width*.5-.213,.199,z+1.062,.095,.019,.121,opal)
        box_collider('Door '+ref,wall.pt(0,.032,z+1.241),(.194,width+.153,2.482),angle)
        stats['doors'][ref]=[x,y,round(z,4)]
        return z

    entrance=door('492',-164.0837,-517.7832,0.,public=True)
    for y,w in [(-518.918,1.027),(-516.702,.946)]:
        doors.box((-164.094,y,entrance+1.199),(.113,w,2.446),panes[1])
        doors.box((-164.026,y,entrance+.094),(.098,w,.178),zinc)
    doors.box((-164.09,-517.96,entrance+3.641),(.124,3.482,2.19),panes[3])
    for y in (-519.655,-518.38,-517.21,-516.276):
        hardware.box((-164.024,y,entrance+2.385),(.15,.094,4.773),alu)
    signs.box((-163.858,-517.949,entrance+2.916),(.122,3.177,.482),enamel)
    letters('Pacific Museum of Earth',-163.785,-517.949,entrance+2.912,2.826)
    signs.box((-163.794,-519.158,entrance+1.85),(.087,.731,.528),bronze)
    letters('6339',-163.744,-519.157,entrance+1.945,.496)
    letters('STORES ROAD',-163.744,-519.157,entrance+1.74,.551)
    south_z=door('377',-190.378,-567.975,-pi/2,public=True)
    for x in (-191.235,-189.535):
        doors.box((x,-568.,south_z+1.426),(.542,.118,2.836),panes[2])
    signs.box((-190.346,-568.168,south_z+2.746),(2.177,.083,.321),enamel)
    letters('EOS South',-190.346,-568.216,south_z+2.742,1.417,-pi/2)
    doors.box((-190.353,-568.487,south_z+3.496),(2.337,1.096,.228),zinc)
    doors.box((-190.339,-568.346,south_z+4.032),(2.366,.886,1.083),grey)
    # 1058 lies deep inside the narrow link. The other two records, 1059
    # and 1060, straddle its east face and share one exterior door group.
    for ref,x,y,a in [('116',-150.242,-501.434,0.),('118',-148.414,-499.923,-pi/2),
                      ('300',-185.86,-540.143,-pi/2),('965',-157.222,-515.052,-pi/2),
                      ('970',-181.038,-481.342,pi/2),('971',-196.782,-483.765,pi),
                      ('974',-196.782,-486.783,pi),('1056',-199.574,-487.839,pi/2),
                      ('1057',-198.63,-530.338,-pi/2),('1059-1060',-178.039,-541.812,0.),
                      ('1061',-178.039,-548.237,0.)]:
        door(ref,x,y,a,count=2 if ref=='1059-1060' else 1)
    asset('Museum, office and service doors',doors)
    asset('Stainless pulls and power-assist plates',hardware,.002)
    asset('Metal threshold extrusions',sill)
    asset('Museum and south office sign panels',signs)

    # Continuation of the v014 east colonnade around the south end of ESB.
    # The roof crosses the plaza to the museum, observed in the Fairview
    # Commons views and independently visible as a 99.3 m band in the DSM.
    canopy,columns,lining,fittings = Form(),Form(),Form(),Form()
    awning = Form()
    block_west=-165.491
    block_east=-106.521
    canopy.box(((block_west+block_east)/2,-522.167,99.251),
               (block_east-block_west,5.328,.322),dark)
    canopy.box((-150.664,-517.171,99.253),(24.664,4.674,.326),dark)
    for y in (-524.811,-519.518):
        canopy.box((-136.015,y,99.238),(59.048,.121,.404),zinc)
        canopy.box((-136.015,y-.067,99.391),(59.096,.055,.121),alu)
    for j in range(139):
        x=block_west+(j+.5)*(block_east-block_west)/139
        lining.box((x,-522.154,99.049),(.416,5.261,.087),rng.choice([honey,glulam,glulam]))
    for j in range(58):
        lining.box((-162.99+(j+.5)*.425,-517.166,99.054),(.418,4.62,.082),glulam)
    for x in (-161.447,-155.342,-149.271,-143.175,-137.085,-130.994,-124.907,-118.829,-112.734,-108.205):
        y=-520.388
        z=ground(x,y)
        columns.box((x,y,(z+98.987)/2),(.392,.478,98.987-z),glulam)
        columns.box((x,y,z+.14),(.441,.493,.313),wood)
        columns.box((x,y,z+.029),(.51,.544,.088),zinc)
        columns.box((x,-522.154,98.874),(.192,5.321,.298),honey)
        fittings.box((x,y,98.612),(.443,.521,.347),zinc)
        for dz in (.197,5.007):
            for dx in (-.134,.134):
                fittings.stem((x+dx,y-.248,z+dz),(x+dx,y-.274,z+dz),.024,.024,alu,8)
        for d in (1.21,3.93):
            if x+d>block_east: continue
            fittings.stem((x+d,-521.653,98.992),(x+d,-521.653,99.017),.151,.151,zinc,16)
            fittings.stem((x+d,-521.653,98.979),(x+d,-521.653,98.998),.106,.106,opal,16)
        box_collider('Glulam pier',(x,y,(z+99.)/2),(.434,.502,99.-z))
    # ESB south wall, documented in FCOM06. Upper glass and horizontal
    # solar fins follow the retained survey roof and v014 material family.
    esb=next(o for o in scene.objects if o.name.startswith('BLD_ESB_'))
    assert esb['uid']=='VBL10072'
    esb_h=max((esb.matrix_world@v.co).z for v in esb.data.vertices)
    wall=Face((-138.312,-519.489),(-110.275,-519.479))
    span=wall.length
    esb_glass,blades = Form(),Form()
    for i in range(21):
        u=(i+.5)*span/21
        wall.box(esb_glass,u,.163,96.159,span/21-.031,.117,4.927,panes[i//4%5])
        wall.box(awning,i*span/21,.267,96.176,.067,.141,4.988,bronze)
        for level in range(4):
            base=99.443+(esb_h-99.443)*level/4
            rise=(esb_h-99.443)/4
            wall.box(esb_glass,u,.128,base+rise*.53,span/21-.029,.132,rise-.106,panes[level])
            wall.box(awning,i*span/21,.214,base+rise/2,.058,.137,rise,alu)
    for h in (94.04,96.191,97.146,98.583):
        wall.box(awning,span/2,.262,h,span,.136,.091,alu)
    for i in range(4):
        z=99.443+(esb_h-99.443)*i/4
        for j in range(5):
            wall.box(blades,span/2,.575,z+.207+j*.468,span-.199,.937,.138,pearl)
            wall.box(blades,span/2,1.032,z+.183+j*.468,span-.192,.088,.093,alu)
        for j in range(11):
            wall.box(blades,.155+j*(span-.31)/10,.489,z+1.141,.065,.644,2.336,zinc)
    for ref,x in [('167',-112.552),('251',-133.465),('960',-119.362),('961',-126.815)]:
        # A separate visual door set on the south return. The East Mall
        # building's original survey mesh still supplies its wall collider.
        y=-519.854
        z=ground(x,y)
        awning.box((x,y,z+1.226),(1.468,.102,2.453),alu)
        esb_glass.box((x,y-.054,z+1.298),(1.201,.049,2.052),panes[1])
        awning.box((x,y-.093,z+.998),(1.297,.066,.091),alu)
        fittings.stem((x+.49,y-.172,z+.859),(x+.49,y-.172,z+1.322),.019,.019,alu)
        box_collider('ESB south door '+ref,(x,y,z+1.241),(1.412,.14,2.487))
    asset('Shared museum approach canopy',canopy,solid=True)
    asset('Glulam piers and stainless shoes',columns,.007)
    asset('Laminated soffit lining',lining)
    asset('Post fittings and downlights',fittings)
    asset('ESB south glazing and door leaves',esb_glass)
    asset('ESB south transoms and jambs',awning)
    asset('ESB south brise soleil',blades)

    # UBC path 6692 is the level alternative north of both stair runs.
    # Keep the central lines of 5657 and 5438 clear of railings and piers.
    stairs,rails,landings,pavers = Form(),Form(),Form(),Form()
    def patch(f,x0,x1,y0,y1,sample,mat,depth=.061,edges=(True,True,True,True)):
        vs=[(x,y,sample(x,y)) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        faces=[(0,1,2),(0,2,3)]
        for i,show in enumerate(edges):
            if show:
                j=(i+1)%4
                faces.append((i+4,j+4,j,i))
        f.add(vs+[(x,y,z-depth) for x,y,z in vs],faces,mat)

    def apron(a,b,c,d,nx,ny,level=None):
        for i in range(nx):
            x0,x1=a+i*(b-a)/nx,a+(i+1)*(b-a)/nx
            for j in range(ny):
                y0,y1=c+j*(d-c)/ny,c+(j+1)*(d-c)/ny
                if level is None:
                    if hit((x0+x1)/2,(y0+y1)/2)[1] not in (0,16,17): continue
                else:
                    patch(landings,x0,x1,y0,y1,level,wet,.685,
                          (j==0,i==nx-1,j==ny-1,i==0))
                z=ground if level is None else level
                patch(pavers,x0+.006,x1-.006,y0+.006,y1-.006,
                      lambda x,y:z(x,y)+.014,rng.choice([grey,walk,walk,walk,walk]))
                stats['pavers']+=1

    # Both short flights are adapted to the current terrain. A thin inclined
    # support below the visible treads avoids trapping the capsule on risers.
    for y,z,rise in [(-523.014,93.802,.119),(-528.303,93.798,.122)]:
        start=-147.82
        run=.431
        end=start-3*run
        top=z+3*rise
        half=1.187
        for i in range(3):
            x=start-run*(i+.5)
            h=z+(i+1)*rise
            stairs.box((x,y,h-.263),(run,2*half,.526),walk)
            stairs.box((x+run*.5-.031,y,h+.001),(.058,2*half-.014,.008),zinc)
            for sign in (-1,1):
                stairs.box((x,y+sign*(half-.092),h+.002),(run-.007,.164,.007),drip)
        angle=atan2(rise,run)
        box_collider('Fairview stair incline',((start+end)/2-.073*sin(angle),y,(z+top)/2-.073*cos(angle)),
                     (3*hypot(run,rise),2*half,.146),angle,'Y')
        def lower(x,t):
            f=(x-start)/1.82
            return max(ground(x,t)+.004,(1-f)*z+f*(ground(-146.,t)+.004))
        def upper(x,t):
            f=(end-x)/(end+153.02)
            return max(ground(x,t)+.004,(1-f)*top+f*(ground(-153.02,t)+.004))
        apron(start,-146.,y-half,y+half,3,4,lower)
        apron(-153.02,end,y-half,y+half,6,4,upper)
        for side in (-1,1):
            yy=y+side*(half-.076)
            for x,h in ((start,z),(end,top)):
                rails.stem((x,yy,h-.086),(x,yy,h+.96),.021,.021,alu,12)
                rails.stem((x,yy,h-.018),(x,yy,h+.043),.061,.061,zinc,12)
            for h in (.642,.958):
                rails.stem((start,yy,z+h),(end,yy,top+h),.026,.026,alu,12)
                rails.stem((start,yy,z+h),(start+.256,yy,z+h),.026,.026,alu,12)
                rails.stem((end,yy,top+h),(end-.256,yy,top+h),.026,.026,alu,12)
            box_collider('Fairview side rail',((start+end)/2,yy,z+.651),(1.822,.078,1.433))
    def south_walk(x,y):
        t=(y+571.98)/3.969
        return max(ground(x,y)+.005,ground(x,y)*(1-t)+south_z*t)
    apron(-191.407,-189.272,-571.98,-568.011,3,6,south_walk)
    for args in [(-164.,-138.377,-521.827,-515.094,28,8),
                 (-164.677,-153.02,-529.471,-521.827,12,8),
                 (-153.02,-146.,-527.116,-524.201,8,3),
                 (-146.,-138.376,-529.49,-521.827,9,8),
                 (-165.361,-159.64,-554.418,-529.471,6,26),
                 (-151.72,-145.096,-551.737,-529.49,6,21),
                 (-144.374,-140.243,-549.534,-529.49,4,22),
                 (-148.676,-140.943,-514.99,-500.603,8,15)]:
        apron(*args)
    asset('Threaded steel rails and sole plates',rails)
    asset('Two Fairview stair flights',stairs,.001)
    asset('Supported landings and office threshold',landings,solid=True)
    asset('Fairview concrete paving and joints',pavers)

    # Raised seating ledges, woody beds and curb grass at the west edge
    # of Fairview Commons. Preserve registry tree origins and long paths.
    bench,bed,plants = Form(),Form(),Form()
    foliage=[paint('Leaf '+str(i),k,.662,0.) for i,k in enumerate(
             ((.035,.066,.014),(.079,.113,.028),(.086,.147,.041),
              (.148,.193,.067),(.207,.158,.057)))]
    for x0,x1,y0,y1 in [(-159.402,-151.979,-548.763,-529.726),
                       (-144.402,-143.316,-548.631,-529.696),
                       (-150.384,-148.916,-514.73,-504.889)]:
        for k in range(5):
            a,b=y0+k*(y1-y0)/5,y0+(k+1)*(y1-y0)/5
            patch(bed,x0,x1,a,b,lambda x,y:ground(x,y)+.019,soil,.095)
        for _ in range(190 if x1-x0>4 else 93):
            x=rng.uniform(x0+.096,x1-.096)
            y=rng.uniform(y0+.148,y1-.148)
            root=Vector((x,y,ground(x,y)-.023))
            size=rng.uniform(.181,.411)
            for j in range(11):
                angle=rng.uniform(0.,2*pi)
                axis=Vector((cos(angle),sin(angle),rng.uniform(.75,1.66)))*size
                w=Vector((-sin(angle),cos(angle),0.))*rng.uniform(.012,.032)
                mid=root+axis*.44+Vector((0,0,.058))
                plants.add([root,mid-w,root+axis,mid+w],[(0,1,2),(2,3,0)],
                           rng.choices(foliage,[4,3,4,2,1])[0])
    for x,y in [(-151.36,-532.207),(-151.36,-537.385),(-151.36,-542.037),
                (-151.36,-547.004),(-143.002,-533.875)]:
        z=ground(x,y)
        bench.box((x,y,z+.155),(.631,2.973,.521),wet)
        bench.box((x,y,z+.397),(.678,3.028,.094),grey)
        for j in range(8):
            bench.box((x+(j-3.5)*.079,y,z+.46),(.071,2.914,.046),wood if j%3 else honey)
        for j in range(6):
            bench.box((x-.267-j*.016,y,z+.539+j*.071),(.056,1.887,.064),wood)
        for dy in (-.725,.725):
            bench.stem((x-.186,y+dy,z+.429),(x-.321,y+dy,z+.926),.029,.029,zinc,10)
        box_collider('Timber seat',(x,y,z+.361),(.727,3.03,.983))
    asset('Timber seats and raised concrete ledges',bench,.006)
    asset('East planting bed soil',bed)
    asset('Fairview tufted underplanting',plants)

    fixtures=Form()
    for x,y in [(-139.089,-536.127),(-139.073,-555.06)]:
        z=ground(x,y)
        fixtures.stem((x,y,z-.141),(x,y,z+.21),.139,.139,zinc,16)
        fixtures.stem((x,y,z+.171),(x,y,z+3.617),.055,.042,bronze,12)
        fixtures.stem((x,y,z+3.293),(x,y,z+3.419),.179,.251,opal,16)
        fixtures.stem((x,y,z+3.417),(x,y,z+3.624),.476,.139,zinc,20)
        box_collider('Path light',(x,y,z+1.75),(.153,.153,3.564))
    # The spherical marker beside the timber colonnade appears in UBC
    # Planning photo FCOM14 and the July 2019 site survey, view 7.
    x,y=-160.204,-524.432
    z=ground(x,y)
    stone=paint('Iron-rich stone',(.209,.078,.046),.586,.045)
    fixtures.stem((x,y,z-.04),(x,y,z+.148),.261,.231,zinc,20)
    for i in range(14):
        a,b=-pi/2+pi*i/14,-pi/2+pi*(i+1)/14
        def point(t,j):
            q=j*pi/12
            return (x+.518*cos(t)*cos(q),y+.518*cos(t)*sin(q),z+.653+.518*sin(t))
        for j in range(24):
            v=[point(a,j),point(a,j+1),point(b,j+1),point(b,j)]
            if i==0: v.pop(0)
            if i==13: v.pop()
            fixtures.add(v,[tuple(range(len(v)))],stone)
    box_collider('Spherical marker',(x,y,z+.655),(.932,.932,1.045))
    asset('Fairview lights and spherical marker',fixtures)

    for name,x,y,target,lens in [
        ('OceanFront',-141.84,-534.19,(-163.416,-522.675,98.348),21.424),
        ('OceanSouth',-181.38,-583.034,(-185.236,-568.716,97.618),17.961)]:
        camera(col,name,(x,y,ground(x,y)+1.639),target,lens).parent=frame
    bpy.context.view_layer.update()
    return dict(**stats,roof_m=[106.66,103.162,101.132],stack_top_m=round(peak,4),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects))

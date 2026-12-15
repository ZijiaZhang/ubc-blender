"""Health Sciences precinct. Exterior modules SPPH and FBIC.

Coordinates in metres in the project Garden frame. FBIC shares its south
boundary with Health Sciences Parkade. Preserve that separate survey body.
See Documentation/Research/ScienceStudies_Health.md.
"""
from math import atan2, cos, hypot, pi, sin
import random
import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Ocean import Face
import Garden_Materials as gm


MODULE='HealthMall'
VIEWS=('PublicHealth','FoodInnovation')
TINTS={'Cast stone':(1.614,1.548,1.529),'Board form':(1.223,1.174,1.126),
       'Recess':(.493,.508,.551),'Soffit':(.997,.986,.939),'Drip':(.736,.749,.811)}
SCANS={**ESB_SCANS,**{'Health | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
SPPH=((190.646,-471.433),(190.592,-464.588),(189.695,-464.596),
      (189.702,-465.561),(159.856,-465.931),(159.845,-464.478),
      (158.835,-464.486),(158.873,-469.193),(155.9,-469.217),
      (155.891,-468.052),(146.651,-468.125),(146.679,-471.653),
      (150.219,-471.625),(150.237,-473.836),(149.067,-473.846),
      (149.098,-477.731),(149.795,-477.726),(149.954,-497.7),
      (149.101,-497.707),(149.106,-498.435),(154.283,-498.393),
      (154.295,-499.953),(153.984,-499.956),(154.041,-507.046),
      (157.365,-507.020),(157.338,-503.396),(159.144,-503.381),
      (159.156,-504.978),(162.366,-504.952),(162.354,-503.525),
      (189.679,-503.308),(189.653,-500.074),(191.444,-500.059),
      (191.451,-500.895),(197.706,-500.845),(197.679,-497.418),
      (196.407,-497.428),(196.22,-473.939),(197.759,-473.927),
      (197.751,-473.007),(189.936,-473.069),(189.924,-471.439))
FBIC=((135.663,-527.899),(137.180,-527.901),(137.177,-532.842),
      (193.748,-533.003),(197.929,-532.992),(201.074,-518.257),
      (160.576,-520.373),(139.073,-518.938))


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    tin=Grade(scene)
    col=group(scene,'136 | East Mall · Population Health and Food Innovation',MODULE)
    col['source_uid']='VBL10107'
    col['innovation_uid']='VBL10448'
    col['sources']='UBCV, Kasian, UBC School of Population and Public Health, Human Studio A400/A401, Hapa'
    stats=dict(uids=['VBL10107','VBL10448'],views=VIEWS,windows=0,pavers=0,doors={})
    rng=random.Random(10107)

    def survey(code,uid,controls):
        obj=next(o for o in scene.objects if o.name.startswith('BLD_'+code+'_') and o['uid']==uid)
        local=world.inverted()@obj.matrix_world
        pts=[local@v.co for v in obj.data.vertices]
        z=max(p.z for p in pts)
        crown=[p for p in pts if abs(p.z-z)<.02]
        return [tuple(min(crown,key=lambda p:hypot(p.x-x,p.y-y)).xy) for x,y in controls],z

    school,sch_peak=survey('SPPH','VBL10107',SPPH)
    food,fb_peak=survey('FBIC','VBL10448',FBIC)
    def ground(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def use(label,tile=1.):
        key='health_'+label
        gm.materials[key]=bpy.data.materials[label]
        gm.meters[key]=tile
        return key

    def concrete(name):
        label='Health | '+name
        m=bpy.data.materials['Garden | Coping'].copy()
        m.name=label
        node=next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                  and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value=(*TINTS[name],1.)
        return use(label,3.126)

    def paint(name,colour,rough=.374,metal=.175):
        key='health_'+name
        gm.basic(key,colour,rough,metal,'Health | '+name)
        return key

    chalk,grey,recess,soffit,drip=map(concrete,TINTS)
    cedar,honey,rain=[use('Earth | '+k,2.54) for k in ('Glulam','Honey','Rain wash')]
    broom=use('Earth | Broom finish',3.33)
    zinc,alu,dark=[use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    porcelain=use('IBLC | Porcelain')
    opal=use('Barber | Opal')
    black=use('IBLC | Shadow')
    glass=[use('Street | Reflected daylight '+str(i)) for i in range(5)]
    umbra=paint('Dark bronze',(.039,.051,.05),.303,.599)
    navy=paint('UBC blue',(.013,.035,.119),.346,.147)
    gun=paint('Galvanized high carbon steel',(.145,.168,.17),.366,.506)
    charcoal=paint('Anthracite rib',(.027,.029,.028),.417,.243)
    iron=paint('Folded edge',(.067,.072,.077),.402,.258)
    clear=paint('Low iron canopy',(.097,.223,.198),.19,.442)
    putty=paint('Primer',(.402,.429,.438),.393,.239)

    def asset(name,f,edge=0.,solid=False):
        obj=gm.asset(col,code+' | '+name,f,edge,np.mean(f.v,axis=0))
        obj.parent=frame
        if edge:
            obj.modifiers[0].segments=2
        if solid:
            obj['collider']='mesh'
        return obj

    def collider(name,p,d,angle=0.,axis='Z'):
        obj=bpy.data.objects.new(code+' | '+name,None)
        col.objects.link(obj)
        obj.parent=frame
        obj.location=p
        obj.rotation_euler=Matrix.Rotation(angle,3,axis).to_euler()
        obj.empty_display_size=.029
        obj['collider']='box'
        obj['size_m']=list(d)

    def shell(f,pts,bot,heights,finish):
        n=len(pts)
        f.add([(x,y,bot) for x,y in pts]+[(x,y,z) for (x,y),z in zip(pts,heights)],
              [(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],finish)
        f.add([(x,y,z) for (x,y),z in zip(pts,heights)],[tuple(range(n))],recess)
        f.add([(x,y,bot) for x,y in pts],[tuple(reversed(range(n)))],soffit)

    def panes(f,g,wall,u0,u1,n,lo,hi,depth=.067,caps=umbra,transom=None):
        width=(u1-u0)/n
        for i in range(n):
            u=u0+width*(i+.5)
            wall.box(f,u,depth,(lo+hi)/2,width-.026,.065,hi-lo-.041,glass[(i//3+int(lo))%5])
            wall.box(g,u-width*.5,depth+.066,(lo+hi)/2,.054,.141,hi-lo,caps)
            stats['windows']+=1
        wall.box(g,u1,depth+.066,(lo+hi)/2,.054,.141,hi-lo,caps)
        for z in (lo,hi):
            wall.box(g,(u0+u1)*.5,depth+.095,z,u1-u0,.201,.087,caps)
        if transom:
            wall.box(g,(u0+u1)*.5,depth+.079,transom,u1-u0,.127,.062,caps)

    def entrance(f,g,ref,x,y,theta,count,level=None):
        w=Face((x,y),(x-sin(theta),y+cos(theta)))
        width=1.073*count
        z=level if level is not None else ground(x,y)+.024
        w.box(f,0.,.046,z+1.234,width+.213,.158,2.523,umbra)
        w.box(g,0.,.099,z+.002,width+.163,.287,.041,zinc)
        for i in range(count):
            u=(i-(count-1)*.5)*1.073
            w.box(f,u,.133,z+1.221,1.019,.052,2.366,glass[2 if i==0 else 1])
            for j in (-1,1):
                w.box(g,u+j*.506,.177,z+1.236,.074,.115,2.39,umbra)
            for h,t in ((.112,.191),(.917,.084),(2.368,.079)):
                w.box(g,u,.178,z+h,1.021,.113,t,umbra)
            v=u+(.387 if i==0 else -.387)
            w.post(g,v,.338,z+.798,z+1.422,.019,alu,8)
            for h in (.854,1.365):
                g.stem(w.pt(v,.204,z+h),w.pt(v,.338,z+h),.017,.017,zinc,8)
            w.box(g,u,.168,z+1.461,.139,.013,.124,navy)
        w.box(g,0.,.145,z+2.449,width+.202,.188,.127,gun)
        w.box(g,-width*.5-.165,.178,z+.994,.163,.192,.239,gun)
        w.box(g,-width*.5-.165,.283,z+.993,.112,.025,.133,opal)
        collider('Door '+ref,w.pt(0.,.116,z+1.237),(.221,width+.167,2.507),theta)
        stats['doors'][ref]=[x,y,round(z,4)]
        return z

    def plate(f,x,y,z,w,t,k,depth=.04):
        f.box((x,y,z),(depth,w,t),k)

    def letters(text,x,y,z,span,ink=porcelain):
        font=bpy.data.curves.new('Health temporary','FONT')
        font.body=text
        font.align_x=font.align_y='CENTER'
        font.resolution_u=3
        font.extrude=.014
        obj=bpy.data.objects.new(font.name,font)
        col.objects.link(obj)
        try:
            mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(font)
        scale=span/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        vertices=[(-v.co.z*scale,-v.co.x*scale,v.co.y*scale) for v in mesh.vertices]
        mesh.calc_loop_triangles()
        faces=[tuple(t.vertices) for t in mesh.loop_triangles if t.area>1e-10]
        mesh.clear_geometry()
        mesh.from_pydata(vertices,[],faces)
        mesh.update()
        mesh.materials.append(gm.materials[ink])
        mesh.name=code+' | '+text
        obj=bpy.data.objects.new(mesh.name,mesh)
        col.objects.link(obj)
        obj.location=(x,y,z)
        obj.parent=frame

    def surf(f,x0,x1,y0,y1,z,k,d=.053,edges=(True,True,True,True)):
        p=[(x,y,z(x,y)) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        fs=[(0,1,2),(2,3,0)]
        for i,edge in enumerate(edges):
            if edge:fs.append((i+4,(i+1)%4+4,(i+1)%4,i))
        f.add(p+[(x,y,h-d) for x,y,h in p],fs,k)

    def paving(f,x0,x1,y0,y1,nx,ny,z=ground,support=None):
        for i in range(nx):
            for j in range(ny):
                a=x0+i*(x1-x0)/nx
                b=a+(x1-x0)/nx
                c=y0+j*(y1-y0)/ny
                d=c+(y1-y0)/ny
                if support:
                    surf(support,a,b,c,d,z,grey,1.12,(j==0,i==nx-1,j==ny-1,i==0))
                surf(f,a+.005,b-.005,c+.005,d-.005,lambda x,y:z(x,y)+.015,
                     grey if rng.random()<.145 else broom)
                stats['pavers']+=1


    # School of Population and Public Health. Former library processing
    # centre with a cedar-clad entry canopy facing East Mall.
    code='SPPH'
    level=93.041
    building,frames,windows,caps,steel=Form(),Form(),Form(),Form(),Form()
    roof=107.459
    # Recess the rear service pair by the measured offset to the door.
    footprint=school[:37]+[(196.396,-497.226),(195.745,-497.231),
                            (195.731,-495.192),(196.389,-495.187)]+school[37:]
    shell(building,footprint,88.428,[roof]*len(footprint),grey)
    for i,(a,b) in enumerate(zip(school,school[1:]+school[:1])):
        w=Face(a,b)
        mid=w.length/2
        w.box(caps,mid,0.,roof-.139,w.length+.049,.178,.282,chalk)
        w.box(caps,mid,.029,roof+.013,w.length+.072,.224,.057,zinc)
        if i not in (3,16,29,36):
            if w.length>1.54:
                for z in (94.141,97.412,100.618,103.907):
                    w.box(caps,mid,.008,z,w.length,.029,.027,drip)
                for j in range(int(w.length/2.47)):
                    w.box(caps,1.917+j*2.47,.002,99.782,.013,.022,14.847,drip)
            continue
        n={3:24,16:18,29:22,36:19}[i]
        step=w.length/n
        for j in range(3):
            z=97.004+j*3.469
            panes(windows,frames,w,.047,w.length-.047,n,z,z+1.547)
            # Painted light spandrels have fine vertical corrugations and
            # a shadow at their underside. Vary weathering by elevation.
            height=1.803 if j!=2 else 1.751
            w.box(caps,mid,.244,z+1.592+height/2,w.length,.62,height,chalk)
            w.box(caps,mid,.543,z+1.596,w.length,.112,.073,drip)
            w.box(caps,mid,.556,z+1.548,w.length,.099,.024,alu)
            for k in range(n*8):
                u=(k+.5)*step/8
                w.box(steel,u,.562,z+1.59+height/2,.034,.049,height-.058,
                      grey if (k+j*2)%29 else soffit)
            for k in range(1,n):
                if k%6==1 or k%6==5:
                    w.box(frames,k*step,.163,z+.755,.089,.172,1.527,gun)
                if k%2==1:
                    w.box(steel,k*step,.573,z+2.453,.015,.033,1.718,drip)
        w.box(caps,mid,.208,96.41,w.length,.454,1.023,chalk)
        w.box(caps,mid,.436,96.943,w.length,.093,.047,alu)
        if i==16:
            panes(windows,frames,w,.135,14.989,12,93.367,95.866,transom=95.478)
            panes(windows,frames,w,18.331,19.768,1,93.302,95.862)
            panes(windows,frames,w,14.991,18.324,3,95.488,95.891)
            for u in (2.672,7.649,12.664):
                w.box(caps,u,.229,94.507,.459,.471,3.023,putty)
        else:
            u0=2.497 if i==36 else .29
            panes(windows,frames,w,u0,w.length-.299,n-2,93.274,95.594,transom=94.966)
            w.box(caps,(u0+w.length-.299)/2,.103,93.208,w.length-u0-.25,.217,.144,grey)
        for u in (.029,w.length-.029):
            w.box(caps,u,.193,101.728,.286,.849,11.549,chalk)
    # South and west higher areas read separately in the DSM.
    caps.box((167.691,-496.465,108.334),(12.324,5.238,1.81),gun)
    caps.box((167.691,-496.465,sch_peak-.072),(12.478,5.351,.144),zinc)
    for j in range(24):
        steel.box((161.83+j*.51,-499.122,108.309),(.119,.119,1.676),alu)
    caps.box((154.928,-473.63,108.199),(6.72,7.118,1.529),grey)
    caps.box((154.928,-473.63,108.979),(6.834,7.23,.075),zinc)
    asset('Main shell and service recess',building,solid=True)
    asset('Dark ribbon glazing',windows)
    asset('Aluminium window caps',frames)
    asset('Light spandrel bands, reveals and rooftop bulkheads',caps)
    asset('Vertical folded seams and intake screen',steel)

    doors,hardware=Form(),Form()
    entrance(doors,hardware,'613',149.9306,-494.7057,pi,2,level+.022)
    for ref,x,y,a in [
        ('59',157.0754,-469.257,pi/2),('1457',190.0033,-500.417,0.),
        ('1458',195.8842,-496.2007,0.),('1459',152.746,-468.1768,pi/2),
        ('1460',152.4997,-499.0526,-pi/2),('1461',157.8949,-503.6126,-pi/2)]:
        z=entrance(doors,hardware,ref,x,y,a,1)
        if ref in ('1457','1460','1461'):
            w=Face((x,y),(x-sin(a),y+cos(a)))
            w.box(doors,0.,-.317,z+1.297,1.519,.667,2.656,grey)
            collider('Service reveal '+ref,w.pt(0.,-.315,z+1.297),(.664,1.491,2.643),a)
    plate(doors,149.796,-495.943,94.991,.601,.746,black)
    letters('2206',149.759,-495.94,95.177,.345)
    letters('East Mall',149.759,-495.94,95.021,.473)
    asset('Glazed entry pair and six side exits',doors)
    asset('Lift plates, access buttons and pulls',hardware,.002)

    # Independent steel canopy. The cedar return carrying the building
    # name is on the south side. Its leading edge is west of the door.
    structure,lining,shade,fittings=Form(),Form(),Form(),Form()
    x0,x1=145.399,149.739
    y0,y1=-498.092,-479.614
    structure.box((x0+.089,(y0+y1)/2,96.463),(.256,y1-y0,.721),gun)
    structure.box((x1-.079,(y0+y1)/2,96.449),(.232,y1-y0,.692),gun)
    for i in range(16):
        y=y0+i*(y1-y0)/15
        structure.box(((x0+x1)/2,y,96.433),(x1-x0,.121,.258),gun)
        structure.box(((x0+x1)/2,y,96.327),(x1-x0,.178,.048),alu)
        if i<15:
            shade.box(((x0+x1)/2,y+.5*(y1-y0)/15,96.584),
                      (x1-x0-.098,(y1-y0)/15-.089,.031),clear)
        if i%2==0:
            fittings.stem((x0+.206,y,96.333),(x0+.051,y,96.156),.071,.094,zinc,10)
            fittings.stem((x0+.051,y,96.157),(x0+.037,y,96.141),.076,.076,opal,10)
    # An L of narrow horizontal rainscreen boards in two warm tones.
    for j in range(26):
        z=93.143+j*.151
        end=y1 if j>=20 else -495.927
        n=7 if j>=20 else 1
        for i in range(n):
            y=y0+(i+.5)*(end-y0)/n
            lining.box((x0-.073,y,z),(.086,(end-y0)/n-.009,.143),cedar if (j+i)%5 else honey)
        lining.box(((x0+x1)/2,y0,z),(x1-x0,.095,.143),cedar if j%4 else honey)
    clipping=(x0-.012,(y0-495.927)/2,(level+97.013)/2)
    structure.box(clipping,(.123,2.153,97.013-level),rain)
    collider('Canopy sign face',clipping,(.214,2.159,97.036-level))
    collider('South wood return',((x0+x1)/2,y0,95.001),(x1-x0,.11,4.218))
    structure.box((x0+.025,(y0+y1)/2,97.021),(.321,y1-y0+.139,.081),gun)
    structure.box(((x0+x1)/2,y0,97.017),(x1-x0,.331,.091),gun)
    for y in (y0,-495.91):
        structure.box((x0-.039,y,95.048),(.173,.042,3.967),alu)
    letters('SCHOOL OF POPULATION',x0-.146,-496.986,96.341,1.956)
    letters('AND PUBLIC HEALTH',x0-.146,-496.834,96.117,1.646)
    for x in (145.657,148.918):
        for y in (-490.914,-485.353,-480.946):
            for d in (-1,1):
                p=(x,y,level+.027)
                q=(x,y+.626*d,96.39)
                structure.stem(p,q,.085,.083,gun,12)
                fittings.stem((x,y,level),(x,y,level+.097),.163,.163,zinc,12)
            collider('V post',(x,y,94.366),(.201,.926,2.695))
    # Long wood table with a lower seat on each side of its base.
    for x in (146.637,147.826):
        structure.box((x,-486.383,level+.211),(.403,10.059,.427),chalk)
        for i in range(4):
            lining.box((x+(i-1.5)*.119,-486.384,level+.45),(.114,10.371,.059),honey)
        collider('Courtyard seat',(x,-486.383,level+.227),(.502,10.343,.509))
    for y in (-490.39,-486.329,-482.29):
        structure.box((147.248,y,level+.383),(.533,.213,.792),grey)
    for i in range(7):
        lining.box((146.832+i*.136,-486.371,level+.813),(.129,10.548,.082),cedar if i%3 else honey)
    collider('Courtyard table',(147.243,-486.371,level+.419),(.941,10.529,.857))
    asset('Canopy beams and V supports',structure)
    asset('Wood return and outdoor table boards',lining,.003)
    asset('Canopy glazing',shade)
    asset('Downlights and footings',fittings)


    # UBC route 2346 loops south from the lower walk and comes back up
    # along the lawn. A direct three-step route serves the same landing.
    base,pavers,rails,treads,stands=Form(),Form(),Form(),Form(),Form()
    lo,hi=139.719,141.246
    step0,step1=-496.305,-492.092
    foot=92.619
    width=step1-step0
    mid=(step0+step1)/2
    def flat(x,y):
        return level
    def west_ramp(x,y):
        return foot+(-496.305-y)*.0097
    def runout(x,y):
        return max(ground(x,y)+.004,foot-(lo-x)*.075)
    paving(pavers,hi,149.906,-497.336,-483.312,10,16,flat,base)
    paving(pavers,138.031,lo,step0,step1,3,6,runout,base)
    paving(pavers,138.031,lo,-502.943,step0,3,9,west_ramp,base)
    paving(pavers,141.608,143.312,-502.943,-497.336,3,8,
           lambda x,y:level-(y+497.336)*(-.05343),base)
    paving(pavers,138.031,143.312,-504.618,-502.943,7,3,
           lambda x,y:92.684+.01085*(x-138.031),base)
    paving(pavers,134.374,138.031,-498.462,-494.729,5,5,
           lambda x,y:max(ground(x,y)+.003,92.503-(138.031-x)*.059),base)
    paving(pavers,155.912,158.249,-469.124,-459.164,3,11)
    for j in range(3):
        run=(hi-lo)/3
        rise=(level-foot)/3
        x=lo+(j+.5)*run
        z=foot+(j+1)*rise
        treads.box((x,mid,z-.341),(run,width,.692),broom)
        treads.box((x-run/2+.034,mid,z+.009),(.064,width-.013,.012),drip)
    a=atan2(rise,run)
    collider('Stair incline',((lo+hi)/2+.072*sin(a),mid,(foot+level)/2-.072*cos(a)),
             (hypot(hi-lo,level-foot),width,.144),-a,'Y')
    for y in (step0+.061,step1-.061):
        for x,z in ((lo,foot),(hi,level)):
            rails.stem((x,y,z-.017),(x,y,z+.917),.026,.026,alu,10)
        rails.stem((lo,y,foot+.91),(hi,y,level+.91),.032,.032,alu,10)
        collider('Stair rail',((lo+hi)/2,y,foot+.626),(hi-lo,.068,1.339))
    for x,z0,z1,y1r in [(138.111,92.692,92.618,step0),(139.623,92.697,92.638,step0),
                         (141.703,92.717,level,-497.336),(143.214,92.734,level,-497.336)]:
        for j in range(5):
            y=-502.977+(y1r+502.977)*j/4
            z=z0+(z1-z0)*j/4
            rails.stem((x,y,z-.087),(x,y,z+.938),.026,.026,alu,10)
            rails.stem((x,y,z-.024),(x,y,z+.055),.061,.061,zinc,12)
        for h in (.614,.938):
            rails.stem((x,-502.977,z0+h),(x,y1r,z1+h),.029,.029,alu,10)
        collider('Ramp rail',(x,(-502.977+y1r)/2,93.157),(.096,y1r+502.977,1.247))
    treads.box((141.372,-487.681,92.833),(.295,8.65,.731),chalk)
    collider('Seat wall',(141.374,-487.681,92.837),(.293,8.65,.722))
    for j in range(4):
        x=135.929+j*.542
        y=-496.891
        z=ground(x,y)+.018
        path=[(x,y-.369,z-.087)]+[(x,y-.369*cos(pi*k/14),z+.505+.369*sin(pi*k/14))
                                  for k in range(15)]+[(x,y+.369,z-.078)]
        for p,q in zip(path,path[1:]):
            stands.stem(p,q,.028,.028,alu,10)
        collider('Cycle arch',(x,y,z+.446),(.077,.803,.917))
    asset('Ramp runs, landing and turn',base,solid=True)
    asset('Main approach pavers',pavers)
    asset('Three steps and low seating wall',treads)
    asset('Loop handrails and stair grips',rails)
    asset('Stainless cycle hoops',stands)


    # Dan On centre. The grade and upper south wall meet the adjacent
    # parkade. Keep the rear fire wall simple in the 2.5 m service gap.
    code='FBIC'
    mass,panels,ribs,glazing,mullions,metal=Form(),Form(),Form(),Form(),Form(),Form()
    def roof_at(x,y):
        return fb_peak+.108*(y-food[5][1])
    shell(mass,food,91.267,[roof_at(x,y) for x,y in food],charcoal)
    # The western roof continues across the recessed entrance. The
    # building's surveyed main door remains at the back of the recess.
    lip=[(135.671,-532.838),food[2],food[1],food[0]]
    shell(mass,lip,95.627,[roof_at(x,y) for x,y in lip],charcoal)

    def cap(w,l,h,d,z0,z1,t,k):
        # Long folded edge or sloping jamb strip, with fixed plumb ends.
        points=[w.pt(u,x,z) for zoff in (-t,0.) for u,x,z in (
            (l,d-.119,z0+zoff),(l,d+.023,z0+zoff),
            (h,d+.023,z1+zoff),(h,d-.119,z1+zoff))]
        metal.add(points,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                          (2,3,7,6),(3,0,4,7)],k)
    def roof_height(w,u):
        return roof_at(*w.pt(u,.0,0.).xy)
    def clad(w,l,h,bottom=93.786):
        count=max(1,round((h-l)/.107))
        for j in range(count):
            u=l+(j+.5)*(h-l)/count
            top=roof_height(w,u)-.144
            w.box(ribs,u,.048,(bottom+top)/2,.038,.087,top-bottom,
                  charcoal if j%15 else iron)
        cap(w,l,h,.129,roof_height(w,l),roof_height(w,h),.163,iron)
        w.box(panels,(l+h)/2,.021,bottom-.031,h-l,.077,.095,iron)

    def corner(w,l,h,n):
        base=93.793
        step=(h-l)/n
        for i in range(n):
            a=l+i*step
            b=a+step
            z0=roof_height(w,a)-.731
            z1=roof_height(w,b)-.731
            glazing.add([w.pt(a,.103,base),w.pt(b,.103,base),w.pt(b,.103,z1),w.pt(a,.103,z0)],
                        [(0,1,2,3)],glass[(i//2+1)%5])
            stats['windows']+=1
            w.box(mullions,a,.153,(z0+base)/2,.052,.136,z0-base+.05,umbra)
            for z in (base,96.062):
                w.box(mullions,(a+b)/2,.171,z,step,.163,.064,umbra)
            cap(w,a,b,.18,z0+.729,z1+.729,.729,iron)
            cap(w,a,b,.204,z0+.019,z1+.019,.067,umbra)
            cap(w,a,b,.214,z0+.747,z1+.747,.056,zinc)
        z=roof_height(w,h)-.729
        w.box(mullions,h,.155,(z+base)/2,.061,.158,z-base,umbra)

    west=Face(food[7],food[0])
    west_hood=Face(food[0],lip[0])
    north_w=Face(food[6],food[7])
    north_e=Face(food[5],food[6])
    east=Face(food[4],food[5])
    for w in (west,north_w,north_e,east):
        w.box(panels,w.length/2,.016,93.104,w.length,.087,1.311,iron)
    corner(west,0.,4.871,5)
    clad(west,4.888,west.length)
    clad(west_hood,0.,west_hood.length,95.649)
    corner(north_w,north_w.length-1.587,north_w.length,2)
    corner(north_e,0.,1.517,2)
    corner(east,east.length-5.037,east.length,4)
    # Hospital Lane follows the two angled north faces. Dark louvres occur
    # over selected narrow slots. Openings and dock follow A400 and A401.
    for w,first,last,slots in [
        (north_w,0.,north_w.length-1.587,[(4.376,.759,True),(13.173,.781,True),(17.951,.567,False)]),
        (north_e,1.518,north_e.length,[(4.265,.627,False),(8.634,1.462,False),
            (15.718,.779,False),(23.286,.557,False),(30.621,.968,False),(36.414,.732,True)])]:
        ranges=[]
        for u,d,grille in slots:
            a,b=u-d/2,u+d/2
            ranges.append((a,b))
            panes(glazing,mullions,w,a,b,1,93.75,95.351 if grille else 98.186,
                  .109,umbra,None if grille else 96.586)
            if grille:
                w.box(mullions,u,.104,97.549,d,.101,4.254,black)
                for k in range(24):
                    w.box(metal,u,.171,95.54+k*.173,d-.024,.101,.045,iron)
        if w is north_w:
            ranges.append((5.993,11.285))
        start=first
        for a,b in sorted(ranges):
            if a>start+.063:
                clad(w,start,a)
            start=b
        if last-start>.098:
            clad(w,start,last)
    def dock(w,centre,width,height):
        xy0=w.pt(centre,.077,0.).xy
        z=ground(*xy0)+.061
        w.box(panels,centre,.11,z+height/2,width+.142,.179,height+.147,umbra)
        for i in range(6):
            for j in range(3):
                u=centre+(j-1)*width/3
                w.box(glazing,u,.209,z+(i+.5)*height/6,width/3-.078,.064,
                      height/6-.074,glass[(i//2+j)%5])
                stats['windows']+=1
        for u in (centre-width/2,centre+width/2):
            w.box(mullions,u,.201,z+height/2,.089,.116,height+.129,zinc)
        w.box(mullions,centre,.22,z+height,width+.149,.197,.163,zinc)
        collider('Loading door',w.pt(centre,.123,z+height/2),(.246,width+.155,height),w.angle)
    dock(north_w,8.051,2.491,2.719)
    clad(north_w,5.994,11.284,96.156)
    clad(east,0.,east.length-5.038)
    dock(east,5.749,3.117,3.343)
    for w,u in [(north_w,10.304),(east,3.441)]:
        x,y=w.pt(u,.133,0.).xy
        z=ground(x,y)
        w.box(mullions,u,.168,z+1.248,1.091,.103,2.496,gun)
        w.box(mullions,u,.244,z+1.236,.979,.086,2.321,charcoal)
        w.post(metal,u-.358,.358,z+.842,z+1.248,.017,alu,8)
    entrance(glazing,mullions,'64',137.1784,-530.5305,pi,2)
    w=Face(food[1],food[2])
    for a,b in [(.28,1.435),(3.814,4.668)]:
        panes(glazing,mullions,w,a,b,1,93.046,95.481,.09)
    plate(metal,137.013,-532.092,94.791,.601,.767,black)
    letters('2220',136.969,-532.091,94.931,.472)
    letters('East Mall',136.968,-532.095,94.716,.41)
    asset('Pitched roof and western entry recess',mass,solid=True)
    asset('Vertical metal cladding',ribs)
    asset('Dark plinth and dock surrounds',panels)
    asset('Tall corner panes, entry and yard glazing',glazing)
    asset('Corner posts, loading doors and access hardware',mullions)
    asset('Folded fascia and metal grilles',metal)

    # East Mall and Hospital Lane planting and pedestrian surfaces.
    paving_fb,furniture,fixtures,stones=Form(),Form(),Form(),Form()
    paving(paving_fb,125.198,137.092,-532.748,-528.073,12,5)
    paving(paving_fb,125.199,129.483,-528.07,-518.772,4,10)
    paving(paving_fb,149.882,197.617,-518.152,-516.373,49,2)
    x,y=134.375,-532.373
    z=ground(x,y)
    for sign in (-1,1):
        fixtures.box((x,y+sign*.822,z+.817),(.129,.094,1.717),zinc)
    for h,t in [(1.366,.555),(.938,.261),(.679,.187)]:
        fixtures.box((x,y,z+h),(.099,1.579,t),navy)
    letters('Dan On',x-.055,y+.294,z+1.534,.546)
    letters('Food and Beverage',x-.055,y,z+1.338,1.339)
    letters('Innovation Centre',x-.055,y+.049,z+1.171,1.241)
    letters('2220 East Mall',x-.055,y+.169,z+.689,.987)
    collider('Directory',(x,y,z+.858),(.143,1.736,1.762))
    x,y=129.239,-526.734
    z=ground(x,y)
    for j in range(5):
        furniture.box((x+(j-2)*.095,y,z+.467),(.087,2.162,.041),cedar if j%2 else honey)
    for j in range(3):
        furniture.box((x+.215+j*.031,y,z+.596+j*.124),(.048,2.155,.116),cedar,
                      Matrix.Rotation(.202,3,'Y'))
    for d in (-.887,.887):
        for q in (-1,1):
            fixtures.stem((x+q*.173,y+d,z-.076),(x+q*.153,y+d,z+.439),.021,.021,alu,10)
        fixtures.stem((x+.132,y+d,z+.289),(x+.274,y+d,z+.89),.027,.027,zinc,10)
        fixtures.stem((x-.219,y+d,z+.426),(x+.253,y+d,z+.426),.027,.027,zinc,10)
    collider('Bench',(x,y,z+.427),(.532,2.167,.912))
    for x,y in [(126.528,-527.919),(130.863,-516.921),(147.026,-516.554),(193.936,-517.441)]:
        z=ground(x,y)
        fixtures.stem((x,y,z-.144),(x,y,z+.371),.165,.139,gun,16)
        fixtures.stem((x,y,z+.304),(x,y,z+4.014),.063,.049,gun,12)
        fixtures.stem((x,y,z+3.95),(x,y,z+4.023),.179,.23,opal,16)
        fixtures.stem((x,y,z+4.021),(x,y,z+4.099),.344,.288,gun,20)
        collider('Path light',(x,y,z+2.017),(.163,.163,4.157))
    for x,y in [(130.352,-518.041),(131.837,-517.623),(135.921,-517.112),
                (133.723,-520.97),(135.314,-523.734),(137.728,-521.087)]:
        z=ground(x,y)
        size=rng.uniform(.306,.593)
        stones.crown((x,y,z+.115),(size,size*.754,size*.722),rng.choice([grey,drip]),rng,2)
        collider('Glacial stone',(x,y,z+.167),(size*1.641,size*1.385,size*.802))
    asset('Lane paving and threshold',paving_fb)
    asset('Bench slats',furniture,.004)
    asset('Lamps, wayfinding and bench hardware',fixtures)
    asset('Boulders in rain garden',stones)


    growth,tips=Form(),Form()
    leaf=[paint('Groundcover '+str(i),c,.714,.0) for i,c in enumerate([
        (.014,.041,.009),(.034,.074,.013),(.049,.102,.028),(.098,.185,.029),
        (.157,.244,.043),(.214,.231,.076),(.276,.173,.058)])]
    for a,b,n,h in [
        ((129.627,-518.301),(134.963,-525.093),35,.674),
        ((131.913,-517.144),(145.477,-517.093),47,.472),
        ((132.293,-520.159),(137.692,-518.437),27,.633),
        ((133.489,-522.286),(135.794,-521.121),13,.741),
        ((134.212,-525.614),(135.093,-523.076),14,.491),
        ((137.253,-505.487),(145.481,-505.679),39,.608),
        ((144.201,-504.779),(144.093,-497.861),28,.604),
        ((145.319,-505.483),(145.663,-498.274),23,.721),
        ((141.233,-482.076),(148.942,-482.604),28,.666),
        ((143.918,-477.128),(147.833,-480.889),17,.719)]:
        for i in range(n):
            t=(i+.5)/n
            x=a[0]+t*(b[0]-a[0])+rng.uniform(-.178,.178)
            y=a[1]+t*(b[1]-a[1])+rng.uniform(-.171,.171)
            z=ground(x,y)
            size=h*rng.uniform(.79,1.183)
            growth.crown((x,y,z+size*.408),(.407,.386,size*.586),rng.choice(leaf[:3]),rng,1)
            for j in range(19):
                angle=rng.random()*2*pi
                r=rng.uniform(.04,.347)
                p=Vector((x+r*cos(angle),y+r*sin(angle),z+size*(1.109-.582*r)))
                length=rng.uniform(.061,.158)
                turn=Matrix.Rotation(angle+rng.uniform(-.904,.904),3,'Z')
                v=[p+turn@Vector(q) for q in ((-.061,0.,-.122),(.015,-.033,.011),
                                              (length,0.,.035),(.021,.031,.022),(.027,0.,.043))]
                tips.add(v,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choices(leaf,[2,3,4,5,3,1,1])[0])
    asset('Groundcover at both forecourts',growth)
    asset('Leaf tips and scattered dry stems',tips)
    for name,x,y,target,lens in [
        ('PublicHealth',133.943,-499.121,(146.598,-490.336,97.432),16.952),
        ('FoodInnovation',119.171,-512.616,(138.531,-525.937,95.761),23.182)]:
        camera(col,name,(x,y,ground(x,y)+1.643),target,lens).parent=frame
    bpy.context.view_layer.update()
    return dict(**stats,school_peak_m=round(sch_peak,4),innovation_peak_m=round(fb_peak,4),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects))

"""Belkin and Lasserre Main Mall elevations. Exterior additions in Garden metres.
Sources: Garden shell crowns and building_entraces, R13 and L03, UBC Admissions
Architecture, WhichMuseum Belkin and Lonely Planet gallery exterior photos.
Opening divisions and detail dimensions are inferred, not survey measurements.
"""
import bpy, bmesh, random, math
import numpy as np
from mathutils import Vector, Matrix
from Campus_Access import group,camera,Grade
from Maquette import Form
import Garden_Materials as gm

SCANS={'Arts | Silicate wash':('Architecture/concrete_wall_007_base.jpg',[1.55,1.53,1.49])}

def build(scene):
    col=group(scene,'55 | Main Mall · Belkin and Lasserre','ArtsMall')
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    tin=Grade(scene)
    col['sources']='R13, L03 / building_entraces, shell VBL10315, VBL10042'
    r=random.Random(10315)
    def ground(x,y):
        return tin.hit(*(world@Vector((x,y,0))).xy)[0]
    def add(name,f,edge=0.):
        ob=gm.asset(col,'Arts | '+name,f,edge,np.mean(f.v,axis=0))
        ob.parent=frame
        if edge:ob.modifiers[0].segments=2
        return ob
    def block(name,pos,size):
        o=bpy.data.objects.new('Arts | '+name,None)
        col.objects.link(o)
        o.parent=frame;o.location=pos;o.empty_display_size=.055
        o['collider']='box';o['size_m']=list(size)
    def finish(k,label,size=1.):
        k='Art'+k
        gm.materials[k]=bpy.data.materials[label]
        gm.meters[k]=size
        return k
    def paint(k,v):
        gm.basic('Art'+k,v,title='Arts | '+k)
        return 'Art'+k
    stone=finish('Precast','Garden | Cast',3.23)
    concrete=finish('Granite','Garden | Coping',2.12)
    pewter=finish('Pewter','Garden | Pewter')
    alloy=finish('Silver','Garden | Aluminium')
    dark=finish('Dark','Garden | Slate')
    black=finish('Black','Street | Black gasket')
    gap=finish('Shade','IBLC | Shadow')
    panes=[finish(str(i),'Street | Reflected daylight '+str(i)) for i in range(5)]
    panel=finish('Panel','Street | Pale precast spandrel',2.5)
    white=finish('White','IBLC | Porcelain')
    blue=paint('UBC navy',(.014,.04,.109))
    green=paint('Pine',(.048,.228,.119))
    mortar=paint('Mortar',(.29,.278,.26))
    bricks=[paint('Lime '+str(i),(v,v*.978,v*.93)) for i,v in enumerate((.615,.644,.66,.674,.688,.698,.705))]
    wash='ArtWash'
    mat=gm.materials[stone].copy();mat.name='Arts | Silicate wash'
    gm.materials[wash]=mat;gm.meters[wash]=3.7
    nt=mat.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bc=bs.inputs['Base Color']
    if bc.is_linked:
        mx=nt.nodes.new('ShaderNodeMixRGB');mx.blend_type='SCREEN'
        mx.inputs[0].default_value=.58;mx.inputs[2].default_value=(.68,.65,.6,1)
        nt.links.new(bc.links[0].from_socket,mx.inputs[1])
        nt.links.new(mx.outputs[0],bc)
    def label(body,pos,size,key):
        cv=bpy.data.curves.new('Arts lettering','FONT')
        cv.body=body;cv.align_x='CENTER';cv.align_y='CENTER'
        cv.size=size;cv.resolution_u=4;cv.extrude=.005
        ob=bpy.data.objects.new('Letters',cv);col.objects.link(ob)
        try:
            me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cv)
        me.transform(Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))))
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-7],context='FACES')
        bm.to_mesh(me);bm.free()
        me.update();me.materials.append(gm.materials[key])
        ob=bpy.data.objects.new('Arts | '+body,me);col.objects.link(ob)
        ob.parent=frame;ob.location=pos

    # Normal positive outward. Carry the edge past the bay study at 144 mm.
    class Wall:
        def __init__(self,a,b):
            dx,dy=b[0]-a[0],b[1]-a[1]
            self.w=math.hypot(dx,dy);self.o=Vector((*a,0))
            self.rot=Matrix.Rotation(math.atan2(-dx,dy),3,'Z')
        def p(self,d,t,z):return self.o+self.rot@Vector((d,t,z))
        def box(self,f,d,t,z,h,w,k,mat):
            f.box(self.p(d,t,z),(h,w,k),mat,self.rot)
    units=0
    for side,a,b in [('Front',(-104.829,148.189),(-104.818,174.693)),
                     ('South',(-121.82,148.344),(-104.829,148.189)),
                     ('North',(-104.818,174.693),(-120.783,174.707)),
                     ('Chamfer',(-130.859,145.714),(-121.821,148.344)),
                     ('West',(-130.88,174.294),(-130.859,145.714)),
                     ('Wing',(-117.694,184.488),(-114.589,195.209))]:
        wall=Wall(a,b);w=wall.w;box=wall.box
        body=Form();blockwork=Form();lights=Form()
        # Concrete curb, recessed grout and alternating stretcher courses.
        box(body,.076,w/2,92.1,.268,w+.38,13.73,mortar)
        box(body,.167,w/2,86.88,.235,w+.47,3.04,concrete)
        box(body,.284,w/2,88.364,.012,w+.49,.04,gap)
        box(body,.226,w/2,88.475,.275,w+.57,.145,stone)
        rows=91;sy=(96.37-88.544)/rows
        nx=round((w+.42)/.253);sx=(w+.42)/nx
        for i in range(rows):
            z=88.544+i*sy+.004
            for j in range(nx+i%2):
                u=(j-.5*(i%2))*sx
                t0=max(u,0)-.206;t1=min(u+sx,w+.42)-.214
                face=.213+r.random()*.0018
                blockwork.add([wall.p(face,t,h) for t,h in
                    ((t0,z),(t1,z),(t1,z+sy-.008),(t0,z+sy-.008))],[(0,1,2,3)],r.choice(bricks))
                units+=1
        box(body,.199,w/2,97.51,.09,w+.41,2.28,dark)
        box(body,.24,w/2,96.405,.26,w+.56,.105,pewter)
        n=round(w/1.37)
        for j in range(n):
            box(lights,.256,(j+.5)*w/n,97.44,.02,w/n-.018,1.94,r.choice(panes[:3]))
            box(lights,.303,j*w/n,97.44,.105,.057,1.98,dark)
        box(lights,.293,w/2,98.08,.063,w,.044,pewter)
        box(body,.283,w/2,98.701,.61,w+.64,.545,dark)
        box(body,.298,w/2,98.962,.67,w+.7,.071,pewter)
        add('Belkin '+side+' · curb and fascia',body,.004)
        add('Belkin '+side+' · lime brick',blockwork)
        add('Belkin '+side+' · clerestory',lights,.003)
        if side=='West':
            # R13 confirms exposed pipework under the blue upper ribbon.
            # The temporary storage boxes obscure the ground-level layout.
            drain=Form()
            for t in (3.69,18.24,18.56,25.14):
                base=ground(*wall.p(.373,t,0).xy)
                def pipe(d,lo,hi,radius,k):
                    drain.stem(wall.p(d,t,lo),wall.p(d,t,hi),radius,radius,k,16)
                pipe(.387,base-.18,98.45,.073,pewter)
                pipe(.387,base-.05,base+.69,.082,dark)
                pipe(.387,base+.64,base+.72,.092,alloy)
                for z in [88.74,91.08,93.42,95.76]:
                    box(drain,.291,t,z,.13,.088,.07,dark)
                    pipe(.387,z-.029,z+.029,.082,alloy)
                pipe(.387,98.24,98.55,.096,dark)
            add('Belkin West · pipes and wall collars',drain)
    label('MORRIS AND HELEN BELKIN ART GALLERY',(-104.599,161.47,91.04),.818,black)

    # Set-back gallery foyer. Preserve the existing graded accessible approach.
    f=Form();trim=Form()
    def east(x,y,z,dx,dy,dz,k):
        f.box((x,y,z),(dx,dy,dz),k)
    east(-120.72,179.6,92,.284,9.92,13.94,gap)
    for i in range(8):
        y=174.79+(i+.5)*1.2
        for z,h in [(88.06,2.75),(90.54,2.17),(92.8,2.28)]:
            east(-120.555,y,z,.037,1.174,h,r.choice(panes))
        east(-120.514,y-.6,90.28,.136,.07,7.43,pewter)
    for z in [86.73,89.44,91.65,93.964]:
        east(-120.514,179.59,z,.143,9.74,.088,dark)
    east(-120.598,179.59,96.45,.41,9.87,4.95,wash)
    east(-120.475,179.59,98.847,.7,10.06,.25,dark)
    for y in [175.22,176.36]:
        east(-120.456,y,87.91,.089,.065,2.375,alloy)
    for z in [86.853,89.063]:
        east(-120.46,175.79,z,.091,1.12,.162,alloy)
    trim.stem((-120.32,176.25,87.46),(-120.32,176.25,88.22),.019,.019,alloy,14)
    for z in [87.46,88.22]:
        trim.stem((-120.485,176.25,z),(-120.32,176.25,z),.016,.016,alloy)
    # Revolving drum with open centre and a fixed leaf at an angle.
    x0,y0=-120.46,177.675
    for i in range(24):
        a=(i+.5)*math.pi/24-math.pi/2
        rot=Matrix.Rotation(a,3,'Z')
        for z,h,rad,k in [(86.753,.061,1.08,alloy),(89.117,.214,1.089,pewter),(87.9,2.29,1.06,panes[1])]:
            if h>1 and abs(a)<.59:continue
            trim.box((x0+rad*math.cos(a),y0+rad*math.sin(a),z),(.064,.144,h),k,rot)
    for a in [-.981,.589]:
        rot=Matrix.Rotation(a,3,'Z')
        trim.box(Vector((x0,y0,87.91))+rot@Vector((.52,0,0)),(1.02,.035,2.26),panes[3],rot)
        trim.box(Vector((x0,y0,87.91))+rot@Vector((1.018,0,0)),(.046,.046,2.26),alloy,rot)
    block('Revolving portal',(-120.09,177.675,87.94),(1.28,2.12,2.43))
    east(-120.34,179.44,88.32,.118,1.08,.465,black)
    east(-120.375,181.701,88.626,.123,2.66,3.62,green)
    east(-119.33,178.769,89.65,2.55,7.67,.09,panes[2])
    for i in range(7):
        east(-119.35,175.003+i*1.251,89.548,2.62,.076,.136,pewter)
    east(-118.021,178.769,89.635,.076,7.68,.198,dark)
    add('Belkin · gallery foyer canopy and doors',f,.006)
    add('Belkin · curved glass and pulls',trim,.002)
    label('1825 Main Mall',(-120.28,179.44,88.321),.139,white)
    label('BELKIN',(-120.31,181.701,89.856),.59,white)
    label('belkin.ubc.ca',(-120.31,181.701,87.16),.207,white)

    # Lower-level ribbon and three studio floors in a white concrete grid.
    # GIS north exit at -138.0 m, secondary east door at y=100.89 m.
    lights_count=0
    for side,a,b,n in [('East',(-111.737,92.27),(-111.771,114.507),6),
                       ('North',(-111.771,114.507),(-160.895,114.433),13),
                       ('South',(-160.862,92.196),(-111.737,92.27),13)]:
        wall=Wall(a,b);box=wall.box;w=wall.w;pitch=w/n
        body=Form();sash=Form();windows=Form();detail=Form()
        box(body,.079,w/2,94.57,.237,w+.33,20.28,gap)
        box(body,.21,w/2,85.998,.239,w+.51,3.349,concrete)
        box(body,.327,w/2,104.486,.69,w+1.04,.49,wash)
        box(body,.351,w/2,104.726,.731,w+1.08,.057,pewter)
        for j in range(n+1):
            t=j*pitch
            if side=="North" and j==7:
                box(body,.301,t,97.733,.534,.373,13.26,wash)
            else:
                box(body,.301,t,96.008,.534,.373,16.71,wash)
            box(body,.199,t,86.352,.462,.4,2.737,concrete)
            if not(side=='North' and j==7):
                box(sash,.568,t-.153,96.192,.017,.016,16.003,stone)
            for z in (91.203,95.576,99.947):
                box(detail,.568,t,z,.007,.347,.018,concrete)
        for k in range(4):
            z0,z1=[(87.67,91.18),(91.18,95.55),(95.55,99.92),(99.92,104.29)][k]
            sill=z0+(.395 if k==0 else 1.266)
            top=z1-.245
            box(body,.371,w/2,z1-.098,.384,w+.36,.214,wash)
            box(sash,.514,w/2,z1-.218,.073,w+.27,.029,concrete)
            for j in range(n):
                t0=j*pitch+.18;t1=(j+1)*pitch-.18;t=(t0+t1)*.5
                span=t1-t0
                if k==0 and ((side=='East' and j==2) or (side=='North' and j in (6,7))):
                    # Extra jamb at the north pair is omitted below at the shared mullion.
                    continue
                box(body,.298,t,(z0+sill)*.5,.162,span-.01,sill-z0-.028,panel if k else concrete)
                box(body,.381,t,sill,.285,span,.123,wash)
                box(sash,.465,t,sill-.072,.062,span-.022,.028,pewter)
                box(detail,.385,t,z0+.075,.017,span-.02,.047,concrete)
                # Weathering under setting blocks and sill water tracks
                for offset in [-.394,.372]:
                    length=r.uniform(.08,.27)
                    box(detail,.381,t+span*offset,sill-.07-length/2,.005,.036,length,stone)
                height=top-sill
                rail=sill+height*.346
                for i in range(3):
                    u=t0+span*(i+.5)/3
                    glass=r.choice(panes[1:] if k else panes[:3])
                    for lo,hi in [(sill,rail),(rail,top)]:
                        box(windows,.223,u,(lo+hi)*.5,.029,span/3-.017,hi-lo-.019,glass)
                        lights_count+=1
                    if k and r.random()<.32:
                        depth=r.uniform(.18,1.17)
                        box(windows,.244,u,top-depth/2,.009,span/3-.045,depth,panel)
                        box(detail,.249,u,top-depth,.011,span/3-.055,.031,dark)
                    box(sash,.281,u,rail,.095,span/3,.054,alloy)
                    box(sash,.297,u,rail-.032,.029,span/3-.05,.011,black)
                for i in range(4):
                    box(sash,.281,t0+i*span/3,(sill+top)*.5,.124,.061,height,pewter)
        # Insert the glazed entry screens on the same exterior plane as the shell.
        if side!='South':
            left,right,cnt=(2*pitch+.173,3*pitch-.173,1) if side=='East' else (6*pitch+.173,8*pitch-.173,2)
            center=100.89-a[1] if side=='East' else a[0]+138
            bottom=ground(*wall.p(.77,center,0).xy)+.015
            width=1.11*cnt
            door=Form()
            box(door,.235,(left+right)/2,(bottom+91.)*.5,.043,right-left,91.-bottom,panes[1])
            for i in range(cnt):
                t=center+(i-(cnt-1)/2)*1.11
                box(door,.348,t,bottom+1.18,.074,1.086,2.34,panes[3])
                for d in [-.52,.52]:
                    box(door,.39,t+d,bottom+1.18,.091,.062,2.34,dark)
                for z,h in [(.118,.204),(1.,.086),(2.296,.132)]:
                    box(door,.396,t,bottom+z,.087,1.04,h,pewter)
                dp=.397 if i==0 else -.397
                door.stem(wall.p(.547,t+dp,bottom+.83),wall.p(.547,t+dp,bottom+1.44),.019,.019,alloy,12)
                for z in [.83,1.44]:
                    door.stem(wall.p(.415,t+dp,bottom+z),wall.p(.547,t+dp,bottom+z),.019,.019,alloy,10)
            for t in [left,center-width/2,center+width/2,right]:
                box(door,.319,t,(bottom+91.)*.5,.15,.086,91.-bottom,pewter)
            for z in [bottom+.036,bottom+2.394,90.94]:
                box(door,.305,(left+right)/2,z,.199,right-left,.092,pewter)
            box(door,.821,center,bottom+2.817,1.35,width+1.18,.131,dark)
            box(door,1.478,center,bottom+2.807,.061,width+1.22,.164,alloy)
            box(door,.443,center,bottom+2.38,.161,width+.145,.089,dark)
            add('Lasserre '+side+' · threshold and doors',door,.004)
        add('Lasserre '+side+' · precast grid',body,.008)
        add('Lasserre '+side+' · anodized sash',sash)
        add('Lasserre '+side+' · glass and blinds',windows)
        add('Lasserre '+side+' · seals and weathering',detail)

    # UBC address blade at the grass verge, clear of the continuous footway.
    sign=Form()
    x,y=-106.83,103.875
    z=ground(x,y)
    for dy in [-.884,.884]:
        sign.box((x,y+dy,z+.935),(.102,.102,2.19),alloy)
        sign.box((x,y+dy,z+2.036),(.116,.116,.029),pewter)
        sign.box((x,y+dy,z-.112),(.252,.252,.316),concrete)
    sign.box((x,y,z+1.406),(.078,1.72,1.081),blue)
    for dz in [1.11,1.887]:
        sign.box((x+.039,y,z+dz),(.009,1.626,.009),alloy)
    add('Lasserre · address blade',sign,.002)
    label('Frederic Lasserre',(x+.042,y,z+1.704),.193,white)
    label('Building',(x+.042,y-.353,z+1.491),.193,white)
    label('6333 Memorial Road',(x+.042,y,z+.989),.119,white)
    block('Blade footings',(x,y,z+1),(.118,1.892,2.05))
    rack=Form()
    for i in range(4):
        x,y=-110.704,106.6+i*1.158
        # low inverted U, individually seated on the approach grade
        z=ground(x,y)
        points=[(x-.396,y,z-.08)]
        for s in [-1,1]:
            for j in range(6):
                a=(j if s<0 else 5-j)*math.pi/10
                points.append((x+s*(.285+.111*math.cos(a)),y,z+.672+.111*math.sin(a)))
            zg=ground(x+s*.396,y)+.009
            rack.stem((x+s*.396,y,zg-.04),(x+s*.396,y,zg),.072,.072,pewter,14)
        points.append((x+.396,y,z-.08))
        for p,q in zip(points,points[1:]):
            rack.stem(p,q,.026,.026,pewter,10)
        block('Bicycle stand',(x,y,z+.391),(.884,.081,.782))
    add('Lasserre · galvanized bicycle loops',rack)
    for name,x,y,target,lens in [('ArtsFront',-94.66,179.87,(-107.1,167.7,91.61),21.4),
                                 ('ArtsPath',-97.17,118.76,(-113.5,104.89,93.54),23.4)]:
        camera(col,name,(x,y,ground(x,y)+1.63),target,lens).parent=frame
    bpy.context.view_layer.update()
    return dict(bricks=units,studio_lights=lights_count,entries=3,bike_loops=4,
                camera_names=['ArtsFront','ArtsPath'],uids=['VBL10315','VBL10042'])

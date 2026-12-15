"""Old Auditorium VBL10335. Exterior in the Garden metre frame.
Sources: UBC School of Music, https://music.ubc.ca/old-auditorium-at-100/
(2007 doors photograph); UBC Studios 2019 R07, R10, W10, CIHM0ogKEICAgIDavcj4BQ
and CIHM0ogKEICAgIDanYT14AE. UBCV building_entraces and landscape_hard 692.
Keep the archival mass and old bays. Estimated fittings and upper windows.
"""
import math,random
from math import sin,cos,tau,hypot,atan2
import bpy,bmesh
import numpy as np
from mathutils import Matrix,Vector
from Campus_Access import Grade,group,camera
from Maquette import Form
from Mall_North import _lay
import Garden_Materials as gm

SCANS={'Theatre | Ochre render':('Architecture/concrete_wall_007_base.jpg',[1.51,1.279,.928]),
       'Theatre | Plinth':('Architecture/concrete_wall_007_base.jpg',[1.18,.989,.784]),
       'Theatre | Stained oak':('Architecture/fine_grained_wood_base.jpg',[.295,.127,.071]),
       'IBLC | Granite':('Architecture/granite_wall_base.jpg',[1.12]*3)}


def build(scene):
    col=group(scene,'62 | Main Mall · Auditorium','TheatreMall')
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    tin=Grade(scene)
    shell=next(o for o in scene.objects if o.name.startswith('BLD_AUDI_'))
    assert shell['uid']=='VBL10335'
    M=world.inverted()@shell.matrix_world
    V=[M@v.co for v in shell.data.vertices]
    assert abs(V[2].x+157.093)<.004 and abs(V[50].y-44.597)<.004
    col['source_uid']=shell['uid']
    col['sources']='Old Auditorium at 100, 2007 entrance. UBC Studios R07, R10, W10. Recess and grade from v012.'
    r=random.Random(10335)
    def hit(x,y):return tin.hit(*(world@Vector((x,y,0))).xy)
    def g(x,y):return hit(x,y)[0]
    def put(f,title,edge=0):
        o=gm.asset(col,'AUDI | '+title,f,edge,np.mean(f.v,axis=0))
        o.parent=frame
        if edge:o.modifiers[0].segments=2
        return o
    def solid(title,p,size,axis='Z',turn=0):
        o=bpy.data.objects.new('AUDI | '+title,None)
        col.objects.link(o)
        o.parent=frame;o.location=p;o.empty_display_size=.031
        o['collider']='box';o['size_m']=list(size)
        o.rotation_euler=Matrix.Rotation(turn,3,axis).to_euler()
    def use(name,tile=1):
        key='aud_'+name
        gm.materials[key]=bpy.data.materials[name]
        gm.meters[key]=tile
        return key
    def tinted(source,name,tile):
        m=bpy.data.materials[source].copy()
        m.name='Theatre | '+name
        gain=SCANS[m.name][1]
        mx=next(n for n in m.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        mx.inputs[2].default_value=(*gain,1.)
        return use(m.name,tile)
    plaster=tinted('Garden | Coping','Ochre render',2.38)
    base=tinted('Garden | Coping','Plinth',1.84)
    oak=tinted('Garden | Cedar','Stained oak',1.45)
    slate=use('Garden | Slate')
    metal=use('Garden | Pewter')
    shade=use('IBLC | Shadow')
    cream=use('IBLC | Porcelain')
    brass=use('IBLC | Brass')
    red=use('Sedgewick | Brick3')
    pewter=use('Learners | zinc')
    lit=use('Barber | Opal')
    bronze=use('CHEM | Oxidized bronze')
    granite=use('IBLC | Granite',2.16)
    cast=use('Garden | Cast',3.7)
    panes=[use('Street | Reflected daylight '+str(i)) for i in [0,1,3,4]]
    roof=V[0].z
    masonry=Form();trim=Form();glass=Form();iron=Form();landing=Form()
    doors=Form();porch=Form();lights=Form()
    metrics=dict(sashes=0,vents=0,side_doors=0,lanterns=0)

    # Counter-clockwise roof perimeter. Every panel sits in front of the
    # 144 mm relief on the old cladding, even on non-orthogonal returns.
    class Face:
        def __init__(self,a,b):
            self.p=Vector((*V[a].xy,0))
            diff=V[b]-V[a]
            self.n=diff.length
            self.angle=atan2(-diff.x,diff.y)
            self.R=Matrix.Rotation(self.angle,3,'Z')
        def xyz(self,d,u,z):return self.p+self.R@Vector((d,u,z))
        def box(self,f,d,u,z,w,l,h,k,turn=0):
            f.box(self.xyz(d,u,z),(w,l,h),k,self.R@Matrix.Rotation(turn,3,'X') if turn else self.R)
        def wall(self):
            u=self.n*.5
            self.box(masonry,.059,u,(roof+82.36)/2,.275,self.n+.381,roof-82.36,plaster)
            self.box(masonry,.129,u,84.721,.203,self.n+.452,4.861,base)
            self.box(trim,.223,u,87.135,.101,self.n+.48,.084,base)
            self.box(trim,.245,u,87.193,.109,self.n+.51,.031,red)
            for z,d,w,h,k in [(roof-.172,.201,.146,.215,base),(roof-.043,.178,.318,.089,metal),
                              (roof+.017,.115,.427,.037,pewter)]:
                self.box(trim,d,u,z,w,self.n+.312,h,k)
            if self.n>1.85:
                self.box(trim,.187,u,96.038,.126,self.n+.458,.069,base)
                self.box(trim,.191,u,96.173,.172,self.n+.422,.073,plaster)
                solid('Perimeter',self.xyz(.107,u,86.1),(.288,self.n,7.7),'Z',self.angle)
        def window(self,u,z,n=3,h=2.26,w=.815,rows=6):
            metrics['sashes']+=1
            L=n*w
            self.box(glass,.224,u,z+h/2,.071,L+.199,h+.178,shade)
            for i in range(n):
                a=u-L/2+w*(i+.5)
                self.box(glass,.271,a,z+h/2,.032,w-.059,h-.058,r.choice(panes))
                for b in [-.5,.5]:
                    self.box(trim,.32,a+b*(w-.1),z+h/2,.077,.05,h,cream)
                self.box(trim,.307,a,z+h/2,.039,.022,h,cream)
                for j in range(rows+1):
                    self.box(trim,.316,a,z+j*h/rows,.062,w-.09,.055 if j in [0,rows,rows//2] else .021,cream)
            for j in range(n+1):
                self.box(trim,.303,u-L/2+w*j,z+h/2,.147,.065,h+.103,oak)
            self.box(trim,.36,u,z-.089,.212,L+.336,.114,oak)
            self.box(trim,.377,u,z-.034,.229,L+.393,.04,red)
            self.box(trim,.296,u,z+h+.081,.133,L+.204,.064,base)
        def vent(self,u,z):
            metrics['vents']+=1
            self.box(glass,.256,u,z,.066,.618,.495,shade)
            for i in range(8):
                self.box(iron,.311,u,z-.221+.063*i,.129,.576,.034,base)
        def exit(self,u):
            metrics['side_doors']+=1
            z=g(*self.xyz(.39,u,0).xy)+.038
            self.box(doors,.244,u,z+1.264,.107,1.32,2.564,shade)
            self.box(doors,.322,u,z+1.088,.112,1.109,2.157,oak)
            for k in range(3):
                self.box(glass,.316,u+.353*(k-1),z+2.347,.092,.312,.28,panes[1])
            self.box(iron,.436,u+.414,z+1.061,.129,.056,.32,brass)
            self.box(trim,.377,u,z+.005,.332,1.28,.063,granite)
        def lamp(self,u,z):
            for d,L,k in [(.265,.41,bronze),(.344,.325,lit)]:
                self.box(lights,d,u,z,.127,L,L,k,tau/8)
            self.box(lights,.425,u,z,.04,.035,.464,bronze)
            self.box(lights,.387,u,z+.086,.147,.489,.068,bronze)
    ring=[0,1,2,50,51,46,47,40,41,42,54,34,35,36,30,31,26,24,25,20,21,14,15,16,10,11,6,7]
    faces={}
    for i,j in zip(ring,ring[1:]+ring[:1]):
        f=faces[i]=Face(i,j)
        f.wall()
    for i in [0,51,46,7]:
        f=faces[i];u=f.n*.5
        f.window(u,85.255,3,1.57,.851,4)
        f.window(u,88.088,3,2.357,.926,6)
        f.window(u,92.121,3,2.336,.926,6)
        f.vent(.968,86.433)
        f.vent(f.n-.963,86.433)
        f.lamp(1.13,90.46)
        f.lamp(f.n-1.12,90.46)
    for i,u in [(40,1.87),(34,2.23),(31,1.91),(20,.76),(21,14.39),(14,16.65),(16,8.584),(11,1.67)]:
        faces[i].exit(u)
    for i in [42,36,24,14,16,21]:
        f=faces[i]
        # Ventilated blind walls between projecting egress bays.
        n=round(f.n/4.2)
        for j in range(n):
            u=(j+.5)*f.n/n
            f.vent(u,94.279)
            if i in (14,21) and abs(u-(16.65 if i==14 else 14.39))>2.4:
                f.window(u,86.28,2,1.85,.745,4)
            if j:
                f.box(masonry,.273,j*f.n/n,91.317,.301,.529,12.71,plaster)
                f.box(trim,.309,j*f.n/n,97.706,.401,.611,.096,metal)
        f.lamp(.875,89.18)

    # The 2007 entrance has three shallow arches over a recessed porch.
    # Two narrow stepped buttresses and a dark brass lantern on each axis.
    C=(V[2].y+V[50].y)*.5
    Z=87.258
    X=-153.878
    back=-156.81
    width=V[50].y-V[2].y
    def box(f,x,u,z,d,w,h,k,R=None):
        f.box((x,C+u,Z+z),(d,w,h),k,R)
    def arch(f,x,u,span,spring,bow,top,depth,k):
        for j in range(24):
            a=j/12-1;b=(j+1)/12-1
            v=[(d,C+u+span*.5*t,Z+zz) for d in (x-depth*.5,x+depth*.5)
               for t,zz in [(a,spring+bow*(1-a*a)),(b,spring+bow*(1-b*b)),(b,top),(a,top)]]
            f.add(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
    for i,u in enumerate([-3.046,0.,3.046]):
        arch(porch,X-.22,u,2.196,3.033,.207,4.947,.476,plaster)
        faces[2].window(width*.5+u*.706,92.79,2,2.611,.747,6)
        faces[2].window(width*.5+u*.706,96.892,2,1.783,.747,4)
        if i!=1:faces[2].window(width*.5+u,88.468,2,1.329,.815,3)
    # Continuous coping and drip channel with runoff below the edge.
    box(porch,X-1.63,0,4.811,2.465,width,.263,base)
    for z,d,h,k in [(4.922,.278,.168,base),(4.988,.365,.051,metal),(5.026,.424,.039,pewter)]:
        box(trim,X-.03,0,z,d,width+.162,h,k)
    for i,u in enumerate([-4.412,-1.523,1.523,4.412]):
        w=.851 if i in [1,2] else .538
        box(porch,X-.22,u,2.443,.476,w,5.001,plaster)
        solid('Arcade pier',(X-.158,C+u,Z+1.853),(.669,w,3.815))
        if i in [0,3]:continue
        box(porch,X+.142,u,2.082,.341,.533,4.206,plaster)
        box(porch,X+.294,u,1.245,.395,.59,2.515,base)
        solid('Pier shoe',(X+.322,C+u,Z+1.198),(.432,.579,2.499))
        for zz,xx in [(2.543,.292),(4.198,.153)]:
            box(trim,X+xx,u,zz,.482,.667,.069,metal,Matrix.Rotation(.382,3,'Y'))
            box(trim,X+xx+.218,u,zz-.088,.042,.665,.061,bronze)
        if i==1:
            box(iron,X+.497,u,2.121,.042,.113,.206,bronze)
            for j in range(5):box(iron,X+.523,u,2.062+j*.029,.021,.047,.013,pewter)
    def light(x,u,z):
        metrics['lanterns']+=1
        def stem(z0,z1,r1,r2,k):
            lights.stem((x,C+u,Z+z+z0),(x,C+u,Z+z+z1),r1,r2,k,6)
        stem(-.214,.215,.098,.165,lit)
        for z0,z1,r0,r1 in [(-.278,-.217,.058,.119),(-.231,-.192,.121,.12),
                            (.202,.243,.188,.196),(.241,.355,.19,.027),(.344,.401,.03,.018)]:
            stem(z0,z1,r0,r1,bronze)
        for i in range(6):
            a=tau*i/6
            lights.stem((x+.111*cos(a),C+u+.111*sin(a),Z+z-.215),
                       (x+.176*cos(a),C+u+.176*sin(a),Z+z+.211),.012,.013,bronze,6)
    for u in [-1.523,1.523]:
        box(iron,X+.338,u,3.162,.077,.164,.335,bronze)
        box(iron,X+.46,u,3.095,.264,.058,.069,bronze)
        light(X+.582,u,3.379)
        # Rust wash beneath the aged fixings.
        for j in range(4):
            h=r.uniform(.147,.423)
            box(porch,X+.316,u+r.uniform(-.049,.056),3.005-h/2,.007,.011,h,red)
    box(iron,X-1.363,0,3.826,.023,.023,1.866,bronze)
    light(X-1.363,0,2.956)
    box(trim,X+.037,0,4.037,.06,1.223,.243,slate)
    def lettering(body,u,z,size):
        cv=bpy.data.curves.new('Theatre text','FONT')
        cv.body=body;cv.align_x='CENTER';cv.align_y='CENTER'
        cv.size=size;cv.resolution_u=3;cv.extrude=.003
        tmp=bpy.data.objects.new('Door plate',cv);col.objects.link(tmp)
        try:me=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(cv)
        me.transform(Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))))
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-9],context='FACES')
        bm.to_mesh(me);bm.free()
        me.update();me.materials.append(gm.materials[cream])
        ob=bpy.data.objects.new('AUDI | '+body,me);col.objects.link(ob)
        ob.location=(X+.073,C+u,Z+z);ob.parent=frame
    lettering('6344',-.29,4.031,.245)
    lettering('Memorial',.283,4.084,.099)
    lettering('Road',.215,3.989,.099)
    # Recessed four-light doors and matching fixed lights either side.
    box(doors,back,0,1.471,.109,3.341,2.937,oak)
    for i in range(4):
        u=(i-1.5)*.806
        box(doors,back+.069,u,1.079,.064,.784,2.155,oak)
        box(doors,back+.102,u,1.66,.034,.603,.713,shade)
        for a in [-1,1]:
            for b in [-1,1]:
                box(glass,back+.132,u+.151*a,1.66+.178*b,.022,.267,.316,panes[(i+1)%3])
            box(doors,back+.125,u+.159*a,.663,.041,.271,.93,bronze)
            box(doors,back+.148,u+.159*a,.663,.034,.201,.875,oak)
        if i in [1,2]:
            box(iron,back+.157,u,.068,.033,.75,.103,pewter)
            box(iron,back+.18,u+(.322 if i==1 else -.322),1.052,.119,.053,.338,brass)
    for i in range(10):
        u=(i-4.5)*.32
        L=.628-.216*(u/1.51)**2
        box(glass,back+.095,u,2.28+L*.5,.055,.304,L,panes[2])
        box(doors,back+.135,u-.156,2.28+L*.5,.049,.027,L+.013,cream)
    arch(doors,back+.125,0,3.338,2.667,.271,3.051,.106,oak)
    for u in [-1.65,1.65]:
        box(trim,back+.125,u,1.332,.171,.109,2.662,oak)
    box(iron,back+.167,0,.019,.288,3.39,.043,metal)
    for i in range(4):
        box(iron,back+.103+i*.051,0,.044,.014,3.385,.007,pewter)
    block_depth=X-back
    box(landing,(X+back)/2+.185,0,-.309,block_depth+.687,width,.615,granite)
    solid('Porch',(back+block_depth/2+.267,C,Z-.272),(block_depth+.538,width,.544))

    # Fit two exposed treads above the graded walk. The side return to
    # the ramp is flush with the porch and fits entirely on hardscape 692.
    edge=X+.525
    rise=.147
    T=.351
    U=2.43
    L=width/2+U
    for j in [1,2]:
        x=edge+(j-.5)*T
        top=Z-rise*j
        box(landing,x,U-L/2,top-Z-.27,T,L,.464,base)
        for k in range(7):
            box(landing,x+.014,U-L*(k+.5)/7,top-Z-.025,T+.021,L/7-.006,.049,granite)
            box(landing,x+.184,U-L*(k+.5)/7,top-Z-.021,.039,L/7-.009,.021,cast)
    solid('Entrance stair',(edge+1.5*T,C+U-L/2,Z-1.5*rise-.035),
          (3*hypot(T,rise),L,.084),'Y',atan2(rise,T))
    ramp_x=-152.794
    span=1.562
    start=44.51
    end=59.58
    drop=Z-g(ramp_x,end)-.006
    run=end-start
    pitch=-atan2(drop,run)
    hyp=hypot(run,drop)
    def level(y):return Z-(y-start)*drop/run
    x0=ramp_x-span*.5
    x1=ramp_x+span*.5
    y0=C+U
    landing.box(((x1+edge)/2-.02,(y0+start)/2,Z-.346),(x1-edge+.044,start-y0,.692),cast)
    solid('Upper turn',((x1+edge)/2,(y0+start)/2,Z-.212),(x1-edge,start-y0,.424))
    rot=Matrix.Rotation(pitch,3,'X')
    for j in range(12):
        y=start+run*(j+.5)/12
        landing.box((ramp_x,y,level(y)-.035),(span,hyp/12-.005,.07),cast,rot)
    landing.box((ramp_x,start+run*.5-.022,level(start+run*.5)-.426),(span-.02,hyp,.765),granite,rot)
    solid('Ramp',(ramp_x,start+run*.5-.008,level(start+run*.5)-.065),(span,hyp,.13),'X',pitch)
    for x in [x0+.076,x1-.076]:
        def rail(y,z,y2,z2,rad):
            iron.stem((x,y,z),(x,y2,z2),rad,rad,metal,12)
        for i in range(11):
            y=start+run*i/10
            z=level(y)
            rail(y,z-.031,y,z+.961,.022)
            rail(y,z-.003,y,z+.023,.065)
        for h in [.169,.638,.963]:
            rail(start, Z+h,end,level(end)+h,.024)
        solid('Tubular rail',(x,start+run*.5,level(start+run*.5)+.473),(.056,hyp,.973),'X',pitch)
        if x>ramp_x:
            rail(y0+.02,Z-.084,y0+.02,Z+.961,.024)
            for h in [.169,.638,.963]:rail(y0+.02,Z+h,start,Z+h,.024)
            solid('Turn rail',(x,(y0+start)*.5,Z+.47),(.053,start-y0,.968))
    # Small corner grille, rain leaders, joint shadows and downpipe straps.
    for u in [-14.526,-4.864,4.919,14.837]:
        x=-153.605
        y=C+u
        bottom=g(x,y)+.115
        iron.stem((x,y,bottom),(x,y,roof-.241),.054,.054,metal,14)
        for z in np.arange(bottom+.18,roof-.176,1.59):
            iron.stem((x,y,z),(x,y,z+.056),.063,.063,bronze,14)
            iron.box((x-.135,y,z+.027),(.195,.092,.052),bronze)
        iron.stem((x,y,roof-.241),(x-.201,y,roof-.073),.054,.055,metal,14)
        iron.stem((x,y,bottom),(x+.121,y,bottom-.087),.054,.056,bronze,14)
    def grades(_,xy):
        p=xy.reshape(-1,2)
        h=np.asarray([hit(x,y)[:2] for x,y in p])
        assert np.all(h[:,1]==17),p[h[:,1]!=17][:3]
        return h[:,0].reshape(xy.shape[:-1])
    n=_lay(col,frame,(24.741,60.522,-152.974,-149.63,-152.974,-149.63),
           'Auditorium passage',grades,np.random.default_rng(10335))
    stones=col.objects[-1]
    stones.name=stones.data.name='AUDI | Passage · staggered grey brick'
    stones['ground_source']='UBCV landscape_hard 692, Grade +5 mm, outside the OAB threshold'
    for tag in ['field_units','border_units']:
        stones[tag]=stones['north_'+tag]
        del stones['north_'+tag]
    put(masonry,'Ochre stucco over retained walls')
    put(trim,'Double string courses and sash bars')
    put(glass,'Dark reflected lights')
    put(doors,'Recessed stained oak and transom',.002)
    put(iron,'Patinated rails, roof drains and bronze',0)
    put(porch,'Three shallow arches and piers')
    put(lights,'Six-sided lanterns and diamond sconces')
    put(landing,'Portico apron and ramp',.003)
    for name,x,y,u,v,z,lens in [('TheatreFront',-150.067,39.628,-154.168,40.076,89.477,14.4),
                               ('TheatrePath',-150.671,55.167,-153.946,44.293,89.741,19.5)]:
        assert hit(x,y)[1]==17
        eye=g(x,y)+1.647
        camera(col,name,(x,y,eye),(u,v,z),lens).parent=frame
    bpy.context.view_layer.update()
    return dict(uid=shell['uid'],apron_z=Z,arches=3,entry_width_m=round(width,3),
                ramp_m=round(run,3),ramp_slope=round(drop/run,5),
                pavers=n,area_m2=round(stones['horizontal_area_m2'],3),
                colliders=sum('collider' in ob for ob in col.objects),
                cameras=['TheatreFront','TheatrePath'],**metrics)

"""VBL10044, Frank Forward Building. Garden coordinates with survey roof
and mass preserved. UBC doors 1272 and 377, walks 867/6895 and 396/5900,
landscape 1846/1761, local observation F19. Exterior study only.
North and south elevation photographs, UBC Materials Engineering and
Built Rain City, inform the terracotta, lab and office bays and south towers.
 https://mtrl.ubc.ca/department/contact/
 https://www.builtraincity.com/buildings/2017/10/16/frank-a-forward-building
Brick screen references the George Norris entrance installation catalogued
by the Belkin. The relief here is an original geometric study, not a tracing.
 https://belkin.ubc.ca/wp-content/uploads/2024/02/Belkin-Public-Art-Map-2024-reader_FINAL.pdf
Side returns, overhang, service gates and stair dimensions are estimates.
"""
from math import sin,cos,pi,tau,hypot,atan2
import random
import bpy
import numpy as np
from mathutils import Vector,Matrix
from Campus_Access import Grade,group,camera
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm

STONE={'Oxblood':(.693,.349,.234),'Fawn':(.977,.647,.458),'Kiln':(.815,.479,.322),
       'Bloom':(1.102,.832,.618),'Mortar':(.702,.603,.535),'Soot':(.306,.205,.159),
       'Clay':(.694,.276,.147),'Oxide':(.521,.179,.1),'Honey':(1.063,.554,.173),
       'Dark fire':(.341,.162,.103),'Ash':(.417,.357,.332),'Sand':(1.234,1.286,1.367)}
SCANS={'Forward | '+k:('Architecture/concrete_wall_007_base.jpg',list(v)) for k,v in STONE.items()}
SCANS['Earth | Broom finish']=('Architecture/concrete_wall_007_base.jpg',[1.18,1.153,1.10])

def build(scene):
    col=group(scene,'79 | Stores Road · Frank Forward','ForwardMall')
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    tin=Grade(scene)
    def shell(code,uid):
        ob=next(o for o in scene.objects if o.name.startswith('BLD_'+code+'_'))
        assert ob['uid']==uid
        m=world.inverted()@ob.matrix_world
        return [m@v.co for v in ob.data.vertices]
    F=shell('FORW','VBL10044')
    top=F[0].z
    assert abs(F[0].x+148.329)<.012 and abs(top-120.171)<.013
    col['source']='UBCV FORW 10044 / 1272, 377; UBC MTRL; F19; Built Rain City 2017.'
    r=random.Random(10044)
    def g(x,y):return tin(*(world@Vector((x,y,0))).xy)
    def put(f,title,edge=0):
        o=gm.asset(col,'Forward | '+title,f,edge,np.mean(f.v,axis=0))
        o.parent=frame
        if edge:o.modifiers[0].segments=2
        return o
    def solid(title,p,size,rot=0,axis='Z'):
        o=bpy.data.objects.new('Forward | '+title,None)
        col.objects.link(o)
        o.parent=frame;o.location=p;o.empty_display_size=.031
        o['collider']='box';o['size_m']=list(size)
        o.rotation_euler=Matrix.Rotation(rot,3,axis).to_euler()
    def use(name,tile=1):
        key='fw_'+name
        gm.materials[key]=bpy.data.materials[name]
        gm.meters[key]=tile
        return key
    def tinted(source,name,tile):
        path='Forward | '+name
        mat=bpy.data.materials.get(path)
        if mat is None:
            mat=bpy.data.materials[source].copy()
            mat.name=path
            mx=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
            mx.inputs[2].default_value=(*SCANS[path][1],1)
        return use(path,tile)
    def finish(name,colour,rough,metal):
        key='fw_'+name
        mat,bs=gm.basic(key,colour,rough,metal,'Forward | '+name)
        if rough<.3:bs.inputs['Coat Weight'].default_value=.39
        return key


    rust,fawn,kiln,salt,mortar,soot,clay,oxide,honey,char,ash,sand=[tinted('Garden | Coping',k,2.41) for k in STONE]
    panel=use('Earth | Broom finish',3.33)
    stone=use('Garden | Coping',3.4)
    cast=use('Garden | Cast',3.82)
    white=use('IBLC | Porcelain')
    dark=use('Garden | Slate')
    black=use('IBLC | Shadow')
    zinc=use('Learners | zinc')
    alu=use('Garden | Aluminium')
    opal=use('Barber | Opal')
    panes=[use('Street | Reflected daylight '+str(i)) for i in range(5)]


    blue=finish('UBC navy',(.009,.035,.117),.31,.15)
    copper=finish('Burnished bronze',(.196,.131,.071),.365,.54)
    steel=finish('Charcoal',(.046,.055,.064),.411,.631)
    purple=finish('Cycle enamel',(.115,.024,.061),.309,.229)
    gold=finish('Safety band',(.857,.461,.062),.44,.153)
    scarlet=finish('Valve red',(.401,.026,.021),.53,.197)
    pale=finish('Pale shade',(.197,.279,.283),.254,.129)
    def glass():return r.choice([panes[1],panes[0],panes[1],panes[3],panes[4]])
    def letters(body,x,y,z,width,mat,angle=0):
        t=bpy.data.curves.new('Forward temporary','FONT')
        t.body=body;t.align_x=t.align_y='CENTER'
        t.space_character=1.06;t.resolution_u=3;t.extrude=.012
        o=bpy.data.objects.new('Forward temporary',t)
        col.objects.link(o)
        try:
            mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.curves.remove(t)
        scale=width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        for v in mesh.vertices:
            u,h,q=v.co*scale
            v.co=(q,u,h)
        mesh.update()
        coords=[tuple(v.co) for v in mesh.vertices]
        faces=[tuple(t.vertices) for t in mesh.loop_triangles if t.area>1.e-11]
        mesh.clear_geometry();mesh.from_pydata(coords,[],faces)
        mesh.update();mesh.materials.append(gm.materials[mat])
        obj=bpy.data.objects.new('Forward | '+body,mesh)
        col.objects.link(obj);obj.location=(x,y,z);obj.parent=frame;obj.rotation_euler.z=angle



    def box(f,x,y,z,w,d,h,k):f.box((x,y,z),(w,d,h),k)
    def pipe(f,p,q,rad,k=steel,n=8):f.stem(p,q,rad,rad,k,n)
    def beam3(f,p,q,wide,deep,k):
        p,q=Vector(p),Vector(q)
        f.box((p+q)/2,(wide,deep,(q-p).length),k,(q-p).to_track_quat('Z','Y').to_matrix())
    def incline(f,x1,y1,z1,x2,y2,z2,w,depth,k,label):
        a=Vector((x1,y1,z1));b=Vector((x2,y2,z2))
        dx=x2-x1;dy=y2-y1
        assert dx==0 or dy==0
        axis='Y' if dx else 'X'
        tilt=atan2((z1-z2 if dx else z2-z1)*(1 if (dx or dy)>0 else -1),abs(dx or dy))
        rot=Matrix.Rotation(tilt,3,axis)
        size=((b-a).length,w,depth) if dx else (w,(b-a).length,depth)
        c=(a+b)/2+rot@Vector((0,0,-depth*.5))
        if f is not None:f.box(c,size,k,rot)
        solid(label,c,size,tilt,axis)
    metrics=dict(motifs=0,windows=0,paving=0,racks=0,bricks=0,screen_bays=0)
    paving=Form();metal=Form();lights=Form();site=Form();way=Form()
    windows=Form();trim=Form();wall=Form();roof=Form();boards=Form()
    def pavement(x0,x1,y0,y1,n,m,skew=0.):
        # Individual saw-cut panels. The existing collision terrain is
        # continuous below this 13 mm nominal finish.
        def P(i,j,s,t):
            x=x0+(x1-x0)*i/n+s
            y=y0+(y1-y0)*j/m+skew*i/n+t
            return x,y,g(x,y)+.013
        for i in range(n):
            for j in range(m):
                pts=[P(i,j,.004,.004),P(i+1,j,-.004,.004),P(i+1,j+1,-.004,-.004),P(i,j+1,.004,-.004)]
                k=r.choice((stone,panel,panel))
                paving.add(pts+[(x,y,z-.073) for x,y,z in pts],
                   [(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
                metrics['paving']+=1
    faces=Form();bond=Form();trim=Form();glazing=Form();entries=Form();mural=Form();steps=Form()
    beam=use('Garden | Cedar',2.36)
    bronze=finish('Deep bronze',(.115,.082,.061),.341,.567)
    chalk=finish('Sun bleached shade',(.474,.435,.369),.739,0)
    def brickface(x,y,distance,z0,z1,angle=0,close=True):
        # x,y are the mortar plane and the south end in east-facing space.
        # The material projection follows the cardinal wall axes in metres.
        R=Matrix.Rotation(angle,3,'Z')
        O=Vector((x,y,0))
        faces.box(O+R@Vector((-.102,distance/2,(z0+z1)/2)),(.204,distance,z1-z0),mortar,R)
        pitch=.091 if close else .106
        courses=round((z1-z0)/pitch)
        h=(z1-z0)/courses
        n=round(distance/(.254 if close else .282))
        dx=distance/n
        for row in range(courses):
            z=z0+h*row
            for i in range(n+row%2):
                start=(i-(row%2)*.5)*dx
                u=max(0.,start)+.0048;v=min(distance,start+dx)-.0048
                # Dark iron-rich patches, mortar efflorescence along edges
                # and irregular washed bands directly below the parapet.
                a=.5+.24*sin(u*3.31+.97*z)+.26*cos(z*1.64-.61*u)
                d=min(u,distance-v)
                near=min(z-z0,z1-z)
                k=r.choice((rust,rust,kiln,kiln,fawn,kiln))
                if d<.47 and r.random()<.235+a*.38:k=salt
                if near<.199 and a>.57:k=fawn
                if z1-z<.125+a**4*.64 and r.random()<.36:k=soot
                if z<z0+.385 and r.random()<.5:k=soot
                q=r.uniform(.0058,.009)
                bond.add([O+R@Vector((q,b,t)) for b,t in ((u,z+.004),(v,z+.004),(v,z+h-.004),(u,z+h-.004))],
                         [(0,1,2,3)],k)
                metrics['bricks']+=1

    # Follow all survey edges including the seven changes of direction in
    # the loading court. u increases toward the viewer's right. q faces out.
    xy=[(-143.652,-615.049),(-143.661,-601.569),(-168.175,-601.447),
        (-168.178,-611.242),(-172.093,-611.236),(-172.092,-609.807),
        (-190.248,-609.819),(-190.252,-616.153),(-192.079,-616.153),
        (-192.075,-640.987),(-185.562,-640.987),(-185.562,-643.717),
        (-179.135,-643.716),(-179.136,-639.852),(-177.04,-639.851),
        (-177.038,-649.082),(-166.818,-649.081),(-166.822,-622.297),
        (-160.644,-622.296),(-160.645,-619.926),(-148.329,-619.933),
        (-148.335,-616.329),(-149.774,-616.324),(-149.775,-614.644),
        (-147.997,-614.639),(-147.995,-615.06)]
    def at(x,y,ang):
        R=Matrix.Rotation(ang,3,'Z');p=Vector((x,y,0.))
        def place(group,q,u,z,w,d,h,k):
            group.box(p+R@Vector((q,u,z)),(w,d,h),k,R)
        return place
    def elevation(j,x,y,xx,yy):
        w=hypot(xx-x,yy-y)
        ang=atan2(x-xx,yy-y)
        A=at(x,y,ang)
        R=Matrix.Rotation(ang,3,'Z')
        def brick(q,u,z,d,h,near=True):
            p=Vector((x,y,0))+R@Vector((q,u,0))
            brickface(p.x,p.y,d,z,z+h,ang,near)
        # F19: seven broad lab bays, five lower northern window bands.
        # West offices: much narrower vertical light slots and deep fins.
        n={0:4,1:7,3:1,5:16,8:17,13:1,16:6,17:2,19:4}.get(j,0)
        office=j in (5,8)
        tight=j in (3,4,21,22,23,24,25)
        depth=.061 if tight else .162
        ground=89.087
        A(faces,depth/2,w/2,(ground+top)/2,depth,w+.016,top-ground,kiln)
        A(trim,depth*.5,w/2,top+.058,depth+.221,w+.077,.149,ash)
        if not n:
            if tight:
                if w>1.2:brick(depth+.011,0.,92.866,w,6.237)
            else:
                if j in (2,6,9,11,15,20):brick(depth+.026,0.,89.71,w,9.866,False)
                for iz in range(8):
                    z=90.044+iz*3.724
                    A(faces,depth+.005,w*.5,z+1.752,.023,w-.004,3.567,r.choice((kiln,kiln,fawn)))
            for z in (94.686,99.096,103.506,107.916,112.326,116.736):
                A(trim,depth+.041,w*.5,z,.111,w+.063,.199,sand)
            # Black runoff below caps and at selected corners.
            for _ in range(round(w*2.1)):
                h=r.uniform(.175,.906)
                A(faces,depth+.031,r.uniform(.025,w-.025),top-h*.5,.021,r.uniform(.034,.151),h,r.choice((soot,ash,rust)))
            return
        gap=.212 if tight else (.188 if office else .337)
        pitch=(w-2*gap)/n
        blade=.339 if office else .311
        projection=.213 if tight else (.816 if office else .606)
        N=1 if office else (3 if pitch<4 else 4)
        for i in range(n+1):
            if tight:break
            u=gap+i*pitch
            A(faces,projection/2,u,103.33,projection,blade,28.576,kiln)
            brick(projection+.013,u-blade/2,90.119,blade,27.517,False)
            for k in range(6):
                A(trim,projection/2,u,94.686+k*4.41,projection+.069,blade+.027,.204,sand)
            A(trim,projection/2,u,117.68,projection+.029,blade+.017,.122,ash)
            if j in (1,5) and i in (0,n):
                A(faces,.358,u,104.812,.687,.316,31.165,kiln)
                A(trim,.368,u,120.425,.744,.355,.122,ash)
        for k in range(6):
            topz=94.686+k*4.41
            A(trim,depth+.041,w/2,topz,.117,w+.031,.188,sand)
            if not k and j in (1,3,19):continue
            for i in range(n):
                winw=pitch-.397
                if tight:winw=pitch-.282
                u=gap+(i+.5)*pitch
                h=2.582 if office else 1.461
                if not k:h=1.671
                if tight:h=2.693
                z=topz-.195-h/2
                A(trim,.222,u,z,.101,winw+.127,h+.117,bronze)
                for part in range(N):
                    s=u+winw*((part+.5)/N-.5)
                    A(glazing,.272,s,z,.035,winw/N-.04,h,glass())
                    if office or tight:
                        A(trim,.301,s,z-.271,.057,winw/N-.018,.061,bronze)
                        if r.random()<.47:
                            level=r.uniform(.216,1.171)
                            A(glazing,.297,s,z+h/2-level/2,.017,winw/N-.086,level,r.choice((pale,chalk)))
                    metrics['windows']+=1
                A(trim,.235,u,z-h/2-.098,.264,winw+.096,.133,sand)
                if j in (1,5) and k in (1,2):
                    start=topz-4.41+.114
                    brick(.181,u-winw*.5,start,winw,topz-h-.362-start)
                if j in (1,5):
                    for sg in (-1,1):
                        A(trim,.192,u+sg*(winw/2-.113),topz+.154,.033,.016,.105,soot)
        if j in (1,5,16,19):
            brick(.183,.014,116.871,w-.031,3.208,False)
        metrics['screen_bays']+=n
    for i,a in enumerate(xy):elevation(i,*a,*xy[(i+1)%len(xy)])
    # Traces of runoff and paired louvres at the blank return into the court.
    for z in (94.67,99.1,103.51,107.92,112.33,116.74):
        box(trim,-168.446,-602.141,z-2.219,.117,.478,4.173,dark)
        for j in range(36):box(trim,-168.511,-602.14,z-.278-j*.109,.066,.487,.052,bronze)

    # North screen and the sheltered flight. The older GIS surface falls
    # away behind the first step. A new landing bridges that low patch.
    xc=-170.253;wallx=-172.008;lo=-610.73;hi=-597.697;head=99.638
    for sign in (-1,1):
        brickface(wallx+sign*.216,lo if sign==1 else hi,hi-lo,90.473,head,0 if sign==1 else pi)
    box(trim,wallx,(lo+hi)*.5,head+.068,.456,hi-lo+.017,.157,ash)
    solid('Brick screen',(wallx,(lo+hi)*.5,95.004),(.512,hi-lo,9.379))
    # Sculptural fired block, inset pipe ends and angular terracotta laid in
    # counter-rotating rosettes. Widths are in metres, with mounting relief.
    def mosaic(sgn,y,z,angle,scale,shape):
        x=wallx+sgn*.224
        rot=Matrix.Rotation(angle,3,'X')
        tone=r.choice((clay,oxide,honey,char,soot,kiln))
        if shape==0:
            # Proud triangular tile.
            pts=[Vector((x,y,z))+rot@Vector((0.,a*scale,b*scale)) for a,b in ((-.53,-.422),(.535,-.422),(0,.536))]
            D=Vector((sgn*.134,0,0))
            faces_=[(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]
            if sgn<0:faces_=[tuple(reversed(f)) for f in faces_]
            mural.add(pts+[p+D for p in pts],faces_,tone)
        elif shape==1:
            pipe(mural,(x,y,z),(x+sgn*.169,y,z),.447*scale,tone,9)
            pipe(mural,(x+sgn*.166,y,z),(x+sgn*.181,y,z),.293*scale,soot,9)
        else:
            mural.box((x+sgn*.056,y,z),(.173,scale,.412*scale),tone,rot)
        metrics['motifs']+=1
    for sign in (1,-1):
        for y,z in ((-599.642,96.212),(-603.461,95.201),(-607.453,96.442)):
            for n,rad,size,shape in [(6,.389,.356,0),(14,.819,.289,2),(22,1.152,.293,0),(33,1.487,.213,1),(36,1.746,.173,2)]:
                for j in range(n):
                    a=tau*j/n+.197;rr=rad*(1.+(.136 if shape==2 else .04)*cos(6*a))
                    mosaic(sign,y+rr*cos(a),z+rr*sin(a),a-pi/2,size,shape)
            for j in range(21):
                mosaic(sign,y+(j%3-1)*.146,z+1.834+j//3*.145,pi/2,.136,j%3)
        for j in range(60):
            y=-609.026+j*.184;z=95.917+.27*sin(y*2.63)
            mosaic(sign,y,z,pi/3 if j%2 else -pi/3,.218,2)
        for j in range(34):
            z=93.729+j*.161
            mosaic(sign,hi-.102,z,0,.163,int(j%3))
    for k in range(38):
        box(mural,wallx,hi+.033,93.218+k*.166,.441,.139,.123,r.choice((oxide,clay,kiln,soot)))
    box(trim,-170.079,-606.981,95.981,3.666,8.254,.914,stone)
    box(trim,-170.079,-606.974,96.493,3.711,8.341,.135,ash)
    box(trim,-170.079,-606.981,95.505,3.658,8.236,.054,sand)
    for y in (-604.026,-606.329,-608.771):
        for x in (-169.131,-171.004):
            pipe(lights,(x,y,95.422),(x,y,95.519),.098,steel,12)
            pipe(lights,(x,y,95.414),(x,y,95.44),.071,opal,12)
    bottom=91.45;landing=92.69;sy=-607.35;run=.301
    for j in range(8):
        y=sy-run*(j+.5);h=bottom+.155*(j+1)
        box(steps,xc,y,(h+90.617)*.5,3.489,run+.004,h-90.617,fawn)
        for i in range(12):
            box(steps,xc+(i-5.5)*.289,y,h+.003,.283,run-.007,.019,r.choice((kiln,kiln,fawn,mortar)))
        box(steps,xc,y+run/2-.025,h-.019,3.493,.055,.032,ash)
    incline(steps,xc,sy+.894,91.417,xc,sy,bottom,3.517,.149,stone,'Approach')
    incline(None,xc,sy,bottom,xc,sy-run*8,landing,3.517,.172,stone,'North stair')
    box(steps,xc,-610.485,91.604,3.517,1.484,2.172,kiln)
    solid('Upper landing',(xc,-610.485,91.604),(3.514,1.484,2.172))
    for j in range(3):
        y=sy-j*(run*4)
        pipe(metal,(xc,y,bottom+j*.62-.044),(xc,y,bottom+j*.62+.934),.026,steel)
    for h in (.641,.937):
        pipe(metal,(xc,sy+.039,bottom+h),(xc,sy-8*run,landing+h),.027,steel)
        pipe(metal,(xc,sy-8*run,landing+h),(xc,sy-8*run-.241,landing+h),.027,steel)
    solid('Central rail',(xc,sy-4*run,92.272),(.062,2.502,2.122))
    def entry(x,y,z,angle,n,name):
        a=at(x,y,angle)
        w=n*1.036
        a(entries,0,0,z+1.333,.157,w+.167,2.723,bronze)
        for i in range(n):
            u=(i-(n-1)*.5)*1.036
            a(glazing,.084,u,z+1.174,.032,.904,1.895,glass())
            a(glazing,.082,u,z+2.448,.041,.943,.374,glass())
            a(entries,.091,u,z+.123,.032,.976,.194,ash)
            p=u+(.395 if i==0 else -.395)
            a(metal,.174,p,z+1.039,.031,.028,.321,zinc)
            for h in (.914,1.175):a(metal,.136,p,z+h,.089,.028,.029,zinc)
        a(metal,.097,0,z+.012,.211,w+.053,.032,alu)
        solid(name,(x,y,z+1.35),(.174,w+.118,2.71),angle)
    entry(xc,-611.052,landing,pi/2,2,'Main pair 1272')
    entry(-149.642,-615.543,94.302,0,1,'Accessible 377')
    entry(-152.914,-620.231,g(-152.914,-620.247),-pi/2,1,'Service 133')
    entry(-182.199,-644.014,90.56,-pi/2,1,'Service 134')
    box(roof,-149.066,-615.571,97.171,1.627,1.861,.179,steel)
    box(roof,-149.103,-615.57,97.274,1.693,1.889,.061,stone)
    # The existing ramp path surface rises across the 377 threshold.
    box(steps,-149.379,-615.543,94.192,.91,1.485,.224,panel)
    solid('Side sill',(-149.379,-615.543,94.192),(.912,1.491,.224))
    def sign(x,y,z,angle,lines,span,h,colour):
        a=at(x,y,angle)
        a(way,0.,0,z,.073,span,h,colour)
        for label,up,width in lines:
            letters(label,x+.044*cos(angle),y+.044*sin(angle),z+up,width,white,angle)
    sign(-167.742,-600.702,94.974,pi/2,[('6350',.106,.48),('Stores Road',-.125,.471)],.727,.558,dark)
    sign(-166.246,-601.235,94.347,pi/2,[('Engineering Physics',0.,1.628)],1.891,.337,blue)
    sign(-173.644,-597.251,g(-173.644,-597.251)+1.096,pi/2,
         [('Frank Forward',.21,1.384),('Building',.02,.836),('6350 Stores Road',-.229,1.206)],1.831,.848,blue)
    for x in (-174.588,-172.708):box(way,x,-597.254,93.812,.077,.089,1.758,alu)
    solid('Wayfinding',(-173.644,-597.251,93.857),(1.968,.109,1.636))

    # F19 bike hoops along the eastern retaining edge.
    for j in range(9):
        x=-166.484;y=-600.016+j*.967;z=g(x,y)
        pts=[(x-.376,y,z-.161),(x-.376,y,z+.475)]
        pts.extend((x-.376*cos(a*pi/12),y,z+.475+.376*sin(a*pi/12)) for a in range(1,13))
        pts.append((x+.376,y,z-.16))
        for a,b in zip(pts,pts[1:]):pipe(metal,a,b,.026,zinc)
        for off in (-.376,.376):pipe(metal,(x+off,y,z-.077),(x+off,y,z+.046),.063,steel)
        solid('Cycle hoop',(x,y,z+.389),(.847,.091,.968))
        metrics['racks']+=1
    for j in range(10):
        y=-600.933+j*.998
        box(site,-164.958,y,g(-164.958,y)+.127,.254,1.002,.539,stone)
        box(site,-164.957,y,g(-164.957,y)+.428,.283,.989,.067,beam)
    solid('Raised curb',(-164.958,-596.402,93.126),(.288,9.871,.795))
    for x,y in ((-165.451,-598.627),(-173.791,-601.828)):
        z=g(x,y)
        pipe(lights,(x,y,z-.196),(x,y,z+.128),.146,steel,12)
        lights.stem((x,y,z+.112),(x,y,z+3.083),.083,.051,steel,10)
        for dz,rad,k in [(3.081,.149,steel),(3.236,.098,steel),(3.315,.343,opal),(3.419,.402,steel)]:
            pipe(lights,(x,y,z+dz-.059),(x,y,z+dz+.064),rad,k,16)
        solid('Lamp',(x,y,z+1.423),(.189,.194,3.115))
    pavement(-171.721,-168.478,-607.329,-601.357,4,9)
    pavement(-171.719,-165.14,-601.357,-591.509,6,13)
    pavement(-171.804,-165.108,-591.509,-587.979,6,3)
    pavement(-189.79,-172.279,-608.892,-605.742,14,4)
    pavement(-148.977,-143.834,-616.238,-615.068,10,3)
    pavement(-143.834,-142.297,-618.071,-615.253,2,4)
    # South return: two high short ends and a slim glazing strip. Retain the
    # workshop canopy, metal storage frame and bin row as seen from Stores Rd.
    x=-171.862;y=-650.782;z=g(x,y)
    box(roof,x,y,z+4.695,9.978,3.027,.164,ash)
    for j in range(47):box(roof,x-4.918+j*.213,y,z+4.795,.071,3.023,.071,bronze)
    for sx in (-176.593,-173.499,-170.362,-167.264):
        for sy2 in (-652.166,-649.427):
            box(metal,sx,sy2,z+2.256,.113,.117,4.668,bronze)
            solid('Service post',(sx,sy2,z+2.34),(.143,.137,4.737))
        box(metal,sx,y,z+4.424,.133,3.162,.194,steel)
    for h in (.012,1.37,2.842,4.387):
        box(metal,x,y+.037,z+h,9.628,2.867,.123,steel)
    solid('Service frame',(x,y,z+2.172),(9.627,2.862,4.416))
    for j in range(9):
        x0=x-4.407+j*1.071;y0=-652.835
        z0=g(x0,y0)
        box(site,x0,y0,z0+.522,.723,.732,.977,r.choice((blue,steel,dark)))
        box(site,x0,y0,z0+1.044,.768,.769,.114,dark)
    solid('Bin row',(x,-652.835,z+.515),(9.552,.778,1.115))
    # Site planting. Actual tree origins remain untouched. Leaf colour is
    # kept in the Patina attribute for both renderers.
    v=[];f=[];c=[]
    def leaf(p,angle,size,tone):
        tangent=Vector((cos(angle),sin(angle),.417))*size
        b=Vector((-sin(angle),cos(angle),.035))*size*.27
        i=len(v)
        v.extend([p,p+tangent*.47-b,p+tangent,p+tangent*.47+b])
        f.extend([(i,i+1,i+2),(i,i+2,i+3)])
        c.extend([tone*.6,tone*.78,tone*1.24,tone])
    def shrub(x,y,z,radius,h,density):
        for i in range(density):
            ang=r.uniform(0,tau);d=r.random()**.52
            p=Vector((x+radius*d*cos(ang),y+radius*d*sin(ang),z))
            height=h*r.uniform(.295,1.041)*(1.-.52*d)
            tone=np.array(r.choice([(.038,.064,.011),(.072,.131,.023),(.081,.119,.019)]))*r.uniform(.561,1.331)
            if i%19==0:pipe(site,p,p+Vector((0,0,height)),.006,beam,5)
            leaf(p+Vector((0,0,height)),ang+r.uniform(-1.7,1.7),r.uniform(.076,.209),tone)

    for j in range(17):
        x=-162.784+j*1.125;y=-599.886+r.uniform(-.618,.633)
        shrub(x,y,g(x,y)-.037,.901,1.361,489)
    for j in range(17):
        x=-174.396-j*.969;y=-604.861
        shrub(x,y,g(x,y)-.054,.92,1.242,377)
    # Patchy climbing vines around the office corners. Respect existing trees.
    for x,y,angle in ((-190.442,-608.924,pi/2),(-190.553,-609.771,pi),(-191.683,-641.279,-pi/2)):
        R=Matrix.Rotation(angle,3,'Z');O=Vector((x,y,0))
        for t in range(11):
            phase=r.uniform(0,5.)
            h=15.304+7.184*sin(t*.624)
            prev=None
            for j in range(int(h*6)):
                p=O+R@Vector((.05*cos(j*.117+phase),t*.183-1.181+.282*sin(j*.163+phase),91.276+j*.165))
                if prev is not None:pipe(site,prev,p,.016,beam,5)
                prev=p
                for k in range(6):
                    tone=np.array(r.choice([(.047,.083,.016),(.023,.063,.011),(.086,.119,.022),(.104,.029,.013)]))
                    leaf(p,r.uniform(0,tau),r.uniform(.109,.274),tone)
    o=_mesh(col,frame,'Forward planting',np.asarray(v),np.asarray(f,'i'),'Wells | Summer foliage',{'Patina':np.asarray(c)})
    o.name=o.data.name='Forward | Virginia creeper and shrubs'
    for body,title in ((faces,'Brick fins and backing'),(bond,'Red weathered brick'),(trim,'Copings and band courses'),
                       (entries,'Screen doors'),(glazing,'Office and laboratory glass'),(lights,'Canopy lights'),(metal,'Stainless fittings'),
                       (mural,'Terracotta facade relief'),(roof,'Service shed'),(site,'Site fixtures and planting'),
                       (steps,'Sheltered flight'),(paving,'Concrete approaches'),(way,'Wayfinding')):
        put(body,title)
    camera(col,'ForwardFront',(-166.48,-589.774,g(-166.48,-589.774)+1.653),(-171.687,-600.613,96.64),17.971).parent=frame
    return dict(uid='VBL10044',camera='ForwardFront',boxes=sum(o.get('collider')=='box' for o in col.objects),
                meshes=sum(o.type=='MESH' for o in col.objects),**metrics)

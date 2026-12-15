"""Street-side skins over the v011 ANGU / DLAM simplified envelopes.
UBCV VBL10067 / VBL10278, planting beds 7685-88, building_entraces.
UBC Studios Main Mall: CIHM0ogKEICAgIDag5CmlwE, CIHM0ogKEICAgIDandHO1QE,
CIHM0ogKEICAgIDa_b75_QE (2019) and CIHM0ogKEICAgICOh4-doAE,
CIHM0ogKEICAgICOh4ec5QE (2022). Also R22, C11 and CIHM0ogKEICAgIDag-CTdQ.
Ground-storey recesses are compressed against the retained footprint. Upper
registers continue to GIS roof datum rather than reconstructing stepped roofs.
All distances in Garden metres. Exterior relief only.
"""
from math import atan2, sin, cos, hypot
import random
import bpy
import numpy as np
from mathutils import Vector, Matrix
import Garden_Materials as gm
from Campus_Access import Grade, group, camera
from Maquette import Form
from Mall_North import _mesh

SCANS={'Business | Bluff aggregate':('Architecture/concrete_wall_007_base.jpg',[1.36,1.14,.99]),
       'IBLC | Granite':('Architecture/granite_wall_base.jpg',[1.12]*3)}


def build(scene):
    col=group(scene,'57 | Main Mall · Sauder frontages','BusinessMall')
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    tin=Grade(scene)
    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)
    def shell(code,uid):
        ob=next(o for o in scene.objects if o.name.startswith('BLD_'+code+'_'))
        assert ob['uid']==uid
        m=world.inverted()@ob.matrix_world
        return [m@v.co for v in ob.data.vertices]
    a=shell('ANGU','VBL10067')
    d=shell('DLAM','VBL10278')
    assert abs(a[1].x+109.266)<.005 and abs(d[112].x+113.06)<.005
    col['reference']='UBC Studios 2019/07 and 2022/06, UBCV building_entraces. Door axes projected to preserved exterior shells.'
    r=random.Random(10067)
    def use(k,name,scale=1):
        gm.materials[k]=bpy.data.materials[name]
        gm.meters[k]=scale
        return k
    white=use('biz white','IBLC | Porcelain')
    alum=use('biz aluminium','Garden | Aluminium')
    steel=use('biz pewter','Garden | Pewter')
    ink=use('biz black','Garden | Slate')
    joint=use('biz shadow','IBLC | Shadow')
    cast=use('biz precast','Garden | Cast',4.08)
    stone=use('biz concrete','Garden | Coping',2.18)
    granite=use('biz granite','IBLC | Granite',2.13)
    opal=use('biz opal','Barber | Opal')
    light=[use('biz glass'+str(i),'Street | Reflected daylight '+str(i)) for i in range(5)]
    def glass():return r.choice([light[0],light[1],light[1],light[3],light[2],light[4]])
    buff='biz sand'
    bmat=gm.materials[stone].copy()
    bmat.name='Business | Bluff aggregate'
    mix=next(n for n in bmat.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
    mix.inputs[2].default_value=(*SCANS[bmat.name][1],1)
    use(buff,bmat.name,2.58)
    def new(key,color,rough,metal=.15):
        m,b=gm.basic('biz '+key,color,rough,metal,'Business | '+key)
        if rough<.3:b.inputs['Coat Weight'].default_value=.45
        return 'biz '+key
    leaf=new('Enamel',(.246,.55,.034),.32)
    blue=new('Coastal blue',(.034,.192,.294),.19,.37)
    green=new('Olive',(.113,.206,.034),.21,.35)
    mist=new('Frit',(.241,.362,.37),.25,.23)
    licorice=new('Anodized charcoal',(.049,.055,.067),.32,.53)
    def add(label,f,edge=0):
        ob=gm.asset(col,'Business | '+label,f,edge,np.mean(f.v,axis=0))
        ob.parent=frame
        if edge:ob.modifiers[0].segments=2
        return ob
    def block(label,x,y,z,w,l,h,tilt=0):
        ob=bpy.data.objects.new('Business | '+label,None)
        col.objects.link(ob);ob.parent=frame;ob.location=(x,y,z)
        ob.empty_display_size=.06
        ob['collider']='box';ob['size_m']=[w,l,h]
        ob.rotation_euler.y=tilt
    def letters(body,x,y,z,width,mat):
        t=bpy.data.curves.new('Business temporary','FONT')
        t.body=body;t.align_x=t.align_y='CENTER'
        t.space_character=1.06;t.resolution_u=3;t.extrude=.012
        o=bpy.data.objects.new('Business temporary',t)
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
        mesh.update();mesh.materials.append(gm.materials[mat])
        obj=bpy.data.objects.new('Business | '+body,mesh)
        col.objects.link(obj);obj.location=(x,y,z);obj.parent=frame
    ground=Form();hardware=Form();ledges=Form();hedges=[]
    def approach(x,y,z,span,depth,count,rise,railing=True):
        # x is the outer door plane. A sloped collision plane bridges
        # individual risers and meets the old terrain just beyond the toe.
        t=.37
        ledges.box((x+depth/2,y,z-.538),(depth,span,1),stone)
        block('Landing',x+depth/2,y,z-.245,depth,span,.49)
        for j in range(count+1):
            u=x+(depth*.5 if not j else depth+t*(j-.5))
            width=depth if j==0 else t
            h=z-j*rise
            if j:
                ledges.box((u,y,h-.456),(t-.002,span,.835),granite)
                ledges.box((u+t/2+.002,y,h-.087),(.009,span-.1,.023),ink)
            n=round(span/1.05)
            for i in range(n):
                ledges.box((u+.013,y+span*((i+.5)/n-.5),h-.023),
                           (width+.018,span/n-.007,.046),cast)
        length=(count+1)*t
        drop=(count+1)*rise
        block('Nosings',x+depth+length/2-.019,y,z-drop/2-.035,hypot(length,drop),span,.08,atan2(drop,length))
        if railing:
            for yy in [y-span*.5+.135,y+span*.5-.135]:
                q=x+depth-.17;v=q+length
                for u,b in [(q,z),(v,z-drop)]:
                    hardware.stem((u,yy,b-.18),(u,yy,b+.924),.021,.021,steel,12)
                    hardware.stem((u,yy,b-.01),(u,yy,b+.012),.069,.067,alum,16)
                for h in [.553,.922]:
                    for u,b,w,c in [(q-.268,z,q,z),(q,z,v,z-drop),(v,z-drop,v+.268,z-drop)]:
                        hardware.stem((u,yy,b+h),(w,yy,c+h),.024,.024,steel,12)
                block('Rail',q+.5*length,yy,z+.39-drop/2,length+.45,.05,1.04)
    def doorway(x,y,z,leaves):
        # Door lights, anodised stiles, kick plates, hinges and return pulls.
        step=.953
        for i in range(leaves):
            u=y+step*(i+.5-leaves*.5)
            side=1 if i%2==0 else -1
            ground.box((x,u,z+1.206),(.104,step-.004,2.416),ink)
            ground.box((x+.064,u,z+1.262),(.043,.818,2.094),light[3 if i%2 else 0])
            for j in [-1,1]:
                hardware.box((x+.092,u+j*.434,z+1.18),(.072,.073,2.36),alum)
            for zz,h in [(.113,.216),(2.319,.122)]:
                hardware.box((x+.098,u,z+zz),(.075,.81,h),alum)
            for zz in [.796,1.382]:
                hardware.stem((x+.117,u+side*.396,z+zz),(x+.208,u+side*.396,z+zz),.019,.019,steel,10)
            hardware.stem((x+.204,u+side*.396,z+.787),(x+.204,u+side*.396,z+1.39),.019,.019,alum,12)
            for j in range(7):
                hardware.box((x+.091,u+(j-3)*.108,z+1.545),(.006,.061,.024),white)
        ground.box((x+.101,y,z+2.422),(.116,step*leaves+.056,.085),alum)
        ground.box((x+.101,y,z+.018),(.148,step*leaves+.054,.035),steel)
    def planting(x,u,v,w,top):
        length=v-u
        ledges.box((x,(u+v)/2,top-.577),(w,length,1.089),stone)
        n=round(length/1.7)
        for i in range(n):
            ledges.box((x,u+length*(i+.5)/n,top-.038),(w+.039,length/n-.008,.076),cast)
        block('Planting strip',x,(u+v)/2,top-.133,w,length,1.412)
        hedges.append((x,u+.06,v-.06,w-.1,top))
    # ANGU. The surveyed east edge deviates 34 mm over the 94 m run.
    # A single aligned screen fronts that edge. The three glazed tiers above
    # the arcade are backed by a quieter continuation up to the shell parapet.
    lo=a[1].y;hi=a[44].y;xc=-109.266
    w=(hi-lo)/80
    end=a[1].z
    base=95.32
    block('Angus curtain wall',xc+.12,(lo+hi)/2,93,.48,hi-lo,6.95)
    front=Form()
    front.box((xc+.167,(lo+hi)/2,93.02),(.353,hi-lo,5.04),joint)
    front.box((xc+.365,(lo+hi)/2,base-.312),(.774,hi-lo,.592),cast)
    front.box((xc+.429,(lo+hi)/2,base-.038),(.92,hi-lo,.112),alum)
    front.box((xc+.272,(lo+hi)/2,(end+base)/2),(.558,hi-lo,end-base),ink)
    zline=[base,99.45,103.57,107.67,111.81,115.94,end-.53]
    fins=0
    for j,(z,h) in enumerate(zip(zline,zline[1:])):
        for i in range(80):
            y=lo+(i+.5)*w
            # Alternating blue-green backpainted glass and vertical aluminium fins.
            blade=14<=i<57
            k=glass()
            if not blade and j<3 and i%7 in (1,2,5):k=green if i%7!=2 else blue
            if blade and j<3 and (i+j*3)%11==1:k=mist
            front.box((xc+.596,y,(h+z-.624)/2),(.082,w-.035,h-z-.681),k)
            front.box((xc+.613,y,h-.326),(.068,w-.032,.583),mist if j<3 else steel)
            if blade and j<3:
                for q in [-.293,.233]:
                    front.box((xc+.722,y+q,(z+h-.63)/2),(.207,.038,h-z-.701),alum if q>0 else white,
                              Matrix.Rotation(.47*sin(i*.49)+.29,3,'Z'))
                    fins+=1
                if i%5 in [0,2]:
                    front.box((xc+.648,y-.228,(h+z-.63)/2),(.018,.134,h-z-.705),green if i%5==0 else mist)
        for z1 in [z,h-.631]:
            front.box((xc+.657,(lo+hi)/2,z1+.006),(.091,hi-lo,.062),alum if j<3 else steel)
    for i in range(81):
        front.box((xc+.662,lo+i*w,(base+end-.522)/2),(.121,.059,end-base-.522),alum)
    for z,h,dep,k in [(107.71,.127,.94,white),(end-.272,.533,.768,cast),(end-.011,.049,.844,alum)]:
        front.box((xc+dep*.5-.015,(lo+hi)/2,z),(dep,hi-lo,h),k)
    add('ANGU · market glass and fins',front)
    # Painted arcade. Columns and panels fitted around the surveyed door axes.
    az=91.446
    entries=[(-245.757,91.091,1),(-227.792,az,2),(-223.904,az,1),
             (-214.18,az,1),(-207.102,az,1),(-194.41,91.319,2)]
    cuts=[lo,-247.16,-243.32,-239.4,-235.51,-231.63,-229.735,-225.842,
          -221.97,-218.04,-216.15,-212.23,-209.08,-205.15,-201.27,-197.37,
          -192.51,-188.61,-184.77,-180.86,-177.0,-173.15,hi]
    for i,(u,v) in enumerate(zip(cuts,cuts[1:])):
        y=(u+v)*.5
        z=grade(xc+.45,y)+.12
        ground.box((xc+.54,u+.039,92.56),(.562,.286,4.458),cast)
        if i%2==1:hardware.box((xc+.854,u+.039,94.22),(.098,.148,.31),opal)
        if i in (0,8,14,19):
            ground.box((xc+.412,y,92.638),(.182,v-u-.186,4.45),stone)
            continue
        n=round((v-u)/1.12)
        for k in range(n):
            yy=u+(v-u)*(k+.5)/n
            ground.box((xc+.389,yy,92.57),(.075,(v-u)/n-.034,4.37),mist if i in (2,3,4,18) else glass())
            ground.box((xc+.427,yy-.5*(v-u)/n,92.58),(.064,.052,4.339),alum)
        ground.box((xc+.451,y,93.853),(.058,v-u-.17,.065),alum)
        ground.box((xc+.414,y,z-.482),(.156,v-u-.163,.943),stone)
    for y,z,num in entries:
        doorway(xc+.531,y,z,num)
    ground.box((xc+.782,-227.792,94.985),(.089,1.645,.271),ink)
    letters('2053  Main Mall',xc+.84,-227.792,94.985,1.472,white)
    approach(xc+.538,-227.792,az,5.095,1.085,3,.145)
    approach(xc+.538,-194.41,91.319,5.07,1.21,4,.146)
    # Green canopy on thin posts behind the clipped planting bed.
    for i in range(5):
        y=-221.53+i*4.345
        x=-107.322
        ground.box((x,y,92.995),(.094,.102,3.987),leaf)
        ground.box((x,y,91.17),(.15,.147,.097),steel)
        block('Canopy post',x,y,93,.114,.122,4)
    for i in range(16):
        y=-221.53+(i+.5)*17.38/16
        ground.box((-107.963,y,94.798),(1.884,1.066,.074),leaf)
        ground.box((-107.96,y-.539,94.733),(1.917,.047,.113),steel)
    ground.box((-107.052,-212.84,94.797),(.114,17.56,.269),leaf)
    planting(-106.518,-225.137,-197.435,.935,91.262)
    planting(-105.956,-180.703,-172.579,.894,90.875)
    planting(-108.877,-257.086,-246.254,.667,91.517)

    # DLAM: wrap the five planar facets of the glazed junction with the
    # management centre. Front-most glass clears old bay strips by >40 mm.
    lam=Form()
    count=0
    def curtain(p,q,n,curved=False):
        nonlocal count
        delta=q-p
        L=delta.length
        R=Matrix.Rotation(atan2(delta.y,delta.x),3,'Z')
        def put(i,offset,z,w,depth,h,k):
            lam.box(Vector((p.x,p.y,z))+R@Vector((i,-offset,0)),(w,depth,h),k,R)
        levels=[89.32,93.067,97.651,102.429,107.303,112.095,117.33]
        put(.5*L,.115,102.86,L+.02,.158,29.74,licorice)
        for j,(z,h) in enumerate(zip(levels,levels[1:])):
            for i in range(n):
                glassmat=r.choice([light[0],light[0],light[3],light[1]])
                put(L*(i+.5)/n,.216,(z+h)/2,L/n-.031,.076,h-z-.035,glassmat)
                if curved and j==0:
                    for b in range(16):
                        put(L*(i+.5)/n,.275,z+.79+b*.135,L/n-.075,.029,.022,steel)
                count+=1
            put(L/2,.272,h-.174,L+.043,.072,.343,licorice)
            put(L/2,.28,h-.83,L+.012,.093,.046,steel)
        put(L/2,.251,117.55,L+.058,.244,.438,licorice)
        for i in range(n):
            put(L*i/n,.267,103.28,.105,.185,28.87,licorice)
        if curved:put(L/2,.3,93.112,L+.137,.419,.67,licorice)
    for i,j,n in [(122,118,2),(118,116,3),(116,117,2),(117,125,2)]:
        curtain(d[i],d[j],n)
    arc=[78,79,71,76,72,70,128,68,64,62,63,58,59,53,56,52,44,48,49,42,43,38,39,34,35,28,29,30]
    for i,j in zip(arc,arc[1:]):
        curtain(d[i],d[j],1,True)
    lam.box((-105.869,-160.198,97.131),(.105,4.435,2.146),licorice)
    letters('UBC SAUDER',-105.794,-160.198,97.682,3.83,white)
    letters('SCHOOL OF BUSINESS',-105.792,-160.198,97.22,3.78,white)
    letters('ROBERT H. LEE',-105.792,-160.198,96.615,2.29,white)
    letters('GRADUATE SCHOOL',-105.792,-160.198,96.326,2.107,white)
    for side in [-1,1]:
        y=-160.198+side*2.605
        R=Matrix.Rotation(.74*side,3,'Z')
        for shift,z,width,h in [(0.,97.94,.984,.156),(-.412,97.344,.158,1.19),(.412,97.344,.158,1.19)]:
            lam.box(Vector((-106.094,y,z))+R@Vector((.042,shift,0)),(.086,width,h),leaf,R)
    # Sand coloured strip-window frontage and deeply shadowed ground loggia.
    x=-113.055
    block('David Lam facade',x+.347,-139.36,92,.55,31.7,5.55)
    lam.box((x+.153,-139.35,103.443),(.155,31.72,28.624),licorice)
    def stripe(a,b,n):
        dy=(b-a)/n
        for j in range(n):
            y=a+(j+.5)*dy
            for i in range(5):
                z=94.139+4.672*i
                lam.box((x+.413,y,z+.943),(.415,dy-.024,1.891),buff)
                lam.box((x+.419,y,z+4.194),(.432,dy-.023,.951),buff)
                lam.box((x+.439,y,z+1.895),(.528,dy-.037,.126),stone)
                lam.box((x+.446,y,z+3.683),(.421,dy-.043,.065),stone)
                for side in (-1,1):
                    lam.box((x+.422,y+side*(dy/2-.314),z+2.802),(.417,.601,1.83),buff)
                for s1 in range(3):
                    u=y+(s1-1)*(dy-1.196)/3
                    lam.box((x+.304,u,z+2.81),(.084,(dy-1.196)/3-.041,1.742),glass())
                    lam.box((x+.363,u-(dy-1.196)/6,z+2.81),(.069,.061,1.746),steel)
            lam.box((x+.424,y-dy*.5+.068,91.82),(.614,.799,5.676),buff)
            for j2 in range(4):
                lam.box((x+.482,y,93.71+.214*j2),(.537,dy-.581,.109),buff)
            for j2 in range(6):
                u=y+dy*((j2+.5)/6-.5)
                lam.box((x+.28,u,91.484),(.08,dy/6-.044,4.3),light[3 if j else 1])
                lam.box((x+.336,u-dy/12,91.49),(.069,.057,4.3),steel if j else alum)
            lam.box((x+.369,y,92.691),(.089,dy-.665,.077),alum if j==0 else steel)
            if j:hardware.box((x+.464,y,93.298),(.164,.274,.188),opal)
        lam.box((x+.421,b-.156,91.82),(.586,.708,5.644),buff)
        lam.box((x+.398,(a+b)/2,117.625),(.557,b-a,.288),buff)
    stripe(-155.216,-123.474,4)
    for i,j,n in [(112,113,1),(113,108,1),(108,104,4),(104,82,3),(82,78,1)]:
        curtain(d[i],d[j],n)
    doorway(x+.436,-149.297,90.213,2)
    doorway(x+.436,-152.638,90.213,2)
    doorway(x+.436,-143.307,89.789,1)
    # Shift the northern pair 53 cm south to clear the corner pier.
    doorway(x+.436,-124.903,89.588,2)
    lam.box((x+.713,-154.932,92.595),(.074,.629,.277),ink)
    letters('2033',x+.766,-154.932,92.599,.485,white)
    # Shallow existing grade change already rises to meet these doors.
    ledges.box((-111.511,-150.901,90.132),(2.195,7.81,.164),cast)
    block('2033 landing',-111.511,-150.901,90.132,2.195,7.81,.164)
    add('DLAM · bays and dining rotunda',lam)
    add('Entries and Angus arcade',ground)
    add('Door fittings and stair rails',hardware)
    add('Exposed concrete decks and planting curbs',ledges,.003)
    # Crown sleeves follow the three linear planter outlines. Tinted vertices
    # drive both the Blender Summer foliage shader and the standard module export.
    verts=[];colors=[];faces=[]
    for x,u,v,width,z in hedges:
        n=round((v-u)/.127)
        for i in range(n+1):
            y=u+(v-u)*i/n
            a=len(verts)
            for j,(dx,h) in enumerate([(.402,0),(.503,.28),(.463,.624),(.334,.686),
                                        (-.312,.683),(-.468,.619),(-.499,.263),(-.41,0)]):
                pt=(x+dx*width+r.uniform(-.027,.027),y,z+h+r.uniform(-.021,.012))
                verts.append(pt)
                colors.append(np.array([.032,.058,.008])*r.uniform(.62,1.33)*(.33+1.14*h))
                if i and j:
                    k=a+j
                    faces.extend([(k-9,k-1,k),(k-9,k,k-8)])
            if i==0 or i==n:
                for j in range(1,7):
                    tri=(a,a+j,a+j+1)
                    faces.append(tri if i==0 else tri[::-1])
        for i in range(int((v-u)*204)):
            theta=r.uniform(0,6.283)
            y=r.uniform(u,v)
            q=r.random()
            if q<.32:
                h=.68;dx=r.uniform(-.439,.439)
            else:
                h=r.uniform(.106,.655);dx=.482 if q<.785 else -.48
            c=Vector((x+width*dx,y,z+h))
            t=Vector((cos(theta)*.043,sin(theta)*.043,r.uniform(.027,.098)))
            b=Vector((-sin(theta)*.022,cos(theta)*.022,.004))
            k=len(verts)
            verts.extend([tuple(c),tuple(c+t*.52+b),tuple(c+t),tuple(c+t*.52-b)])
            faces.extend([(k,k+1,k+2),(k,k+2,k+3)])
            tone=np.array([.053,.093,.014])*r.uniform(.4,1.73)
            colors.extend([tone*.62,tone*.81,tone*1.33,tone])
    ob=_mesh(col,frame,'Sauder clipped hedges',np.asarray(verts),np.asarray(faces,'i'),
             'Wells | Summer foliage',{'Patina':np.asarray(colors)})
    ob.name=ob.data.name='Business | Three clipped beds'
    for key,x,y,u,v,h,lens in [('BizFront',-97.52,-232.66,-109.,-226.89,94.073,20.5),
                              ('BizPath',-97.71,-147.89,-111.19,-154.293,94.637,21.5)]:
        camera(col,key,(x,y,grade(x,y)+1.648),(u,v,h),lens).parent=frame
    return dict(uids=['VBL10067','VBL10278'],frontage_m=[round(hi-lo,2),31.74],
                angus_fins=fins,angus_glazed_modules=480,dlam_curtain_lights=count,
                angus_leaves=sum(i[-1] for i in entries),lam_leaves=7,
                canopy_m=17.56,hedges=3,boxes=sum('collider' in o for o in col.objects),
                cameras=['BizFront','BizPath'])

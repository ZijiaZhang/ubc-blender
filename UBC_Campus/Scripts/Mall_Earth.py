"""ESB VBL10072. Eastern and northern street faces, 2207 Main Mall.
UBCV entrances, hardscape 692, beds 3502, 3503, 11403, roof vertices 7→0→1.
UBC Studios 2019, F05, CIHM0ogKEICAgICu4qDbWQ, CIHM0ogKEICAgICu1ovZkwE,
CIHM0ogKEICAgICupqikkQE, CIHM0ogKEICAgICuppKrZA, CIHM0ogKEICAgICuorX98gE.
https://you.ubc.ca/ubc_programs/geology/ and https://ubyssey.ca/news/ubc-no-policy-associate-deans/
Glulam and glass rhythms, finish, panel dimensions and fittings are visual estimates.
The north entrance axes are projected onto the retained shell. No interior.
"""
from math import sin,cos,pi,tau,atan2
import random
import bpy,bmesh
import numpy as np
from mathutils import Vector,Matrix
from Campus_Access import Grade,group,camera
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm

SCANS={'Earth | Glulam':('Architecture/fine_grained_wood_base.jpg',[2.16,1.27,.619]),
       'Earth | Honey':('Architecture/fine_grained_wood_base.jpg',[1.87,.978,.452]),
       'Earth | Rain wash':('Architecture/fine_grained_wood_base.jpg',[1.09,.659,.389]),
       'Earth | Pearl':('Architecture/concrete_wall_007_base.jpg',[1.94,1.854,1.796]),
       'Earth | Broom finish':('Architecture/concrete_wall_007_base.jpg',[1.18,1.153,1.10])}


def build(scene):
    col=group(scene,'65 | Main Mall · Earth Sciences','EarthMall')
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    tin=Grade(scene)
    shell=next(o for o in scene.objects if o.name.startswith('BLD_ESB_'))
    assert shell['uid']=='VBL10072'
    m=world.inverted()@shell.matrix_world
    V=[m@v.co for v in shell.data.vertices]
    assert abs(V[7].y+519.479)<.005 and abs(V[1].x+170.195)<.005
    col['source_uid']=shell['uid']
    col['source']='UBC Studios 2019/07, UBCV building_entraces and hardscape 692. North door depths compressed.'
    r=random.Random(10072)
    def g(x,y):return tin(*(world@Vector((x,y,0))).xy)
    def put(f,title,edge=0):
        o=gm.asset(col,'ESB | '+title,f,edge,np.mean(f.v,axis=0))
        o.parent=frame
        if edge:o.modifiers[0].segments=2
        return o
    def solid(title,p,size,rot=0):
        o=bpy.data.objects.new('ESB | '+title,None)
        col.objects.link(o)
        o.parent=frame;o.location=p;o.empty_display_size=.031
        o['collider']='box';o['size_m']=list(size)
        o.rotation_euler.z=rot
    def use(name,tile=1):
        key='esb_'+name
        gm.materials[key]=bpy.data.materials[name]
        gm.meters[key]=tile
        return key
    def tinted(source,name,tile):
        path='Earth | '+name
        mat=bpy.data.materials.get(path)
        if mat is None:
            mat=bpy.data.materials[source].copy()
            mat.name=path
            mx=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
            mx.inputs[2].default_value=(*SCANS[path][1],1)
        return use(path,tile)
    def finish(name,colour,rough,metal):
        key='esb_'+name
        mat,bs=gm.basic(key,colour,rough,metal,'Earth | '+name)
        if rough<.3:bs.inputs['Coat Weight'].default_value=.39
        return key
    glulam,honey,rain=[tinted('Garden | Cedar',k,2.54) for k in ('Glulam','Honey','Rain wash')]
    pearl=tinted('Garden | Coping','Pearl',2.91)
    grey=tinted('Garden | Coping','Broom finish',3.33)
    stone=use('Garden | Coping',2.35)
    cast=use('Garden | Cast',3.82)
    white=use('IBLC | Porcelain')
    dark=use('Garden | Slate')
    black=use('IBLC | Shadow')
    zinc=use('Learners | zinc')
    alu=use('Garden | Aluminium')
    opal=use('Barber | Opal')
    panes=[use('Street | Reflected daylight '+str(i)) for i in range(5)]
    frit=finish('Frit',(.23,.363,.362),.235,.212)
    mist=finish('Mint',(.283,.402,.4),.244,.223)
    blue=finish('UBC blue',(.009,.034,.118),.379,.19)
    blade=finish('Solar blade',(.187,.379,.41),.183,.34)
    edge=finish('Polished edge',(.405,.656,.692),.19,.28)
    def letters(body,x,y,z,width,mat):
        t=bpy.data.curves.new('ESB temporary','FONT')
        t.body=body;t.align_x=t.align_y='CENTER'
        t.space_character=1.06;t.resolution_u=3;t.extrude=.012
        o=bpy.data.objects.new('ESB temporary',t)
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
        # Tiny collinear caps sometimes occur on tessellated font outlines.
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.delete(bm,geom=[p for p in bm.faces if p.calc_area()<1.e-11],context='FACES_ONLY')
        bm.to_mesh(mesh)
        bm.free()
        mesh.update();mesh.materials.append(gm.materials[mat])
        obj=bpy.data.objects.new('ESB | '+body,mesh)
        col.objects.link(obj);obj.location=(x,y,z);obj.parent=frame

    roof=V[0].z
    upper=Form();jambs=Form();wall=Form();panels=Form();fins=Form()
    doors=Form();timber=Form();soffit=Form();hardware=Form()
    equipment=Form();walk=Form();fixtures=Form()
    count=dict(entrance_pairs=0,glulam_piers=0,blade_shades=0,racks=0,slabs=0)
    for start,end,bays in [(7,0,14),(0,1,10)]:
        east=start==7
        A=Vector((*V[start].xy,0))
        D=V[end]-V[start]
        length=D.length
        angle=atan2(-D.x,D.y)
        R=Matrix.Rotation(angle,3,'Z')
        def pt(d,u,z):return A+R@Vector((d,u,z))
        def box(f,d,u,z,w,l,h,k):
            f.box(pt(d,u,z),(w,l,h),k,R)
        def pipe(d,u,z,a,b,c,radius,k):
            hardware.stem(pt(d,u,z),pt(a,b,c),radius,radius,k,10)
        # 14 intervals from the southeast corner to the northeast corner.
        # In the north return, centre bays on the two GIS north exits.
        if east:
            stations=list(np.linspace(0,length,15))
            stations[9]=-465.053-A.y
        else:
            stations=[0,4.29,8.676,14.432,19.923,25.986,32.66,39.43,46.21,53.05,length]
        box(wall,.123,length/2,(roof+92.40)/2,.201,length+.445,roof-92.40,black)
        solid('Curtain wall',pt(.153,length/2,95.43),(.382,length+.43,5.64),angle)
        box(jambs,.256,length/2,roof-.03,.41,length+.669,.15,alu)
        box(jambs,.332,length/2,roof-.16,.16,length+.604,.12,zinc)
        # The timber canopy continuous around the northeast corner.
        a=-3.75 if not east else 0
        span=length-a
        box(soffit,1.925,(a+length)/2,99.275,3.684,span,.332,black)
        for d,w,z,h,k in [(3.71,.138,99.262,.433,dark),(3.797,.045,99.433,.091,alu),
                           (3.76,.035,99.063,.115,zinc),(3.53,.085,99.005,.12,rain)]:
            box(soffit,d,(a+length)/2,z,w,span,h,k)
        box(soffit,.485,length/2,98.834,.488,length,.53,honey)
        box(hardware,.726,length/2,98.608,.046,length,.064,rain)
        for i,u in enumerate(stations):
            # One common glulam at the joint of the elevations.
            if not east and i==0:continue
            grade=g(*pt(.48,u,0).xy)
            count['glulam_piers']+=1
            box(timber,.484,u,(grade+98.98)/2,.496,.378,98.98-grade,r.choice([glulam,glulam,honey]))
            box(timber,.484,u,grade+.033,.524,.403,.352,cast)
            box(timber,.484,u,grade+.251,.535,.419,.106,zinc)
            box(timber,.484,u,grade+.381,.501,.384,.164,rain)
            for z in (grade+.584,98.289):
                for off in (-.119,.119):
                    pipe(.716,u+off,z,.748,u+off,z,.021,dark)
                    pipe(.745,u+off,z,.76,u+off,z,.012,zinc)
            box(jambs,.754,u,98.74,.085,.419,.384,dark)
            box(soffit,2.109,u,98.959,2.866,.141,.212,honey)
            box(jambs,3.484,u,98.977,.129,.186,.246,zinc)
            solid('Glulam',pt(.484,u,grade+1.98),(.533,.404,4.27),angle)
        for i,(lo,hi) in enumerate(zip(stations,stations[1:])):
            u=(lo+hi)*.5
            w=hi-lo
            ground=g(*pt(.391,u,0).xy)
            entrance=i in ((8,9) if east else (2,4))
            frosted=(east and i>10) or (not east and i not in (3,4,5))
            # Dark insulated glass with transoms and vertical silicone seals.
            for j in range(4):
                b=lo+(j+.5)*w/4
                tint=r.choice([frit,mist,frit]) if frosted else r.choice(panes)
                for low,high in ((92.46,96.187),(96.206,97.14),(97.153,98.638)):
                    box(wall,.268,b,(low+high)*.5,.078,w/4-.018,high-low,tint)
            for z,d,h,k in [(96.196,.332,.109,alu),(97.146,.311,.044,dark),
                            (98.563,.33,.076,zinc),(ground+.088,.334,.169,zinc)]:
                box(jambs,d,u,z,.086,w-.212,h,k)
            if entrance:
                count['entrance_pairs']+=1
                if east:u0=stations[9]+(-1.922 if i==8 else 1.922)
                else:u0=A.x+(121.844 if i==2 else 133.245)
                box(doors,.365,u0,ground+1.216,.123,2.946,2.484,dark)
                box(doors,.438,u0,ground+1.25,.072,.659,2.244,panes[1])
                for sign in (-1,1):
                    pos=u0+sign*.89
                    box(doors,.451,pos,ground+1.236,.079,1.05,2.258,panes[3])
                    for du in (-.521,.521):
                        box(doors,.486,pos+du,ground+1.222,.078,.073,2.431,alu)
                    for z,h in ((.148,.263),(.97,.093),(2.369,.114)):
                        box(doors,.492,pos,ground+z,.077,1.031,h,alu)
                    for z in (.57,1.26,2.15):
                        box(hardware,.531,pos+sign*.523,ground+z,.03,.056,.116,zinc)
                    for du in (-.389,.389):
                        pipe(.528,pos+du,ground+.977,.611,pos+du,ground+.977,.017,alu)
                    pipe(.61,pos-.39,ground+.977,.61,pos+.39,ground+.977,.024,alu)
                    box(hardware,.501,pos,ground+1.527,.015,.109,.109,blue)
                box(doors,.46,u0,ground+2.474,.191,3.04,.133,alu)
                box(doors,.452,u0,ground+.014,.246,3.037,.056,zinc)
                box(hardware,.549,u0,ground+2.357,.158,.255,.092,dark)
                solid('Portal',pt(.457,u0,ground+1.212),(.266,3.006,2.44),angle)
            # Individual laminated soffit boards and recessed discs.
            for j in range(14):
                box(soffit,1.914,lo+(j+.5)*w/14,99.083,3.43,w/14-.009,.081,r.choice((honey,glulam,glulam)))
            for off in (-.21,.21):
                for z,radius,k in [(99.034,.113,dark),(99.025,.081,opal)]:
                    fixtures.stem(pt(2.081,u+w*off,z-.009),pt(2.081,u+w*off,z+.009),radius,radius,k,16)
            atrium=east and entrance
            for level in range(4):
                rise=(roof-99.44)/4
                z=99.44+level*rise
                # Blue glazed strips with alternating blind panels. The two
                # taller atrium bays omit the opaque bands and sunshades.
                h=rise-(.082 if atrium else 1.593)
                for j in range(5):
                    b=lo+(j+.5)*w/5
                    opaque=not atrium and (i*7+level*9+j)%13==5
                    k=pearl if opaque else r.choice(panes)
                    box(upper,.259,b,z+h/2,.092,w/5-.018,h,k)
                    box(upper,.313,b-w/10,z+h/2,.092,.057,h+.033,alu if atrium else dark)
                    if not east or atrium or opaque:continue
                    count['blade_shades']+=1
                    b-=w/10
                    az=.203*sin((i*5+j)*.33)
                    rot=R@Matrix.Rotation(az,3,'Z')
                    mid=pt(.352,b,z+h*.5)
                    fins.box(mid+rot@Vector((.292,0,0)),(.584,.037,h-.103),blade,rot)
                    fins.box(mid+rot@Vector((.584,0,0)),(.029,.042,h-.101),edge,rot)
                    for off in (-1,1):
                        fins.box(mid+rot@Vector((.128,0,off*(h*.5-.15))),(.31,.071,.069),alu,rot)
                box(upper,.311,u,z+h+.033,.13,w,.078,alu)
                box(upper,.35,u,z+.024,.158,w,.069,zinc)
                if atrium:
                    box(upper,.358,u,z+1.32,.131,w,.066,alu)
                    if i==8:box(panels,.39,lo,z+rise/2,.224,.38,rise,pearl)
                    if i==9:box(panels,.39,hi,z+rise/2,.224,.38,rise,pearl)
                    continue
                # Open shadow joints in the cladding.
                for j in range(3):
                    for band in range(2):
                        box(panels,.318,lo+(j+.5)*w/3,z+h+.44+band*.762,.163,w/3-.021,.744,pearl)
                box(upper,.385,u,z+rise-.065,.108,w,.083,zinc)
    for j in range(9):
        soffit.box((-108.37,-434.819+(j+.5)*3.749/9,99.088),(3.68,3.749/9-.01,.087),honey)
    # Encapsulate the existing inferred header and its two short hangers.
    doors.box((-109.607,-465.053,96.25),(1.137,8.026,.327),dark)
    doors.box((-109.035,-465.053,96.423),(.066,8.113,.061),alu)
    doors.box((-109.052,-465.053,96.091),(.106,8.09,.038),zinc)
    letters('2207  Main Mall',-109.021,-463.21,96.245,1.691,white)
    put(wall,'Weather screen and frit')
    put(jambs,'Dark gaskets and transoms')
    put(timber,'Laminated piers and damp shoes',.007)
    put(soffit,'Cantilever and exposed hardwood')
    put(doors,'Entrances • silver rails and insulated glass',.003)
    put(hardware,'Closers pulls and ferrules')
    put(fixtures,'Recessed downlights')
    put(upper,'Atrium and ribbon glazing')
    put(panels,'Open-joint spandrels')
    put(fins,'Solar fins and clamps')

    # At-grade cast concrete panels. Use the existing collision terrain
    # underneath. The joints expose a few mm of the original class 17 TIN.
    def panels_on_grade(x0,x1,y0,y1,n,m):
        for i in range(n):
            for j in range(m):
                a,b=x0+(x1-x0)*i/n+.004,x0+(x1-x0)*(i+1)/n-.004
                c,d=y0+(y1-y0)*j/m+.004,y0+(y1-y0)*(j+1)/m-.004
                coords=[(a,c),(b,c),(b,d),(a,d)]
                points=[(x,y,g(x,y)+.011) for x,y in coords]
                verts=points+[(x,y,z-.043) for x,y,z in points]
                walk.add(verts,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                         r.choice((grey,grey,stone,grey,stone)))
                count['slabs']+=1
    stations_e=[-519.479+84.66*i/14 for i in range(15)]
    stations_e[9]=-465.053
    for a,b in zip(stations_e,stations_e[1:]):
        panels_on_grade(-109.962,-105.914,a+.069,b-.069,3,4)
        mid=a+.002
        # Across a drain the TIN crowns slightly. Segment the grating so
        # the strips do not disappear under that crown at the centre.
        profile=[(x,g(x,mid)+.012) for x in np.linspace(-109.948,-105.922,9)]
        for j in range(5):
            y=mid+(j-2)*.026
            for (xs,zs),(xe,ze) in zip(profile,profile[1:]):
                walk.add([(xs,y-.011,zs),(xe,y-.011,ze),
                          (xe,y+.011,ze),(xs,y+.011,zs)],[(0,1,2,3)],dark if j%2 else zinc)
    panels_on_grade(-105.914,-92.34,-467.467,-460.721,10,5)
    panels_on_grade(-105.914,-101.68,-460.721,-454.62,3,4)
    panels_on_grade(-170.14,-158.41,-433.521,-429.16,8,3)
    panels_on_grade(-158.41,-109.962,-434.483,-429.16,34,4)
    panels_on_grade(-109.962,-105.914,-434.819,-429.16,3,4)
    put(walk,'Broom finish panels and slot drains')
    # U-shaped hot-dipped bicycle rails on the two mapped aprons.
    def rack(x,y,rotate=False):
        q=pi/2 if rotate else 0
        R=Matrix.Rotation(q,3,'Z')
        z=g(x,y);p=Vector((x,y,z))
        path=[]
        for sign in (-1,1):
            a=p+R@Vector((sign*.402,0,0))
            equipment.stem(a-Vector((0,0,.04)),a+Vector((0,0,.037)),.083,.083,zinc,12)
        path.append((-.402,0))
        for j in range(6):
            t=pi/2*j/5
            path.append((-.266-.136*cos(t),.707+.136*sin(t)))
        path.extend([(-a,b) for a,b in path[::-1]])
        for (a,h),(b,l) in zip(path,path[1:]):
            equipment.stem(p+R@Vector((a,0,h-.004)),p+R@Vector((b,0,l+.004)),.027,.027,zinc,9)
        solid('Bicycle rack',p+Vector((0,0,.414)),(.863,.085,.862),q)
        count['racks']+=1
    for j in range(7):rack(-102.711,-460.194+j*.775)
    for j in range(6):rack(-115.311-j*.752,-433.102,True)
    x,y=-102.551,-455.028
    z=g(x,y)
    for h,l,d,k in [(-.011,.816,.231,dark),(.088,.792,.248,zinc),(.801,.937,.239,black),(.926,.984,.261,alu)]:
        equipment.stem((x,y,z+h),(x,y,z+l),d,d,k,24)
    solid('Bin',(x,y,z+.471),(.496,.496,.981))
    x,y=-105.217,-468.276
    z=g(x,y)
    for sign in (-1,1):
        equipment.box((x,y+.921*sign,z+.871),(.078,.079,1.855),zinc)
    equipment.box((x,y,z+1.296),(.085,1.823,.857),blue)
    equipment.box((x+.05,y,z+1.081),(.013,1.618,.013),white)
    for text,h,w in [('Earth Sciences',1.555,1.39),('Building (ESB)',1.303,1.359),('2207 Main Mall',.984,.937)]:
        letters(text,x+.052,y,z+h,w,white)
    solid('Building sign',(x,y,z+.889),(.113,1.931,1.826))
    put(equipment,'Bicycle racks • address post • litter bin')
    # Preserve the survey tree positions, lawn and north bed. Only the
    # uneven short foliage by the joint and the low planted mass are new.
    verts=[];colors=[];faces=[]
    for i in range(3660):
        if i<2080:x,y=-105.904+r.random()**2*.189,r.uniform(-519.228,-467.546)
        elif i<2890:x,y=-105.897+r.random()**2*.175,r.uniform(-454.541,-434.981)
        elif i<3200:x,y=r.uniform(-105.806,-92.545),-467.512-r.random()**2*.124
        else:x,y=r.uniform(-101.485,-92.545),-460.646+r.random()**2*.112
        z=g(x,y)-.012
        for j in range(2):
            a=r.uniform(0,tau)
            h=r.uniform(.027,.097)*(.85+.15*sin(x+y))
            v=Vector((.011*cos(a),.011*sin(a),0))
            p=Vector((x,y,z));k=len(verts)
            verts.extend([p-v,p+v,p+Vector((.032*sin(a),-.032*cos(a),h))])
            faces.append((k,k+1,k+2))
            tone=np.array(r.choice([(.053,.087,.011),(.121,.153,.035),(.177,.152,.05)]))*r.uniform(.66,1.33)
            colors.extend([tone*.33,tone*.54,tone*1.42])
    for i in range(21):
        x=-168.053+.455*i
        y=-434.083+r.uniform(-.155,.155)
        origin=Vector((x,y,g(x,y)))
        h=r.uniform(.325,.533)
        for j in range(103):
            a=r.uniform(0,tau)
            v=Vector((cos(a),sin(a),0))
            base=origin+v*r.uniform(.026,.163)
            b=Vector((-sin(a),cos(a),0))*r.uniform(.021,.051)
            tip=origin+v*r.uniform(.139,.349)+Vector((0,0,h*r.uniform(.452,1.057)))
            mid=base.lerp(tip,.563)+Vector((0,0,.077))
            k=len(verts)
            verts.extend([base,mid-b,tip,mid+b])
            faces.extend([(k,k+1,k+2),(k,k+2,k+3)])
            tone=np.array([.044,.094,.014])*r.uniform(.55,1.61)
            colors.extend([tone*.27,tone*.77,tone*1.38,tone])
    o=_mesh(col,frame,'ESB verge',np.asarray(verts),np.asarray(faces,'i'),
            'Wells | Summer foliage',{'Patina':np.asarray(colors)})
    o.name=o.data.name='ESB | Grass verge and shade planting'
    for key,x,y,u,v,h,lens in [('EarthFront',-95.82,-462.007,-109.89,-464.81,97.32,21.35),
                              ('EarthPath',-108.34,-483.13,-110.14,-467.35,96.52,19.7)]:
        camera(col,key,(x,y,g(x,y)+1.648),(u,v,h),lens).parent=frame
    return dict(uid=shell['uid'],east_m=84.66,north_m=59.9,boxes=sum('collider' in o for o in col.objects),
                cameras=['EarthFront','EarthPath'],verge_triangles=len(faces),**count)

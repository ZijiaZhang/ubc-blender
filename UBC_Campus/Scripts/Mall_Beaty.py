"""VBL10086, 2212 Main Mall. Exterior only, Garden metres.
UBCV VSBL10137 / VSBL10229, four door axes, F11 UBC Studios July 2019,
https://www.patkau.ca/projects/ubc-biodiversity-research-centre
https://planning.ubc.ca/sites/default/files/2024-07/0MAIN09_0.png
The glass lantern height, frame rhythms, finishes, and rear infill are
visual estimates. AERL owns the shared canopy, supports and north apron.
"""
from math import sin, cos, atan2, pi, tau
import random
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm

SCANS={
    'Beaty | Board finish': ('Architecture/concrete_wall_007_base.jpg',[1.51,1.49,1.418]),
    'Beaty | Runoff': ('Architecture/concrete_wall_007_base.jpg',[.776,.759,.703]),
    'Beaty | Limestone': ('Architecture/concrete_wall_007_base.jpg',[1.836,1.816,1.753]),
    'Beaty | Sun grey cedar': ('Architecture/fine_grained_wood_base.jpg',[1.38,.974,.644]),
}


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    old=next(o for o in scene.objects if o.name.startswith('BLD_BETY_'))
    assert old['uid']=='VBL10086'
    local=world.inverted()@old.matrix_world
    V=[local@v.co for v in old.data.vertices]
    assert len(V)==80 and abs(V[1].x+48.881)<.006 and abs(V[6].y+525.162)<.006
    col=group(scene,'68 | Main Mall · Beaty Biodiversity Centre','BeatyMall')
    col['source_uid']=old['uid']
    col['source']='VSBL10137, VSBL10229, F11, Patkau and UBC Main Mall 09. Rear detail and low roof inferred.'
    tin=Grade(scene)
    rng=random.Random(10086)
    def hit(x,y):return tin.hit(*(world@Vector((x,y,0))).xy)
    def g(x,y):return hit(x,y)[0]
    def put(title,f,edge=0.,solid=False):
        obj=gm.asset(col,'BETY | '+title,f,edge,np.mean(f.v,axis=0))
        obj.parent=frame
        if edge:obj.modifiers[0].segments=2
        if solid:obj['collider']='mesh'
        return obj
    def use(tag,tile=1.):
        k='bety_'+tag
        gm.materials[k]=bpy.data.materials[tag];gm.meters[k]=tile
        return k
    def mineral(tag,source,tile):
        title='Beaty | '+tag
        mat=bpy.data.materials[source].copy();mat.name=title
        n=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY'
               and not n.inputs[2].is_linked)
        n.inputs[2].default_value=(*SCANS[title][1],1.)
        return use(title,tile)
    def finish(tag,rgb,rough=.41,metal=.17):
        k='bety_'+tag
        gm.basic(k,rgb,rough,metal,'Beaty | '+tag)
        return k
    cast=mineral('Board finish','Garden | Coping',3.155)
    wash=mineral('Runoff','Garden | Coping',2.822)
    white=mineral('Limestone','Garden | Coping',2.985)
    cedar=mineral('Sun grey cedar','Garden | Cedar',2.5)
    walk=use('Garden | Coping',3.4)
    broom=use('Earth | Broom finish',3.33)
    chalk=use('IBLC | Porcelain')
    dark=use('Street | Black gasket')
    shadow=use('IBLC | Shadow')
    slate=use('Garden | Slate')
    pewter=use('Garden | Pewter')
    zinc=use('Garden | Aluminium')
    opal=use('Barber | Opal')
    soil=use('Garden | Earth',.87)
    grey=finish('Rain screen',(.167,.206,.235),.288,.48)
    frit=finish('Reeded glass',(.198,.282,.283),.219,.36)
    bronze=finish('Dark etched bronze',(.064,.048,.033),.42,.63)
    amber=finish('Rust flecks',(.259,.103,.037),.53,.13)
    teal=finish('Museum blue',(.013,.132,.184),.38,.26)
    glass=[use('Street | Reflected daylight '+str(i)) for i in range(5)]
    def letters(text,point,width,material):
        # North-facing letters, +Y extrusion and local reading direction -X.
        t=bpy.data.curves.new('Beaty outline','FONT')
        t.body=text;t.align_x=t.align_y='CENTER';t.space_character=1.068
        t.resolution_u=4;t.extrude=.014
        tmp=bpy.data.objects.new('Beaty outline',t);col.objects.link(tmp)
        try:
            m=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(t)
        scale=width/(max(v.co.x for v in m.vertices)-min(v.co.x for v in m.vertices))
        for v in m.vertices:
            x,y,z=v.co*scale;v.co=(-x,z,y)
        bm=bmesh.new();bm.from_mesh(m)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-10],context='FACES_ONLY')
        bm.to_mesh(m);bm.free();m.update()
        m.materials.append(gm.materials[material])
        obj=bpy.data.objects.new('BETY | '+text,m);col.objects.link(obj)
        obj.parent=frame;obj.location=point

    # Follow both original footprints, including the two 2024 notches and
    # the south service court. Split the low west volume from the 16 m bar.
    def shell(label,ids,roof,material):
        ring=[V[i].xy[:] for i in ids]
        n=len(ring)
        assert sum(x*y1-x1*y for (x,y),(x1,y1) in zip(ring,ring[1:]+ring[:1]))>0
        form=Form()
        form.add([(x,y,z) for z in (88.579,roof) for x,y in ring],
                 [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],material)
        form.add([(x,y,roof) for x,y in ring],[tuple(range(n))],slate)
        form.add([(x,y,88.579) for x,y in ring],[tuple(reversed(range(n)))],wash)
        ob=put(label,form,solid=True);ob['replaces_uid']='VBL10086'
    shell('Museum lantern',[0,1,6,2],100.92,shadow)
    lab=[8,9,10,78,64,65,66,60,58,59,70,52,53,54,76,46,47,48,42,43,36,37,38,32,30,31,74,72,24,25,26,20,21,16,14,15]
    shell('Research Centre',lab,V[8].z,white)
    def side(a,b):
        v=V[b]-V[a]
        R=Matrix.Rotation(atan2(-v.x,v.y),3,'Z')
        A=Vector((*V[a].xy,0))
        def p(d,u,h):return A+R@Vector((d,u,h))
        def box(f,d,u,h,w,l,t,m):f.box(p(d,u,h),(w,l,t),m,R)
        return v.xy.length,box,p
    # Express the glass as an exterior reflective skin and dark perimeter
    # seals. Avoid both a transparent window into the blockout and interior props.
    windows=Form();bars=Form();piers=Form();caps=Form();shadowlines=Form()
    ribs=Form();brackets=Form();base=Form();drains=Form()
    for a,b,n in [(1,6,36),(6,2,9),(2,0,36),(0,1,9)]:
        length,box,p=side(a,b)
        span=length/n
        west=a==1
        box(base,.093,length/2,92.811,.217,length,.902,wash)
        box(base,.127,length/2,93.278,.279,length,.089,cast)
        box(caps,.16,length/2,100.682,.419,length+.127,.437,grey)
        box(caps,.25,length/2,100.902,.298,length+.149,.068,zinc)
        box(caps,.26,length/2,100.487,.287,length+.114,.072,dark)
        if a in (1,2):
            reach=1.628 if west else .981
            box(caps,reach*.5,length*.5,100.227,reach,length+.112,.421,white)
            box(caps,reach-.015,length*.5,100.375,.058,length+.123,.183,pewter)
            box(caps,reach-.117,length*.5,100.012,.038,length,.023,dark)
            for j in range(1,n):
                box(shadowlines,reach*.5,j*span,100.013,reach-.085,.021,.015,slate)
            for j in range(10):
                u=.295+(length-.59)*j/9
                d=reach-.419
                box(piers,d,u,96.472,.452,.455,7.101,white if j%3 else cast)
                box(piers,d,u,93.226,.486,.498,.467,wash)
                box(piers,d,u,99.921,.531,.525,.198,cast)
                box(ribs,d+.227,u,99.708,.007,.216,.024,pewter)
                for h in (94.184,96.896,99.625):
                    box(ribs,d+.227,u,h,.007,.438,.011,slate)
                    for du in (-.136,.136):
                        brackets.stem(p(d+.226,u+du,h-.111),p(d+.234,u+du,h-.111),.017,.017,wash)
                if j in (1,5,8):
                    drains.stem(p(d-.264,u,93.09),p(d-.264,u,100.12),.063,.063,pewter,12)
                    for h in (93.48,95.13,97.87,99.665):
                        drains.stem(p(d-.264,u,h),p(d-.264,u,h+.051),.074,.074,zinc,12)
        for j in range(n):
            u=(j+.5)*span
            # All rows share the same full-height pressure plate.
            shade=rng.choice([0,1,2,2,2,3,3,4])
            for k,(z0,z1) in enumerate([(93.308,95.891),(95.891,98.562),(98.562,100.469)]):
                mat=glass[shade] if k<2 else glass[(shade+1)%5]
                if a==2 and 8<j<16 and k==0:mat=frit
                box(windows,.056,u,(z0+z1)*.5,.109,span-.019,z1-z0-.021,mat)
            for h in (93.467,93.578,95.712):
                box(shadowlines,.112,u,h,.009,span-.069,.017,frit)
            if a in (1,2) and j%4==2:
                for k in range(4):
                    box(ribs,.116,u,98.369-k*.041,.009,span-.087,.015,frit)
        for i in range(n+1):
            u=min(length-.026,max(.026,i*span))
            box(bars,.092,u,96.893,.158,.052,7.168,dark)
            box(bars,.173,u,96.893,.028,.033,7.168,pewter)
        for h in (93.327,95.891,98.562):
            box(bars,.125,length*.5,h,.061,length,.064,grey)
    put('Lantern · pressure plates and transoms',bars)
    put('Lantern · 270 external panes',windows)
    put('Lantern · limestone colonnade',piers,.009,True)
    put('Lantern · roof lip and drip groove',caps,.003)
    put('Lantern · sill and water table',base,.005)
    put('Lantern · fall lines and safety bands',shadowlines)
    put('Lantern · shutter joints and frit',ribs)
    put('Lantern · tie holes',brackets)
    put('Lantern · zinc leader pipes',drains)

    # Research wing: retain setbacks along the courtyard and vary the frame
    # intervals to fit the measured wall segments. Use horizontal sun shades.
    screen=Form();fins=Form();sash=Form();services=Form()
    for a,b in zip(lab,lab[1:]+lab[:1]):
        length,box,p=side(a,b)
        if length<1.03:continue
        box(fins,.064,length*.5,108.651,.214,length,.202,grey)
        box(fins,.069,length*.5,108.494,.155,length,.065,dark)
        if length<4.:continue
        bays=max(2,round((length-1.)/1.88))
        width=(length-1.)/bays
        for j in range(4):
            z=94.992+j*3.789
            if a==36 and j==0:continue
            for k in range(bays):
                u=.5+width*(.5+k)
                box(screen,.067,u,z,.125,width-.046,2.786,rng.choice(glass))
                box(sash,.142,u-width*.5,z,.127,.073,2.856,grey)
                if k%3==1:box(sash,.146,u,z+.794,.105,width-.068,.064,zinc)
            box(sash,.142,length-.5,z,.127,.073,2.856,grey)
            for h in (z-1.386,z+1.387):
                box(sash,.13,length*.5,h,.171,length-.945,.085,pewter)
            if a in (59,70,74,30,15,36):
                box(fins,.418,length*.5,z+1.009,.926,length-.548,.089,white)
                for k in range(0,bays,2):
                    box(fins,.451,.505+k*width,z+.934,.819,.055,.086,grey)
        if length>10:
            for j in range(1,round(length/2)):
                box(sash,.004,j*2.,104.91,.012,.016,7.021,wash)
    for j in range(5):
        x=27.52+j*1.94
        services.box((x,-502.105,109.556),(1.878,10.55,1.607),grey)
        for k in range(11):
            services.box((x,-496.807,108.919+.132*k),(1.885,.119,.047),zinc)
    put('Research · laboratory ribbons',screen)
    put('Research · dark glazing frames',sash)
    put('Research · white sunshades',fins)
    put('Research · mechanical screens',services)

    entry=Form();trim=Form();brass=Form();band=Form()
    # Fixed light alongside the single GIS main leaf. The two pale framed
    # panels are distinct from the glass doors along the research courtyard.
    X,Y,Z=-37.81,-469.789,93.106
    entry.box((X,Y+.168,Z+1.73),(3.666,.112,3.49),dark)
    for i in range(-1,2):
        x=X+i*1.162
        trim.box((x,Y+.259,Z+1.276),(1.144,.092,2.511),glass[2 if i else 4])
        trim.box((x,Y+.259,Z+2.947),(1.144,.092,.772),frit)
        for d in (-.553,.553):
            entry.box((x+d,Y+.316,Z+1.262),(.062,.134,2.509),zinc)
        for z,h in ((.141,.238),(1.074,.068),(2.467,.103)):
            entry.box((x,Y+.328,Z+z),(1.067,.116,h),zinc)
        for k in range(12):
            band.box((x-.462+k*.084,Y+.311,Z+1.451),(.041,.009,.041),chalk)
        if i==0:
            for z in (.742,1.566):
                brass.stem((x-.398,Y+.369,Z+z),(x-.398,Y+.49,Z+z),.016,.016,zinc,10)
            brass.stem((x-.398,Y+.49,Z+.681),(x-.398,Y+.49,Z+1.625),.023,.023,zinc,12)
            brass.box((x+.226,Y+.314,Z+1.681),(.379,.018,.481),chalk)
            for k in range(6):
                brass.box((x+.226,Y+.324,Z+1.823-k*.043),(.243 if k else .31,.004,.013),teal)
    for d in (-1.774,1.774):
        entry.box((X+d,Y+.309,Z+1.712),(.133,.212,3.442),white)
    entry.box((X,Y+.318,Z+2.566),(3.65,.202,.106),grey)
    entry.box((X,Y+.261,Z+3.396),(3.693,.218,.156),zinc)
    entry.box((X,Y+.349,Z+3.923),(4.177,.199,.791),teal)
    letters('BEATY BIODIVERSITY MUSEUM',(X,Y+.455,Z+3.993),3.691,chalk)
    letters('2212 Main Mall',(X,Y+.454,Z+3.714),1.154,chalk)
    brass.box((X-1.787,Y+.433,Z+1.068),(.099,.057,.239),dark)
    brass.box((X-1.787,Y+.469,Z+1.107),(.067,.019,.073),teal)
    brass.stem((X+1.775,Y+.419,Z+1.032),(X+1.775,Y+.451,Z+1.032),.072,.072,pewter,16)
    brass.stem((X+1.775,Y+.451,Z+1.032),(X+1.775,Y+.46,Z+1.032),.049,.049,zinc,16)
    # Project the three secondary markers to their nearest exterior walls.
    for a,b,x,y,n in [(2,0,-35.379,-507.07,1),(6,2,-44.099,-517.989,2),(26,20,29.791,-528.679,1)]:
        length,box,p=side(a,b)
        u=(Vector((x,y))-V[a].xy).dot((V[b]-V[a]).xy.normalized())
        u=max(.5*n+.092,min(u,length-.5*n-.092))
        z=g(*p(.445,u,0).xy)+.007
        box(entry,.209,u,z+1.264,.154,n+.171,2.561,grey)
        for j in range(n):
            v=u+j-(n-1)*.5
            box(trim,.316,v,z+1.201,.094,.918,2.348,glass[0])
            for k in (-.453,.453):box(entry,.343,v+k,z+1.219,.078,.069,2.392,zinc)
            for h in (.113,1.13,2.322):box(entry,.339,v,z+h,.101,.869,.105,zinc)
            brass.stem(p(.41,v+.323,z+.811),p(.41,v+.323,z+1.429),.019,.019,pewter)
    put('Entry · aluminium frames and fascia',entry,.003,True)
    put('Entry · main leaf and fixed lights',trim,.002,True)
    put('Entry · entrance notices, pulls and readers',brass)
    put('Entry · safety dots',band)

    # Provide a continuous joint with AERL at y=-462. The survey TIN is
    # the walk support. No additional coplanar layer of collision triangles.
    paving=Form();inlay=Form()
    xs=[-65.5,-63.15,-60.85,-58.55,-56.25,-53.95,-51.65,-49.35,-47.05,-44.75,
        -42.45,-40.15,-37.85,-35.65,-33.35,-31.05,-28.75,-26.45,-25.49]
    count=0
    for x0,x1 in zip(xs,xs[1:]):
        for j in range(5):
            y1=-462.-1.8*j
            y0=max(y1-1.8,-467.332 if x0< -49.35 else -469.665)
            if y1-y0<.071:continue
            coords=[(x0+.006,y0+.006),(x1-.006,y0+.006),(x1-.006,y1-.006),(x0+.006,y1-.006)]
            vs=[(x,y,g(x,y)+.015) for x,y in coords]
            paving.add(vs+[(x,y,h-.049) for x,y,h in vs],
                       [(0,1,2),(2,3,0),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],
                       rng.choice((walk,broom,broom)))
            count+=1
    for i in range(29):
        x=X+(i-14)*.111
        z=g(x,-468.549)+.02
        inlay.box((x,-468.549,z),(.11,.923,.011),dark)
        for j in range(3):inlay.box((x+(j-1)*.036,-468.549,z+.008),(.013,.92,.008),pewter)
    put('Apron · sloping slabs',paving)
    put('Apron · recessed scraper',inlay)
    # The freestanding cast wall and its weathering sit entirely beyond the
    # traffic line. The lawn rises east-to-west by almost half a metre.
    sign=Form();spots=Form();flag=Form()
    sx,sy,top=-55.286,-467.933,94.532
    sign.box((sx,sy,top-.878),(8.622,.438,1.756),cast)
    sign.box((sx,sy,top-.028),(8.651,.469,.084),white)
    letters('Beaty Biodiversity Museum',(sx,sy+.226,top-.438),7.742,dark)
    for i in range(6):
        x=sx+(i-2.5)*1.427
        for s in (-.484,.484):
            for h in (.163,.789):
                spots.stem((x+s,sy+.217,top-h),(x+s,sy+.222,top-h),.018,.018,wash,12)
        if i:spots.box((x-.7135,sy+.219,top-.869),(.008,.005,1.626),wash)
        for j in range(7):
            xx=x+rng.uniform(-.68,.68)
            w=rng.uniform(.014,.094);z=g(xx,sy+.226)
            h=rng.uniform(.078,.218)
            spots.box((xx,sy+.22,z+h*.29),(w,.004,h),wash)
    # Small changeable wayfinding panel and a low bench clear of the door.
    flag.box((-46.259,-469.424,94.498),(1.741,.121,2.664),teal)
    letters('BEATY',(-46.259,-469.357,95.441),1.313,chalk)
    letters('Biodiversity Museum',(-46.259,-469.356,95.131),1.386,chalk)
    letters('2212 Main Mall',(-46.259,-469.356,93.624),1.032,chalk)
    for j in range(19):
        x=-46.259+(j-9)*.068
        h=.68*(1.-abs(j-9)/13.)
        flag.box((x,-469.361,94.427+.127*sin(.36*j)),(.041,.013,h),opal if j%3 else frit)
    for x in (-43.198,-41.041):
        flag.box((x,-468.775,93.269),(.174,.477,.407),cast)
    for j in range(6):
        flag.box((-42.119,-469.+.088*j,93.505),(2.903,.077,.096),cedar)
    put('Forecourt · cast museum name wall',sign,.012,True)
    put('Forecourt · construction joints and runoff',spots)
    put('Forecourt · directory panel and cedar seat',flag,.003,True)

    strip=Form();trunk=Form()
    for j in range(54):
        y=-470.51-j
        z=g(-51.528,y)
        strip.box((-51.577,y,z+.007),(.638,.999,.054),soil)
        strip.box((-51.92,y,z+.025),(.076,.996,.081),wash)
        strip.box((-51.236,y,z+.024),(.049,.996,.064),cast)
    # Fallen timber beside the name wall, sections of bark broken off at
    # either end. Estimate from exterior visitor photos, not a surveyed asset.
    a=Vector((-58.315,-469.256,g(-58.315,-469.256)+.189))
    b=Vector((-53.091,-470.46,g(-53.091,-470.46)+.108))
    axis=(b-a).normalized()
    trunk.stem(a,b,.267,.181,cedar,18)
    for j in range(22):
        u=tau*j/22.
        direction=Vector((.221*cos(u),cos(u),sin(u)))
        start,end=rng.uniform(0.,.14),rng.uniform(.83,.979)
        trunk.stem(a.lerp(b,start)+direction*.248,a.lerp(b,end)+direction*.176,
                   rng.uniform(.017,.042),rng.uniform(.011,.037),rng.choice([bronze,cedar,wash]),6)
    for i in range(5):
        root=a.lerp(b,rng.uniform(.11,.85))
        tip=root+Vector((rng.uniform(-.22,.28),rng.uniform(-.41,.37),rng.uniform(.17,.42)))
        trunk.stem(root,tip,.082,.044,cedar)
    for j in range(6):
        trunk.stem(a-axis*j*.003,a-axis*(j+1)*.003,.231-.035*j,.231-.035*j,cedar if j%2 else bronze,18)
    put('West · shallow planting strip',strip)
    put('West · nurse log',trunk)
    verts=[];faces=[];colors=[]
    def tuft(x,y,size,blades,palette):
        root=Vector((x,y,g(x,y)+.012))
        for i in range(blades):
            angle=rng.random()*tau
            radial=Vector((cos(angle),sin(angle),0))
            w=Vector((-radial.y,radial.x,0))*size*rng.uniform(.015,.062)
            base=root+radial*size*rng.uniform(.026,.216)
            tip=base+radial*size*rng.uniform(.264,.893)+Vector((0,0,size*rng.uniform(.412,1.116)))
            mid=base.lerp(tip,.483)+Vector((0,0,size*.238))
            k=len(verts)
            verts.extend([base,mid-w,tip,mid+w])
            faces.extend([(k,k+1,k+2),(k,k+2,k+3)])
            tone=np.asarray(rng.choice(palette))*rng.uniform(.62,1.39)
            colors.extend([tone*.29,tone*.86,tone*1.29,tone])
    sedge=[(.047,.116,.019),(.147,.177,.048),(.061,.132,.041),(.217,.191,.082)]
    for i in range(159):
        tuft(rng.uniform(-51.763,-51.403),-470.299-i*.338,rng.uniform(.246,.573),27,sedge)
    for i in range(74):
        tuft(rng.uniform(-59.662,-51.949),rng.uniform(-471.461,-468.401),rng.uniform(.12,.423),31,sedge)
    for i in range(755):
        x=rng.uniform(-65.274,-51.833);y=-467.48-rng.uniform(.004,.256)
        if hit(x,y)[1]==5:tuft(x,y,rng.uniform(.039,.095),5,sedge)
    o=_mesh(col,frame,'Beaty foliage',np.asarray(verts),np.asarray(faces,'i'),
            'Wells | Summer foliage',{'Patina':np.asarray(colors)})
    o.name=o.data.name='BETY | Sedge, log garden and lawn edge'
    for key,x,y,u,v,h,lens in [('BeatyFront',-62.18,-461.922,-48.94,-475.643,96.328,21.24),
                              ('BeatyPath',-41.573,-462.498,-39.111,-469.674,95.53,20.3)]:
        camera(col,key,(x,y,g(x,y)+1.645),(u,v,h),lens).parent=frame
    return dict(uid=old['uid'],museum_roof_m=100.92,lab_roof_m=V[8].z,lantern_bays=90,
                entrance_axes=4,slabs=count,piers=20,verge_triangles=len(faces),
                colliders=sum('collider' in o for o in col.objects),cameras=['BeatyFront','BeatyPath'])

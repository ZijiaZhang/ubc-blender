"""Fred Kaiser, west facade, engineering cairn and Main Mall furniture.
UBC Studios July 2019 CIHM0ogKEICAgIDL0oWlEQ / CIHM0ogKEICAgICu4oiZ0AE.
Sightline fit to F04, EPSG:32610 shell and city's ground triangles take priority.
"""
import math, random, bpy, bmesh
from mathutils import Matrix, Vector
from Maquette import Form
from Campus_Access import Grade, group, camera
import Garden_Materials as gm


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    M=frame.matrix_world.copy()
    tin=Grade(scene)
    def grade(x,y): return tin(*(M@Vector((x,y,0))).xy)
    src=next(o for o in scene.objects if o.name.startswith('BLD_KAIS_'))
    assert src['uid']=='VBL10085'
    assert abs(max((src.matrix_world@v.co).z for v in src.data.vertices)-114.769)<.01
    col=group(scene,'66 | Main Mall · Fred Kaiser','KaiserMall')
    col['sources']='VBL10085 west + UBC Studios F04 and adjoining northbound footway'
    rand=random.Random(10085)
    def use(k,w=1.):
        gm.materials[k]=bpy.data.materials[k]
        gm.meters[k]=w
        return k
    def paint(name,c,r=.52,m=.0):
        gm.basic('Ks'+name,c,r,m,'Kaiser | '+name)
        return 'Ks'+name
    panes=[use('Street | Reflected daylight '+str(i)) for i in range(5)]
    cast=use('Garden | Cast',1.7)
    stone=use('Garden | Coping',1.95)
    metal=use('Garden | Aluminium')
    cedar=use('Garden | Cedar',1.55)
    dark=use('IBLC | Shadow')
    paintwork=paint('Painted concrete',(.74,.735,.684),.87)
    rib=paint('Frit',(.43,.52,.508),.39,.17)
    silver=paint('Bright trim',(.567,.573,.564),.32,.46)
    sash=paint('Graphite',(.039,.046,.047),.34,.42)
    blue=paint('Campus blue',(.009,.031,.106),.71)
    red=paint('Oxblood',(.208,.022,.013),.32,.09)
    warm=paint('Buff',(.5,.396,.294),.86)
    soffit=paint('Soffit',(.323,.297,.249),.8)
    grey=paint('Weathered slats',(.287,.26,.218),.77)
    leaf=[paint('Laurel'+str(i),c,.81) for i,c in enumerate([
        (.023,.044,.008),(.037,.076,.012),(.067,.111,.013),(.108,.155,.024),(.172,.217,.04)])]
    screen=[paint('Screen '+str(i),c,.38,.27) for i,c in enumerate([
        (.171,.249,.253),(.209,.276,.289),(.271,.325,.32),(.214,.29,.277),(.188,.272,.294)])]
    stats=dict(uid=src['uid'],length_m=84.954,entry_y=-630.128,doors=4,
               operable=0,benches=0,hoops=0,lights=0,plant_clusters=0,slabs=0)
    wall,glazing,grille,foyer,ground,hedge,furniture,cairn=[Form() for _ in range(8)]
    def box(f,x,y,z,a,b,c,k,r=None):
        f.box((x,y,z),(a,b,c),k,r)
    def solid(label,x,y,z,a,b,c):
        o=bpy.data.objects.new('KAIS | '+label,None)
        col.objects.link(o)
        o.parent=frame
        o.location=(x,y,z)
        o['collider']='box'
        o['size_m']=[a,b,c]
        o.empty_display_size=.04
    def bar(f,a,b,r,k=metal):
        f.stem(a,b,r,r,k,12)
    # Inset operable windows between fluted multi-storey sheets.
    mid=-610.384
    span=84.954
    bay=span/24
    box(wall,-50.265,mid,104.29,.392,span,20.92,sash)
    box(wall,-50.52,mid,114.74,.934,span+.143,.159,silver)
    for b in range(24):
        y=-567.907-bay*(b+.5)
        for level in range(3):
            h=102.64+level*4.017
            for i in range(3):
                cy=y+(1-i)*bay/3
                k=rand.choice(screen)
                box(glazing,-50.505,cy,h+1.99,.113,bay/3-.022,3.975,k)
                # Slightly offset the rib widths on adjacent panel groups.
                for j in range(11):
                    edge=cy+bay/3*((j+.5)/11-.5)
                    box(grille,-50.572,edge,h+1.99,.024,rand.uniform(.012,.043),3.949,
                        rib if j%4 else rand.choice(screen))
            if b%5 not in (0,4):
                t=y+(.42 if b%3 else -.42)
                z=h+1.867
                box(grille,-50.604,t,z,.184,1.236,1.52,dark)
                box(glazing,-50.708,t,z,.04,1.102,1.374,rand.choice(panes))
                for edge in (-1,1):
                    box(grille,-50.756,t+.573*edge,z,.14,.06,1.46,sash)
                    box(grille,-50.733,t,z+.717*edge,.165,1.203,.061,sash)
                if rand.random()<.23:
                    box(glazing,-50.839,t,z,.072,1.097,1.371,panes[0],Matrix.Rotation(.138,3,'Y'))
                box(grille,-50.783,t,z-.751,.27,1.247,.036,metal)
                stats['operable']+=1
        box(grille,-50.591,y+bay/2-.02,108.635,.234,.061,12.112,metal)
        box(grille,-50.421,y,115.172,.05,.05,.802,metal)
        # Narrow transoms and mullions across the recessed first two storeys.
        north=y>-621.
        for i in range(3):
            t=y+(i-1)*bay/3
            for lo,hi in [(93.78,97.21),(97.27,98.31),(98.36,101.955)]:
                k=rand.choice(panes[:4])
                if north and lo>97: k=warm
                if not north and 97.25<lo<98.3: k=red
                box(glazing,-50.51,t,(lo+hi)/2,.114,bay/3-.024,hi-lo,k)
            box(grille,-50.607,t-bay/6,95.419,.145,.049,3.61,metal)
            if not north:
                box(grille,-50.608,t-bay/6,99.61,.145,.049,4.852,silver)
        if north:
            for z in (97.31,99.067,101.912):
                box(wall,-50.695,y,z,.425,bay-.017,.089,soffit)
            box(wall,-50.65,y+bay/2,99.49,.22,.075,4.71,warm)
        else:
            box(wall,-50.79,y+bay/2,98.01,.49,.127,8.124,silver)
        for j in range(6):
            box(grille,-50.678,y,102.027+j*.091,.255,bay-.012,.029,metal)
    for z in (115.19,115.576):
        box(grille,-50.425,mid,z,.049,span,.051,metal)
    box(wall,-50.693,mid,97.225,.353,span,.122,silver)
    box(wall,-50.772,mid,102.614,.633,span,.137,metal)
    solid('West elevation',-50.327,mid,98.07,.79,span,8.98)
    def letters(body,x,y,z,width,mat):
        t=bpy.data.curves.new('KAIS temporary','FONT')
        t.body=body;t.align_x=t.align_y='CENTER'
        t.space_character=1.06;t.resolution_u=3;t.extrude=.012
        o=bpy.data.objects.new('KAIS temporary',t)
        col.objects.link(o)
        try:
            mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.curves.remove(t)
        scale=width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        for v in mesh.vertices:
            u,h,q=v.co*scale
            v.co=(-q,-u,h)
        # Tiny collinear caps sometimes occur on tessellated font outlines.
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.delete(bm,geom=[p for p in bm.faces if p.calc_area()<1.e-11],context='FACES_ONLY')
        bm.to_mesh(mesh)
        bm.free()
        mesh.update();mesh.materials.append(gm.materials[mat])
        obj=bpy.data.objects.new('KAIS | '+body,mesh)
        col.objects.link(obj);obj.location=(x,y,z);obj.parent=frame
    # Door centre is the GIS threshold. Glass vestibule masks generic landing.
    t=-630.128
    z=94.1335
    box(foyer,-50.925,t,z+1.63,.746,8.35,3.785,sash)
    for j in range(8):
        y=t+(j-3.5)*1.026
        door=2<=j<6
        box(foyer,-51.339,y,z+1.126,.103,.981,2.245,panes[1 if door else 3])
        box(foyer,-51.325,y,z+2.866,.12,.98,1.122,panes[2])
        box(foyer,-51.404,y-.512,z+1.67,.115,.068,3.776,silver)
        for ht in (.117,2.255):
            box(foyer,-51.407,y,z+ht,.09,.967,.124 if ht<1 else .064,metal)
        if door:
            h=y+(.379 if j%2==0 else -.379)
            bar(foyer,(-51.519,h,z+.652),(-51.519,h,z+1.438),.018,silver)
            for a in (.698,1.406):
                bar(foyer,(-51.43,h,z+a),(-51.52,h,z+a),.018,silver)
            box(foyer,-51.413,y,z+1.454,.018,.143,.121,blue)
    for s in (-1,1):
        box(foyer,-50.981,t+4.216*s,z+1.57,1.228,.305,3.99,metal)
    box(foyer,-52.26,t,z+3.628,3.436,11.866,.158,screen[2])
    box(foyer,-53.981,t,z+3.632,.1,11.99,.208,silver)
    for i in range(-5,6):
        y=t+1.153*i
        box(foyer,-52.283,y,z+3.513,3.597,.072,.126,silver)
        if i%2:
            bar(foyer,(-53.773,y,z+3.672),(-50.623,y,z+5.728),.026)
    box(foyer,-51.429,t,z+2.747,.089,4.174,.415,sash)
    letters('2332 Main Mall',-51.482,t,z+2.759,2.379,paintwork)
    for k in range(8):
        y=t+(k-3.5)*1.026
        for i in range(5):
            # Frosted visibility dots on the glass doors
            bar(foyer,(-51.414,y+(i-2)*.154,z+1.019),(-51.423,y+(i-2)*.154,z+1.019),.023,paintwork)
    for k in range(-3,4):
        x=-52.615
        y=t+1.153*k+.43
        foyer.stem((x,y,z+3.5),(x,y,z+3.587),.094,.094,metal,16)
        foyer.stem((x,y,z+3.491),(x,y,z+3.501),.072,.072,paintwork,16)
    solid('Vestibule',-50.972,t,z+1.502,1.062,8.688,3.64)
    # Actual triangulated grade sampled at each corner including the apron crossfall.
    def slab(x,y,dx,dy,k):
        a=[(x+u*(dx-.011)/2,y+v*(dy-.011)/2) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
        pts=[(u,v,grade(u,v)+.015) for u,v in a]
        ground.add(pts,[(0,1,2),(0,2,3)],k)
        stats['slabs']+=1
    for i in range(13):
        for j in range(5):
            slab(-51.205-(i+.5)*1.087,t+(j-2)*.929,1.087,.929,stone if (i+j)%11 else cast)
    for i in range(14):
        y=-636.3-i*1.091
        x=-56.6
        z=grade(x,y)
        for s in (-1,1):
            foot=x+s*.408
            bar(furniture,(foot,y,z-.092),(foot,y,z+.642),.027)
            furniture.stem((foot,y,grade(foot,y)),(foot,y,grade(foot,y)+.031),.089,.089,sash,14)
        arc=[(x+.408*math.cos(j*math.pi/12),y,z+.642+.252*math.sin(j*math.pi/12)) for j in range(13)]
        for a,b in zip(arc,arc[1:]):bar(furniture,a,b,.027)
        solid('Bicycle staple',x,y,z+.421,.862,.059,.909)
        stats['hoops']+=1
    for y in (-594.14,-598.36,-602.35,-610.41,-614.49,-618.53):
        x=-65.126
        z=grade(x,y)
        for i in range(8):
            box(furniture,x+(i-3.5)*.068,y,z+.432,.061,1.962,.065,grey if i%5 else cedar)
        for i in range(5):
            box(furniture,x+.23+i*.02,y,z+.535+i*.085,.047,1.962,.077,grey,Matrix.Rotation(.19,3,'Y'))
        for s in (-1,1):
            v=y+s*.798
            for u in (-.172,.172):
                bar(furniture,(x+u,v,z-.127),(x+u,v,z+.655),.034,sash)
            bar(furniture,(x-.17,v,z+.653),(x+.261,v,z+.653),.04,metal)
            bar(furniture,(x+.172,v,z+.396),(x+.32,v,z+.888),.026,sash)
        solid('Bench',x,y,z+.417,.587,1.967,.951)
        stats['benches']+=1
    # Engineering cairn, battered sides and raised flush-mounted E.
    x,y=-80.022,-604.54
    z=grade(x,y)
    box(cairn,x,y,z-.049,2.397,2.396,.169,stone)
    for a,b,r,s,k in ((.022,.188,1.123,1.108,cast),(.188,2.129,1.107,.68,cast),
                      (2.128,2.194,.681,.67,paintwork)):
        pts=[(x+u*t,y+v*t,z+h) for h,t in ((a,r),(b,s)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
        cairn.add(pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
    for side in (-1,1):
        for dy,h,w,l in ((.446,1.148,.262,1.367),(-.087,.61,.806,.266),
                         (-.02,1.151,.672,.251),(-.087,1.69,.806,.259)):
            box(cairn,x+side*(1.162-.22*(h-.188)),y-side*dy,z+h,.125,w,l,paintwork,
                Matrix.Rotation(-side*.217,3,'Y'))
    solid('Cairn',x,y,z+1.07,2.162,2.162,2.252)
    stats['cairn_xy']=[x,y]
    # Verge fixtures, follow the long walk, skip paved junctions and known trunks.
    trees=[(M.inverted()@o.matrix_world.translation).xy for o in scene.objects if 'tree_id' in o]
    trees=[q for q in trees if -92<q.x<-63 and -660<q.y<-312]
    for i in range(15):
        x,y=-72.34,-325.18-22.48*i
        if tin.hit(*(M@Vector((x,y,0))).xy)[1]!=5:continue
        if any((q-Vector((x,y))).length<2.28 for q in trees):continue
        z=grade(x,y)
        furniture.stem((x,y,z-.099),(x,y,z+.167),.224,.211,stone,20)
        furniture.stem((x,y,z+.162),(x,y,z+4.852),.111,.048,sash,16)
        bar(furniture,(x,y,z+4.831),(x+.48,y,z+5.059),.047,sash)
        bar(furniture,(x+.48,y,z+5.059),(x+1.117,y,z+5.059),.047,sash)
        box(furniture,x+1.063,y,z+5.033,.664,.315,.112,sash)
        box(furniture,x+1.078,y,z+4.972,.484,.257,.025,paintwork)
        if i%2:
            for u in (2.69,4.392):
                bar(furniture,(x,y,z+u),(x,y+.872,z+u),.019,sash)
            box(furniture,x,y+.48,z+3.544,.021,.715,1.689,blue)
            for j in range(6):
                box(furniture,x-.015,y+.481,z+2.909+j*.041,.011,.638-j*.087,.024,silver)
        solid('Light base',x,y,z+1.666,.193,.193,3.46)
        stats['lights']+=1
    for i in range(71):
        x=-53.451+rand.uniform(-.372,.382)
        y=-570.-i*1.135
        if -635.<y<-624.5 or -603.<y<-598. or -581.9<y<-578.:continue
        h=rand.uniform(.427,1.122)
        c=Vector((x,y,grade(x,y)+h*.411))
        hedge.crown(c,(.844,.812,h*.58),leaf[0],rand,2)
        stats['plant_clusters']+=1
        for j in range(327):
            a=rand.random()*math.tau
            b=rand.uniform(-.74,1.)
            v=math.sqrt(1-b*b)
            pt=c+Vector((v*math.cos(a)*.853,v*math.sin(a)*.835,b*h*.602))*rand.uniform(.96,1.147)
            d=Vector((math.cos(a),math.sin(a),rand.uniform(-.42,.759)))*rand.uniform(.049,.115)
            w=Vector((-d.y,d.x,.02))*.49
            hedge.add([pt-d,pt-w,pt+d,pt+w,pt+Vector((0,0,.022))],
                [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rand.choice(leaf[1:4] if b<.49 else leaf[2:]))
    for f,label,bev in [(wall,'Buff and aluminium',0),(glazing,'Silkscreen glazing',0),
        (grille,'Frit and vent sashes',0),(foyer,'West vestibule',.005),(ground,'Apron',0),
        (hedge,'Laurels',0),(furniture,'Street furniture',0),(cairn,'Engineering cairn',.009)]:
        obj=gm.asset(col,'KAIS | '+label,f,bev,(-59.,-610.,94.))
        obj.parent=frame
        if bev:obj.modifiers[0].segments=1
    x,y=-90.838439,-602.438782
    z=grade(x,y)+1.62
    a=math.radians(101.090067)
    target=(x+math.sin(a)*41.53,y+math.cos(a)*41.53,z+math.tan(math.radians(6.58))*41.53)
    camera(col,'KaiserPath',(x,y,z),target,18/math.tan(math.radians(42))).parent=frame
    x,y=-68.35,-626.846
    camera(col,'KaiserFront',(x,y,grade(x,y)+1.64),(-51.25,-630.13,98.816),19.6).parent=frame
    bpy.context.view_layer.update()
    stats['boxes']=sum('collider' in ob for ob in col.objects)
    return stats

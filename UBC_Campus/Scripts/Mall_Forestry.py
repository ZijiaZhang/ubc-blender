"""West pavilion of Forest Sciences Centre, 2424 Main Mall. Garden metres.
Western end of VBL10119 and #702 from UBC GIS. Entrance photos:
https://woodtour.forestry.ubc.ca/files/2014/02/FSC3-W1600.jpg
https://www.grad.ubc.ca/sites/default/files/image/news/forest-sciences-centre.jpg
https://forestry.ubc.ca/files/2023/01/UBC-Faculty-of-Forestry-Forest-Sciences-Centre.jpg
The setback, local roof heights, wood spacing and finishes are visual estimates.
Keep the existing eastern lab and its envelope past the separation plane.
"""
import sys, math, random
import bpy, bmesh
from mathutils import Matrix,Vector
import numpy as np
from Campus_Access import Grade,group,camera
from Maquette import Form
import Garden_Materials as gm

SCANS={'Forest | Glulam':('Architecture/fine_grained_wood_base.jpg',[1.49,.81,.416]),
       'Forest | Buff':('Architecture/concrete_wall_007_base.jpg',[1.56,1.222,.869]),
       'Forest | Limestone':('Architecture/concrete_wall_007_base.jpg',[1.81,1.587,1.239]),
       'Forest | Patina':('Architecture/concrete_wall_007_base.jpg',[1.184,1.016,.819])}


def build(scene):
    col=group(scene,'76 | Main Mall · Forest Sciences Centre','ForestryMall')
    col['source_uid']='VBL10119'
    col['source']='UBCV building and Main entrance 702. Forestry + Wood Tour exterior photos. Heights west of joint inferred.'
    frame=scene.objects['EPSG 32610 · Garden frame']
    M=frame.matrix_world.copy()
    tin=Grade(scene)
    rng=random.Random(10119)
    def grade(x,y):return tin(*(M@Vector((x,y,0))).xy)
    def mesh(form,name,bevel=0.,solid=False):
        o=gm.asset(col,'FSC | '+name,form,bevel,np.mean(form.v,axis=0))
        o.parent=frame
        if bevel:o.modifiers[0].segments=1
        if solid:o['collider']='mesh'
        return o
    def use(name,period=1.):
        k='fsc_'+name
        gm.materials[k]=bpy.data.materials[name]
        gm.meters[k]=period
        return k
    def tint(name,source,tile):
        full='Forest | '+name
        mat=bpy.data.materials[source].copy()
        mat.name=full
        node=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY'
                  and not n.inputs[2].is_linked)
        node.inputs[2].default_value=(*SCANS[full][1],1.)
        return use(full,tile)
    def paint(name,rgb,rough=.4,metal=.17):
        k='fsc_'+name
        gm.basic(k,rgb,rough,metal,'Forest | '+name)
        return k
    buff=tint('Buff','Garden | Coping',3.3)
    pale=tint('Limestone','Garden | Coping',2.84)
    stain=tint('Patina','Garden | Coping',2.07)
    timber=tint('Glulam','Garden | Cedar',2.59)
    cast=use('Garden | Coping',3.2)
    dark=use('Street | Black gasket')
    slate=use('Garden | Slate')
    rail=use('Garden | Aluminium')
    pewter=use('Garden | Pewter')
    lit=use('Barber | Opal')
    glass=[use('Street | Reflected daylight '+str(i)) for i in range(5)]
    purple=paint('Violet enamel',(.082,.026,.174),.31,.29)
    bronze=paint('Manganese',(.126,.089,.066),.375,.58)
    green=paint('Pine frame',(.036,.084,.082),.375,.36)
    frit=paint('Fritted blue',(.132,.216,.241),.192,.57)

    # Cut both previous meshes in the same frame. Retain their UVs, door
    # rhythm and massing outside the rebuilt west pavilion.
    old=next(o for o in scene.objects if o.name.startswith('BLD_FSC_'))
    assert old['uid']=='VBL10119'
    V=[M.inverted()@old.matrix_world@v.co for v in old.data.vertices]
    assert abs(V[104].x+58.41)<.012
    for source,name,collider in [(old,'East laboratory',True),(scene.objects['FSC | Campus envelope'],'Retained east elevations',False)]:
        bm=bmesh.new();bm.from_mesh(source.data)
        bmesh.ops.transform(bm,matrix=M.inverted()@source.matrix_world,verts=list(bm.verts))
        cut=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                    plane_co=(-41.225,0,0),plane_no=(1,0,0),dist=.0001,clear_inner=True)
        if collider:
            boundary=[e for e in cut['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
            if boundary:bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
        assert min(v.co.x for v in bm.verts)>-41.24
        shift=Vector((20,-860,107))
        bmesh.ops.translate(bm,vec=-shift,verts=list(bm.verts))
        bm.normal_update()
        data=bpy.data.meshes.new(name)
        for mat in source.data.materials:data.materials.append(mat)
        bm.to_mesh(data);bm.free();data.update()
        ob=bpy.data.objects.new('FSC | '+name,data)
        col.objects.link(ob);ob.parent=frame;ob.location=shift
        if collider:ob['collider']='mesh'

    # U is right, D is toward the viewer, standing at the street corner.
    U=(V[104]-V[111]).xy.to_3d().normalized()
    D=Vector((U.y,-U.x,0))
    angle=math.atan2(U.y,U.x)
    R=Matrix.Rotation(angle,3,'Z')
    door=Vector((-50.628,-840.304,0.))
    depth=(V[104]-door).dot(D)
    assert 6.8<depth<7.9,depth
    z0=grade(*door.xy)+.027
    def P(u,d,z):return door+U*u+D*d+Vector((0,0,z+z0))
    def loc(f,u,d,z,w,l,h,k):f.box(P(u,d,z),(w,l,h),k,R)
    def solid(name,u,d,z,w,l,h):
        ob=bpy.data.objects.new('FSC | '+name,None)
        col.objects.link(ob);ob.parent=frame;ob.location=P(u,d,z)
        ob.empty_display_size=.04;ob.rotation_euler.z=angle
        ob['collider']='box';ob['size_m']=[w,l,h]
    def sign(body,u,d,h,width,k):
        t=bpy.data.curves.new('Forest lettering','FONT')
        t.body=body;t.align_x=t.align_y='CENTER';t.resolution_u=5
        t.space_character=1.055;t.extrude=.024
        obj=bpy.data.objects.new('type',t);col.objects.link(obj)
        me=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(obj,do_unlink=True);bpy.data.curves.remove(t)
        scale=width/(max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices))
        f=Form()
        f.add([P(u+v.co.x*scale,d+v.co.z*scale,h+v.co.y*scale) for v in me.vertices],
              [tuple(q.vertices) for q in me.loop_triangles if q.area>1e-11],k)
        bpy.data.meshes.remove(me)
        mesh(f,body)
    q1=(V[111]-door).dot(U);q2=(V[104]-door).dot(U)
    def ring(height,lower):
        outline=[(-41.225,-831.885),V[111].xy[:]]
        if lower:
            outline.extend(P(u,d,0).xy[:] for u,d in [(q1+.36,depth),(q1+.36,-.105),(q2-.36,-.105),(q2-.36,depth)])
        outline.extend(V[i].xy[:] for i in [104,105,106,100,101,96,94])
        outline.extend([(-41.225,-892.79)])
        n=len(outline)
        f=Form()
        f.add([(x,y,z) for z in ((90.7 if lower else z0+5.03),height) for x,y in outline],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],buff)
        f.add([(x,y,height) for x,y in outline],[tuple(range(n))],slate)
        f.add([(x,y,(90.7 if lower else z0+5.03)) for x,y in outline],[tuple(reversed(range(n)))],stain)
        mesh(f,'Recessed lobby' if lower else 'West wing',solid=True)
    ring(z0+5.03,True);ring(z0+15.37,False)
    windows=Form();steel=Form();arches=Form();lintel=Form()
    ends=Form();panels=Form();porch=Form();apron=Form();racks=Form()
    # Portal of laminated roof beams, bolted shoes, glass, fascia and columns.
    for u in (q1+.652,q2-.652):
        for d in (depth+.205,depth-3.78):
            loc(arches,u,d,2.408,.63,.743,5.105,cast)
            loc(arches,u,d,.148,.692,.792,.409,stain)
            loc(steel,u,d,4.801,.689,.79,.17,pewter)
            solid('Portal column',u,d,2.42,.653,.76,5.07)
            for v in (-.19,.19):
                steel.stem(P(u+v,d+.39,4.8),P(u+v,d+.422,4.8),.029,.029,rail)
        loc(porch,u,.5*depth+1.04,4.721,.404,depth+2.5,.3,bronze)
    for i in range(15):
        u=q1+.171+(q2-q1-.342)*i/14
        loc(lintel,u,depth*.5+1.,4.48,.166,depth+2.48,.572,timber)
        loc(steel,u,depth+2.256,4.48,.174,.036,.588,bronze)
        for h in (4.307,4.637):
            steel.stem(P(u,depth+2.27,h),P(u,depth+2.305,h),.026,.026,rail)
        if i%3==1:
            for d in (2.56,5.76):
                steel.stem(P(u,d,4.191),P(u,d,4.153),.124,.124,dark,12)
                steel.stem(P(u,d,4.152),P(u,d,4.143),.096,.096,lit,12)
    for j in range(4):
        loc(steel,0,1.18+2.318*j,4.803,q2-q1+.25,2.294,.055,frit)
    loc(arches,0,depth+1.751,5.098,9.57,.491,.663,pale)
    loc(steel,0,depth+1.75,5.453,9.69,.56,.058,pewter)
    loc(steel,0,depth+1.976,4.792,9.61,.129,.058,bronze)
    sign("FOREST SCIENCES CENTRE",0,depth+2.022,5.108,8.553,purple)
    loc(arches,q1+.652,depth+.643,2.82,.936,.197,1.03,pale)
    sign('2424',q1+.652,depth+.754,2.978,.613,dark)
    sign('MAIN MALL',q1+.652,depth+.754,2.666,.762,dark)
    loc(porch,0,.03,2.405,7.291,.15,4.88,dark)
    solid('Main doors',0,.108,1.32,7.247,.18,2.713)
    for i in range(6):
        u=(i-2.5)*1.202
        loc(windows,u,.117,1.29,1.158,.085,2.404,glass[3 if i in (2,3) else i%3])
        loc(windows,u,.133,3.373,1.158,.089,1.571,glass[i%3])
        for edge in (-.581,.581):loc(steel,u+edge,.182,2.196,.065,.137,4.424,green)
        for z,h in [(.185,.202),(1.019,.096),(2.549,.154),(4.162,.119)]:
            loc(steel,u,.19,z,1.128,.105,h,green)
        if i in (2,3):
            h=math.copysign(.196,u)
            steel.stem(P(h,.308,.746),P(h,.308,1.341),.024,.024,rail,10)
            for z in (.77,1.31):loc(steel,h,.258,z,.041,.13,.041,rail)
    for j in range(2):
        for i in range(6):
            u=(i-2.5)*1.46
            loc(windows,u,depth+.048,7.586+4.106*j,1.374,.129,3.368,glass[rng.randrange(5)])
            loc(steel,u-.713,depth+.136,7.64+4.106*j,.117,.229,3.586,pewter)
            loc(steel,u,depth+.148,8.31+4.106*j,1.408,.111,.085,green)
        loc(arches,0,depth+.142,5.682+4.106*j,9.14,.39,.334,pale)
    loc(arches,0,depth+.123,14.412,9.064,.463,.943,pale)
    loc(steel,0,depth+.156,15.399,9.198,.539,.121,pewter)
    # Three storeys of buff brick beside Main Mall. Vary mortar, returns,
    # coloured transoms and concrete ledges independently of the old wall.
    for i in range(10):
        y=-840.553-i*4.345
        for j in range(3):
            z=z0+2.78+j*4.592
            arches.box((-58.501,y,z-1.795),(.434,4.339,.319),cast)
            arches.box((-58.525,y,z+1.582),(.306,4.327,.242),stain if not (i+j)%4 else pale)
            for q in range(3):
                dy=y+(q-1)*1.089
                windows.box((-58.481,dy,z),(.154,1.05,2.755),glass[rng.choice([0,1,2,3])])
                windows.box((-58.517,dy,z+.913),(.089,1.048,.817),frit if not i%2 else glass[4])
                steel.box((-58.624,dy+.53,z),(.182,.067,2.81),green)
                steel.box((-58.626,dy,z+.481),(.188,1.103,.063),green)
            steel.box((-58.633,y-1.624,z),(.184,.091,2.8),green)
            steel.box((-58.668,y,z-1.383),(.302,3.462,.087),rail)
        if i>0:
            for q in range(155):
                z=z0+.096*q+.28
                for j in range(3):
                    dy=y+1.778+j*.269+.066*(q%2)
                    panels.box((-58.59,dy,z),(.422,.259,.087),rng.choices([buff,pale,stain],[.675,.27,.055])[0])
            arches.box((-58.658,y+2.18,z0+.213),(.436,.842,.759),stain)
    for z in (.378,4.81,9.495,14.994):
        arches.box((-58.589,-860.196,z0+z),(.348,43.528,.399),cast)
    # Raised balcony and narrow metal pickets, no interior floor.
    arches.box((-59.446,-856.04,z0+5.011),(1.95,8.335,.283),cast)
    for i in range(12):
        y=-859.967+.712*i
        steel.box((-60.368,y,z0+5.728),(.073,.067,1.162),pewter)
        if i:windows.box((-60.351,y-.358,z0+5.728),(.046,.69,.932),frit)
    steel.box((-60.37,-856.052,z0+6.284),(.103,8.14,.107),bronze)
    for j in range(3):
        for i in range(6):
            for y in [-831.844,-892.862]:
                x=-42.2-1.718*i
                if y<-860 and i>=4:continue
                windows.box((x,y,z0+2.71+4.579*j),(1.621,.139,2.574),glass[rng.randrange(4)])
                steel.box((x-.819,y,z0+2.71+4.579*j),(.09,.294,2.694),green)
                arches.box((x,y,z0+1.368+4.579*j),(1.705,.341,.147),cast)

    # Faceted apron follows the actual terrain below the cantilever.
    for i in range(-4,4):
        for j in range(9):
            u0=1.045*i+.004;u1=1.045*(i+1)-.004
            d0=.203+j*1.226;d1=d0+1.218
            pts=[]
            for u,d in [(u0,d0),(u0,d1),(u1,d1),(u1,d0)]:
                x,y,_=P(u,d,0)
                pts.append((x,y,grade(x,y)+.033))
            mid=np.mean(pts,axis=0)
            apron.add(pts+[mid],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choice([cast,cast,cast,pale]))
    for i in range(7):
        x=-60.818;y=-848.2-i*1.09;z=grade(x,y)
        for dx in (-.375,.375):
            racks.stem((x+dx,y,z-.07),(x+dx,y,z+.718),.031,.031,rail,9)
            racks.stem((x+dx,y,z-.02),(x+dx,y,z+.029),.101,.101,pewter,12)
        racks.stem((x-.375,y,z+.718),(x+.375,y,z+.718),.031,.031,rail,9)
        solid_box=bpy.data.objects.new('FSC | Cycle hoop',None)
        col.objects.link(solid_box);solid_box.parent=frame
        solid_box.location=(x,y,z+.345);solid_box.empty_display_size=.03
        solid_box['collider']='box';solid_box['size_m']=[.816,.066,.792]
    for f,name,edge in [(arches,'Aggregate and spandrels',.008),(panels,'Pale brick fins',0),
                        (windows,'Vision glazing and clerestory',0),(steel,'Window caps and canopy fixings',.002),
                        (lintel,'Laminated beams',.007),(porch,'Vestibule and overhang',.004),
                        (apron,'Entry apron',0),(racks,'Cycle racks',0)]:
        mesh(f,name,edge)
    x,y,_=P(0,19.52,0)
    camera(col,'ForestFront',(x,y,grade(x,y)+1.654),P(0,depth,4.91),19.71).parent=frame
    x,y=-70.76,-871.809
    camera(col,'ForestWalk',(x,y,grade(x,y)+1.645),(-58.53,-852.703,98.568),21.06).parent=frame
    bpy.context.view_layer.update()
    return dict(uid='VBL10119',depth=round(depth,3),roof=round(z0+15.37,3),
                aperture=[round(q1,2),round(q2,2)],centre=list(door),rows=10,
                threshold=list(P(0,1.29,0)),start=list(P(0,16.5,0)),rafters=15,bricks=4185,apron=72)

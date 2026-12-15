"""Old Administration Building VBL10138 · 6328 Memorial Road.
UBC Archives, campus-buildings/admin/: stucco original, western addition
1955/59. MapQuest/455922415 exterior: white window trim, lawn, ivy, racks.
Door axes from UBC building_entraces; remaining details estimated in Garden m.
"""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form

SCANS={
    'OAB | Pebble stucco':('Architecture/concrete_wall_007_base.jpg',[1.03,.985,.938]),
    'OAB | Annex render':('Architecture/concrete_wall_007_base.jpg',[.868,.891,.876]),
    'OAB | Chalk trim':('Architecture/concrete_wall_008_base.jpg',[1.9,1.92,2.10]),
    'OAB | Oak leaf':('Architecture/fine_grained_wood_base.jpg',[.645,.483,.323]),
}

def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    shell=next(o for o in scene.objects if o.name.startswith('BLD_OAB_'))
    assert shell['uid']=='VBL10138'
    local=world.inverted()@shell.matrix_world
    crown=[local@v.co for v in shell.data.vertices if (local@v.co).z>99.]
    assert len(crown)==12 and abs(max(v.x for v in crown)+112.922)<.01
    col=group(scene,'60 | Main Mall · Old Administration','AdminMall')
    col['sources']='VBL10138, UBC building_entraces, UBC Archives campus-buildings/admin, exterior photograph 455922415'
    tin=Grade(scene);rng=random.Random(10138)
    def ground(x,y):
        return tin.hit(*(world@Vector((x,y,0))).xy)[0]
    def put(name,f,edge=0.,solid=False):
        if not f.v:return
        ob=gm.asset(col,'OAB | '+name,f,edge,np.mean(f.v,axis=0))
        ob.parent=frame
        if edge:ob.modifiers[0].segments=2
        if solid:ob['collider']='mesh'
        return ob
    def existing(name,tile=1.):
        key='OAB '+name
        gm.materials[key]=bpy.data.materials[name];gm.meters[key]=tile
        return key
    def toned(name,sample,scale,tone,operation='MULTIPLY'):
        key='OAB | '+name
        mat=bpy.data.materials[sample].copy();mat.name=key
        gm.materials[key]=mat;gm.meters[key]=scale
        nt=mat.node_tree
        bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        bc=bs.inputs['Base Color']
        if bc.is_linked:
            mix=nt.nodes.new('ShaderNodeMixRGB')
            mix.blend_type=operation;mix.inputs[0].default_value=1.
            mix.inputs[2].default_value=(*tone,1.)
            nt.links.new(bc.links[0].from_socket,mix.inputs[1])
            nt.links.new(mix.outputs[0],bc)
        return key
    grey=toned('Pebble stucco','Garden | Cast',3.12,(.88,.826,.757))
    cool=toned('Annex render','Garden | Cast',3.28,(.648,.668,.622))
    trim=toned('Chalk trim','Garden | Cast',1.69,(.48,.46,.411),'SCREEN')
    oak=toned('Oak leaf','Learners | Silvered cedar',1.45,(.621,.373,.208))
    stone=existing('Garden | Coping',2.31)
    curb=existing('Garden | Cast',2.85)
    black=existing('Street | Black gasket')
    shadow=existing('IBLC | Shadow')
    gasket=existing('Street | Mullion shadow')
    patina=existing('Garden | GreenPatina')
    blue=existing('Arts | UBC navy')
    white=existing('IBLC | Porcelain')
    blind=existing('IBLC | Blind')
    silver=existing('Garden | Aluminium')
    pewter=existing('Garden | Pewter')
    glass=[existing('Street | Reflected daylight '+str(i)) for i in range(5)]
    ivy=[]
    for idx,c in enumerate([(.026,.063,.016),(.055,.109,.032),(.09,.143,.044),(.108,.157,.036),(.199,.166,.052)]):
        k='OAB | Ivy '+str(idx)
        gm.basic(k,c,.55,title=k)
        ivy.append(k)

    def lettering(body,position,h,k):
        cv=bpy.data.curves.new('Memorial Road','FONT')
        cv.body=body;cv.size=h;cv.align_x='CENTER';cv.align_y='CENTER'
        cv.extrude=.004;cv.resolution_u=4
        ob=bpy.data.objects.new(body,cv);col.objects.link(ob)
        try:
            me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cv)
        me.transform(Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1))))
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-8],context='FACES')
        bm.to_mesh(me);bm.free();me.update()
        me.materials.append(gm.materials[k])
        ob=bpy.data.objects.new('OAB | '+body,me)
        col.objects.link(ob);ob.parent=frame;ob.location=position
    class Wall:
        def __init__(self,a,b):
            self.o=Vector((*a,0))
            dx,dy=b[0]-a[0],b[1]-a[1]
            self.angle=math.atan2(-dx,dy)
            self.rot=Matrix.Rotation(self.angle,3,'Z')
            self.w=math.hypot(dx,dy)
        def p(self,d,t,z):
            return self.o+self.rot@Vector((d,t,z))
        def box(self,f,d,t,z,depth,width,height,k):
            f.box(self.p(d,t,z),(depth,width,height),k,self.rot)
        def rod(self,f,d,t,z,d2,t2,z2,r,k,n=10):
            f.stem(self.p(d,t,z),self.p(d2,t2,z2),r,r,k,n)

    # 1925 body and rear addition. The two shallow seams between them share
    # the corner piers. Local outward projection clears 144 mm v011 bay mesh.
    strips=[
      ('Main Mall',(-112.940,29.827),(-112.922,49.554),7,[]),
      ('North return',(-112.922,49.554),(-118.66,49.570),2,[]),
      ('North flank',(-118.66,49.570),(-118.654,55.007),2,[]),
      ('Memorial Road',(-118.654,55.007),(-131.325,55.022),5,[6.138]),
      ('West annex north',(-131.325,54.961),(-149.061,54.981),5,[8.414]),
      ('Auditorium lane',(-149.061,54.981),(-149.096,24.622),8,[7.524,15.292,23.235]),
      ('West annex south',(-149.096,24.622),(-131.04,24.602),5,[4.319,13.86]),
      ('South',(-131.040,24.269),(-118.311,24.255),5,[6.836]),
      ('South flank',(-118.311,24.255),(-118.304,29.833),2,[]),
      ('South return',(-118.304,29.833),(-112.940,29.827),2,[])]
    counts={'windows':0,'doors':0,'panes':0}
    for j,(side,a,b,n,doors) in enumerate(strips):
        wall=Wall(a,b);w=wall.w;box=wall.box;rod=wall.rod
        addition=j in (4,5,6)
        lane=j==5
        finish=cool if addition else grey
        body,windows,sashes,details,door=Form(),Form(),Form(),Form(),Form()
        # Continuous shadow wall behind recessed glazing. Projecting render
        # is divided into spandrels and piers so window depth is real.
        box(body,.085,w/2,91.95,.21,w+.348,14.39,shadow)
        bar=.274 if lane else .357
        def band(z1,z2,k):
            box(body,(bar+.117)*.5,w/2,(z1+z2)/2,bar-.117,w+.424,z2-z1,k)
        sill1,head1,sill2,head2=(89.49,92.52,93.89,96.96) if addition else (89.89,92.80,94.168,97.076)
        band(84.78,86.804,stone)
        band(86.804,sill1,finish)
        band(head1,sill2,finish)
        band(head2,99.13,finish)
        for z,h,pr,k in [(88.887,.141,.043,stone),(88.99,.052,.065,curb),(93.29,.05,.021,stone),
                         (97.893,.053,.014,stone),(98.398,.091,.039,trim),(98.53,.069,.05,shadow)]:
            box(body,bar+pr-.043,w/2,z,.086,w+.555,h,k)
        eave=.384 if lane else (.497 if addition else .638)
        box(body,(eave+.08)/2,w/2,98.659,eave-.08,w+.709,.201,trim)
        box(body,eave-.033,w/2,98.78,.092,w+.78,.076,stone)
        box(body,(bar+.045)/2,w/2,98.974,bar+.129,w+.716,.304,finish)
        box(body,(eave-.057)/2,w/2,99.141,eave+.054,w+.778,.089,pewter)
        # Edge reference marks, metal downpipes and clamps on the blank piers.
        for t in [0,w]:
            box(body,bar-.058,t,93.238,.155,.383,9.51,finish)
            box(body,bar-.015,t,87.52,.094,.378,2.046,stone)
        for t in ([.347,w-.31] if n>=5 and not lane else []):
            rod(details,bar+.088,t,87.985,bar+.088,t,98.57,.052,pewter,12)
            rod(details,bar+.088,t,87.99,bar+.088,t,ground(*wall.p(bar+.088,t,0).xy)-.17,.062,gasket)
            for z in [88.871,90.816,93.152,95.487,97.79]:
                rod(details,bar+.088,t,z-.024,bar+.088,t,z+.024,.068,silver,12)
                box(details,bar+.052,t,z,.083,.055,.037,pewter)
        for s0,s1 in [(sill1,head1),(sill2,head2)]:
            t0=-.213
            for i in range(n):
                t=(i+.5)*w/n
                width=w/n*(.795 if addition else .68)
                low=s0==sill1
                if low and any(abs(dt-t)<width*.5+1.02 for dt in doors):
                    continue
                left=t-width/2;right=t+width/2
                box(body,(bar+.124)/2,(left+t0)/2,(s0+s1)/2,bar-.124,left-t0,s1-s0,finish)
                t0=right
                box(windows,.218,t,(s0+s1)*.5,.034,width-.015,s1-s0-.011,gasket)
                q=3 if addition else 2
                rail=s1-(.715 if addition else .862)
                frame_mat=trim if not addition else silver
                for col_i in range(q):
                    u=left+(col_i+.5)*width/q
                    k=glass[rng.choices(range(5),weights=[1,3,4,2,1])[0]]
                    for lo,hi in [(s0,rail),(rail,s1)]:
                        box(windows,.241,u,(lo+hi)/2,.012,width/q-.037,hi-lo-.032,k)
                        counts['panes']+=1
                    if rng.random()<.31:
                        drop=rng.uniform(.196,1.496)
                        box(windows,.251,u,s1-drop/2,.005,width/q-.055,drop,blind)
                        box(sashes,.256,u,s1-drop,.006,width/q-.055,.021,gasket)
                    if not addition:
                        # Upper lights split again with fine painted muntins.
                        box(sashes,.273,u,(rail+s1)/2,.033,.024,s1-rail,trim)
                for k in range(q+1):
                    box(sashes,.277,left+k*width/q,(s0+s1)/2,.052,.066,s1-s0,frame_mat)
                for z in [s0+.015,rail,s1-.015]:
                    box(sashes,.285,t,z,.055,width+.074,.074,frame_mat)
                if not addition:
                    for offset in [-.5,.5]:
                        box(sashes,bar,t+offset*width,(s0+s1)/2,.083,.113,s1-s0+.166,trim)
                    box(sashes,bar,t,s1+.04,.089,width+.226,.145,trim)
                    box(sashes,bar+.026,t,s1+.124,.11,width+.302,.055,curb)
                box(sashes,bar-.032,t,s0-.067,.207,width+.266,.127,curb)
                box(sashes,bar+.014,t,s0-.142,.045,width+.207,.028,stone)
                for u in [left+.045,right-.045]:
                    h=rng.uniform(.10,.43)
                    box(details,bar+.002,u,s0-.14-h*.5,.006,.019,h,stone)
                counts['windows']+=1
            box(body,(bar+.124)/2,(w+.213+t0)/2,(s0+s1)/2,bar-.124,w+.213-t0,s1-s0,finish)
        if addition:
            for i in range(n):
                t=(i+.5)*w/n
                if any(abs(dt-t)<1.74 for dt in doors):continue
                if ground(*wall.p(.41,t,0).xy)>87.32: continue
                box(details,bar+.012,t,87.69,.042,2.44,1.146,gasket)
                for u in [-.778,0,.778]:
                    box(details,bar+.044,t+u,87.692,.035,.709,.978,glass[0])
                box(details,bar+.034,t,87.077,.078,2.536,.106,stone)
        for t in doors:
            counts['doors']+=1
            main=j==3
            z=88.592 if main else ground(*wall.p(.51,t,0).xy)+.038
            # Single door with glazed sidelights on Memorial Road, brushed
            # aluminium leaves on the lower rear annex service level.
            d=.378 if not lane else .285
            k=oak if not addition else pewter
            width=2.308 if main else 1.266
            box(door,d+.106,t,z+1.363,.072,width,2.727,shadow)
            box(door,d+.152,t,z+1.143,.044,1.067,2.222,k)
            box(door,d+.184,t,z+1.47,.021,.818,1.219,glass[2])
            for offset in [-.253,.253]:
                box(door,d+.18,t+offset,z+.463,.022,.396,.594,k)
            for offset in [-.517,.517]:
                box(door,d+.186,t+offset,z+1.145,.049,.085,2.271,k)
            for u in [-1,1]:
                if main:
                    box(door,d+.153,t+u*.817,z+1.195,.054,.461,2.025,glass[1])
                    for h in [.74,1.42,2.13]:
                        box(door,d+.192,t+u*.817,z+h,.061,.483,.041,k)
                box(door,d+.106,t+u*width/2,z+1.387,.252,.152,2.775,trim if main else stone)
            box(door,d+.155,t,z+2.49,.069,width-.154,.368,glass[0])
            box(door,d+.197,t,z+2.244,.067,width-.05,.099,k)
            box(door,d+.095,t,z+2.772,.271,width+.236,.14,trim)
            box(door,d+.229,t,z+.132,.022,.988,.18,pewter)
            pull=d+(.242 if lane else .294)
            rod(door,pull,t+.393,z+.86,pull,t+.393,z+1.322,.017,silver)
            for h in [.87,1.306]:
                rod(door,d+.174,t+.393,z+h,pull,t+.393,z+h,.015,silver)
            if not main:
                box(door,d+.089,t,z-.025,.211 if lane else .414,width+.212,.135,stone)
                if not lane:box(door,d+.355,t,z+2.893,.996,width+.546,.115,patina)
        put(side+' · masonry and reveals',body,.004)
        put(side+' · daylight and blinds',windows)
        put(side+' · frames and sill drip',sashes,.0019)
        put(side+' · service runs',details)
        put(side+' · doors',door,.003)

    # Memorial Road porch. Four short rises terminate at the local grade of
    # the existing apron. Count and projection are estimated from the site.
    x=-124.7924;z=88.592;end=58.006
    steps=Form();rails=Form();porch=Form()
    def north(f,y,h,width,depth,height,k,dx=0.):
        f.box((x+dx,y,z+h),(width,depth,height),k)
    under=ground(x,end)
    rise=(z-under)/4.
    assert .095<rise<.176, (z,under)
    for i in range(4):
        y1=end-i*.337
        y0=y1-.337 if i<3 else 55.16
        h=(i-3)*rise
        north(steps,(y0+y1)/2,h-.386,2.771,y1-y0,.728,stone)
        north(steps,(y0+y1)/2+.014,h-.0325,2.815,y1-y0-.004,.065,curb)
        north(rails,y1-.044,h+.001,2.71,.022,.003,gasket)
        if i==3:
            for u in [-.461,.461]:
                north(rails,(y0+y1)/2,h+.001,.006,y1-y0-.03,.003,stone,u)
    put('Memorial · steps and landing',steps,.005,True)
    for sign in [-1,1]:
        dx=sign*1.274
        def post(a,b,c,d,r,k):
            rails.stem((x+dx,a,z+b),(x+dx,c,z+d),r,r,k,14)
        for y,h in [(55.94,0),(56.886,0),(57.874,-3*rise)]:
            post(y,h-.07,y,h+.864,.026,gasket)
            post(y,h-.04,y,h+.028,.078,pewter)
        for h,rad in [(.46,.017),(.866,.027)]:
            post(55.854,h,56.886,h,rad,gasket)
            post(56.886,h,57.874,h-3*rise,rad,gasket)
            post(57.874,h-3*rise,58.054,h-3*rise,rad,gasket)
        post(58.054,.866-3*rise,58.054,.46-3*rise,.022,gasket)
        # Bracketed hood with folded zinc drip and porch lights
        for y in [55.425,55.52]:
            north(porch,y,2.286,.178,.142,1.28,trim,dx)
        porch.stem((x+dx,55.48,z+1.954),(x+dx,56.384,z+2.873),.074,.074,trim,4)
        north(porch,56.096,2.826,.161,1.43,.134,trim,dx)
        u=1.409*sign
        north(porch,55.498,2.059,.136,.084,.371,gasket,u)
        north(porch,55.595,2.105,.187,.17,.266,white,u)
        for h in [1.932,2.268]:
            north(porch,55.592,h,.237,.197,.068,black,u)
        for v in [-.087,.087]:
            north(porch,55.685,2.098,.017,.016,.322,gasket,u+v)
    put('Memorial · tubular rails and tread inlays',rails)
    north(porch,56.05,3.004,3.841,1.716,.246,trim)
    north(porch,56.065,3.152,3.945,1.773,.068,patina)
    north(porch,56.946,3.092,3.964,.064,.145,pewter)
    north(porch,56.914,2.926,2.748,.046,.277,blue)
    north(porch,55.404,3.939,5.353,.134,.505,blue)
    put('Memorial · canopy and lamps',porch,.004)
    lettering('6328 Memorial Road',(x,56.943,z+2.925),.192,white)
    lettering('Old Administration Building',(x,55.474,z+3.936),.334,white)
    # Galvanized stands face the annex. Keep the Memorial pedestrian line
    # at y=59.6 and the Auditorium passage x=-150.68 clear.
    rack=Form()
    for i in range(4):
        a=-138.052+1.028*i
        y=55.959
        grade=ground(a,y)
        def bend(h,j):
            return (a,y+h,grade+j)
        arc=[bend(-.387,-.24)]
        for s in (-1,1):
            for t in range(6):
                angle=(t if s<0 else 5-t)*math.pi*.1
                arc.append(bend(s*(.265+.122*math.cos(angle)),.662+.122*math.sin(angle)))
            b=y+s*.387;lvl=ground(a,b)
            rack.stem((a,b,lvl-.038),(a,b,lvl+.017),.069,.069,pewter,12)
        arc.append(bend(.387,-.24))
        for p,q in zip(arc,arc[1:]):rack.stem(p,q,.025,.025,pewter,10)
    put('Memorial · cycle parking',rack,solid=True)

    # Sparse ivy on the Main Mall return, not a tree screen. Each twig is
    # attached to the roughcast and carries pointed, folded leaves in depth.
    f=Form();vines=Form()
    east=Wall(strips[0][1],strips[0][2])
    for k in range(15):
        hand=-1 if k<9 else 1
        u=19.19 if hand==-1 else .484
        u+=rng.uniform(-.22,.22)
        height=rng.uniform(3.62,9.41) if k<9 else rng.uniform(1.85,5.45)
        bottom=ground(*east.p(.44,u,0).xy)
        n=round(height/.178);phase=rng.uniform(-2.,2.)
        p=east.p(.426,u,bottom-.12)
        for i in range(n):
            v=i/n
            t=u+hand*(v*v*.664+.149*math.sin(14*v+phase)+.063*math.sin(25*v+2*phase))
            depth=.443+rng.uniform(.004,.086)
            q=east.p(depth,t,bottom+v*height)
            vines.stem(p,q,.011-.008*v,.011-.008*v,oak,5)
            p=q
            for j in range(6):
                size=rng.uniform(.063,.139)
                center=q+Vector((rng.uniform(.01,.106),rng.uniform(-.217,.217),rng.uniform(-.12,.13)))
                rot=Matrix.Rotation(rng.uniform(-1.37,1.37),3,'X')@Matrix.Rotation(rng.uniform(-.54,.75),3,'Z')
                verts=[center+rot@(Vector(pt)*size) for pt in [(0,0,.68),(-.19,-.735,.25),(-.16,-.65,-.34),(0,0,-.93),(-.21,.64,-.17),(-.13,.785,.375),(.19,0,0)]]
                f.add(verts,[(6,a,(a+1)%6) for a in range(6)],rng.choices(ivy,[3,6,4,2,.52])[0])
    put('Main Mall · vines',vines)
    put('Main Mall · climbing ivy',f)
    for name,x,y,target,lens in [('AdminFront',-124.7,65.5,(-124.8,55.04,92.48),19.65),
                                 ('AdminPath',-96.945,38.39,(-113.87,39.69,93.052),21.3)]:
        camera(col,name,(x,y,ground(x,y)+1.636),target,lens).parent=frame
    bpy.context.view_layer.update()
    return dict(uid='VBL10138',frontage_m=19.727,door_axes=counts['doors'],window_groups=counts['windows'],
        panes=counts['panes'],entry_steps=4,rise_m=round(rise,4),cycle_stands=4,
        camera_names=['AdminFront','AdminPath'])

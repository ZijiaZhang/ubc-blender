"""VBL10047, 2045 East Mall. Exterior only, Garden local metres.
UBC Heritage HERITAGE_UBC_HebbSOS.pdf pp. 2–4; UBC Archives /buildings/hebb;
Acton Ostry renewal 2020, Architizer /projects/ubc-hebb-building-1/;
Urban Arts /hebb-theatre-1/. Dimensions other than surveyed footprint,
maximum roof datum and entrance axes are estimates. Use in place of both
the old extruded mass and the preliminary HEBB campus envelope.
"""
import math,random
import bpy,bmesh
import numpy as np
from mathutils import Matrix,Vector
from Campus_Access import Grade,camera,group
import Garden_Materials as gm
from Maquette import Form

SCANS={
 'Hebb | Mineral grey':('Architecture/concrete_wall_007_base.jpg',[1.24,1.21,1.19]),
 'Hebb | Rain marks':('Architecture/concrete_wall_007_base.jpg',[.74,.73,.682]),
 'Hebb | Poured walk':('Architecture/gravel_concrete_02_base.jpg',[1.196,1.176,1.143]),
}
# Roof ring in GIS order. The source stores the same height at all 42 corners.
RING=[
    (56.85,-215.918),(56.836,-209.713),(61.458,-209.621),(61.452,-206.865),
    (60.880,-206.867),(60.846,-191.514),(67.242,-191.499),(67.236,-188.769),
    (69.347,-188.764),(69.353,-191.278),(73.164,-191.271),(73.172,-194.885),
    (84.151,-194.860),(84.149,-194.029),(89.017,-194.018),(89.010,-191.116),
    (92.952,-191.107),(92.946,-188.665),(95.545,-188.659),(95.516,-175.633),
    (93.065,-175.638),(93.060,-173.348),(89.140,-173.356),(89.134,-170.459),
    (86.335,-170.466),(86.333,-169.499),(73.339,-169.528),(73.347,-173.188),
    (69.248,-173.196),(69.253,-175.536),(66.998,-175.541),(66.995,-173.993),
    (61.136,-174.006),(61.141,-176.135),(59.156,-176.139),(59.154,-175.638),
    (57.079,-175.642),(57.083,-177.152),(54.559,-177.158),(54.543,-170.030),
    (41.698,-170.058),(41.799,-215.921)]

def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    shell=next(o for o in scene.objects if o.name.startswith('BLD_HEBB_'))
    assert shell['uid']=='VBL10047'
    local=world.inverted()@shell.matrix_world
    crown=[local@v.co for v in shell.data.vertices if (local@v.co).z>111.]
    assert len(crown)==42
    assert max(min(math.hypot(p.x-x,p.y-y) for p in crown) for x,y in RING)<.006
    col=group(scene,'64 | University Blvd · Hebb','HebbMall')
    col['sources']='HEBB / VBL10047 / 2045 East Mall / UBC building_entraces, campus heights, Heritage SOS, Acton Ostry'
    tin=Grade(scene);rng=random.Random(10047)
    def hit(x,y):return tin.hit(*(world@Vector((x,y,0))).xy)
    def ground(x,y):return hit(x,y)[0]
    def put(name,f,edge=0.,solid=False):
        if not f.v:return
        ob=gm.asset(col,'Hebb | '+name,f,edge,np.mean(f.v,axis=0));ob.parent=frame
        if edge:ob.modifiers[0].segments=2
        if solid:ob['collider']='mesh'
        return ob
    def mat(name,meters=1.):
        key='Hebb '+name
        gm.materials[key]=bpy.data.materials[name];gm.meters[key]=meters
        return key
    def tint(name,source,gain,meters):
        key='Hebb | '+name
        m=bpy.data.materials[source].copy();m.name=key
        gm.materials[key]=m;gm.meters[key]=meters
        nt=m.node_tree
        base=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color']
        if base.is_linked:
            mult=nt.nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY'
            mult.inputs[0].default_value=1.;mult.inputs[2].default_value=(*gain,1.)
            nt.links.new(base.links[0].from_socket,mult.inputs[1])
            nt.links.new(mult.outputs[0],base)
        return key
    grey=tint('Mineral grey','Garden | Cast',(.97,.95,.90),3.6)
    stained=tint('Rain marks','Garden | Cast',(.543,.549,.508),2.43)
    walk=tint('Poured walk','Garden | Coping',(1.19,1.16,1.13),2.19)
    curb=mat('Garden | Cast',3.1)
    stone=mat('Garden | Coping',2.51)
    slate=mat('Garden | Slate')
    black=mat('Street | Black gasket')
    gap=mat('IBLC | Shadow')
    metal=mat('Garden | Pewter')
    silver=mat('Garden | Aluminium')
    copper=mat('Garden | GreenPatina')
    blue=mat('Arts | UBC navy')
    white=mat('IBLC | Porcelain')
    blind=mat('IBLC | Blind')
    mortar=mat('Arts | Mortar')
    brick=[mat('Arts | Lime '+str(i)) for i in range(7)]
    glass=[mat('Street | Reflected daylight '+str(i)) for i in range(5)]
    def writing(text,pos,h,angle=0.,k=white):
        font=bpy.data.curves.new('Hebb typography','FONT')
        font.body=text;font.size=h;font.align_x='CENTER';font.align_y='CENTER'
        font.extrude=.005;font.resolution_u=4
        tmp=bpy.data.objects.new(text,font);col.objects.link(tmp)
        try:me=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(font)
        me.transform(Matrix.Rotation(angle,4,'Z')@Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))))
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1.e-8],context='FACES')
        bm.to_mesh(me);bm.free();me.update();me.materials.append(gm.materials[k])
        ob=bpy.data.objects.new('Hebb | '+text,me);col.objects.link(ob)
        ob.parent=frame;ob.location=pos
    class Elevation:
        def __init__(self,a,b):
            self.o=Vector((*a,0))
            dx,dy=b[0]-a[0],b[1]-a[1]
            self.angle=math.atan2(-dx,dy)
            self.R=Matrix.Rotation(self.angle,3,'Z')
            self.w=math.hypot(dx,dy)
        def p(self,d,t,z):
            return self.o+self.R@Vector((d,t,z))
        def box(self,f,d,t,z,h,w,l,k):
            f.box(self.p(d,t,z),(h,w,l),k,self.R)
        def rod(self,f,d,t,z,d2,t2,z2,r,k):
            f.stem(self.p(d,t,z),self.p(d2,t2,z2),r,r,k,12)

    # Four closed prisms match the source ring. Internal parting faces
    # are kept for watertight collisions, never laid over a street face.
    ring=[(min(crown,key=lambda v:(v.x-x)**2+(v.y-y)**2)).xy[:] for x,y in RING]
    join=(60.846,-176.1355)
    tower=ring[:6]+[join]+ring[34:]
    link=ring[5:11]+ring[27:34]+[join]
    hall=ring[10:16]+ring[22:28]
    foyer=ring[15:23]
    def solid(name,points,z,finish):
        n=len(points);f=Form()
        f.add([(x,y,h) for h in [84.05,z] for x,y in points],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],finish)
        f.add([(x,y,z) for x,y in points],[tuple(range(n))],slate)
        f.add([(x,y,84.05) for x,y in points],[tuple(reversed(range(n)))],stone)
        ob=put(name,f,solid=True);ob['replaces_uid']='VBL10047'
    solid('Tower envelope',tower,108.44,grey)
    solid('Link envelope',link,91.91,stone)
    solid('Lecture theatre envelope',hall,94.81,stone)
    solid('Theatre entrance envelope',foyer,92.86,gap)
    roof=Form()
    roof.box((50.263,-193.652,109.63),(9.08,30.781,2.85),stained)
    roof.box((50.263,-193.652,111.068),(9.32,31.006,.098),metal)
    for side in [-1,1]:
        for y in [-203.865,-197.786,-188.586,-183.699]:
            roof.box((50.263+side*4.546,y,109.793),(.079,3.799,1.773),gap)
            for i in range(17):
                roof.box((50.263+side*4.626,y,109.006+i*.097),(.101,3.718,.046),metal)
    put('Roof · screened mechanical penthouse',roof,.006,True)

    core=Form();ribbons=Form();sash=Form();drips=Form();bricks=Form()
    counts=dict(panes=0,brick_units=0,door_leaves=0)
    def glazing(wall,u,v,lo,hi,n,each=1.,k=black):
        # Thin structural grid, transom, dark gasket and varied exposed lites.
        box=wall.box
        step=(v-u)/n
        box(ribbons,.038,(v+u)/2,(lo+hi)/2,.056,v-u,hi-lo,gap)
        for i in range(n):
            t=u+step*(i+.5)
            pane=rng.choice(glass)
            box(ribbons,.087,t,(lo+hi)/2,.028,step-.036,hi-lo-.054,pane)
            counts['panes']+=1
            if each and rng.random()<.315:
                drop=rng.uniform(.156,.575)*(hi-lo)
                box(ribbons,.107,t,hi-drop/2,.008,step-.074,drop,blind)
            if each:
                box(sash,.141,t,lo+.678,.074,step,.039,k)
                if each==3:
                    box(sash,.161,t,hi-.53,.071,step,.035,k)
        for i in range(n+1):
            box(sash,.14,u+i*step,(lo+hi)/2,.113,.057,hi-lo,k)
        for z in [lo+.013,hi-.013]:
            box(sash,.151,(u+v)*.5,z,.115,v-u+.062,.065,k)
    def norman(wall,u,v,z0,z1):
        # Nominal 12-inch long glazed units. Exposed mortar avoids a tiled
        # white noise texture across the shadow under each concrete slab.
        box=wall.box
        box(core,.084,(u+v)/2,(z0+z1)/2,.134,v-u,z1-z0,mortar)
        rows=round((z1-z0)/.076);dz=(z1-z0)/rows
        n=max(2,round((v-u)/.308));dt=(v-u)/n
        for j in range(rows):
            z=z0+dz*j+.003
            for i in range(n+j%2):
                t=(i-.5*(j%2))*dt
                l=u+max(0,t)+.004;r=u+min(t+dt,v-u)-.004
                d=.154+rng.uniform(0,.0016)
                bricks.add([wall.p(d,a,b) for a,b in ((l,z),(r,z),(r,z+dz-.006),(l,z+dz-.006))],[(0,1,2,3)],rng.choice(brick))
                counts['brick_units']+=1
    for i in [0,1,2,3,4,34,35,36,37,38,39,40,41]:
        wall=Elevation(ring[i],ring[(i+1)%42]);w=wall.w;box=wall.box
        if i==4:
            wall=Elevation(ring[4],join);w=wall.w;box=wall.box
        box(core,.074,w/2,85.703,.186,w+.128,3.25,stained)
        for j in range(5):
            z0=87.312+j*4.19;z1=z0+4.19
            box(core,.081,w/2,z1-.131,.363,w+.398,.244,curb)
            box(drips,.222,w/2,z1-.295,.059,w+.081,.036,stained)
            if w<1.56 or (i==37 and j==0) or (i==1 and j==0):
                continue
            if i in (39,41,40,4):
                # End towers of continuous steel-framed glazing. Rear
                # punched bays between white Norman brick panels.
                pitch=4.65 if i==40 else 5.357
                n=max(2,round(w/pitch))
                for b in range(n):
                    u=w*b/n;v=w*(b+1)/n
                    if b in [0,n-1]:
                        glazing(wall,u+.02,v-.02,z0+.04,z1-.278,4)
                    elif i==40:
                        norman(wall,u,v,z0,z0+.839)
                        norman(wall,u,u+.49,z0+.839,z1-.269)
                        norman(wall,v-.49,v,z0+.839,z1-.269)
                        glazing(wall,u+.52,v-.52,z0+.873,z1-.274,3,3)
                        box(core,.142,(u+v)/2,z0+.817,.19,v-u-.697,.122,curb)
                    else:
                        norman(wall,u,u+.871,z0,z1-.274)
                        glazing(wall,u+.9,v-.887,z0+.149,z1-.274,3)
                        norman(wall,v-.864,v,z0,z1-.274)
            elif i in [2,38,0]:
                glazing(wall,.059,w-.059,z0+.047,z1-.311,max(2,round(w/1.023)))
            else:
                norman(wall,0,w,z0+.012,z1-.286)
        box(core,.071,w/2,108.353,.342,w+.332,.196,grey)
        box(core,.081,w/2,108.457,.379,w+.387,.073,metal)
    put('Tower · exposed floor slabs',core,.006)
    put('Tower · glazed Norman brick',bricks)
    put('Tower · experimental corner glazing',ribbons)
    put('Tower · steel mullions and awnings',sash,.004)
    put('Tower · recessed drips',drips)

    # Third-floor stepped skywalk to the Hennings projection across
    # Volkoff Lane. Preserve the full lane below and avoid ground supports.
    bridge=Form()
    for j in range(3):
        z=95.622-.191*j;y=-170.183+(j+.5)*2.39
        bridge.box((51.914,y,z),(3.16,2.416,.31),curb)
        bridge.box((51.914,y,z+3.272),(3.169,2.416,.217),grey)
        bridge.box((51.914,y,z+3.405),(3.232,2.437,.061),metal)
        bridge.box((50.483,y,z+1.62),(.223,2.404,3.139),stone)
        bridge.box((53.366,y,z+1.621),(.083,2.389,3.055),glass[j+1])
        for h in [.342,2.549,3.09]:
            bridge.box((53.436,y,z+h),(.108,2.41,.058),black)
        for u in [-1.173,-.392,.392,1.173]:
            bridge.box((53.423,y+u,z+1.627),(.097,.055,3.064),metal)
    put('Volkoff · stepped glazed skywalk',bridge,.005,True)

    # Vertical precast panels and stepped copper fascia wrap all exposed
    # theatre returns, including the short orthogonal jogs at the plaza.
    panel=Form();caps=Form();patina=Form();ribbons=Form();sash=Form()
    for i in range(5,34):
        w0=Elevation(ring[i],ring[i+1]);box=w0.box;w=w0.w
        is_link=i<10 or i>=27
        is_lobby=15<=i<22
        roof_z=91.91 if is_link else (92.86 if is_lobby else 94.81)
        z0=ground(*w0.p(.148,w/2,0).xy)
        z1=roof_z-.52
        if is_link:
            if i in (6,7,29,30,31,32,33):
                glazing(w0,.048,w-.048,z0-.085,z1,max(1,round(w/1.409)),0)
            else:
                box(panel,.051,w/2,(z1+84.08)/2,.154,w+.083,z1-84.08,grey)
        else:
            if is_lobby:
                z_low=89.108
                glazing(w0,.031,w-.031,85.578,z_low,max(1,round(w/1.226)),0)
                box(caps,.135,w/2,z_low,.366,w+.294,.132,slate)
            else:
                z_low=86.237
                box(panel,.082,w/2,85.201,.208,w+.185,2.117,stained)
            n=max(1,round(w/1.336))
            box(panel,.064,w/2,(z1+z_low)/2,.102,w+.057,z1-z_low,stained)
            for j in range(n):
                t=(j+.5)*w/n
                box(panel,.132,t,(z1+z_low)/2,.159,w/n-.016,z1-z_low-.024,rng.choice([grey,grey,grey,curb]))
                # Narrower runoff at alternate panel joints plus weep holes.
                if j%2==1:
                    h=rng.uniform(.283,1.171)
                    box(patina,.213,t-.5*w/n+.031,z1-h/2,.006,.021,h,stained)
                for m in [-1,1]:
                    for z in [z_low+.19,z1-.232]:
                        w0.rod(patina,.210,t+m*.321*w/n,z,.217,t+m*.321*w/n,z,.013,stone)
            box(caps,.097,w/2,z_low-.046,.389,w+.324,.116,stained)
        box(caps,.051,w/2,z1+.026,.411,w+.33,.095,black)
        box(caps,.131,w/2,z1+.284,.36,w+.46,.435,metal if is_link else copper)
        box(caps,.125,w/2,roof_z-.011,.424,w+.581,.077,metal)
        for j in range(1,round(w/1.37)):
            box(patina,.314,w*j/round(w/1.37),z1+.283,.025,.032,.426,metal)
    put('Theatre · precast fins',panel,.006)
    put('Theatre · weathered copper fascias',caps,.007)
    put('Theatre · rain marks and form ties',patina)
    put('Theatre · foyer and link glazing',ribbons)
    put('Theatre · foyer mullions',sash,.004)

    # The east bank of three leaves is distinct from the north tower entry.
    # All four mapped door axes are projected orthogonally to their wall.
    entries=[(18,-182.098,3,85.692,'East Mall'),(37,55.485,1,87.304,'Volkoff'),
             (1,58.597,1,87.241,'Tower service'),(26,-172.825,1,86.936,'Link service')]
    for i,axis,n,base,name in entries:
        wall=Elevation(ring[i],ring[i+1]);box=wall.box
        center=(axis-wall.o.y) if i==18 else (wall.o.x-axis if i==37 else (wall.o.y-axis if i==26 else axis-wall.o.x))
        width=n*1.151
        frame_d=.299 if i!=18 else .363
        f=Form();e=Form()
        box(f,frame_d,center,base+1.459,.179,width+.43,2.927,black)
        box(f,frame_d+.103,center,base+2.616,.07,width+.163,.453,glass[0])
        for sign in [-1,1]:
            box(f,frame_d+.17,center+sign*(width/2+.065),base+1.455,.146,.135,2.93,metal)
        box(f,frame_d+.166,center,base+2.331,.172,width+.285,.165,silver)
        for j in range(n):
            t=center+1.151*(j-(n-1)/2)
            box(f,frame_d+.133,t,base+1.138,.087,1.105,2.206,glass[(2+j)%5])
            for q in [-.526,.526]:
                box(f,frame_d+.196,t+q,base+1.143,.078,.074,2.286,metal)
            for z,h in [(.143,.216),(.93,.075),(2.21,.093)]:
                box(f,frame_d+.19,t,base+z,.081,1.062,h,silver)
            for z in [.865,1.496]:
                wall.rod(f,frame_d+.218,t+.402,base+z,frame_d+.346,t+.402,base+z,.014,silver)
            wall.rod(f,frame_d+.347,t+.402,base+.865,frame_d+.347,t+.402,base+1.496,.018,silver)
            counts['door_leaves']+=1
        box(f,frame_d+.185,center,base+.014,.423,width+.394,.061,metal)
        if i==18:
            box(f,.831,center,base+3.147,1.959,9.06,.179,stone)
            box(f,1.758,center,base+3.186,.127,9.123,.302,copper)
            box(f,.627,center,base+2.852,.128,3.629,.342,black)
            writing('2045 East Mall',wall.p(.693,center,base+2.857),.255,wall.angle)
            for s in [-1,1]:
                u=center+s*2.957
                box(f,.39,u,base+1.768,.211,1.724,2.627,slate)
                box(f,.476,u,base+2.141,.081,1.687,.867,black)
                writing('HEBB',wall.p(.519,u,base+2.145),.496,wall.angle)
                box(e,.91,u,base+3.038,.04,2.15,.021,white)
            for j in range(8):
                box(e,1.551,center+(j-3.5)*1.068,base+3.043,.117,.123,.037,white)
        if i==37:
            box(f,2.946,center,base+3.215,5.48,2.278,.261,grey)
            box(f,5.656,center,base+3.212,.134,2.394,.301,black)
            box(e,2.972,center,base+3.064,5.361,.198,.042,metal)
            box(e,2.965,center,base+3.041,5.277,.132,.013,white)
            box(f,.549,center,base+2.759,.096,2.039,.353,black)
            writing('2045 East Mall',wall.p(.601,center,base+2.764),.199,wall.angle)
            # Keep the projecting directory clear of the approach below.
            f.box((54.887,-174.933,89.929),(.119,2.938,.682),blue)
            writing('Physics and Astronomy',(54.95,-174.933,90.003),.201)
            writing('Hebb Building',(54.95,-174.933,89.721),.159)
        put(name+' · aluminium entrance',f,.003,True)
        put(name+' · linear soffit lights',e,.002)

    # Existing Access 024–026 remain at the north crossing. Leave court 850
    # and street centerline unobstructed. Reuse the continuous TIN collider.
    pavers=Form();grate=Form()
    for i in range(5):
        for j in range(15):
            x=95.743+i*.659;y=-187.047+j*.661
            coords=[(x+.005,y+.005),(x+.654,y+.005),(x+.654,y+.656),(x+.005,y+.656)]
            grade=[hit(*q) for q in coords]
            if any(g[1]!=17 for g in grade):continue
            vs=[(px,py,g[0]+.012) for (px,py),g in zip(coords,grade)]
            pavers.add(vs+[(a,b,z-.043) for a,b,z in vs],[(0,1,2),(2,3,0),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],
                       rng.choice([walk,walk,walk,grey]))
    put('East Mall · sloping concrete apron',pavers)
    for j in range(15):
        x=99.102;y=-186.723+j*.661;z=ground(x,y)+.015
        pitch=Matrix.Rotation(-math.atan2(ground(x+.2,y)-ground(x-.2,y),.4),3,'Y')
        grate.box((x,y,z-.017),(.119,.652,.038),black,pitch)
        for u in range(16):
            grate.box((x,y+(u-7.5)*.041,z+.004),(.118,.016,.009),metal,pitch)
    put('East Mall · channel grate',grate)
    bed=Form();leaves=Form()
    earth=mat('Garden | Earth',.8)
    leaf=[]
    for j,tone in enumerate([(.036,.074,.014),(.058,.119,.043),(.109,.152,.035),(.126,.146,.043),(.211,.141,.049)]):
        k='Hebb | Sedge '+str(j)
        gm.basic(k,tone,.638,title=k);leaf.append(k)
    for x,y in [(96.505,-173.236),(96.423,-191.755)]:
        z=ground(x,y)+.441
        bed.box((x,y,z-.36),(2.913,.884,.662),stained)
        bed.box((x,y,z),(2.97,.951,.128),curb)
        bed.box((x,y,z+.052),(2.618,.713,.058),earth)
        for i in range(85):
            cx=x+rng.uniform(-1.26,1.26);cy=y+rng.uniform(-.31,.31)
            for j in range(13):
                R=Matrix.Rotation(rng.random()*math.tau,3,'Z')
                h=rng.uniform(.113,.433);span=rng.uniform(.083,.313)
                o=Vector((cx,cy,z+.075))
                vertices=[o+R@Vector(a) for a in [(0,-.01,0),(0,.01,0),(.28*span,.022,h*.868),(.28*span,-.022,h*.868),(span,0,h*.722)]]
                leaves.add(vertices,[(0,1,2,3),(3,2,4)],rng.choices(leaf,[5,5,3,3,1])[0])
    put('Theatre · planter kerb and bed',bed,.011,True)
    put('Theatre · sedge and dry tips',leaves)
    for name,x,y,target,lens in [('HebbFront',108.324,-183.947,(95.536,-182.04,88.602),22.08),
                                 ('HebbPath',78.751,-165.786,(54.834,-174.337,94.117),20.4)]:
        camera(col,name,(x,y,ground(x,y)+1.62),target,lens).parent=frame
    bpy.context.view_layer.update()
    return dict(uid='VBL10047',towers=1,storeys=5,roof_max_m=111.117,lecture_roof_m=94.81,
                foyer_roof_m=92.86,door_groups=4,planters=2,apron_units=len(pavers.f)//6,
                cameras=['HebbFront','HebbPath'],**counts)

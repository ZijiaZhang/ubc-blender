"""Learners' Walk to Hennings north entry, in the v010 Garden frame.
Pedestrian surface 692, planting beds 2753, 2738, 2746, 11941 and 11942.
Exterior dimensions are photo estimates registered to VBL10359. The mapped
main entrance is a four-door group at (46.83,-118.60). No interiors.
"""
from math import sin,cos,tau,atan2,hypot,ceil
import random
import bpy
import numpy as np
from mathutils import Matrix, Vector
from Campus_Access import group,camera,Grade
from Maquette import Form
from Mall_North import _lay,_mesh
import Garden_Materials as gm

SCANS={'IBLC | Ashlar':('Architecture/stone_brick_wall_001_base.jpg',[2.10]*3),
       'IBLC | Granite':('Architecture/granite_wall_base.jpg',[1.12]*3),
       'Learners | Silvered cedar':('Architecture/fine_grained_wood_base.jpg',[.71,.66,.57])}


def build(scene):
    col=group(scene,'52 | Learners Walk · Hennings approach','HennWalk')
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    tin=Grade(scene)
    shell=next(o for o in scene.objects if o.name.startswith('BLD_HENN_'))
    assert shell['uid']=='VBL10359'
    m=world.inverted()@shell.matrix_world
    crown=[m@v.co for v in shell.data.vertices if (m@v.co).z>103.]
    anchors=sorted((p for p in crown if -119.<p.y<-116.),key=lambda p:p.x)
    assert len(anchors)==6 and abs(anchors[2].x-37.921)<.01
    assert abs(anchors[3].x-53.53)<.01
    col['sources']='UBCV landscape_hard 692 / building_entraces VBL10359 / campus_trees'
    rng=np.random.default_rng(10359)
    r=random.Random(10359)
    def hit(x,y):
        return tin.hit(*(world@Vector((x,y,0.))).xy)
    def ground(x,y):
        return hit(x,y)[0]
    def grade(_,xy):
        pts=xy.reshape(-1,2)
        hits=np.asarray([hit(x,y)[:2] for x,y in pts])
        bad=hits[:,1]!=17
        if bad.any():
            raise ValueError(('off pedestrian 692',pts[bad][:4],hits[bad][:4]))
        return hits[:,0].reshape(xy.shape[:-1])
    def add(name,f,edge=0.,solid=False):
        ob=gm.asset(col,'HENN | '+name,f,edge,np.mean(f.v,axis=0))
        ob.parent=frame
        if edge:ob.modifiers[0].segments=2
        if solid:ob['collider']='mesh'
        return ob
    def block(name,pos,size,turn=0):
        ob=bpy.data.objects.new('HENN | '+name,None)
        col.objects.link(ob)
        ob.parent=frame
        ob.location=pos
        ob.rotation_euler.z=turn
        ob.empty_display_size=.048
        ob['collider']='box'
        ob['size_m']=list(size)
    def finish(k,label,size=1.):
        gm.materials[k]=bpy.data.materials[label]
        gm.meters[k]=size
        return k
    cast=finish('HNCast','Garden | Cast',4.08)
    stone=finish('HNStone','Garden | Coping',2.18)
    alloy=finish('HNAlloy','Garden | Aluminium')
    steel=finish('HNSteel','Garden | Pewter')
    dark=finish('HNDark','Garden | Slate')
    recess=finish('HNShade','IBLC | Shadow')
    zinc=finish('HNZinc','Learners | zinc')
    wood=finish('HNCedar','Learners | Silvered cedar',1.64)
    panes=[finish('HNPane'+str(i),'Street | Reflected daylight '+str(i)) for i in range(5)]
    def field(ob,name):
        ob.name=ob.data.name='HENN | '+name
        ob['ground_source']='UBCV landscape_hard 692, evaluated terrain on both sides of sector boundary'
        a=ob.data.color_attributes['Batch tone']
        vals=np.empty(4*len(a.data),'f')
        a.data.foreach_get('color',vals)
        vals.reshape(-1,4)[:,:3]*=[1.05,.993,.875]
        a.data.foreach_set('color',vals)
    # Exact north seam of v010 Learners. The outer soldier courses follow
    # the measured lawn taper. Grade both sides of every shoulder separately.
    n=_lay(col,frame,(-96.764,-74.315,26.26,32.518,26.02,32.32),'Hennings',grade,rng)
    field(col.objects[0],'Learners · south extension')
    def paving(name,edges,w,h,stagger):
        # Piecewise-linear left and right boundaries. Aligned cross joints
        # at surveying breakpoints prevent long skinny fragments in the flare.
        blocks=[];borders=[];area=0.
        for (ya,xa,xb),(yb,xc,xd) in zip(edges,edges[1:]):
            rows=max(1,round((yb-ya)/h)); dy=(yb-ya)/rows
            area+=(xb-xa+xd-xc)*(yb-ya)*.5
            for j in range(rows):
                y=ya+j*dy
                left=xa+(xc-xa)*j/rows;right=xb+(xd-xb)*j/rows
                lo=xa+(xc-xa)*(j+1)/rows;hi=xb+(xd-xb)*(j+1)/rows
                nx=round((right-left+hi-lo)*.5/w)
                # Keep coursing on an even field with fitted opening units.
                shift=.5*(j%2) if stagger else 0.
                for i in range(nx+int(shift>0)):
                    u=max(0.,(i-shift)/nx);v=min(1.,(i+1-shift)/nx)
                    blocks.append([(left+u*(right-left),y),(left+v*(right-left),y),
                                   (lo+v*(hi-lo),y+dy),(lo+u*(hi-lo),y+dy)])
                    borders.append(u==0 or v==1 or j==0 or j==rows-1)
        xy=np.asarray(blocks)
        count=len(blocks)
        signs=np.asarray([[1,1],[-1,1],[-1,-1],[1,-1]])
        shoulders=xy+signs*rng.uniform(.00176,.00232,(count,1,1))
        caps=shoulders+signs*rng.uniform(.002,.0031,(count,1,1))
        z=grade(17,shoulders)
        center=grade(17,shoulders.mean(1))
        lift=rng.uniform(.0048,.0065,(count,1))+np.maximum(0.,center-z[:,[0,2]].mean(1))[:,None]
        v=np.empty((count,12,3),'f')
        v[:,:4,:2]=v[:,4:8,:2]=shoulders
        v[:,8:,:2]=caps
        v[:,:4,2]=z-.012; v[:,4:8,2]=z+lift-.00195; v[:,8:,2]=z+lift
        pattern=[[8,9,10],[8,10,11]]
        for k in [0,4]:
            for i in range(4):
                a=k+i;b=k+(i+1)%4
                pattern.extend([[a,b,b+4],[a,b+4,a+4]])
        tri=(np.arange(count,dtype='i')[:,None,None]*12+np.asarray(pattern,'i')).reshape(-1,3)
        src=np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
        uv=(rng.integers(0,6,(count,1,2))+.038+np.vstack([src+.005,src,src+signs*.014])*.924)/6
        tint=np.clip(rng.normal(.851,.062,count),.59,1.06)
        tint[borders]*=.795
        warm=rng.normal(0.,.023,count)
        color=np.repeat(np.stack([tint+warm,tint,tint-warm],axis=1)[:,None,:],12,axis=1)
        color[:,:4]*=.28; color[:,4:8]*=.78
        attr={'Batch tone':color.reshape(-1,3),'Arris':np.tile([0.]*4+[1.]*4+[0.]*4,count)}
        o=_mesh(col,frame,name,v.reshape(-1,3).astype('d'),tri,'Library Garden | Weathered plaza units',
                attr,uv.reshape(-1,2))
        o['field_units']=count-sum(borders)
        o['border_units']=sum(borders)
        o['horizontal_area_m2']=area
        field(o,name)
        return count
    n+=paving('Agricultural Road · crossing',[(-101.196,26.26,58.598),(-96.764,26.26,58.598)],.291,.14,True)
    n+=paving('Hennings · approach',[(-105.238,27.012,58.598),(-101.196,27.012,58.598)],.59,.59,False)
    n+=paving('Hennings · fan',[(-110.95,35.927,55.30),(-108.609,33.7,57.576),
        (-107.601,33.7,58.598),(-105.238,33.7,58.598)],.59,.59,False)
    area=sum(o.get('horizontal_area_m2',0.) for o in col.objects)
    # The fine terrain atlas is retained below the steps. At the landing the
    # clay units sit on an independent deck, with its own solid in Godot.
    ash=finish('HNAsh','IBLC | Ashlar',2.34)
    granite=finish('HNGranite','IBLC | Granite',2.13)
    oak=finish('HNOak','IBLC | Oak')
    lamp=finish('HNOpal','Barber | Opal')
    clay=[finish('HNClay'+str(i),'Sedgewick | Brick'+str(i)) for i in range(7)]
    x0,x1=38.48,52.96
    mid=(x0+x1)*.5
    width=x1-x0
    toe=-110.95
    ztop=88.078
    rise=.139
    tread=.411
    rear=toe-5*tread
    threshold=-118.312
    base=ztop-5*rise
    steps=Form();treads=Form();masonry=Form();bricks=Form()
    for j in range(5):
        y=toe-j*tread;z=base+(j+1)*rise
        steps.box((mid,y-tread*.5,z-.405),(width,tread+.001,.741),granite)
        for i in range(11):
            x=x0+width*(i+.5)/11
            treads.box((x,y-.197,z-.022),(width/11-.006,.429,.044),cast)
            treads.box((x,y+.008,z-.015),(width/11-.008,.028,.033),stone)
        steps.box((mid,y-.022,z-.063),(width-.02,.029,.026),dark)
    steps.box((mid,(rear+threshold)/2,ztop-.437),(width,rear-threshold,.834),dark)
    block('Top landing',(mid,(rear+threshold)/2,ztop-.387),(width,rear-threshold,.774))
    # Smooth walking plane follows the five nosings. The lower lip tapers
    # into the walk so the collision controller can climb from either flank.
    length=tread*5
    block('Five nosings · walking plane',(mid,(toe+rear)*.5+tread,ztop-.5*rise*5-.045),
          (width,hypot(length,5*rise),.09))
    col.objects[-1].rotation_euler.x=-atan2(5*rise,length)
    block('Head of stair',(mid,rear+.20,ztop-.10),(width,.431,.20))
    # Five-course stacks with bed joints, varied block lengths and fitted caps.
    def blocks(f,x,y,start,end,z0,z1,along_y,depth):
        rows=max(1,round((z1-z0)/.241))
        for row in range(rows):
            h=(z1-z0)/rows
            pos=start
            while pos<end-.01:
                w=min(end-pos,r.uniform(.253,.578))
                if end-pos-w<.18:w=end-pos
                p=pos+w*.5
                d=depth+r.uniform(-.012,.016)
                size=(d,w-.009,h-.011) if along_y else (w-.009,d,h-.011)
                f.box((x if along_y else p,p if along_y else y,z0+(row+.5)*h),
                      size,r.choice([stone,granite,granite,granite]))
                pos+=w
    for side in [-1,1]:
        x=mid+side*(width*.5+.233)
        for j,(a0,b0,z) in enumerate([(toe+.299,toe-.78,87.928),
                       (toe-.78,toe-1.6,88.232),(toe-1.6,threshold,88.641)]):
            steps.box((x,(a0+b0)*.5,(z+86.73)*.5),(.446,a0-b0,z-86.73),ash)
            blocks(masonry,x,0,b0,a0,86.93,z,True,.468)
            count=ceil((a0-b0)/1.19)
            for i in range(count):
                masonry.box((x,b0+(a0-b0)*(i+.5)/count,z+.037),
                            (.519,(a0-b0)/count-.007,.084),stone)
            block('Granite wing return',(x,(a0+b0)/2,(86.73+z+.079)/2),(.489,a0-b0,z+.079-86.73))
    for j in range(52):
        d=(rear-threshold)/52
        for i in range(68+j%2):
            left=x0+max(i-.5*(j%2),0)*width/68
            right=min(x1,x0+(i+1-.5*(j%2))*width/68)
            bricks.box(((left+right)*.5,rear-(j+.5)*d,ztop-.017+r.uniform(-.001,.0007)),
                       (right-left-.0045,d-.0046,.034),r.choice(clay))
    add('Granite foundation and risers',steps)
    add('Five shallow pale concrete nosings',treads,.0038)
    add('Split face wing walls',masonry,.005)
    add('Red clay landing',bricks)
    # A non-through four leaf main entry. Face extends past the earlier
    # generic glazing by 80 mm. Original shell and side windows stay intact.
    col.objects.link(scene.objects['HENN | Distant bay study'])
    trim=Form();front=Form();door=Form();hardware=Form()
    X=46.83
    Y=-118.218
    front.box((mid,Y-.183,ztop+1.621),(15.522,.34,4.217),cast)
    front.box((mid,-117.215,ztop+3.276),(15.541,2.457,.361),cast)
    trim.box((mid,-115.978,ztop+3.417),(15.541,.092,.118),stone)
    trim.box((mid,-116.003,ztop+3.099),(15.534,.082,.072),steel)
    front.box((mid,-117.191,ztop+3.062),(15.477,2.195,.08),stone)
    for i in range(5):
        x=39.71+3.011*i
        hardware.stem((x,-117.176,ztop+3.018),(x,-117.176,ztop+3.046),.119,.119,dark,24)
        hardware.stem((x,-117.176,ztop+3.014),(x,-117.176,ztop+3.025),.097,.097,lamp,24)
    for x in [38.314,42.605,50.782,53.145]:
        front.box((x,-116.633,ztop+1.473),(.585,.592,3.101),ash)
        blocks(trim,x,0,-116.963,-116.302,ztop,ztop+3.04,True,.653)
        block('Rubble porch pier',(x,-116.633,ztop+1.51),(.653,.66,3.04))
    for lo,hi in [(38.09,42.64),(42.64,44.48),(49.18,50.83),(50.83,53.38)]:
        cnt=max(1,round((hi-lo)/1.215))
        for j in range(cnt):
            x=lo+(j+.5)*(hi-lo)/cnt
            w=(hi-lo)/cnt
            door.box((x,Y+.048,ztop+1.59),(w-.07,.143,2.68),r.choice(panes[:3]))
            trim.box((x-w*.5,Y+.107,ztop+1.567),(.084,.152,2.735),stone)
            trim.box((x,Y+.135,ztop+2.368),(w,.073,.076),steel)
            trim.box((x,Y+.124,ztop+.231),(w,.158,.095),granite)
    for j in range(4):
        x=X+(j-1.5)*1.116
        door.box((x,Y+.059,ztop+1.165),(1.107,.165,2.33),oak)
        door.box((x,Y+.142,ztop+1.224),(.904,.052,1.933),panes[j%2])
        door.box((x,Y+.101,ztop+2.64),(1.058,.087,.493),panes[(j+2)%4])
        for e in [-1,1]:
            door.box((x+e*.503,Y+.163,ztop+1.176),(.089,.082,2.322),wood)
            trim.box((x+e*.462,Y+.176,ztop+1.228),(.027,.043,1.976),oak)
        trim.box((x,Y+.180,ztop+1.021),(.94,.052,.092),wood)
        trim.box((x,Y+.155,ztop+.113),(1.032,.037,.194),steel)
        for z in [2.235,2.317]:
            trim.box((x,Y+.157,ztop+z),(1.095,.096,.067),wood)
        u=x+(.434 if j%2==0 else -.434)
        hardware.stem((u,Y+.284,ztop+.823),(u,Y+.284,ztop+1.422),.019,.019,zinc,12)
        for z in [.85,1.395]:
            hardware.stem((u,Y+.169,ztop+z),(u,Y+.284,ztop+z),.018,.018,zinc,12)
    for j in range(5):
        trim.box((X+(j-2)*1.116,Y+.131,ztop+2.623),(.052,.132,.57),steel)
    trim.box((X,Y+.111,ztop+2.376),(4.57,.212,.086),oak)
    trim.box((X,Y+.179,ztop+.016),(4.64,.361,.036),stone)
    block('Entry envelope',(mid,Y+.116,ztop+1.475),(15.468,.298,2.95))
    add('Stone porte cochere',front,.006)
    add('Dressed piers thresholds and rebates',trim,.0027)
    add('Two pairs of glazed doors',door,.003)
    add('Stainless pulls and soffit lamps',hardware)
    # 6224 address plate on the east stone pier. West-to-east lettering
    # reads toward the approach. Bake the temporary font into a static mesh.
    sign=Form()
    sign.box((50.782,-116.272,ztop+1.786),(.545,.067,.219),dark)
    add('Address plate',sign,.005)
    lettering=bpy.data.curves.new('Hennings street number','FONT')
    lettering.body='6224'
    lettering.align_x='CENTER';lettering.align_y='CENTER'
    lettering.extrude=.027;lettering.resolution_u=4
    ob=bpy.data.objects.new('6224',lettering);col.objects.link(ob)
    try:
        dg=bpy.context.evaluated_depsgraph_get()
        me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    finally:
        bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(lettering)
    for v in me.vertices:
        x,y,z=v.co*.189
        v.co=(-x,z,y)
    import bmesh
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-10],context='FACES')
    bm.to_mesh(me);bm.free()
    me.update();me.materials.append(gm.materials[alloy])
    label=bpy.data.objects.new('HENN | 6224 Agricultural Road',me)
    col.objects.link(label);label.parent=frame;label.location=(50.782,-116.231,ztop+1.782)

    # Two square inspection lids and a raised iron ring. Tilt each casting
    # to its own patch of graded paving so neither edge floats.
    lids=Form()
    for j,(x,y) in enumerate([(45.126,-106.87),(47.143,-106.87),(48.266,-104.38)]):
        p=Vector((x,y,ground(x,y)+.014))
        a=Vector((1,0,ground(x+.5,y)-ground(x-.5,y)))
        b=Vector((0,1,ground(x,y+.5)-ground(x,y-.5)))
        R=a.cross(b).normalized().to_track_quat('Z','Y').to_matrix()
        def box(u,v,z,w,d,h,k):
            lids.box(p+R@Vector((u,v,z)),(w,d,h),k,R)
        if j<2:
            box(0,0,-.029,.71,.699,.062,steel)
            box(0,0,-.01,.64,.633,.034,granite)
            for u in [-.26,.26]:
                box(u,0,.009,.047,.117,.007,dark)
        else:
            for rad,z,k in [(.366,0,dark),(.343,.004,steel),(.316,.009,dark)]:
                lids.stem(p+R@Vector((0,0,z-.053)),p+R@Vector((0,0,z)),rad,rad,k,40)
            for i in range(-6,7):
                box(i*.042,0,.01,.013,2*(.302**2-(i*.042)**2)**.5,.006,steel)
    add('Approach covers',lids)

    racks=Form()
    from Learners_Walk import hoop
    finish('LW zinc','Learners | zinc')
    for j in range(5):
        x,y=53.871+j*.935,-103.796
        z0=ground(x,y-.41)+.012;z1=ground(x,y+.41)+.012
        temp=Form();hoop(temp,0,0,0.)
        racks.add([(x-v,y+u,h+z0+(u+.41)*(z1-z0)/.82) for u,v,h in temp.v],temp.f,zinc)
        for v,z in [(y-.41,z0),(y+.41,z1)]:
            racks.stem((x,v,z-.03),(x,v,z+.014),.07,.068,steel,16)
            for i in range(3):
                a=tau*i/3
                p=x+.053*cos(a);q=v+.053*sin(a)
                racks.stem((p,q,z+.011),(p,q,z+.022),.009,.009,zinc,6)
        block('Parking hoop',(x,y,(z0+z1)/2+.414),(.06,.877,.838))
    add('East steel hoops',racks)
    poles=Form();globes=Form()
    for x,y in [(25.887,-78.184),(26.004,-93.349),(56.407,-106.168)]:
        z=ground(x,y)+.007
        for low,high,r0,r1 in [(-.06,.067,.214,.212),(.068,.139,.186,.148),(.133,.543,.14,.112),
                    (.547,.602,.129,.126),(.601,.667,.117,.081),(.665,3.34,.081,.054),
                    (3.34,3.407,.086,.088),(3.403,3.551,.086,.178),(3.53,3.58,.189,.184)]:
            poles.stem((x,y,z+low),(x,y,z+high),r0,r1,dark,20)
        for j in range(12):
            a=tau*j/12
            poles.stem((x+.14*cos(a),y+.14*sin(a),z+.12),
                       (x+.11*cos(a),y+.11*sin(a),z+.56),.009,.008,dark,8)
        # Single continuous opaline sphere with smooth normals, clipped at the shoe.
        vv=[];ff=[]; count=24
        for j in range(13):
            theta=-.98+(tau*.25+.98)*j/13
            for i in range(count):
                a=tau*i/count
                vv.append((x+.282*cos(a)*cos(theta),y+.282*sin(a)*cos(theta),
                           z+3.797+.282*sin(theta)))
                k=j*count+i;q=j*count+(i+1)%count
                if j:ff.append((k-count,q-count,q,k))
        top=len(vv)
        vv.append((x,y,z+4.079))
        for i in range(count):
            ff.append((top-count+i,top-count+(i+1)%count,top))
        globes.add(vv,ff,lamp)
        block('Globe standard',(x,y,z+1.93),(.261,.261,3.86))
    add('Fluted black standards',poles)
    opal=add('Opaline globes',globes)
    for face in opal.data.polygons: face.use_smooth=True
    # H01 panorama registered on the path north of the entrance.
    for key,x,y,u,v,h,lens in [('HennRoute',28.51,-76.66,31.87,-98.62,1.36,22.),
                              ('HennTurn',44.31,-99.04,46.06,-118.19,2.72,23.)]:
        camera(col,key,(x,y,ground(x,y)+1.662),(u,v,ground(u,v)+h),lens).parent=frame
    return dict(uid=shell['uid'],steps=5,door_leaves=4,globes=3,hoops=5,lids=3,
                pavers=n,landing_bricks=len(bricks.v)//8,paved_m2=round(area,2),
                landing_z=ztop,cameras=['HennRoute','HennTurn'])

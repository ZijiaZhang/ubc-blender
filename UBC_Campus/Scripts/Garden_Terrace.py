"""Daylit east edge of the two Sedgewick levels below Main Mall.
Local elevations tie into the fixed garden landing and survey grid. Sections and
finishes interpreted from July 2019 and Aug 2021 views, not as-built dimensions.
"""
from pathlib import Path
import bpy,sys,random,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from math import pi,sin,cos,tau
from mathutils import Vector
from Maquette import Form
from Campus_Access import group,camera
from Street_Planters import BEDS
import Garden_Materials as gm

NAME='37 | Library Garden · Sedgewick terraces'


def build(s):
    return _build(s,False)


def patch(s):
    """Refit only v009's new terrace geometry, in memory. Caller owns saving."""
    col=s.collection.children[NAME]
    assert col['godot_module']=='Sedgewick'
    original=set(bpy.data.materials)
    result=_build(s,True)
    assert set(bpy.data.materials)==original
    return result


def _build(s,patching):
    frame=s.objects['EPSG 32610 · Garden frame']
    col=s.collection.children[NAME] if patching else group(s,NAME,'Sedgewick')
    rng=random.Random(1973)
    def put(f,title,edge=0.,collide=False):
        name='Sedgewick | '+title
        prior=col.objects.get(name)
        obj=gm.asset(col,name,f,edge,(-55,-12,84.5))
        if patching and prior:
            # Keep the existing object, pivot, modifiers, and collider tag.
            old=prior.data
            prior.data=obj.data
            bpy.data.objects.remove(obj,do_unlink=True)
            if old.users==0:bpy.data.meshes.remove(old)
            prior.data.name=name
            return prior
        obj.parent=frame
        if collide:obj['collider']='mesh'
        return obj
    def material(name,rgb,rough,metal=0.):
        if patching:
            mat=bpy.data.materials.get('Sedgewick | '+name)
            if mat is None:
                assert name in ('Precast','Sill')
                return None
            gm.materials['S'+name]=mat
            gm.meters['S'+name]=1.
            return mat.node_tree.nodes['Principled BSDF']
        return gm.basic('S'+name,rgb,rough,metal,'Sedgewick | '+name)[1]
    for k in ['Cast','Coping','Earth','Grit']:
        m=gm.materials[k]=bpy.data.materials['Garden | '+k]
        gm.meters[k]=m.get('metres_per_tile',3.2)
    material('Seal',(.015,.016,.018),.54)
    material('Frame',(.057,.055,.047),.389,.48)
    material('Cap',(.174,.163,.139),.437,.65)
    material('Precast',(.308,.289,.256),.76)
    material('Sill',(.182,.159,.134),.8)
    material('Bed',(.059,.041,.02),.88)
    material('Joint',(.19,.121,.089),.93)
    for k,c in enumerate([(.325,.107,.064),(.291,.093,.064),(.28,.112,.077),(.247,.073,.046),(.4,.136,.092),(.325,.122,.098),(.226,.087,.061)]):
        material('Brick'+str(k),c,.815)
    for k,c in enumerate([(.024,.038,.043),(.043,.057,.062),(.063,.074,.071),(.136,.116,.073),(.086,.084,.065)]):
        bs=material('Glazing'+str(k),c,.173,.19)
        if patching:continue
        bs.inputs['Coat Weight'].default_value=.39
        bs.inputs['Emission Color'].default_value=(*c,1)
        bs.inputs['Emission Strength'].default_value=.29 if k==3 else .09
        bs.inputs['Coat Roughness'].default_value=.1
    for k,c in enumerate([(.025,.069,.013),(.045,.091,.021),(.073,.102,.018),(.095,.141,.036),(.166,.152,.041),(.147,.057,.026)]):
        material('Leaves'+str(k),c,.646)
    # Do not disturb the recorded trees or the high planter rims at street grade.
    hidden=0
    for c in (() if patching else s.collection.children_recursive):
        if not c.name.startswith(('06 |','06b |')):continue
        for o in c.objects:
            if o.parent!=frame or o.hide_render or 'tree_id' in o:continue
            x,y,z=o.location
            if (-52.75<x<-47.01 and -27.4<y<11.6) or (-66.92<x<-58.0 and -35.5<y<18.4 and z<89.47):
                o.hide_render=o.hide_viewport=True
                hidden+=1
    # Main floor and upper cut. The TIN is unmodified behind the two fenestrated
    # retaining elevations. Separate solids carry only their actual outer faces.
    def section(f,y1,y2,p,k):
        n=len(p)
        vv=[(x,y,z) for y in (y1,y2) for x,z in p]
        f.add(vv,[tuple(range(n)),tuple(range(n,2*n))[::-1]]+
              [(j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n)],k)
    front=Form();stone=Form();iron=Form();plant=Form();guards=Form()
    def pillar(f,x,y,z,w,h,k='Cast'):
        f.box((x,y,z+h/2),(.48,w,h),k)
    def foliage(x,y1,y2,z):
        y=y1+.17
        while y<y2-.1:
            v=rng.uniform(.139,.37)
            t=y+rng.uniform(-.04,.04);u=x+rng.uniform(-.072,.065)
            hue=rng.choices([0,1,2,3,4,5],[9,12,6,5,1,1])[0]
            plant.crown((u,t,z+.039),(v*.86,v*1.31,v*.65),'SLeaves'+str(min(hue,1)),rng,1)
            for j in range(40):
                a=rng.random()*tau
                b=Vector((cos(a),sin(a),0));r=Vector((-b.y,b.x,0))
                p=Vector((u,t,z))+b*rng.uniform(.038,v)+Vector((0,0,rng.uniform(.018,v*.71)))
                q=p+b*rng.uniform(.067,.188)+Vector((0,0,rng.uniform(-.075,.109)))
                mid=(p+q)*.5+Vector((0,0,.035))
                w=rng.uniform(.017,.051)
                plant.add([p,mid-r*w,q,mid+r*w,mid+Vector((0,0,.008))],
                       [(0,1,4),(4,1,2),(0,4,3),(3,4,2)],'SLeaves'+str(min(5,hue+rng.randrange(2))))
            y+=rng.uniform(.205,.313)
    def barrier(x,a,b,z):
        n=math.ceil((b-a)/1.96)
        for k in range(n+1):
            y=a+(b-a)*k/n
            iron.stem((x,y,z-.046),(x,y,z+.985),.036,.036,'SFrame',12)
            iron.stem((x,y,z),(x,y,z+.038),.083,.083,'SCap',12)
        for h,r in [(.32,.012),(.65,.015),(1.01,.041)]:
            iron.stem((x,a,z+h),(x,b,z+h),r,r,'SCap',12)
        guards.box((x,(a+b)/2,z+.49),(.082,b-a,.986),'SFrame')
    # The original mall rail is already fixed at x=-66.78. The planted
    # reveal falls away from it to the head of the upper glazing. Its
    # far edge is visually below the lawn from the Library Garden camera.
    def crown_z(t):
        return 89.37-.188*(t+66.56)
    def cover():
        garden=Form()
        r=random.Random(82480)
        u=r.uniform
        beds=[(a,b,rad) for oid,a,b,rad,*_ in BEDS if oid in (605,5254,725)]
        count=0
        # Low drift planting. Shorter, finer leaves at the lip avoid both a
        # hedge silhouette and a repeating seam at the planter wall.
        for ix in range(25):
            for iy in range(214):
                x=-66.48+.239*ix+u(-.078,.078)
                y=-35.34+.25*iy+u(-.104,.104)
                if any((x-a)**2+(y-b)**2<(rad+.12)**2 for a,b,rad in beds):continue
                z=crown_z(x)
                field=.54+.24*sin(x*1.6+y*.5)+.22*sin(y*2.2-x*.43)
                size=u(.145,.231)*(.84+.36*field)
                height=u(.058,.14)+field*.082
                if x>-61.50:height*=.63
                if x<-65.55:height+=.095
                hue=r.choice([0,0,1,1,1,2]) if field<.65 else r.choice([1,1,2,3])
                # Overlapping lower leaves shade the substrate. Each rising
                # blade has a central crease and a drooping point.
                theta=u(0,tau)
                for j in range(11):
                    t=theta+j*2.3999
                    d=Vector((cos(t),sin(t),-.188*cos(t)))
                    side=Vector((-sin(t),cos(t),.188*sin(t)))
                    a=Vector((x,y,z+.003))
                    reach=size*u(.72,1.4)
                    h=height*u(.39,1.02)
                    b=a+d*(reach*.56)+Vector((0,0,h))
                    c=a+d*reach+Vector((0,0,h*u(.14,.91)))
                    w=u(.026,.077)
                    shade=min(3,hue+r.choice([-1,0,0,1]))
                    if r.random()<.025:shade=r.choice([4,5])
                    garden.add([a,b-side*w,c,b+side*w,b+Vector((0,0,.017))],
                               [(0,1,4),(4,1,2),(0,4,3),(3,4,2)],'SLeaves'+str(max(0,shade)))
                count+=1
        put(garden,'Planted roof · low evergreen drifts')
        return count

    panes=0
    for upper,x,start,end,z,slab,n in [
            (False,-48.48,-27.33,11.3,80.533,84.535,9),
            (True,-60.2,-35.6,18.45,84.496,89.462,12)]:
        span=end-start
        pitch=span/n
        ceiling=slab-(1.73 if upper else .64)
        h=ceiling-z
        # Tied into the sloped survey shoulders. The end faces close both cuts.
        front.box((x-.269,(start+end)/2,z+h*.5-.13),(.5,span,h+.26),'SSeal')
        for sy in [start,end]:
            width=6.96 if upper else 4.28
            if upper:
                section(front,sy-.1175,sy+.1175,[(-66.88,z-.3),(x+.24,z-.3),
                      (x+.24,88.27),(-66.88,89.427)],'Cast')
            else:
                front.box((x-width/2+.24,sy,(slab+z)*.5-.15),(width,.235,slab-z+.3),'Cast')
        if upper:
            # Continuous substrate below and behind the surveyed tree wells.
            lo,hi=-66.59,-60.345
            section(stone,start,end,[(lo,crown_z(lo)-.275),(hi,crown_z(hi)-.275),
                                    (hi,crown_z(hi)),(lo,crown_z(lo))],'SBed')
            for j in range(28):
                a=start+j*span/28
                b=start+(j+1)*span/28
                stone.box((-66.553,(a+b)*.5,89.302),(.174,b-a-.008,.216),'Coping')
                stone.box((-60.45,(a+b)*.5,88.214),(.203,b-a-.008,.213),'Cast')
        else:
            for j in range(n):
                a=start+j*pitch
                stone.box((x-1.848,a+.5*pitch,slab-.186),(5.49,pitch-.005,.37),'Coping')
        for j in range(n+1):
            y=start+j*pitch
            pillar(front,x+.126,y,z-.27,.358,h+.51)
            if j==n:continue
            width=(pitch-.329)/3
            for a in range(3):
                cy=y+.1645+width*(a+.5)
                key=rng.choices([0,1,2,3,4],[12,19,7,3,4])[0]
                front.box((x+.019,cy,z+.5*h),(.052,width-.012,h-.02),'SGlazing'+str(key))
                front.box((x+.092,cy-width/2,z+.5*h),(.113,.046,h),'SFrame')
                for level,size in [(.124,.142),(.949,.055),(h-.588,.069),(h-.026,.068)]:
                    front.box((x+.086,cy,z+level),(.103,width,size),'SFrame')
                panes+=1
            # Projecting sill, return, coping and drip line. Sloped face is
            # split into precast units with a gap to reveal the darker backing.
            stone.box((x+.162,y+pitch/2,z+.042),(.423,pitch-.004,.187),'Coping')
            stone.box((x+.28,y+pitch/2,ceiling+.08),(.84,pitch-.011,.227),'Coping')
        count=5 if upper else 4
        for j in range(count):
            a=start+j*span/count
            b=start+(j+1)*span/count
            X=x+(1.01 if upper else 1.32)
            head=ceiling+.079
            lip=88.303 if upper else slab+.982
            depth=.586 if upper else .52
            # Recessed service joint, sloping rear upstand over shallow planting trough.
            stone.box((X-.458,(a+b)*.5,head+.146),(1.106,b-a-.028,.288),'Cast')
            stone.box((X-.34,(a+b)*.5,head+.33),(.689,b-a-.054,.115),'SBed')
            stone.box((X-.035,(a+b)*.5,head+.263),(.145,b-a-.024,.352),'Coping')
            stone.box((X+.009,(a+b)*.5,head-.009),(.075,b-a-.037,.034),'SFrame')
            mid=(a+b)*.5
            for y1,y2 in [(a+.059,mid-.009),(mid+.009,b-.059)]:
                section(stone,y1,y2,[(X-.805,head+.25),(X-.508,head+.25),(X-.508-depth,lip),(X-.83-depth,lip)],'Cast')
                stone.box((X-.667-depth,(y1+y2)*.5,lip+.024),(.379,y2-y1,.058),'Coping')
            for yy in [a,b]:
                section(stone,yy-.034,yy+.034,[(X-.9,head),(X+.125,head),(X-.923,lip+.099),(X-1.551,lip+.099)],'Coping')
            foliage(X-.301,a+.3,b-.29,head+.459)
        if not upper:barrier(x-.361,start,end,slab+.066)
    put(front,'Two glazed levels',.003,True)
    put(stone,'Sloping precast shelves',.004,True)
    put(iron,'Oxidized bronze rails')
    rosettes=cover()
    if patching:
        for ob in list(col.objects):
            if ob.type=='EMPTY' and ob.name.startswith('Sedgewick | Balustrade envelope') and abs(ob.location.x+60.51)<.01:
                bpy.data.objects.remove(ob,do_unlink=True)
        bpy.context.view_layer.update()
        return dict(panes=panes,roof_rosettes=rosettes,upper_lip_m=88.303,upper_rails=0,
                    cameras=['GardenReturn','GardenVista','WindowWalk'])
    for i in range(0,len(guards.v),8):
        verts=guards.v[i:i+8]
        ob=bpy.data.objects.new('Sedgewick | Balustrade envelope',None)
        col.objects.link(ob);ob.parent=frame;ob.location=(verts[0]+verts[6])*.5
        ob['collider']='box';ob['size_m']=list(verts[6]-verts[0]);ob.empty_display_size=.05
    put(plant,'Mixed evergreen troughs')
    # The round tree wells read as brick cylinders from the garden side.
    # Veneer stops below the retained edge, with alternating stretcher joints.
    backing=Form();bricks=Form()
    def arc(f,x,y,rad,t,u,z1,z2,depth,k):
        vv=[(x+r*cos(a),y+r*sin(a),z) for z in [z1,z2] for r,a in [(rad-depth,t),(rad,t),(rad,u),(rad-depth,u)]]
        f.add(vv,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
    units=0
    for oid,x,y,r,tz,*_ in BEDS:
        if oid not in [5254,605,725]:continue
        ztop=tz-.312
        zbase=84.36
        n=round((ztop-zbase)/.086)
        m=round(r*2.83/.241)
        for j in range(m):arc(backing,x,y,r+.029,-1.415+2.83*j/m,-1.415+2.83*(j+1)/m,zbase,ztop,.079,'SJoint')
        for j in range(n):
            z=zbase+j*(ztop-zbase)/n
            for i in range(m):
                t=-1.415+(i+.5*(j%2))*2.83/m
                arc(bricks,x,y,r+.042+rng.uniform(0,.006),t+.004/r,t+2.83/m-.004/r,z,z+(ztop-zbase)/n-.009,.025,'SBrick'+str(rng.randrange(7)))
                units+=1
    put(backing,'Brick bed joints')
    put(bricks,'Weathered brick well linings')
    for name,eye,target,lens in [('GardenReturn',(-13.44,-7.7,86.265),(-49.4,-14.1,83.63),23.2),
                                  ('GardenVista',(-17.75,-9.92,85.16),(-51.,-13.92,84.58),26.3),
                                  ('WindowWalk',(-39.05,-22.83,82.197),(-48.51,-14.77,82.78),20.8)]:
        c=camera(col,name,eye,target,lens)
        c.parent=frame
    bpy.context.view_layer.update()
    return dict(panes=panes,brick_units=units,cleared_instances=hidden,levels=[80.533,84.535,89.462],
                roof_rosettes=rosettes,upper_lip_m=88.303,upper_rails=0,
                cameras=['GardenReturn','GardenVista','WindowWalk'])

if __name__=='__main__':
    import runpy
    from Garden_Render import args,lighting,BASE
    scene=bpy.context.scene
    results=build(scene)
    print(results,flush=True)
    op=args()
    lighting(scene,op)
    if op.views:runpy.run_path(str(BASE/'Scripts/Preview_Overcast.py'),run_name='__main__')

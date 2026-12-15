"""Thunderbird Residence southern wings. UBC housing Thunderbird gallery
https://vancouver.housing.ubc.ca/residence/thunderbird/ and street panorama
CIHM0ogKEICAgICu8tqOJQ inform brick, stucco, continuous pale eaves and sash.
Footprints and heights from UBC buildings, entrance axes from building_entraces.
Dimensions of units, joinery, shades, guards and bike corrals are estimates.
"""
import math, random
import bpy
from mathutils import Vector,Matrix
import Garden_Materials as gm
from Campus_Access import Grade,camera,group
from Maquette import Form

SCANS={}
class Wall:
    def __init__(self,a,b):
        self.o=Vector((*a,0))
        dx,dy=b[0]-a[0],b[1]-a[1]
        self.angle=math.atan2(-dx,dy)
        self.rot=Matrix.Rotation(self.angle,3,'Z')
        self.w=math.hypot(dx,dy)
    def p(self,d,t,z):return self.o+self.rot@Vector((d,t,z))
    def box(self,f,d,t,z,depth,width,height,k):
        f.box(self.p(d,t,z),(depth,width,height),k,self.rot)
    def rod(self,f,d,t,z,d2,t2,z2,r,k,n=10):
        f.stem(self.p(d,t,z),self.p(d2,t2,z2),r,r,k,n)

def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    M=frame.matrix_world.copy()
    col=group(scene,'80 | Thunderbird · Monashee and Selkirk','ResidenceMall')
    col['sources']='UBC Buildings VBL10098 VBL10215, building_entraces, UBC Housing Thunderbird photo gallery, CIHM0ogKEICAgICu8tqOJQ'
    tin=Grade(scene); rng=random.Random(1009810215)
    def ground(x,y):return tin.hit(*(M@Vector((x,y,0))).xy)[0]
    def existing(name,tile=1.):
        key='Residence '+name
        gm.materials[key]=bpy.data.materials[name];gm.meters[key]=tile
        return key
    mortar=existing('Campus skin | Sand concrete',2.47)
    stone=existing('Garden | Coping',2.78)
    cast=existing('Garden | Cast',2.6)
    stucco=existing('Campus skin | Ochre concrete',3.44)
    dark=existing('Street | Black gasket')
    trim=existing('Campus skin | White')
    silver=existing('Garden | Aluminium')
    ink=existing('Arts | UBC navy')
    blind=existing('IBLC | Blind')
    glass=[existing('Street | Reflected daylight '+str(i)) for i in range(5)]
    tile=[]
    for j,c in enumerate([(.484,.316,.168),(.45,.283,.163),(.505,.345,.193),(.534,.352,.21),(.395,.23,.121),(.312,.143,.061)]):
        k='Residence | Kiln '+str(j)
        gm.basic(k,c,.76,title=k);tile.append(k)
    stats=dict(entries={},windows=0,bricks=0,bicycle_stands=0,guards=0)
    def shell(code,uid,roof,base,wallset,arc,number,name):
        src=next(o for o in scene.objects if o.name.startswith('BLD_'+code+'_'))
        assert src['uid']==uid
        W=M.inverted()@src.matrix_world
        assert abs(max((W@v.co).z for v in src.data.vertices)-roof)<.005
        pad,brick,framekit,guards,details=Form(),Form(),Form(),Form(),Form()
        def put(title,f,edge=0):
            if not f.v:return
            ob=gm.asset(col,code+' | '+title,f,edge,(*wallset[0][0],base))
            ob.parent=frame
            if edge:ob.modifiers[0].segments=1
        def solid(w,d,t,h,width,depth,height,tag):
            ob=bpy.data.objects.new(code+' | '+tag,None)
            col.objects.link(ob);ob.parent=frame;ob.location=w.p(d,t,h)
            ob.rotation_euler.z=w.angle;ob.empty_display_size=.04
            ob['collider']='box';ob['size_m']=[depth,width,height]
        def sign(w,d,t,z,body,sz):
            cv=bpy.data.curves.new(name,'FONT')
            cv.body=body;cv.size=sz;cv.align_x='CENTER';cv.align_y='CENTER'
            cv.extrude=.002;cv.resolution_u=3
            ob=bpy.data.objects.new(body,cv);col.objects.link(ob)
            me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cv)
            me.transform((w.rot@Matrix(((0,0,1),(1,0,0),(0,1,0)))).to_4x4())
            me.materials.append(gm.materials[trim])
            ob=bpy.data.objects.new(code+' | '+body,me);col.objects.link(ob)
            ob.parent=frame;ob.location=w.p(d,t,z)
        def entrance(w,t,main):
            b=w.box
            z=ground(*w.p(.37,t,0).xy)+.018
            stats['entries'][name if main else name+' outer']=[round(v,3) for v in w.p(.229,t,z)]
            b(details,.192,t,z+1.275,.18,1.87,2.59,dark)
            b(details,.293,t,z+1.15,.036,1.76,2.22,glass[2])
            for a in (-.85,-.51,.51,.85):
                b(details,.327,t+a,z+1.15,.074,.065,2.29,trim)
            for h in (.096,2.09,2.31):
                b(details,.327,t,z+h,.082,1.8,.076,trim)
            b(details,.335,t,z+.167,.024,.96,.223,silver)
            b(details,.372,t+.422,z+1.155,.056,.081,.45,silver)
            b(details,.338,t+.718,z+1.27,.058,.132,.206,dark)
            b(details,.368,t+.718,z+1.28,.014,.086,.063,silver)
            b(details,.368,t,z-.036,.431,1.94,.103,cast)
            b(details,.854,t,z+2.549,1.559,2.346,.118,silver)
            b(details,.87,t,z+2.477,1.476,2.29,.047,dark)
            for side in (-.97,.97):
                w.rod(details,.255,t+side,z+2.83,1.473,t+side,z+2.604,.022,silver)
            b(details,1.633,t,z+2.547,.081,2.36,.271,ink)
            sign(w,1.68,t,z+2.552,number+'   '+name.upper(),.164)
            b(details,.295,t,z+2.395,.105,.69,.044,trim)
        def sash(w,t,low,width,high,rail):
            b=w.box;h=high-low;mid=(low+high)/2
            stats['windows']+=1
            b(framekit,.167,t,mid,.107,width+.119,h+.099,dark)
            b(framekit,.227,t,mid,.024,width,h,rng.choice(glass))
            n=3 if width>1.72 else 2
            for j in range(n+1):
                u=t+width*(j/n-.5)
                b(framekit,.265,u,mid,.083,.053,h+.04,trim)
                if j<n and rng.random()<.34:
                    l=rng.uniform(.246,.873)*h
                    b(framekit,.245,u+.5*width/n,high-.5*l,.009,width/n-.059,l,blind)
            for hh in (low,high,high-.34):
                b(framekit,.274,t,hh,.055,width,.049,trim)
            b(framekit,.235,t,low-.066,.253,width+.173,.088,stone)
            b(framekit,.217,t,high+.067,.204,width+.125,.074,tile[5])
            if not rail:return
            stats['guards']+=1
            b(guards,.552,t,low-.097,.748,width+.342,.146,cast)
            for u in (-1,1):
                b(guards,.865,t+u*(width/2+.114),low+.475,.042,.042,1.01,trim)
                b(guards,.58,t+u*(width/2+.114),low+.955,.591,.043,.051,trim)
                for j in range(4):b(guards,.359+j*.124,t+u*(width/2+.114),low+.447,.017,.021,.955,trim)
            for h in (.074,.954):b(guards,.865,t,low+h,.046,width+.274,.048,trim)
            m=round((width+.232)/.116)
            for i in range(1,m):b(guards,.865,t+(width+.232)*(i/m-.5),low+.511,.017,.019,.879,trim)
        floor=(roof-base-.22)/4
        walls=[]
        for a,b,n,doors,rounded in wallset+[(a,b,1,[],True) for a,b in zip(arc,arc[1:])]:
            w=Wall(a,b);walls.append(w)
            L=w.w;pitch=L/n;box=w.box
            toe=min(ground(*w.p(.282,L*j/4,0).xy) for j in range(5))-.244
            extra=.24 if rounded else .037
            box(pad,.046,L/2,(roof+toe)/2,.223,L+extra,roof-toe,stucco if rounded else mortar)
            box(pad,.111,L/2,(toe+base+.252)/2,.18,L+extra,base+.252-toe,stone)
            solid(w,.112,L/2,(toe+roof)/2,L,.332,roof-toe,'Residence exterior')
            box(pad,.145,L/2,roof-.42,.159,L+extra,.838,stucco)
            box(pad,.175,L/2,roof-.081,.772,L+extra*1.86,.172,trim)
            box(pad,.543,L/2,roof-.046,.067,L+extra*1.86,.204,silver)
            box(pad,.418,L/2,roof-.183,.137,L+extra*1.86,.042,dark)
            if not rounded:
                # Staggered faces with a recessed scan visible through mortar joints.
                for j in range(int((roof-base-.97)/.083)):
                    z=base+.236+j*.083
                    accent=((z-base)%floor)<.154
                    x=-.109*(j%2)
                    while x<L-.021:
                        u=max(0.,x)+.005;v=min(L,x+.222)-.005
                        d=.167+rng.uniform(-.002,.003)
                        if v>u+.01:
                            brick.add([w.p(d,px,pz) for px,pz in ((u,z),(v,z),(v,z+.075),(u,z+.075))],
                                [(0,1,2,3)],tile[5] if accent else rng.choice(tile[:5]))
                            stats['bricks']+=1
                        x+=.222
                for t in (.123,L-.123):
                    box(pad,.142,t,(base+roof)/2,.182,.215,roof-base,stucco)
                    if L>6:w.rod(framekit,.271,t,base+.152,.271,t,roof-.159,.043,silver)
            for j in range(n):
                t=pitch*(j+.5)
                for i in range(4):
                    z=base+floor*i
                    if i==0 and any(abs(td-t)<pitch*.6 for td,_ in doors):continue
                    rail=i>0 and not rounded and n>2 and j%4==1
                    wid=pitch*(.915 if rounded else .718 if j%3!=2 else .556)
                    sash(w,t,z+(.147 if rail else .744),wid,z+floor-(.934 if i==3 else .524),rail)
            for td,main in doors:entrance(w,td,main)
            if doors and L>10:
                # Lateral to the entrance, leaving the direct route unobstructed.
                for j in range(4):
                    t=doors[0][0]+3.3+j*.91
                    z=ground(*w.p(1.13,t,0).xy)
                    for d in (.807,1.453):
                        w.rod(guards,d,t,z-.138,d,t,z+.719,.028,silver)
                        box(guards,d,t,z+.013,.123,.12,.037,silver)
                    w.rod(guards,.807,t,z+.719,1.453,t,z+.719,.028,silver)
                    solid(w,1.13,t,z+.353,.106,.703,.744,'Bike hoop')
                    stats['bicycle_stands']+=1
        put('Roughcast corners and coping',pad,.012)
        put('Kiln running bond',brick)
        put('Slide sash and drip',framekit)
        put('Lobbies and nameplates',details,.006)
        put('Guards and stands',guards,.003)
        # Preserve north blocks and all unaltered courtyard study elevations,
        # including their original UVs. Only the old skin needs archiving.
        import bmesh
        study=scene.objects[code+' | Campus envelope']
        me=study.data.copy()
        bm=bmesh.new();bm.from_mesh(me)
        T=M.inverted()@study.matrix_world
        tests=[(w.rot.transposed(),w.o,w.w) for w in walls]
        def covered(f):
            p=T@f.calc_center_median()
            for r,o,L in tests:
                u=r@(p-o)
                if -.055<=u.x<1.211 and -.045<=u.y<=L+.045:return True
            return False
        retired=[f for f in bm.faces if covered(f)]
        assert 0<len(retired)<len(bm.faces)
        bmesh.ops.delete(bm,geom=retired,context='FACES')
        bm.to_mesh(me);bm.free();me.update()
        ob=bpy.data.objects.new(code+' | Retained north and courtyard',me)
        col.objects.link(ob);ob.parent=frame;ob.matrix_basis=T
    shell('THR2','VBL10098',105.869,94.156,[
        ((-25.404,-910.254),(-21.24,-944.134),9,[],False),
        ((-21.931,-944.184),(-21.92,-954.246),3,[],False),
        ((-14.547,-961.669),(-4.377,-961.72),3,[],False),
        ((-4.378,-960.857),(29.715,-960.79),9,[],False),
        ((.151,-946.674),(-2.486,-944.082),1,[],False),
        ((-2.766,-944.345),(-4.37,-942.611),1,[(1.0463,True)],False),
        ((-3.925,-942.149),(-7.403,-939.152),1,[],False)],
        [(-21.20,-954.224),(-20.994,-956.166),(-19.705,-958.667),(-17.775,-960.212),(-16.01,-960.842),(-14.555,-961.049)],'6285','Monashee')
    shell('THR3','VBL10215',102.2387,89.147,[
        ((-185.089,-958.678),(-150.739,-958.572),9,[],False),
        ((-150.786,-959.382),(-140.771,-959.327),3,[],False),
        ((-133.347,-951.864),(-133.353,-941.896),3,[],False),
        ((-134.128,-941.803),(-130.059,-907.972),9,[(2.1181,True),(28.1,False)],False)],
        [(-140.715,-958.665),(-138.813,-958.368),(-136.619,-957.204),(-135.035,-955.47),(-134.224,-953.75),(-133.951,-951.908)],'6335','Selkirk')
    for name,x,y,aim in [('MonasheeFront',3.71,-936.194,(-3.52,-943.48,97.984)),
                         ('SelkirkFront',-121.72,-935.44,(-133.48,-940.,93.55))]:
        camera(col,name,(x,y,ground(x,y)+1.64),aim,18.85).parent=frame
    bpy.context.view_layer.update()
    return stats

"""Street-view props from Bookstore to the two transit facilities.
Run on either Survey copy with Blender 4.5. Saves a separate local project.
"""
from pathlib import Path
import sys, json, math
from math import sin,cos,pi,tau,atan2
import bpy
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'Scripts'))
from Maquette import Form
import Survey_Export
s=bpy.context.scene
film=s.name.startswith('Garden Light')
if not film:
    s=bpy.data.scenes['UBC Vancouver | Street Props']
    bpy.context.window.scene=s
if not s.get('flight_survey'):raise RuntimeError('Use the flight survey assembly')
g=s.objects['EPSG 32610 · Garden frame'].matrix_world.copy()
inv=g.inverted()
R=P/'Build/Post/TransitWalk'
R.mkdir(parents=True,exist_ok=True)
group='Transit walk | Bookstore to Exchange'
if group in bpy.data.collections:raise RuntimeError('Already applied')
root=bpy.data.collections.new(group)
s.collection.children.link(root)
sub={}
templates={}
records={}
terrain={}
surfaces={}
checks=[]
def mat(name,col,r=.55,m=0.,emit=0.):
    a=bpy.data.materials.new('Transit walk | '+name)
    a.use_nodes=True
    b=a.node_tree.nodes.get('Principled BSDF')
    a.diffuse_color=(*col,1.)
    a.metallic=m
    a.roughness=r
    for key,val in [('Base Color',a.diffuse_color[:]),('Roughness',r),('Metallic',m),
                    ('Emission Color',(*col,1.)),('Emission Strength',emit)]:
        b.inputs[key].default_value=val
    return a
black=mat('Graphite',(.031,.037,.046),.43,.46)
rim=mat('Anodised',(.235,.263,.278),.37,.7)
steel=mat('Galvanised',(.481,.528,.543),.36,.67)
navy=mat('Enamel',(.008,.029,.086),.49)
blue=mat('Blue post',(.009,.126,.37),.4,.18)
white=mat('Reflective panel',(.753,.758,.722),.48)
lamp=mat('Opal',(.78,.802,.763),.38,.05,.48)
red=mat('Vermilion',(.59,.019,.014),.48)
gold=mat('Amber',(.939,.596,.026),.45)
aqua=mat('Sea',(.025,.289,.325))
shadow=mat('Recess',(.006,.008,.009))
wood=[mat('Cedar '+str(i),(.218*k,.131*k,.078*k),.74) for i,k in enumerate((.79,.97,1.12,.925,1.03))]
green=mat('Low evergreen',(.041,.099,.019),.84)
petal=mat('Summer red',(.52,.027,.043),.78)
def zone(name):
    global col
    if name not in sub:
        sub[name]=bpy.data.collections.new('Transit walk | '+name)
        root.children.link(sub[name])
    col=sub[name]
def floor_tree(name):
    ob=s.objects[name]
    m=ob.matrix_parent_inverse@ob.matrix_basis if ob.parent and ob.parent.name=='EPSG 32610 · Garden frame' else inv@ob.matrix_world
    v=np.empty((len(ob.data.vertices),3),np.float32)
    ob.data.vertices.foreach_get('co',v.ravel())
    u=np.asarray(m)
    v=v@u[:3,:3].T+u[:3,3]
    surfaces[name]=ob
    return BVHTree.FromPolygons(v.tolist(),[tuple(q.vertices) for q in ob.data.polygons])
def prepare():
    for i,j in [(5,12),(6,12),(6,13),(7,13),(7,12)]:
        name=f'ENV_SEC_{i:03}_{j:03}_Ground'
        terrain[name]=floor_tree(name)
    for name in ['Bus Island | Block paving and crossings','Transit | Mapped curb and apron',
                 'Commons | University Commons field','Alumni | Banded plaza pavers',
                 'Focal | Banded boulevard paving','Terraces | North and south footways',
                 'Sidewalk | SEC_005_012','Sidewalk | SEC_006_012']:
        if name in s.objects:terrain[name]=floor_tree(name)
def level(x,y):
    hits=[]
    for name,tree in terrain.items():
        p,_,f,_=tree.ray_cast((x,y,98.),(0.,0.,-1.))
        if p is not None:hits.append((p.z,name,f))
    if not hits:raise ValueError(('Off terrain',x,y))
    return max(hits)
def z(x,y):return level(x,y)[0]
def rod(f,a,b,r,c=black,n=10,r2=None):
    f.stem(a,b,r,r if r2 is None else r2,c,n)
def place(label,x,y,f=None,angle=0.,datum=None):
    if f is not None:
        assert label not in templates
        me=bpy.data.meshes.new('Walk | '+label)
        me.from_pydata(f.v,[],f.f)
        slots={c:i for i,c in enumerate(dict.fromkeys(f.m))}
        for c in slots:me.materials.append(c)
        me.polygons.foreach_set('material_index',np.array([slots[c] for c in f.m],np.int32))
        me.update()
        if me.validate():raise ValueError(label)
        templates[label]=me
    me=templates[label]
    o=bpy.data.objects.new('Walk | '+label,me)
    col.objects.link(o)
    if datum is None:
        datum,name,face=level(x,y)
        material=surfaces[name].data.materials[surfaces[name].data.polygons[face].material_index]
        checks.append([o.name,x,y,round(datum,4),material.name])
    local=Matrix.Translation((x,y,datum))@Matrix.Rotation(angle,4,'Z')
    o.matrix_world=g@local
    o['transit_walk']=True
    records[o.name]=dict(obj=o,action='add',module='TransitWalk')
    return o
def batch(label,f):
    origin=Vector(f.v[0])
    f.v=[Vector(p)-origin for p in f.v]
    place(label,origin.x,origin.y,f,datum=origin.z)
def repeated(label,f,poses):
    for i,pose in enumerate(poses):
        place(label,pose[0],pose[1],None if i else f,pose[2] if len(pose)>2 else 0.)
def bracket(f,x,y,h,sz=.09):
    rod(f,(x,y,h-.025),(x,y,h+.025),sz,steel,16)

def book():
    zone('01 · East Mall and the roundabout')
    # Soft landscape 2578 is labelled lawn in the GIS, but the existing
    # maple stands in a cutout in a timber plinth in both panoramas.
    tree=inv@s.objects['VEG_Tree_88'].matrix_world.translation
    assert abs(tree.x-111.88)<.1
    f=Form()
    def top(x):return 87.144-.024*(x-106.13)
    def plank(x0,x1,y,dy,depth,material):
        pts=[(x,v,top(x)-h) for h in (depth,0.) for x,v in
             ((x0,y),(x1,y),(x1,y+dy),(x0,y+dy))]
        f.add(pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material)
    for i in range(69):
        y=-307.97+i*.135
        end=123.14 if y<=-303.21 else 123.14-(y+303.21)*3.53
        start=106.18
        if end-start<.14:continue
        segments=[(start,min(end,109.66)),(113.67,end)] if -305.38<y<-302.13 else [(start,end)]
        for a,b in segments:
            if b-a<.08:continue
            plank(a+.04,b-.04,y,.135,.625,shadow)
            splits=[a]+[t for t in [109.11+(i%3)*.54,113.91+(i%3)*.59,118.88+(i%3)*.41] if a+.35<t<b-.35]+[b]
            for j,(u,v) in enumerate(zip(splits,splits[1:])):
                plank(u+.004,v-.004,y+.003,.129,.073,wood[(i*7+j*13+i//3)%5])
                for x in (u+.047,v-.047):
                    rod(f,(x,y+.066,top(x)-.003),(x,y+.066,top(x)+.001),.006,rim,6)
            for u in (a,b-.044):plank(u,u+.044,y,.135,.544,wood[(i//7)%5])
            if i==0:plank(a,b,y-.028,.027,.449,wood[1])
    batch('Maple deck with open tree well',f)
    f=Form()
    rod(f,(0,0,-.055),(0,0,.763),.077,black,14,.068)
    bracket(f,0,0,.728,.073)
    rod(f,(0,0,.766),(0,0,.811),.071,black,14,.02)
    # Preserve existing access posts 032–035 and the Bookstore hydrant.
    repeated('Steel bollard',f,[(104.82,-299.48-i*1.9) for i in range(5)]+
             [(126.44+i*1.53,-301.43+i*.65) for i in range(7)])
    f=Form()
    rod(f,(0,0,-.072),(0,0,.24),.128,black,16,.108)
    rod(f,(0,0,.23),(0,0,4.35),.079,black,16,.055)
    rod(f,(0,0,4.31),(.36,0,4.37),.039,black)
    rod(f,(.36,0,4.29),(.36,0,4.405),.286,black,24,.147)
    rod(f,(.36,0,4.26),(.36,0,4.291),.231,lamp,24)
    for h in (1.78,2.32):bracket(f,0,0,h)
    f.box((0,-.088,2.05),(.353,.032,.687),rim)
    f.box((0,-.109,2.05),(.328,.009,.655),white)
    f.box((0,-.117,2.245),(.284,.008,.047),red)
    repeated('Roundabout lantern',f,[(114.86,-308.93,.18),(132.91,-309.75,2.82),(139.09,-306.13,2.75)])
    f=Form()
    rod(f,(0,0,-.036),(0,0,.368),.634,rim,32,.804)
    rod(f,(0,0,.34),(0,0,.412),.836,rim,32)
    rod(f,(0,0,.412),(0,0,.431),.76,shadow,32)
    import random
    rng=random.Random(2022)
    for j in range(105):
        a=j*2.39996
        d=.766*math.sqrt(j/105)
        p=Vector((d*cos(a),d*sin(a),.472+.231*(1-d)+rng.uniform(-.04,.057)))
        f.crown(p,(.143,.139,.117),green,rng,1)
        if j%3:f.crown(p+Vector((.02,.009,.092)),(.065,.059,.059),petal,rng,1)
    repeated('Planted bowl',f,[(129.61,-304.32),(131.83,-303.74),(134.04,-303.2)])

def alumni():
    zone('02 · Robert H. Lee forecourt')
    f=Form()
    for h,w,t,k in [(.279,.297,.704,rim),(.634,.321,.019,steel),(1.51,.292,1.737,lamp),(2.39,.297,.024,white)]:
        f.box((0,0,h),(w,w,t),k)
    for dx in [-1,1]:
        for dy in [-1,1]:f.box((dx*.145,dy*.145,1.51),(.009,.009,1.738),steel)
    # Cluster on both sides of the diagonal path, avoiding mapped tree roots.
    repeated('Opal garden column',f,[(x,y,-.247) for x,y in [
        (140.42,-298.55),(142.66,-298.86),(145.26,-297.84),(146.15,-296.16),
        (149.41,-300.51),(151.38,-301.16),(153.59,-300.76),(155.69,-302.14),
        (158.89,-294.73),(160.64,-295.47),(161.88,-297.31),(164.14,-295.63),
        (165.31,-298.04),(166.83,-296.11),(169.46,-298.04),(169.31,-301.06)]])
    f=Form()
    for j in range(6):
        f.box((0,(j-2.5)*.097,.45),(2.773,.088,.068),wood[j%5])
    for dx in [-1.11,1.11]:
        f.box((dx,0,.17),(.266,.516,.51),rim)
        f.box((dx,0,.403),(.294,.571,.03),black)
    repeated('Slatted seat',f,[(138.19,-295.48,pi/2),(138.19,-292.42,pi/2),(167.21,-307.61,-.246)])

def sign(f,x,y,h,kind):
    # Local -Y is the face of every sign.
    if kind=='stop':
        for d,r,c in [(0,.419,rim),(-.016,.404,white),(-.025,.378,red)]:
            pts=[(x+r*cos(pi/8+k*pi/4),y+d,h+r*sin(pi/8+k*pi/4)) for k in range(8)]
            f.add(pts,[tuple(range(8))],c)
        font=['111101011111011','111010010010010','111101101101111','111101111100100']
        for i,glyph in enumerate(font):
            for j,on in enumerate(glyph):
                if on=='1': f.box((x+(i*4+j%3-7)*.034,y-.033,h+(2-j//3)*.034),(.0345,.011,.0345),white)
    elif kind=='enter':
        rod(f,(x,y+.026,h),(x,y-.013,h),.325,white,32)
        rod(f,(x,y-.014,h),(x,y-.019,h),.302,red,32)
        f.box((x,y-.023,h),(.491,.011,.117),white)
    elif kind=='tow':
        f.box((x,y,h),(.447,.039,.811),rim)
        f.box((x,y-.023,h),(.426,.011,.785),white)
        rod(f,(x,y-.029,h+.166),(x,y-.038,h+.166),.143,red,28)
        rod(f,(x,y-.038,h+.166),(x,y-.041,h+.166),.112,white,28)
        rod(f,(x,y-.041,h+.166),(x,y-.044,h+.166),.077,black,8)
        f.box((x,y-.047,h+.166),(.279,.008,.023),red,Matrix.Rotation(.76,3,'Y'))
        for off,w,k in [(-.045,.273,black),(-.092,.221,red),(-.161,.306,black),(-.297,.281,black),(-.34,.203,black)]:
            f.box((x,y-.036,h+off),(w,.013,.016),k)
        f.box((x,y-.037,h-.212),(.423,.01,.012),rim)
def meter():
    f=Form()
    f.box((0,0,.492),(.313,.249,1.12),rim)
    f.box((0,0,1.28),(.472,.305,.819),steel)
    f.box((0,-.165,1.28),(.404,.043,.717),black)
    f.box((0,-.192,1.47),(.317,.018,.168),aqua)
    f.box((0,-.193,1.089),(.225,.022,.047),shadow)
    for i in range(4):
        for j in range(3):
            f.box((-.121+i*.042,-.198,1.209+j*.046),(.031,.017,.028),steel)
    for j,c in enumerate([red,green]):
        rod(f,(.115,-.19,1.22+j*.08),(.115,-.207,1.22+j*.08),.026,c)
    f.box((0,0,1.708),(.507,.357,.08),navy)
    f.box((0,0,1.811),(.456,.307,.148),blue)
    f.box((0,-.159,1.813),(.22,.01,.034),white)
    return f

def trolley():
    zone('03 · University Boulevard trolley loop')
    f=Form()
    rod(f,(0,0,-.095),(0,0,.214),.212,black,16,.18)
    rod(f,(0,0,.194),(0,0,8.45),.146,black,16,.09)
    for h in (.21,2.056,2.651,4.425,5.997,7.493,8.28):bracket(f,0,0,h,.154 if h<3 else .122)
    for dy,h in [(1.19,5.96),(-1.48,7.49)]:
        rod(f,(0,0,h),(0,dy,h+.15),.051,black)
        rod(f,(0,dy,h+.082),(0,dy,h+.238),.294,rim,20,.095)
        rod(f,(0,dy,h+.028),(0,dy,h+.081),.229,lamp,20)
    for h in (3.32,4.89):rod(f,(0,0,h),(.873,0,h),.02,rim)
    for j in range(16):
        def point(i,t):
            return (.175+t*.657,.045*sin(i*pi/16)*sin(i*.32+t+.51),3.34+i*.095)
        f.add([point(j,0),point(j,1),point(j+1,1),point(j+1,0)],[(0,1,2,3)],navy if j>4 else aqua)
    sign(f,0,-.163,2.343,'tow')
    # Pole locations inferred from the street edges. Wires terminate at the last
    # observed span. No connection to the more distant Parkway study is implied.
    xs=[213.,233.,255.,277.,299.]
    north=[(215.76,-290.3),(233,-299.47),(255,-309.21),(277,-315.38),(299,-322.05)]
    south=[(213,-324.32),(233,-329.38),(255,-334.82),(277,-340.43),(299,-346.)]
    turn=[(183.14,-310.23),(182.16,-301.81),(186.06,-293.23),(193.63,-301.95),(191.73,-317.48)]
    repeated('Twin arm trolley standard',f,[(x,y,-.246) for x,y in north]+[(x,y,pi-.246) for x,y in south]+
             [(x,y,1.344) for x,y in turn[:3]]+[(x,y,pi-.246) for x,y in turn[3:]])
    f=Form()
    def span(a,b,sag,r):
        p=Vector(a)
        for i in range(1,9):
            t=i/8
            q=Vector(a).lerp(Vector(b),t)-Vector((0,0,4*t*(1-t)*sag))
            rod(f,p,q,r,black,6)
            p=q
    def supports(a,b,xy,normal):
        # Twin contact conductors meet one span wire through two short droppers.
        top=lambda p: Vector((*p,z(*p)+7.907))
        u=Vector((*xy,z(*xy)+6.42))
        off=Vector((*normal,0))*.321
        l,r=u-off,u+off
        if (top(a)-l).length>(top(a)-r).length:a,b=b,a
        L=l+Vector((0,0,.424));H=r+Vector((0,0,.424))
        span(top(a),L,.16,.016)
        span(H,top(b),.16,.016)
        rod(f,L,H,.017,black,6)
        for v in (l,r):
            rod(f,v,v+Vector((0,0,.424)),.02,rim,7)
            rod(f,v+Vector((0,0,.14)),v+Vector((0,0,.224)),.041,black,9)
        return l,r
    # Driveway centre lines run diagonally to the common planting strip.
    pairs=[]
    for i in range(4,-1,-1):
        x=xs[i]; y=[-300.51,-307.03,-313.69,-320.49,-326.23][i]
        pairs.append(supports(north[i],south[i],(x,y),(.245,.97)))
    for outer,xy,n in [(north[0],(200,-297.13),(.246,.969)),(turn[2],(192,-296.53),(-.33,.94)),
                        (turn[1],(187.56,-301.93),(-1.,0)),(turn[0],(190.28,-309.81),(-.69,-.72)),
                        (turn[4],(196.26,-313.51),(-.246,-.97))]:
        pairs.append(supports(outer,turn[3],xy,n))
    for i,x in enumerate(xs):
        # Share the same support pair with the inbound wire, below the span.
        y=[-317.86,-324.03,-329.49,-335.02,-340.77][i]
        u=Vector((x,y,z(x,y)+6.42));off=Vector((.245,.97,0))*.321
        steps=(u+off,u-off)
        A=Vector((*south[i],z(*south[i])+7.907))
        B=pairs[4-i][0]+Vector((0,0,.424))
        for p in steps:
            t=(p.y-A.y)/(B.y-A.y)
            j=min(7,max(0,int(8*t)))
            def cable(k):return A.lerp(B,k/8)-Vector((0,0,.64*(k/8)*(1-k/8)))
            target=cable(j).lerp(cable(j+1),8*t-j)
            rod(f,p,target,.019,rim,7)
        pairs.append(steps)
    for a,b in zip(pairs,pairs[1:]):
        for u,v in zip(a,b):span(u,v,.058,.015)
    batch('Loop spans and twin contact wires',f)
    # Keep a break at the pedestrian crossing.
    f=Form()
    for a,b in [((195.1,-301.17),(237.38,-311.91)),((245.72,-313.95),(297.23,-326.97)),
                ((196.78,-309.74),(237.47,-320.12)),((245.51,-322.14),(297.24,-335.23))]:
        count=math.ceil(math.dist(a,b)/2.72)
        last=None
        for i in range(count+1):
            x,y=Vector(a).lerp(Vector(b),i/count)
            h=z(x,y)
            rod(f,(x,y,h-.062),(x,y,h+.694),.029,black)
            if last:rod(f,last,(x,y,h+.648),.024,black)
            last=x,y,h+.648
    batch('Split median rail',f)
    repeated('Pay station',meter(),[(215.46,-292.19,-.3)])
    f=Form()
    rod(f,(0,0,-.124),(0,0,2.813),.042,steel)
    sign(f,0,-.061,2.458,'stop')
    f.box((0,-.079,1.762),(.516,.036,.513),white)
    for a,b in [((-.096,1.58),(-.096,1.877)),((-.096,1.877),(.137,1.877)),((.067,1.95),(.137,1.877)),((.067,1.8),(.137,1.877))]:
        rod(f,(a[0],-.106,a[1]),(b[0],-.106,b[1]),.022,black)
    repeated('Stop and turn',f,[(207.98,-287.62,pi)])

def exchange():
    zone('04 · MacInnes covered walk')
    # The glass, piers and wire mesh are already modelled. Only add the
    # spider fittings and narrow steel bands at their existing panel joints.
    f=Form()
    for i in range(14):
        y=-271.426+i*3.652
        for dx in (.263,4.422):
            for side in (-1,1):
                x=296.817+dx;h=91.534+.057*dx
                rod(f,(x,y,h-.048),(x,y+side*.182,h+.045),.017,rim,8)
                rod(f,(x,y+side*.182,h+.023),(x,y+side*.182,h+.092),.039,steel,12)
        for j in range(3):
            f.box((297.262,y,88.73+j*.437),(.017,.373,.019),rim,Matrix.Rotation((1 if j%2 else -1)*.52,3,'X'))
    batch('Arcade canopy fasteners',f)
    zone('05 · Exchange bays')
    f=Form()
    for signum in (-1,1):
        f.box((0,signum*.342,.013),(.153,.127,.042),black)
        rod(f,(0,signum*.342,-.09),(0,signum*.342,.643),.031,black)
        rod(f,(0,signum*.342,.643),(0,signum*.202,.811),.031,black)
        for dx in [-.053,.053]:rod(f,(dx,signum*.342,.032),(dx,signum*.342,.046),.012,steel,6)
    rod(f,(0,-.207,.811),(0,.207,.811),.031,black)
    repeated('Angled cycle stand',f,[(316.81+i*.571,-228.73) for i in range(22)])
    # Cases offset from the seven existing overhead flags to clear the columns.
    f=Form()
    for dx in (-.368,.368):
        rod(f,(dx,0,-.092),(dx,0,1.797),.028,rim)
        rod(f,(dx,0,-.043),(dx,0,.085),.074,black)
    for i in range(14):
        def cap(j):return (.368*cos(pi*j/14),0,1.797+.183*sin(pi*j/14))
        rod(f,cap(i),cap(i+1),.024,rim)
    f.box((0,0,1.26),(.746,.097,1.06),black)
    for d in (-1,1):
        f.box((0,d*.054,1.26),(.695,.013,1.007),white)
        f.box((0,d*.066,1.681),(.695,.012,.161),navy)
        f.box((0,d*.073,1.6),(.693,.009,.027),gold)
        for i,k in enumerate((blue,aqua,red)):
            x=-.26+i*.13
            f.box((x,d*.072,1.21),(.017,.014,.593),k)
            for j in range(5):
                y=.982+j*.116
                rod(f,(x,d*.075,y),(x,d*.088,y),.028,k,10)
        for j in range(14):
            f.box((.194,d*.071,.855+.048*j),(.224 if j%3 else .177,.012,.01),rim)
    args=[]
    for a,b,n,indices,y in [(316.319,385.647,10,[1,5,9],-187.748),(332.865,445.037,16,[1,5,10,14],-228.391)]:
        for j in indices:args.append((a+(b-a)*j/n+1.32,y))
    repeated('Timetable case',f,args)
    f=Form()
    for j,c in enumerate((green,blue,black)):
        x=(j-1)*.502
        f.box((x,0,.412),(.488,.525,.943),rim)
        f.box((x,0,.921),(.49,.543,.099),black)
        f.box((x,0,1.004),(.482,.525,.068),steel)
        for side in (-1,1):
            f.box((x,side*.27,.741),(.455,.031,.228),c)
            f.box((x,side*.29,.748),(.312,.021,.104),shadow)
            for i in range(5):
                f.box((x+.076*(i-2),side*.267,.355),(.013,.012,.431),black)
    repeated('Sorting station',f,[(337.26,-228.48),(379.76,-228.46),(368.82,-187.55),(396.33,-185.28)])
    zone('06 · Exchange exit')
    f=Form()
    for i in range(24):
        x=393.1+i*.355
        h=z(x,-186.1)
        p=[(x,-186.1,h-.066),(x+.175,-186.1,h+.586),(x,-186.1,h+1.159)]
        for a,b in zip(p,p[1:]):rod(f,a,b,.024,black)
        if i:
            for a,b in zip(prev[1:],p[1:]):rod(f,a,b,.023,black)
        prev=p
    batch('Folded rail by exit',f)
    f=Form()
    f.box((0,0,1.154),(.197,.174,2.459),blue)
    f.box((0,0,2.436),(.246,.224,.13),steel)
    f.box((0,0,2.876),(.459,.35,.768),navy)
    for side in (-1,1):
        f.box((0,side*.181,2.576),(.451,.023,.101),gold)
        f.box((0,side*.182,3.073),(.33,.018,.088),white)
        f.box((0,side*.182,2.914),(.078,.018,.307),white)
    repeated('Transit marker',f,[(397.38,-185.83)])
    f=Form()
    for h1,h2,r1,r2,k in [(-.091,.028,.312,.312,rim),(.028,.132,.19,.19,red),(.132,.709,.128,.128,red),
                          (.709,.77,.172,.172,gold),(.77,.879,.172,.059,gold),(.879,.925,.051,.051,gold)]:
        rod(f,(0,0,h1),(0,0,h2),r1,k,16,r2)
    for i in (-1,1):
        rod(f,(0,0,.553),(i*.188,0,.553),.067,red)
        rod(f,(i*.188,0,.553),(i*.217,0,.553),.083,gold,12)
    repeated('Red hydrant',f,[(399.36,-176.42)])
    for kind,poses in [('stop',[(402.14,-185.72,pi),(413.41,-187.11,pi)]),('enter',[(414.36,-184.24,0)])]:
        f=Form()
        rod(f,(0,0,-.109),(0,0,2.754),.041,steel)
        sign(f,0,-.05,2.411,kind)
        repeated('Exit '+kind,f,poses)

def audit():
    bpy.context.view_layer.update()
    cameras=json.loads((P/'CINEMATIC/Edit/GardenWide/flight.json').read_bytes())
    poses=np.asarray([i['matrix'] for i in cameras])
    pts=poses[:216,:3,3]
    dense=np.vstack([pts]+[pts[:-1]+(pts[1:]-pts[:-1])*t for t in (.25,.5,.75)])
    summary={}
    for name,row in records.items():
        o=row['obj']
        matrix=np.asarray(inv@o.matrix_world)
        v=np.empty((len(o.data.vertices),3),np.float32)
        o.data.vertices.foreach_get('co',v.ravel())
        v=v@matrix[:3,:3].T+matrix[:3,3]
        assert np.isfinite(v).all() and not o.hide_render
        lo=v.min(0);hi=v.max(0)
        assert lo[0]>97 and hi[0]<451 and lo[2]>84 and hi[2]<105,name
        bounds=np.r_[lo,hi]
        o['flight_bounds']=bounds.tolist()
        item=summary[name]=dict(bounds=bounds.round(4).tolist(),faces=len(o.data.polygons),mesh=o.data.name)
        if lo[0]<165:
            tree=BVHTree.FromPolygons(v.tolist(),[tuple(poly.vertices) for poly in o.data.polygons])
            dist=min(tree.find_nearest(Vector(q))[3] for q in dense)
            item['camera_clearance']=round(dist,3)
            assert dist>.65,(name,dist)
            hit=[i+1 for i,m in enumerate(poses[:216]) if tree.ray_cast(Vector(m[:3,3]),-Vector(m[:3,2]),8.)[0] is not None]
            if hit:print('centre ray',name,hit,flush=True)
    print('geometry',len(records),len(templates),sum(len(m.polygons) for m in templates.values()),flush=True)
    print('nearest',min((item['camera_clearance'],k) for k,item in summary.items() if 'camera_clearance' in item),flush=True)
    print('road',[(o,x,y) for o,x,y,h,k in checks if '13 Road' in k or '15 Parking' in k],flush=True)
    data=dict(objects=summary,surface_checks=checks)
    (R/('film.json' if film else 'campus.json')).write_text(json.dumps(data,indent=2))
    return data

def save():
    audit()
    assert all('13 Road' not in k and '15 Parking' not in k for o,x,y,h,k in checks)
    dest=P/('CINEMATIC/GardenLight_Transit.blend' if film else 'Blender/UBC_Buildings_Transit.blend')
    if dest.exists():raise FileExistsError(dest)
    if not film:
        Survey_Export.write(records,R,stem='TransitWalk')
        if 'site_count' in s:
            assert s['site_count']+len(records)+len(bpy.data.scenes[s['building_bank']].objects)==len(s.objects)
            s['site_count']+=len(records)
    s['transit_walk']=len(records)
    if film:s.render.filepath='//Frames/GardenLight_Transit/####'
    bpy.context.preferences.filepaths.save_version=0
    status=bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=True,compress=True)
    assert 'FINISHED' in status
    print('Saved',dest,dest.stat().st_size,flush=True)
def build():
    prepare()
    book()
    alumni()
    trolley()
    exchange()
if __name__=='__main__':
    build()
    save()

"""Generate the Main Mall furniture library on UBC_Buildings_Transit in Blender 4.5.
Garden coordinates in metres. See Documentation/Research/MainMallWalk.md.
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
R=P/'Build/Post/MainMallWalk'
R.mkdir(parents=True,exist_ok=True)
group='Main Mall survey | Flagpole to Stadium'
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
    a=bpy.data.materials.new('Main Mall survey | '+name)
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
        sub[name]=bpy.data.collections.new('Main Mall survey | '+name)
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
    for tile in ('004_014','004_013','004_012','005_013','005_012','005_011','005_010','006_010',
                 '006_009','007_009','006_008','007_008','007_007'):
        name='ENV_SEC_'+tile+'_Ground'
        if name in s.objects:terrain[name]=floor_tree(name)
def level(x,y):
    hits=[]
    for name,tree in terrain.items():
        p,_,f,_=tree.ray_cast((x,y,180.),(0.,0.,-1.))
        if p is not None:hits.append((p.z,name,f))
    if not hits:raise ValueError(('Off terrain',x,y))
    return max(hits)
def z(x,y):return level(x,y)[0]
def rod(f,a,b,r,c=black,n=10,r2=None):
    f.stem(a,b,r,r if r2 is None else r2,c,n)
def place(label,x,y,f=None,angle=0.,datum=None):
    if f is not None:
        assert label not in templates
        me=bpy.data.meshes.new('MM walk | '+label)
        me.from_pydata(f.v,[],f.f)
        slots={c:i for i,c in enumerate(dict.fromkeys(f.m))}
        for c in slots:me.materials.append(c)
        me.polygons.foreach_set('material_index',np.array([slots[c] for c in f.m],np.int32))
        me.update()
        if me.validate():raise ValueError(label)
        templates[label]=me
    me=templates[label]
    o=bpy.data.objects.new('MM walk | '+label,me)
    col.objects.link(o)
    if datum is None:
        datum,name,face=level(x,y)
        material=surfaces[name].data.materials[surfaces[name].data.polygons[face].material_index]
        checks.append([o.name,x,y,round(datum,4),material.name])
    local=Matrix.Translation((x,y,datum))@Matrix.Rotation(angle,4,'Z')
    o.matrix_world=g@local
    o['main_mall_walk']=True
    records[o.name]=dict(obj=o,action='add',module='MainMallWalk')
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


def build():
    prepare()
    zone('01 Flagpole and Lasserre')
    f=Form()
    for a,b,r,k in [(-.042,.038,.10,rim),(.038,.737,.078,black),(.737,.782,.079,white),(.782,.856,.079,black),(.856,.868,.076,rim)]:
        rod(f,(0,0,a),(0,0,b),r,k,18)
    repeated('Plaza bollard',f,[(x,209.45) for x in (-87.,-83.65,-76.8,-73.3,-66.75,-63.58)])
    # Thin clamp bands and separate slightly billowed fabric. No second pole.
    f=Form()
    for h in (2.14,3.54):
        rod(f,(0,0,h-.038),(0,0,h+.038),.089,rim,16)
        rod(f,(0,0,h),(.819,0,h),.018,steel)
    def fabric(u,v):
        return (.095+u*.693,.037*sin(u*5+v*1.45)*sin(v*pi),2.15+v*1.38)
    for i in range(7):
        for j in range(15):
            f.add([fabric((i+a)/7,(j+b)/15) for a,b in [(0,0),(1,0),(1,1),(0,1)]],
                  [(0,1,2,3)],white if i+j==7 else aqua if i+j<7 else navy)
    poses=[]
    for side in ('W','E'):
        for mall,n in [('N',5),('S',4)]:
            for i in range(1,n+1):
                ob=s.objects[f'{mall} Mall | Pedestrian light {side}{i}']
                a=inv@ob.matrix_world
                place('Blue pennant',a.translation.x,a.translation.y,f if not poses else None,0 if side=='W' else pi,a.translation.z)
                poses.append(ob)
    f=Form()
    f.box((0,0,1.12),(.77,.155,2.30),navy)
    f.box((0,0,.08),(.724,.181,.165),black)
    for d in (1,-1):
        f.box((0,d*.08,1.06),(.685,.009,.78),white)
        for i in range(4):
            for j in range(5):
                if (i,j) in [(1,3),(2,1),(3,3)]:continue
                f.box((-.234+.155*i,d*.086,.758+.15*j),(.102,.005,.099),rim if (i+j)%3 else aqua)
        for i,w in enumerate([.37,.49,.28,.52,.4]):
            f.box((-.31+w*.5,d*.082,2.135-i*.094),(w,.008,.024),white)
    repeated('Map directory',f,[(-65.98,104.3,-.32),(-92.66,-302.4,.43)])
    zone('02 Chemistry and Sauder')
    f=Form()
    for sign in (-1,1):
        rod(f,(0,sign*.316,-.06),(0,sign*.316,.56),.031,steel)
        rod(f,(0,sign*.316,-.018),(0,sign*.316,.036),.072,rim)
    def hoop(t):
        return (0,.316*cos(t),.56+.316*sin(t))
    for i in range(14):
        rod(f,hoop(i*pi/14),hoop((i+1)*pi/14),.031,steel)
    repeated('Loop rack',f,[(x,y-i*1.12,pi/2) for x,y,n in [(-60.89,-168.8,8),(-98.36,-228.1,11)] for i in range(n)])
    f=Form()
    for a,b,r,R0,k in [(-.07,.045,.174,.174,black),(.045,.462,.118,.118,red),
                       (.462,.52,.15,.15,red),(.52,.666,.132,.132,red),
                       (.666,.708,.159,.159,gold),(.708,.812,.144,.069,gold),(.812,.863,.046,.046,rim)]:
        rod(f,(0,0,a),(0,0,b),r,k,20,R0)
    for u,v in [(0,1),(1,0),(-1,0)]:
        rod(f,(0,0,.561),(.19*u,.19*v,.561),.068,red)
        rod(f,(.185*u,.185*v,.561),(.237*u,.237*v,.561),.075,rim,8)
    repeated('Hydrant',f,[(-96.3,201.1),(-65.34,-171.9),(-93.6,-251.4),(-64.81,-360.7),(-64.44,-647.1)])
    zone('03 Science walk')
    f=Form()
    for a,b,r,t,k in [(-.08,.06,.16,.16,rim),(.06,.45,.115,.11,black),(.45,4.08,.075,.048,black),
                      (4.08,4.19,.075,.192,lamp),(4.19,4.24,.293,.329,rim),(4.24,4.37,.329,.075,black)]:
        rod(f,(0,0,a),(0,0,b),r,k,18,t)
    stations=[(x,-500. if x<-90 and y==-506. else y,ang) for x,ang in ((-91.96,0),(-65.37,pi)) for y in (-324.,-357.,-395.,-432.,-468.,-506.,-546.)]
    repeated('Walk light',f,stations)
    for x,y,a in stations[::2]:place('Blue pennant',x,y,angle=a)
    zone('04 Main Mall Greenway')
    f=Form()
    for a,b,r,t,k in [(-.078,.05,.157,.157,rim),(.05,.45,.112,.105,black),(.45,.51,.124,.106,rim),
                      (.51,3.23,.068,.045,black),(3.23,3.37,.069,.168,black),(3.37,3.51,.168,.228,lamp),
                      (3.51,3.66,.228,.193,lamp),(3.66,3.735,.254,.07,black)]:
        rod(f,(0,0,a),(0,0,b),r,k,20,t)
    repeated('Greenway lantern',f,[(-65.12,y) for y in (-1212.,-1233.,-1254.,-1275.,-1296.,-1317.,-1338.,-1359.,-1380.,-1401.)])
    f=Form()
    for i in range(6):
        f.box((i*.08-.2,0,.442),(.072,1.89,.045),wood[i%5])
    for i in range(4):
        f.box((.23+i*.019,0,.559+i*.089),(.045,1.89,.077),wood[(i+2)%5])
    for j in (-.731,.731):
        for d in (-1,1):
            rod(f,(.22*d,j,-.081),(.15*d,j,.40),.032,black)
            rod(f,(.22*d,j,-.035),(.22*d,j,.04),.059,rim)
        rod(f,(-.22,j,.402),(.218,j,.402),.027,black)
        rod(f,(.205,j,.4),(.312,j,.871),.026,black)
        rod(f,(-.183,j,.405),(-.183,j,.64),.021,black)
        rod(f,(-.183,j,.64),(.26,j,.64),.021,black)
    repeated('Park seat',f,[(-64.78,-1239.4),(-64.78,-1278.5),(-64.78,-1341.5)])

def audit():
    bpy.context.view_layer.update()
    poses=np.asarray([i['matrix'] for i in json.loads((P/'CINEMATIC/Edit/GardenWide/flight.json').read_bytes())])
    pts=poses[:,:3,3]
    summary={}
    for name,row in records.items():
        o=row['obj']
        mat=inv@o.matrix_world
        v=np.array([mat@q.co for q in o.data.vertices])
        lo,hi=v.min(0),v.max(0)
        assert np.isfinite(v).all() and lo[0]>-106 and hi[0]<-54 and lo[2]>30 and hi[2]<108,name
        o['flight_bounds']=np.r_[lo,hi].tolist()
        d=float(np.linalg.norm(pts-pts.clip(lo,hi),axis=1).min())
        assert d>.8,(name,d)
        summary[name]=dict(bounds=o['flight_bounds'][:],mesh=o.data.name,clearance=d)
    print('objects, meshes, minimum clearance',len(summary),len(templates),min(i['clearance'] for i in summary.values()),flush=True)
    (R/'placement.json').write_text(json.dumps(dict(objects=summary,surface_checks=checks),indent=2))
def save():
    audit()
    dest=P/'Blender/Modules/MainMallWalk.blend'
    if dest.exists():raise FileExistsError(dest)
    Survey_Export.write(records,R,stem='MainMallWalk')
    bpy.data.libraries.write(str(dest),{root},compress=True,fake_user=True)
    print('Library',dest,dest.stat().st_size,flush=True)
if __name__=='__main__':
    build()
    save()

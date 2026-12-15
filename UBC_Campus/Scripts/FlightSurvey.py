"""Survey the Garden Light route. Run in Blender on a clean campus or film copy.
No animation, lights, linked data or original files are overwritten.
"""
import math, sys, random, json
from pathlib import Path
from math import cos, sin, pi, tau
import numpy as np
import bpy
from mathutils import Matrix, Vector
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'Scripts'))
from Maquette import Form
import Survey_Export

s=bpy.context.scene
if not s.name.startswith('Garden Light'):
    s=bpy.data.scenes['UBC Vancouver | Street Props']
    bpy.context.window.scene=s
    s.frame_set(s.frame_current)
    bpy.context.view_layer.update()
g=s.objects['EPSG 32610 · Garden frame'].matrix_world.copy()
inv=g.inverted()
directory=P/'Build/Post/FlightSurvey'
directory.mkdir(exist_ok=True,parents=True)
rng=random.Random(14723)
records={}
key='Flight survey | East Mall to Library Garden'
if s.get('flight_survey') or key in bpy.data.collections:
    raise ValueError('Apply once to a clean assembly')
col=bpy.data.collections.new(key)
s.collection.children.link(col)

def finish(label,c,r=.65,m=0.):
    a=bpy.data.materials.new('Flight | '+label)
    a.use_nodes=True
    a.diffuse_color=(*c,1)
    a.roughness=r
    a.metallic=m
    node=a.node_tree.nodes.get('Principled BSDF')
    for name,v in [('Base Color',(*c,1)),('Roughness',r),('Metallic',m)]:
        node.inputs[name].default_value=v
    return a

def world(o):
    # A background file switch can leave the cached world matrix at identity
    # on children of the static site frame. Use their authored transforms.
    if o.parent and o.parent.name=='EPSG 32610 · Garden frame':
        return g @ o.matrix_parent_inverse @ o.matrix_basis
    return o.matrix_world

def vertices(o):
    v=np.empty((len(o.data.vertices),3),np.float32)
    o.data.vertices.foreach_get('co',v.ravel())
    mat=np.asarray(inv@world(o))
    return v@mat[:3,:3].T+mat[:3,3]

def record(o,action):
    v=vertices(o)
    assert np.isfinite(v).all()
    o['flight_bounds']=[float(x) for x in np.r_[v.min(0),v.max(0)]]
    records[o.name]=dict(obj=o,action=action,module='FlightSurvey')

def put(label,f,target=None):
    # Local origins keep the thin anodised returns stable in the distance.
    if target is None:
        me=bpy.data.meshes.new('Flight | '+label)
        target=bpy.data.objects.new(me.name,me)
        col.objects.link(target)
        target.matrix_world=g@Matrix.Translation(Vector(f.v[0]))
        action='add'
    else:
        me=bpy.data.meshes.new('Flight | '+label)
        target.data=me
        action='edit'
    to_local=world(target).inverted()@g
    me.from_pydata([to_local@Vector(v) for v in f.v],[],f.f)
    ids={k:i for i,k in enumerate(dict.fromkeys(f.m))}
    for a in ids: me.materials.append(a)
    me.polygons.foreach_set('material_index',np.array([ids[k] for k in f.m],np.int32))
    me.update()
    if me.validate(verbose=False): raise ValueError('Invalid faces in '+label)
    record(target,action)
    print('Survey',label,len(f.f),'faces',flush=True)

ground_trees={}
def ground(names,x,y):
    from mathutils.bvhtree import BVHTree
    levels=[]
    for name in names:
        if name not in ground_trees:
            ob=s.objects[name]
            coords=vertices(ob)
            print('Ground',name,coords.min(0),coords.max(0),flush=True)
            ground_trees[name]=BVHTree.FromPolygons(coords.tolist(),
                [tuple(face.vertices) for face in ob.data.polygons])
        p,_,_,_=ground_trees[name].ray_cast((x,y,98),(0,0,-1))
        if p is not None: levels.append(p.z)
    if not levels: raise ValueError((names,x,y))
    return max(levels)
court=['ENV_SEC_005_009_Ground','ENV_SEC_005_010_Ground']
storewalk=['Bookstore | Scored sidewalk panels']

steel=finish('Brushed aluminium',(.34,.39,.4),.36,.66)
iron=finish('Powder coat',(.029,.036,.044),.43,.4)
cedar=finish('Oiled slats',(.24,.114,.057))
ivory=finish('Paper',(.65,.653,.581))
navy=finish('Deep blue',(.012,.042,.127))
turquoise=finish('Sea blue',(.011,.196,.287))
red=finish('Carmine',(.364,.025,.027))
warm=finish('Apricot',(.581,.238,.062))
cement=finish('Exposed aggregate',(.462,.457,.4),.78)

def bookstore():
    # Preserve the indexed VBL building, its UVs, parallax rooms and doors.
    # The original interleaved microtype is much brighter than the grey frit.
    ob=s.objects['BOOK | VBL10065']
    ob.data=ob.data.copy()
    for name,rgb in [('Bookstore | Ceramic frit',(.135,.162,.163)),
                     ('Bookstore approach | White ceramic print',(.334,.376,.373)),
                     ('Bookstore East | White type',(.358,.391,.394))]:
        i=ob.data.materials.find(name)
        assert i>=0,name
        ob.data.materials[i]=finish(name.split(' | ')[1],rgb,.72)
    record(ob,'edit')

    # Replace tops on the eight green sets only. Keep the three graphite sets.
    ob=s.objects['Bookstore | Folding terrace furniture']
    v=vertices(ob)
    assert len(v)==11*376 and len(ob.data.polygons)==11*262
    mats=list(ob.data.materials)
    tops=Form()
    corner=Form()
    def set_at(f,i,extra=None):
        start=376*i
        base=v[start:start+376].copy()
        p=base[:8].mean(0)
        if extra:
            x,y,bearing=extra
            direction=base[1]-base[0]
            rot=Matrix.Rotation(bearing-math.atan2(direction[1],direction[0]),3,'Z')
            base=(base-p)@np.array(rot).T+[x,y,ground(storewalk,x,y)+.733]
            p=base[:8].mean(0)
        rounded=i<8
        if rounded:
            assert abs(np.linalg.norm(base[1]-base[0])-.641)<.002
            for z,r1,r2,h in [(-.014,.347,.362,.005),(-.009,.362,.362,.02),(.011,.362,.356,.003)]:
                f.stem(p+[0,0,z],p+[0,0,z+h],r1,r2,mats[0],36)
        off=8 if rounded else 0
        k=len(f.v)-start-off
        f.v.extend(base[off:])
        for j in range(i*262+(6 if rounded else 0),(i+1)*262):
            face=ob.data.polygons[j]
            assert min(face.vertices)>=start+off and max(face.vertices)<start+376
            f.f.append(tuple(k+a for a in face.vertices))
            f.m.append(mats[face.material_index])
    for i in range(11): set_at(tops,i)
    set_at(corner,0,(95.55,-311.13,.48))
    set_at(corner,1,(95.65,-314.08,1.37))
    put('Round terrace tables',tops,ob)
    put('Recessed cafe seating',corner)

    trim=Form()
    a,b=Vector((94.506,-312.379,90.196)),Vector((98.323,-308.462,90.196))
    length=(b-a).length
    angle=math.atan2((b-a).y,(b-a).x)
    rot=Matrix.Rotation(angle,3,'Z')
    trim.box((a+b)/2,(length,.056,.036),iron,rot)
    trim.box((a+b)/2-Vector((0,0,.019)),(length,.026,.004),steel,rot)
    for y in [-313.25,-316.41,-319.57,-322.72]:
        trim.box((96.38,y,90.197),(3.18,.103,.035),iron)
        trim.box((96.38,y,90.175),(3.13,.064,.012),ivory)
    put('Mitred soffit and light reveals',trim)

    # Slim cases fit BETWEEN the recessed existing glass and raised mullion caps.
    # Graphic fields stand in for seasonal posters. No copied photography or logos.
    f=Form()
    pitch=11.049/7
    for j in (1,2,4,5):
        y=-323.535+(j+.5)*pitch
        for side in (-1,1):
            u=y+side*.477
            f.stem((94.519,u,88.5),(94.519,u,89.616),.004,.004,steel,6)
            f.box((94.518,u,88.016),(.029,.015,1.048),steel)
        for z in (87.494,88.538): f.box((94.518,y,z),(.029,.97,.017),steel)
        f.box((94.509,y,88.016),(.022,.938,1.026),red if j!=1 else navy)
        f.box((94.522,y+.078,88.292),(.003,.56,.024),ivory)
        f.box((94.522,y+.132,88.22),(.003,.452,.014),ivory)
        for i in range(4):
            f.box((94.522,y-.305+i*.206,87.79+i*.035),(.003,.175,.306),[warm,red,ivory,turquoise][(i+j)%4])
    put('East window display rails',f)
    # Two graduated blue fabric banners above the East Mall pedestrian line.
    f=Form()
    for x,y,z in [(113.346,-267.229,86.2643),(113.382,-292.443,86.4242)]:
        low=z+4.18
        for h in (low,low+2.26):
            f.stem((x,y,h-.043),(x,y,h+.043),.197,.197,steel,16)
            f.stem((x+.14,y,h),(x+1.141,y,h),.023,.023,iron,8)
        def cloth(u,v):
            return (x+.233+.844*u,y+.067*sin(pi*v)*sin(5*u+3*v),low+.025+2.21*v)
        for j in range(24):
            for i in range(9):
                k=navy if j>=7+i//2 else turquoise
                if j in (17,18,19) and i in (3,4,5) and j+i!=20:k=ivory
                f.add([cloth((i+a)/9,(j+b)/24) for a,b in [(0,0),(1,0),(1,1),(0,1)]],[(0,1,2,3)],k)
    put('East Mall mast banners',f)

leaves=[finish('Leaf '+str(i),rgb,.83) for i,rgb in enumerate([
    (.023,.057,.018),(.04,.105,.036),(.078,.163,.055),(.142,.221,.065),(.198,.255,.085)])]
bark=finish('Wet stems',(.064,.043,.021),.87)
def tuft(f,x,y,z,h,r):
    # Bent leaf sprays with folded midribs. Never use solid spheres as foliage.
    root=Vector((x,y,z-.035))
    phase=rng.random()*tau
    for j in range(13):
        a=phase+j*2.39996
        t=(j/13)**.62
        d=Vector((cos(a),sin(a),0))
        tip=root+d*r*t+Vector((0,0,h*rng.uniform(.91,1.09)*(1-.37*t)))
        f.stem(root,tip,.006,.002,bark,4)
        for k in range(8):
            theta=a+k*2.4
            forward=Vector((cos(theta),sin(theta),0))
            side=Vector((-forward.y,forward.x,0))
            p=root.lerp(tip,.29+k*.1)
            length=rng.uniform(.083,.15)
            mid=p+length*(forward*.51+Vector((0,0,.32)))
            end=p+length*(forward+Vector((0,0,rng.uniform(.12,.58))))
            wing=length*side*.26
            m=mid+Vector((0,0,.014))
            color=rng.choice(leaves[1:4] if k<6 else leaves[2:]) if k>2 else rng.choice(leaves[:2])
            f.add([p,mid-wing,m,mid+wing,end],[(0,1,2),(0,2,3),(2,1,4),(3,2,4)],color)

def waterwalk():
    bank=s.objects['Terraces | Soil and gravel banks']
    v=vertices(bank)
    f=Form()
    for face in bank.data.polygons:
        if bank.data.materials[face.material_index].name!='Science | Packed earth':continue
        x,y,z=v[list(face.vertices)].mean(0)
        if not 6<x<90 or rng.random()>.31:continue
        # Existing south bank mesh omits paths, bridge and weir openings.
        for j in range(17):
            a=j*2.4+rng.random()*.38
            d=Vector((cos(a),sin(a),0))
            side=Vector((-d.y,d.x,0))*rng.uniform(.008,.019)
            h=rng.uniform(.22,.56)
            p=Vector((x,y,z-.028))+d*.041
            u=p+d*.034+Vector((0,0,.61*h))
            w=p+d*.116+Vector((0,0,.88*h))
            t=p+d*.232+Vector((0,0,h*rng.uniform(.61,1.18)))
            f.add([p-side,p+side,u-side,u+side,w-.57*side,w+.57*side,t],
                  [(0,1,3,2),(2,3,5,4),(4,5,6)],rng.choice(leaves[1:]))
    put('University Boulevard bank sedges',f)

def orchard():
    f=Form()
    for x,y in [(-247.5,-758.26),(-242.3,-758.26)]:
        z=ground(court,x,y)
        for u in (-1.11,1.11):
            for sign in (-1,1):
                h=ground(court,x+u,y+.623*sign)
                f.stem((x+u,y+.623*sign,h-.034),(x+u,y+.261*sign,z+.734),.042,.042,iron,10)
            f.box((x+u,y,z+.374),(.095,1.883,.083),iron)
            f.box((x+u,y,z+.694),(.092,.81,.074),iron)
        for offset,n,h in [(0,8,.754),(-.805,3,.442),(.805,3,.442)]:
            for j in range(n):
                b=y+offset+(j-(n-1)/2)*.103
                f.box((x,b,z+h),(3.164,.096,.057),cedar)
                for u in (-1.11,1.11):
                    f.stem((x+u,b,z+h+.027),(x+u,b,z+h+.03),.008,.008,steel,8)
    put('Orchard shared tables',f)
    f=Form()
    x,y=-233.25,-757.6
    z=ground(court,x,y)
    for sign in (-1,1):
        u=x+.799*sign
        # Two arched cast pedestals, with feet taken down to the local grade.
        for k in range(19):
            def arc(i,r,offset):
                a=i*pi/19
                return (u+offset,y+r*cos(a),z+.041+r*sin(a))
            f.add([arc(i,r,o) for o in (-.108,.108) for i,r in [(k,.477),(k,.655),(k+1,.655),(k+1,.477)]],
                  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],cement)
        for side in (-1,1):
            f.box((u,y+side*.566,z-.033),(.224,.181,.151),cement)
    f.box((x,y,z+.724),(2.74,1.525,.076),cement)
    for offset in (-.741,0,.741):f.box((x,y+offset,z+.763),(2.725,.019,.004),ivory)
    for side in (-1,1):f.box((x+1.357*side,y,z+.763),(.019,1.512,.004),ivory)
    f.box((x,y,z+.841),(.012,1.746,.153),steel)
    put('Orchard concrete table tennis',f)
    f=Form()
    for x0,x1 in [(-239,-237.37),(-226.85,-224.69)]:
        for x in np.arange(x0,x1,.29):
            for y in (-811.98,-811.64):
                tuft(f,x,y,ground(court,x,y),rng.uniform(.53,.66),.234)
    put('Agronomy bike dock ends',f)
    f=Form()
    for x in np.arange(-251,-225.4,.36):
        for y in (-765.05,-764.59,-764.16,-763.73):
            y+=rng.uniform(-.092,.092)
            tuft(f,x,y,ground(court,x,y),rng.uniform(.39,.63),.256)
    put('Orchard south bed understory',f)

def library():
    f=Form()
    border=vertices(s.objects['Library borders | Buck Fountain shrub border'])
    z=float(border[:,2].min())
    for y in np.arange(-22.89,-12.16,.279):
        if abs(y+17.66)<1.54:continue
        for i in range(3):
            tuft(f,19.87+i*.337,y+rng.uniform(-.062,.062),z,rng.uniform(.418,.564),.248)
    put('Buck Fountain flanking shrubs',f)

def check():
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    path=P/'CINEMATIC/Edit/GardenWide/flight.json'
    report={}
    if path.exists():
        mats=[np.asarray(r['matrix']) for r in json.loads(path.read_bytes())]
        assert len(mats)==576
        eye=np.array([m[:3,3] for m in mats])
        # Sample along each continuous camera move. Never trace a line across cuts.
        samples=[(j+1,Vector(a)) for j,a in enumerate(eye)]
        for j in range(len(eye)-1):
            if j in (215,359):continue
            samples.extend((j+1+k/4,Vector(eye[j]+(eye[j+1]-eye[j])*k/4)) for k in (1,2,3))
    for name,row in records.items():
        ob=row['obj']
        v=vertices(ob)
        bb=np.r_[v.min(0),v.max(0)]
        assert np.allclose(bb,ob['flight_bounds'],rtol=0,atol=.002)
        assert not ob.hide_render
        item=report[name]=dict(action=row['action'],faces=len(ob.data.polygons),bounds=bb.round(4).tolist())
        if path.exists():
            tree=BVHTree.FromPolygons(v.tolist(),[tuple(p.vertices) for p in ob.data.polygons])
            # Cull against each object's AABB before nearest-point queries.
            lo,hi=bb[:3],bb[3:]
            ordered=sorted((np.linalg.norm(np.maximum(0,np.maximum(lo-np.asarray(a),np.asarray(a)-hi))),t,a) for t,a in samples)
            dist=float('inf')
            for lower,t,a in ordered:
                if lower>dist:break
                d=tree.find_nearest(a)[3]
                if d<dist:dist,frame=d,t
            item.update(nearest_m=round(dist,3),frame=frame)
            print(name,round(dist,3),'m at',frame,flush=True)
            assert dist>.35,name
    assert len(records)==12
    (directory/'geometry.json').write_text(json.dumps(report,indent=2),encoding='utf8')

def save():
    check()
    if not s.name.startswith('Garden Light') and 'site_count' in s and s.get('building_bank'):
        bank=bpy.data.scenes[s['building_bank']]
        count=len(s.objects)-len(bank.objects)
        assert count==s['site_count']+len(col.objects)
        s['site_count']=count
    cinema=s.name.startswith('Garden Light')
    out=P/('CINEMATIC/GardenLight_Survey.blend' if cinema else 'Blender/UBC_Buildings_Survey.blend')
    assert Path(bpy.data.filepath).resolve()!=out
    if cinema:
        Survey_Export.write(records,directory,stem='FlightSurvey')
    s['flight_survey']='East Mall / Orchard / Library Garden'
    bpy.context.preferences.filepaths.save_version=0
    result=bpy.ops.wm.save_as_mainfile(filepath=str(out),copy=True,compress=True,relative_remap=True)
    assert 'FINISHED' in result and out.stat().st_size>100000000
    print('Saved survey',out,out.stat().st_size,flush=True)

if __name__=='__main__':
    bookstore()
    waterwalk()
    orchard()
    library()
    save()

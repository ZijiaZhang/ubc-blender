"""Reversible furnishing of the northern and southern Main Mall thresholds, UBC.
Estimated assembly dimensions in metres. Keep the existing classified TIN intact.
"""
import bpy, math, random
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import Garden_Materials as gm
from Maquette import Form
from math import sin,cos,pi,tau

def finishes():
    def finish(key, low, high, metal, scale, rough, grain=.00056):
        m,b=gm.basic(key,tuple((x+y)/2 for x,y in zip(low,high)),rough,metal,'Street | '+key)
        t=m.node_tree
        def node(name,x,y):
            n=t.nodes.new('ShaderNode'+name);n.location=(x,y);return n
        p=node('NewGeometry',-1080,260)
        n=node('TexNoise',-827,330);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=5.
        t.links.new(p.outputs['Position'],n.inputs[0])
        a=node('ValToRGB',-502,360)
        for stop,rgb,pos in zip(a.color_ramp.elements,[low,high],[.247,.786]):
            stop.position=pos;stop.color=(*rgb,1)
        t.links.new(n.outputs[0],a.inputs[0]);t.links.new(a.outputs[0],b.inputs['Base Color'])
        d=node('TexNoise',-720,-130);d.inputs['Scale'].default_value=290.
        t.links.new(p.outputs['Position'],d.inputs[0])
        bump=node('Bump',-290,-202)
        bump.inputs['Strength'].default_value=.26;bump.inputs['Distance'].default_value=grain
        t.links.new(d.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],b.inputs['Normal'])
        return m
    finish('Graphite',(.021,.024,.026),(.077,.08,.082),.36,5.6,.53)
    finish('Chalked paint',(.052,.051,.049),(.104,.107,.113),.32,7.,.52)
    finish('Flaked coating',(.115,.107,.087),(.348,.324,.281),.53,47.,.49)
    finish('Galvanized',(.153,.159,.143),(.36,.373,.355),.68,25.,.37)
    finish('Reflector',(.304,.285,.223),(.71,.73,.65),.16,58.,.46)
    finish('Black gasket',(.009,.008,.009),(.027,.029,.027),.04,31.,.72)
    finish('Soil seam',(.029,.021,.013),(.083,.065,.037),0.,130.,.95)
    m=finish('Cast riser',(.055,.047,.042),(.26,.229,.194),0.,3.79,.79,.0015)
    for name,source in [('Tread','Garden | Coping'),('Aggregate','Garden | Grit')]:
        m=bpy.data.materials[source].copy();m.name='Street | '+name
        b=m.node_tree.nodes.get('Principled BSDF')
        slot=b.inputs['Base Color']
        if slot.links:
            mix=m.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
            mix.inputs[0].default_value=1.;mix.inputs[2].default_value=(.72,.677,.649,1)
            mix.location=b.location+Vector((-280,380))
            m.node_tree.links.new(slot.links[0].from_socket,mix.inputs[1]);m.node_tree.links.new(mix.outputs[0],slot)
        gm.materials[name]=m
        gm.meters[name]=m.get('metres_per_tile',2.2)

def build(scene):
    frame=bpy.data.objects['EPSG 32610 · Garden frame']
    group=bpy.data.collections.new('22 | Main Mall · thresholds and hardware')
    scene.collection.children.link(group)
    terrain=[bpy.data.objects['ENV_SEC_004_0'+i+'_Ground'] for i in ['12','13']]
    dg=bpy.context.evaluated_depsgraph_get()
    ground=[BVHTree.FromObject(ob,dg) for ob in terrain]
    def height(x,y):
        pt=frame.matrix_world@Vector((x,y,147))
        i=0 if pt.y<0 else 1
        ray=terrain[i]
        hit=ground[i].ray_cast(ray.matrix_world.inverted()@pt,(0.,0.,-1.))
        if hit[0] is None:raise RuntimeError(('no surface',x,y))
        return float((ray.matrix_world@hit[0]).z)
    def add(label,form,origin,edge=0.):
        o=gm.asset(group,'Main Mall | '+label,form,edge,origin)
        o.parent=frame
        o['reference']='UBC Studios · Jul 2019'
        o['method']='estimated in survey frame'
        return o
    finishes()
    rng=random.Random(49031)
    # The north rail and pickets are narrow flat-sided painted steel with light
    # abrasion at the caps. The south edge uses tubular, banded posts.
    def post(south,i,x,y):
        z=height(x,y);f=Form()
        h=(.845 if south else .865)+rng.uniform(-.013,.013)
        def cyl(a,b,r,s,key):
            f.stem((x,y,z+a),(x,y,z+b),r,s,key,28)
        cyl(-.055,.002,.093,.093,'Soil seam')
        if south:
            cyl(-.062,h-.084,.066,.066,'Graphite')
            cyl(h-.085,h-.057,.0662,.0662,'Reflector')
            cyl(h-.057,h-.007,.066,.066,'Chalked paint')
            cyl(h-.007,h,.066,.06,'Galvanized')
        else:
            for off,w,length,level,key in [(-.012,.096,.093,h-.082,'Graphite'),(h-.102,.078,.074,.082,'Reflector'),(h-.031,.098,.093,.021,'Chalked paint')]:
                f.box((x,y,z+off+level*.5),(w,length,level),key)
            for k in [-1,1]:
                f.box((x+k*.041,y,z+h-.07),(.012,.092,.087),'Graphite')
            for k in range(rng.randrange(1,6)):
                f.box((x+rng.uniform(-.039,.039),y+.04656,z+rng.uniform(.2,h-.16)),
                      (rng.uniform(.0014,.008),.0007,rng.uniform(.004,.026)),'Flaked coating')
        o=add(('South' if south else 'North')+' · bollard %02d'%i,f,(x,y,z),.00023 if not south else 0.)
        o['foot_z']=z
    for i in range(17):post(False,i+1,-68.85-i*1.568,26.54-.009*i)
    for i in range(17):post(True,i+1,-65.48-i*1.766,-61.91-.013*i)
    def pole(label,x,y):
        f=Form();z=height(x,y)
        def cyl(a,b,r,s,k='Graphite'):
            f.stem((x,y,z+a),(x,y,z+b),r,s,k,40)
        cyl(-.115,.021,.312,.312,'Cast riser')
        cyl(.021,.058,.215,.215)
        cyl(.058,.092,.211,.157,'Chalked paint')
        cyl(.092,.32,.157,.108)
        cyl(.32,3.74,.108,.067)
        cyl(3.72,3.772,.093,.093,'Chalked paint')
        cyl(3.772,3.89,.079,.079)
        cyl(3.89,3.954,.096,.128,'Galvanized')
        cyl(3.954,4.019,.134,.197,'Reflector')
        for j in range(4):
            t=pi*j*.5+.28;cx=x+.172*cos(t);cy=y+.172*sin(t)
            f.stem((cx,cy,z+.055),(cx,cy,z+.083),.016,.016,'Galvanized',6)
            cx=x+.117*cos(t);cy=y+.117*sin(t)
            f.stem((cx,cy,z+3.956),(cx,cy,z+4.204),.009,.009,'Graphite')
        cyl(4.177,4.203,.366,.369,'Reflector')
        cyl(4.203,4.227,.381,.381,'Chalked paint')
        cyl(4.227,4.29,.381,.112)
        cyl(4.29,4.37,.093,.093)
        cyl(4.37,4.411,.15,.15,'Chalked paint')
        cyl(4.411,4.426,.15,.056)
        add('Disc luminaire · '+label,f,(x,y,z))
    for mark,x,y in [('NE',-65.14,25.185),('NW',-94.18,25.87),('SW',-93.60,-60.35),('SE',-64.34,-60.8)]:
        pole(mark,x,y)
    # A tapered landing attaches four shallow courses to the existing sloping walk.
    start=Vector((-64.94,26.26,0))
    u=Vector((-.97437,.22495,0)).normalized()
    d=Vector((u.y,-u.x,0))
    W=3.64
    def at(s,t,z):
        return start+u*s+d*t+Vector((0,0,z))
    def block(f,s0,s1,t0,t1,h0,h1,thick,material):
        top=[at(s0,t0,h0),at(s0,t1,h1),at(s1,t1,h1),at(s1,t0,h0)]
        f.add([a-Vector((0,0,thick)) for a in top]+top,
              [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material)
    steps=Form()
    for i in range(4):
        top=89.548-i*.116
        t=.44*i
        block(steps,0,W,t-.004,t+.441,top-.023,top-.027,.38,'Cast riser')
        for q in range(3):
            block(steps,q*W/3+.002,(q+1)*W/3-.002,t,t+.457,top,top-.005,.045,'Tread')
        block(steps,0,W,t+.441,t+.447,top-.046,top-.046,.011,'Black gasket')
    for j in range(6):
        block(steps,j*W/6+.002,(j+1)*W/6-.002,-1.222,-.002,89.448,89.548,.325,'Aggregate')
    flight=add('North · four stone steps',steps,start,.0016)
    flight['risers']=4
    rail=Form()
    def bar(a,b,r=.027,mat='Graphite'):
        rail.stem(a,b,r,r,mat,16)
    for s,t,low,high in [(0,2.123,88.755,89.998),(0,.28,89.15,90.465),(0,-1.23,88.91,90.465)]:
        bar(at(s,t,low),at(s,t,high),.033)
        bar(at(s,t,high-.032),at(s,t,high+.018),.038,'Chalked paint')
    bar(at(0,2.123,89.998),at(0,.28,90.465),.031,'Galvanized')
    for j in range(4):
        z=90.465-.208*j
        bar(at(0,.28,z),at(0,-1.23,z),.029 if j==0 else .015)
    add('North · return handrail',rail,start)
    f=Form()
    # Iron access cover with paired lift slots and a diamond tread.
    for x,y in [(-71.25,-62.57),(-85.76,25.04)]:
        z=height(x,y)
        for radius,h,k in [(.332,.006,'Cast riser'),(.30,.011,'Black gasket'),(.287,.015,'Galvanized')]:
            f.stem((x,y,z-.031),(x,y,z+h),radius,radius,k,52)
        for i in [-1,1]:
            f.box((x+i*.217,y,z+.0156),(.025,.076,.002),'Black gasket')
        for i in range(-5,6):
            for j in range(-5,6):
                if i*i+j*j>26 or (abs(i)>3 and j==0):continue
                f.box((x+i*.046,y+j*.046,z+.016),(.029,.009,.0018),'Chalked paint',Matrix.Rotation(pi/4.,3,'Z'))
    add('Paired access covers',f,(-71.25,-62.57,89.56))
    # Worn joint with small irregular pockets of growth beside the southern posts.
    for i,c in enumerate([(.051,.064,.014),(.132,.146,.032),(.195,.153,.043)]):
        gm.basic('Verge '+str(i),c,.83,0.,'Street | Joint grass '+str(i))
    f=Form()
    for j in range(119):
        x=rng.uniform(-81.4,-64.2)
        y=-62.17+rng.uniform(-.004,.004)
        z=height(x,y)
        for _ in range(rng.randrange(4,23)):
            p=Vector((x+rng.uniform(-.056,.056),y+rng.uniform(-.004,.004),z-.002))
            angle=rng.random()*tau
            h=rng.uniform(.014,.056)
            w=Vector((sin(angle),-cos(angle),0))*rng.uniform(.001,.003)
            span=Vector((cos(angle),sin(angle),0))*rng.uniform(.008,.049)
            bend=p+span*.38+Vector((0,0,h*.76))
            tip=p+span+Vector((0,0,h))
            f.add([p-w,p+w,bend+w*.76,bend-w*.76,tip],[(0,1,2,3),(3,2,4)],'Verge '+str(rng.choice([0,0,1,1,2])))
        if j%3==0:
            f.stem((x,y,z-.002),(x,y,z+.0009),.012,.007,'Soil seam',9)
    add('South · volunteer grass along paving joint',f,(-72.,-62.17,89.4))
    group['bollards']=34
    group['lights']=4
    return len(group.objects)

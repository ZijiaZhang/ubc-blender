"""Additional low understory in established planting beds. Mesh leaves with curled edges."""
from mathutils import Vector
from math import sin,cos,tau
from Garden_Materials import asset,Form,basic
import bpy,random
def plant(col,data):
    rng=random.Random(822)
    def unit(t,h):return Vector((cos(t),sin(t),h))
    def prototype(j):
        f=Form()
        for i in range(31):
            t=i*2.4+j
            d=rng.uniform(.1,.56)
            top=unit(t,0)*d;top.z=.63-.8*d*d+rng.uniform(-.13,.12)
            bot=unit(t,0)*.16
            f.stem(bot,top,.013,.004,'Hardwood',5)
            for b in range(5):
                twig=bot.lerp(top,rng.uniform(.54,.99))
                a=rng.uniform(0,tau)
                tip=twig+unit(a,rng.uniform(.24,1.3))*rng.uniform(.097,.208)
                f.stem(twig,tip,.003,.001,'Hardwood',4)
                for k in range(10):
                    p=twig.lerp(tip,.095*k+.144)
                    phi=a+k*2.4
                    w=rng.uniform(.056,.112)
                    L=unit(phi,rng.uniform(-.56,.87))*w
                    V=unit(phi+1.57,rng.uniform(-.62,.51))*w*.215
                    c=p+.53*L+Vector((0,0,.016))
                    f.add([p,c+V,c+Vector((0,0,-.009)),c-V,p+L],[(0,2,1),(0,3,2),(1,2,4),(2,3,4)],'Leaf%d_%d'%(j,rng.randrange(4)))
        ob=asset(col,'Shrub | broadleaf %d'%j,f)
        me=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
        return me
    palette=[(.053,.096,.019),(.105,.129,.034),(.036,.078,.032),(.148,.041,.016),(.088,.019,.021)]
    for j,c in enumerate(palette):
        for k,m in enumerate((.63,.94,1.3,1.73)):
            mat,bs=basic('Leaf%d_%d'%(j,k),tuple(x*m for x in c),.51)
            bs.inputs['Specular IOR Level'].default_value=.24
            bs.inputs['Subsurface Weight'].default_value=.034
            bs.inputs['Subsurface Scale'].default_value=.006
    bank=[prototype(j) for j in range(5)]
    def add(p,j,w,h):
        o=bpy.data.objects.new('Garden | shrub mass',bank[j])
        col.objects.link(o)
        o.location=Vector(p)-Vector((0,0,.045));o.scale=w,w,h
        o.rotation_euler=(rng.uniform(-.14,.14),rng.uniform(-.14,.14),rng.random()*tau)
    for x,y,z in data['bush']:
        if (-50<x<-38 and -21<y<-11) or (x<-60 and -33<y<-2):continue
        if abs(y+10)>28 and rng.random()<.59:continue
        v=sin(.8*x+.76*y)+sin(x*.33-y*.41)
        j=rng.choice([0,1,2,2,3]) if v>1.25 else rng.choice([0,0,1,2])
        s=rng.uniform(.86,1.6)
        if -38<x<21 and abs(y+13)<13:s*=.65
        add((x,y,z),j,s,s*rng.uniform(.65,1.18))
    for x,y in [(36.2,-.62),(36.3,-33.15)]:
        for i in range(22):
            a=i*2.4;d=rng.uniform(.17,2.28)
            add((x+d*cos(a),y+d*sin(a),86.4),rng.choice([4,4,3]),rng.uniform(1.7,2.55),5.74-d+rng.random())
    for y0 in [-21.38,-16.62]:
        for i in range(7):
            add((18.15,y0+i*.37,86.4),0,.87,1.03)

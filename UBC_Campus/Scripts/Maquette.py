"""Preview-only, replaceable form studies in the plaza frame. No photo textures."""
from math import sin,cos,pi,tau
from mathutils import Vector,Matrix
import random
import bmesh

class Form:
    def __init__(self):
        self.v=[];self.f=[];self.m=[]
    def add(self,v,f,m):
        base=len(self.v);self.v.extend(v)
        self.f.extend(tuple(i+base for i in face) for face in f);self.m.extend([m]*len(f))
    def box(self,p,size,m,r=None):
        a,b,c=[x*.5 for x in size]
        p=Vector(p)
        xyz=[Vector((x,y,z)) for z in [-c,c] for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
        self.add([p+(r@v if r else v) for v in xyz],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def stem(self,a,b,r1,r2,m,n=8):
        a=Vector(a);b=Vector(b)
        mat=(b-a).to_track_quat('Z','Y').to_matrix()
        pts=[p+mat@Vector((r*cos(tau*i/n),r*sin(tau*i/n),0)) for p,r in [(a,r1),(b,r2)] for i in range(n)]
        self.add(pts,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
    def crown(self,centre,size,m,rng,sub=2):
        bm=bmesh.new()
        bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
        bm.verts.index_update()
        v=[Vector(centre)+Vector([x*y for x,y in zip(q.co,size)])*rng.uniform(.86,1.1) for q in bm.verts]
        self.add(v,[[v.index for v in face.verts] for face in bm.faces],m);bm.free()
    def dimensions(self):
        self.v=[Vector(p) for p in self.v]
        for i in range(3):
            lo=min(p[i] for p in self.v);hi=max(p[i] for p in self.v)
            for p in self.v:
                if i==2:p[i]/=hi
                else:p[i]/=hi-lo

def trees():
    for family,count in [('Broadleaf',7),('Conifer',5),('Canopy',5)]:
        for k in range(count):
            f=Form(); rng=random.Random(1517+k)
            if family=='Broadleaf':
                leaf=['Oak','Oak','Aspen','Lime','Cedar','Maple','Amber'][k]
                f.stem((0,0,-.025),(0,0,.7),.032,.009,'Bark',9)
                for j in range(9):
                    a=j*2.4+k
                    z=.5+.045*j+rng.uniform(-.035,.035)
                    span=(1-z)*.65
                    x,y=span*cos(a),span*sin(a)
                    f.stem((0,0,z-.25),(x*.94,y*.94,z),.015,.008,'Bark',6)
                    f.crown((x,y,z),(rng.uniform(.19,.27),.22,rng.uniform(.17,.23)),leaf,rng)
                for j in range(14):
                    a=j*2.4;z=rng.uniform(.51,.8)
                    f.crown((.31*cos(a),.31*sin(a),z),(.135,.135,.138),leaf,rng,1)
            else:
                forest=family=='Canopy'
                leaf=['Pine','Cedar','Fir','Spruce','Fir'][k]
                f.stem((0,0,-.04),(0,0,.92),.043,.009,'Trunk',7)
                if forest and k==1:
                    f.crown((0,0,.72),(.48,.48,.29),leaf,rng)
                else:
                    layers=5 if forest else 9
                    base=.19+rng.uniform(0,.17)
                    for j in range(layers):
                        t=j/layers
                        z=base+(1-base)*t; w=.47*(1-t)**.7
                        n=10 if forest else 15
                        shift=rng.uniform(-.04,.04)
                        pts=[(shift,0,z+min(1-z,.25)),(0,0,z-.025)]
                        for i in range(n):
                            a=tau*i/n+j;r=w*rng.uniform(.66,1.15)
                            pts.append((r*cos(a),r*sin(a),z+rng.uniform(-.075,.03)))
                        f.add(pts,[(0,2+i,2+(i+1)%n) for i in range(n)]+[(1,2+(i+1)%n,2+i) for i in range(n)],leaf)
            f.dimensions()
            yield 'VEG_'+family+str(k),f

def clock():
    f=Form()
    top=33.4209
    for j in range(4):
        R=Matrix.Rotation(j*pi/2,3,'Z')
        def box(x,y,z,dx,dy,dz,m,angle=0):
            f.box(R@Vector((x,y,z)),(dx,dy,dz),m,R@Matrix.Rotation(angle,3,'X'))
        # Pier slots and open grille below the clock head
        box(2.05,0,13.1,.19,3.22,26.9,'Stone')
        box(2.038,1.79,13.05,.085,.32,26.6,'Metal')
        for z in range(1,27):
            box(2.09,1.79,z,.08,.34,.045,'Steel')
            box(2.151,0,z,.013,3.19,.019,'Coping')
        box(2.054,0,27.91,.13,3.46,3.06,'Shade')
        for i in range(5): box(2.14,-1.44+i*.72,27.91,.24,.32,3.10,'Stone')
        box(2.1,0,top-2,.35,4.55,4,'Stone')
        z=top-2
        for r,a,b,m in [(1.22,2.263,2.298,'Metal'),(1.09,2.296,2.32,'Clock')]:
            f.stem(R@Vector((a,0,z)),R@Vector((b,0,z)),r,r,m,56)
        for i in range(12):
            a=i*pi/6
            box(2.331,.89*sin(a),z+.89*cos(a),.035,.064,.245,'Shade',-a)
        for angle,length in [(.99,.95),(-.86,.62)]:
            box(2.356,length*.38*sin(angle),z+length*.38*cos(angle),.052,.082,length,'Shade',-angle)
    return f

def barber():
    f=Form()
    def box(x,y,z,dx,dy,dz,m):
        f.box((x,y,z),(dx,dy,dz),m)
    # Historic west elevation, simplified mullions and entry. Wing breaklines from the census.
    for lo,hi,x in [(6.25,13.17,47.54),(15.47,22.2,47.55),(24.57,31.53,47.20),(33.78,40.78,46.9),(40.9,52.2,48.55),(-58.6,-39.45,47.8),(-71,-59,49.4)]:
        count=round((hi-lo)/1.43)
        for i in range(count):
            y=lo+(i+.5)*(hi-lo)/count
            for floor in range(4):
                box(x,y,2.1+4.14*floor,.46,(hi-lo)/count-.055,4.02,['Glass','Aquaglass','Glass','Shade'][(i+floor//3)%4])
            box(x-.26,y-(hi-lo)/count/2,8.35,.14,.125,16.8,'Steel')
        for i in range(9):
            box(x-.27,(lo+hi)/2,i*2.07,.13,hi-lo,.09,'Steel')
        box(x-.2,(lo+hi)/2,16.87,.65,hi-lo,.18,'Cloud')
    for y in [-27.1,-6.8]:
        box(36.5,y,6.67,.8,5.5,14.1,'Mortar')
        box(36.46,y,13.68,1.3,5.9,.45,'Stone')
        for zz in [3.35,9.14]:
            box(36.03,y,zz,.21,4.45,4.05,'Glass')
            for i in range(6): box(35.89,y-2.2+i*.88,zz,.18,.14,4.12,'Stone')
            for i in range(3): box(35.88,y,zz-1.9+i*1.9,.21,4.65,.17,'Stone')
    for y in [-31.5,-24.4,-22.8,-11.2,-9.7,-2.3]:
        box(38.46,y,6.95,.89,.63,14.85,'Mortar')
    for zz in [5.72,12.5,13.84]:
        box(38.56,-17,zz,.77,31.8,.31,'Stone')
    # Pointed tracery over the historic entrance, set back behind the lower wings.
    def lancet(x,y,z,w,h):
        def top(d):
            return z+h-w*.46*(1-(1-abs(d*2/w))**.6)
        for i in range(24):
            d=w*(i/24-.5);e=w*((i+1)/24-.5)
            a=(x-.12,y+d,top(d));b=(x-.12,y+e,top(e))
            f.add([(x-.12,y+d,z),a,b,(x-.12,y+e,z)],[(0,1,2,3)],'Shade')
            f.stem(a,b,.095,.095,'Stone',6)
        n=7 if w>4 else 3
        for i in range(n+1):
            d=w*(i/n-.5)
            box(x-.17,y+d,(top(d)+z)/2,.145,.095 if n==7 else .057,top(d)-z,'Stone')
        for i in range(1,4):
            box(x-.15,y,z+h*.16*i,.14,w,.095,'Stone')
    lancet(50.8,-17,14.06,5.6,7.44)
    for y in [-26.6,-21.4,-12.6,-7.4]:
        lancet(50.82,y,14.12,1.42,5.1)
    box(50.7,-17,24.3,.84,31.6,.34,'Stone')
    for j in [-1,1]:
        f.box((50.73,-17+j*3.33,25.51),(1.05,7.35,.4),'Stone',Matrix.Rotation(-j*.35,3,'X'))
        for y in [7,14.8]:
            box(50.75,-17+j*y,21.55,.8,.93,6.63,'Stone')
            box(50.7,-17+j*y,25.55,1,1.1,2.15,'Mortar')
            box(50.7,-17+j*y,26.68,1.23,1.31,.33,'Stone')
        box(50.8,-17+j*11,26.42,.78,8.15,.28,'Mortar')
    box(50.37,-17,26.68,1.2,.85,.83,'Stone')
    for y in [-30,-24,-10,-4]:
        for z in [2.5,8.56]:
            box(38.3,y,z,.29,1,2.51,'Glass')
            box(38.14,y,z,.13,.083,2.51,'Stone')
            box(38.15,y,z-1.29,.44,1.4,.2,'Stone')
    lancet(38.2,-17.08,-.54,5.68,5.93)
    for i in range(5):
        y=-21.15+i*2.05
        lancet(38.29,y,6.36,1.43,4.83)
    for j in [-1,1]:
        box(37.88,-17.08+j*.8,1.18,.23,1.52,3.25,'Bronze')
        box(37.74,-17.08+j*.8,1.68,.12,1.29,1.85,'Glass')
    box(37.7,-17.15,5.81,2.6,9.5,.48,'Stone')
    return f

def koerner():
    f=Form()
    for side in [-1,1]:
        left,right=(-52.4,-22.4) if side<0 else (-11.7,13.38)
        n=round((right-left)/2.04)
        for i in range(n):
            y=left+(right-left)*(i+.5)/n
            x=-121.22+3.8*max(0,1-(abs(y+17)-4.5)/11)**1.5
            for j in range(4):
                f.box((x+.07,y,7.52+j*3.57),(.6,(right-left)/n-.04,3.49),['Glass','Glass','Aquaglass','Glass'][(i//3+j//3)%4])
            f.box((x+.44,y-(right-left)/n*.5,12.55),(.3,.125,14.45),'Steel')
            f.box((x+.12,y,2.2),(.6,(right-left)/n,4.3),'Slate')
            f.box((x+.16,y,4.9),(.64,(right-left)/n-.12,.96),'Shade')
            f.box((x+.21,y,5.59),(.92,(right-left)/n,.26),'Metal')
            f.box((x+.21,y,19.82),(1.1,(right-left)/n,.29),'Steel')
        f.box((-122.55,(left+right)/2,23.12),(3.2,right-left,.46),'Zinc')
    # Shallow barrel canopy expressed as steel ribs and tinted roof panels.
    for k in range(19):
        y=-24.73+k*.85
        z=29.15-.052*(y+17.08)**2
        f.box((-130.6,y,z),(27.3,1.17,.14),'Aquaglass',Matrix.Rotation(-.10*(y+17.08),3,'X'))
        f.box((-130.6,y,z+.16),(27.7,.10,.23),'Metal')
        f.box((-123.84,y,(z+22.9)/2),(.43,.85,z-22.9),'Aquaglass')
        f.box((-123.57,y,(z+22.9)/2),(.15,.095,z-22.9),'Metal')
    for i in range(10):
        y=-21.08+i*.88
        x=-119.43-.032*(y+17.1)**2
        f.box((x,y,12.6),(.56,.84,19.4),'Aquaglass')
        f.box((x+.32,y,12.6),(.16,.075,19.6),'Metal')
    f.box((-117.45,-17.1,3.99),(5.93,11.4,.31),'Cloud')
    f.box((-119,-17.1,2.29),(1.10,7.19,3.2),'Shade')
    for j in range(6):
        y=-20.1+1.2*j
        f.box((-118.41,y,2.29),(.14,1.09,2.88),'Aquaglass')
        f.box((-118.31,y-.56,2.29),(.142,.082,2.96),'Steel')
    for i in range(5):
        y=-23+i*2.9
        f.box((-117.57,y,3.51),(.22,.19,.66),'Metal')
    for u,v in [(-52.4,-24),(-10,13.38)]:
        for i in range(8):
            f.box((-120.65,(u+v)/2,1.14+.4*i),(.09,v-u,.035),'Metal')
    return f

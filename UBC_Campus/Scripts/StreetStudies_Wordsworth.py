"""Ross Drive at Birney Avenue and shared paving tools for rotated streets."""
from math import pi, sin, cos, atan2
from mathutils import Matrix, Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Theatre import Crossing, SCANS

MODULE = 'WordsworthWalk'
VIEWS = ['WordsworthRoad','WordsworthCrossing']


class Avenue(Crossing):
    """Oriented frame at a local junction, with two-tone herringbone paving."""
    def orient(self,x,y,a):
        self.setup()
        self.O = Vector((x,y))
        self.R = Matrix.Rotation(a,3,'Z')
        self.a = a
        self.clay = self.use('Southern | Fire clay')
        self.tile = Form()

    def xy(self,x,y):
        return self.O+(self.R@Vector((x,y,0))).xy

    def xyz(self,x,y,h=0.):
        p = self.xy(x,y)
        return Vector((*p,self.z(*p)+h))

    def curb(self,*path):
        self.kerb([self.xy(*p) for p in path])

    def slab(self,x,y,X,Y,k,h=.013):
        n = max(1,round((Y-y)/1.25))
        for j in range(n):
            v = y+(Y-y)*j/n
            for a,b in self.spans((self.xy(x,v),self.xy(X,v)),1.56):
                self.strip(self.paving,a,b,(Y-y)/n,0,k,h)

    def units(self,x,y,X,Y,pattern='grey',pitch=.157):
        nx,ny = round((X-x)/pitch),round((Y-y)/pitch)
        dx,dy = (X-x)/nx,(Y-y)/ny
        for i in range(-1,nx):
            for j in range(-1,ny):
                if (i+j)%2:
                    continue
                v = (i+j)%4==2
                l,r = max(i,0),min(i+1+int(not v),nx)
                b,t = max(j,0),min(j+1+int(v),ny)
                if l>=r or b>=t:
                    continue
                # The tan squares have regular spacing but share the same bond.
                u = (l+r)*.5*dx
                w = (b+t)*.5*dy
                length,side = (u,w) if nx>ny else (w,u)
                k = self.rng.choice(self.grey[1:4])
                if pattern=='inset' and abs(length%2.113-1.056)<.676 and abs(side-min(X-x,Y-y)/2)<.66:
                    k = self.rng.choice((self.cast,self.cast,self.patch,self.grey[4]))
                self.strip(self.tile,self.xy(x+dx*l,y+dy*b),self.xy(x+dx*r,y+dy*b),
                           dy*(t-b)-.002,.002,k,self.rng.uniform(.013,.015),gap=.004)

    def tactile(self,x,y,angle=0.):
        # Cast warning panel with offset raised dome grid.
        a = angle+self.a
        R = Matrix.Rotation(a,3,'Z')
        p = self.xy(x,y)
        def q(u,v):
            return p+(R@Vector((u,v,0))).xy
        self.strip(self.paving,q(-.754,0),q(.754,0),.304,-.304,self.clay,.021)
        for i in range(-10,11):
            for j in range(-4,5):
                u = q(i*.069+.01*(j%2),j*.064)
                h = self.z(*u)
                self.metalwork.stem((*u,h+.019),(*u,h+.027),.015,.01,self.iron,6)

    def lamp(self,x,y,d,names=()):
        base = self.xyz(x,y)
        R = Matrix.Rotation(self.a+d,3,'Z')
        f = self.metalwork
        def q(u,v,h):
            return base+R@Vector((u,v,h))
        for lo,hi,r,t in ((-.05,.113,.177,.163),(.113,.247,.16,.098),(.247,6.971,.089,.056)):
            f.stem(q(0,0,lo),q(0,0,hi),r,t,self.dark,12)
        for h,side in ((4.13,-1),(6.952,1)):
            f.stem(q(0,0,h),q(.405*side,0,h-.04),.062,.044,self.dark,8)
            for a,b,r,t,k in ((-.094,-.012,.191,.246,self.opal),(-.012,.041,.259,.23,self.dark),
                              (.041,.103,.23,.092,self.dark)):
                mesh = self.glass if k==self.opal else f
                mesh.stem(q(.541*side,0,h+a),q(.541*side,0,h+b),r,t,k,15)
        self.lamps.append(list(base.xy))
        self.block('Lamp standard',base+Vector((0,0,3.48)),(.162,.162,6.96))
        for i,word in enumerate(names):
            theta = self.a+i*pi/2
            M = Matrix.Rotation(theta,3,'Z')
            c = base+M@Vector((-.694,0,3.271-.256*i))
            f.box(c,(1.257,.054,.216),self.navy,M)
            for t in (0.,pi):
                self.letters(word,c+M@Vector((0,-.031*cos(t),0)),1.063,theta+t,self.white)


def build(scene):
    col = group(scene,'417 | Wordsworth · Ross Drive and Birney Avenue',MODULE)
    col['reference'] = 'UBCV routes 3397–3400, 3480, 3481 and hardscape 769.'
    site = Avenue(scene,col,(192.7,-2079.33,80.),'Wordsworth walk | ',3397)
    site.orient(192.7,-2079.33,.604)
    site.units(-2.732,-4.39,6.19,7.811)
    for y,x,X in ((-6.773,-2.73,5.18),(8.012,-2.712,4.732)):
        site.units(x,y,X,y+2.182,'inset')
        site.slab(x,y-.187,X,y,site.cast)
        site.slab(x,y+2.182,X,y+2.369,site.cast)
    site.units(6.403,-4.721,8.706,6.137,'inset')
    for x in (6.202,8.712):
        site.slab(x,-4.746,x+.19,6.205,site.cast)
    for y in (-6.341,9.151):
        for x in (-3.309,6.202):
            site.tactile(x,y,-pi/2)
    for y in (-2.33,5.752):
        site.tactile(9.004,y)
    site.curb((-2.89,-37.11),(-2.797,-7.489))
    site.curb((-2.76,-4.143),(-2.727,7.535))
    site.curb((-2.704,10.669),(-2.69,17.01),(-3.08,17.82),(-4.99,17.98),(-4.89,31.8))
    site.curb((4.328,-9.204),(4.3,-13.41),(4.9,-13.76),(6.21,-13.76),
              (6.18,-33.73),(4.74,-33.73),(4.14,-34.37),(4.13,-37.16))
    site.curb((6.42,31.97),(6.39,17.94),(4.84,17.83),(4.29,17.09),(4.26,13.12),(4.5,11.611))
    site.curb((27.03,-1.62),(11.42,-1.7),(9.58,-2.351))
    site.curb((10.26,5.094),(11.04,4.8),(13.06,4.61),(27.16,4.56))
    for x,y,d,words in ((6.961,-10.69,pi,('Ross Drive','Birney Ave')),
                         (-4.477,-9.8,0.,()),(6.908,13.44,pi,()),(7.14,-32.122,pi,())):
        site.lamp(x,y,d,words)
    site.stop(*site.xy(11.328,5.612),site.a+pi/2)
    site.line(site.xy(10.41,1.316),site.xy(10.41,4.995),.342)
    for x,y in ((1.745,-3.573),(2.846,-3.43),(-1.462,12.141)):
        site.lid(*site.xy(x,y),.231)
    x,y = 4.84,-12.722
    p = site.xyz(x,y)
    for t,u,r,k in ((-.048,.653,.093,site.dark),(.653,.866,.095,site.amber),(.866,.972,.095,site.iron)):
        site.metalwork.stem(p+Vector((0,0,t)),p+Vector((0,0,u)),r,r,k,14)
    site.block('Marker',p+Vector((0,0,.45)),(.178,.178,.959))
    site.put('Herringbone and warm inset squares',site.tile)
    site.finish_work()
    return site.finish([('WordsworthRoad',tuple(site.xy(-6.685,14.634)),tuple(site.xy(6.1,-8.2)),1.484,24.8),
                        ('WordsworthCrossing',tuple(site.xy(17.58,6.9)),tuple(site.xy(2.1,-3.1)),1.19,23.5)])

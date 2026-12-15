"""Secondary forms used on the public approaches to the engineering blocks."""
from math import ceil, pi

from mathutils import Vector

from EastEngineering_Facades import Face


class Streetside:
    def __init__(self,e):
        self.e = e
        self.edges = e.form('Cast edges and three-dimensional rebates')
        self.metal = e.form('Drain slots and rail fittings')
        self.small = e.form('Streetside fixtures')
        self.pad = e.form('Sills and grade changes',True)
        self.blue = e.paint('Weathered municipal blue',(.019,.088,.248),.449,.082)
        self.brown = e.paint('Oxidised enamel',(.14,.081,.047),.489,.369)
        self.pewter = e.paint('Scuffed alloy',(.368,.388,.397),.43,.481)

    def channel(self,a,b,w=.169):
        """Recessed slots in an edge tray, elevations follow the path."""
        e = self.e
        f = self.metal
        p = Vector(a)
        q = Vector(b)
        run = q-p
        n = max(1,ceil(run.length/.514))
        out = Vector((run.y,-run.x)).normalized()
        def level(t):
            x,y = p.lerp(q,t)
            return Vector((x,y,e.ground(x,y)+.0265))
        for j in range(n):
            u,v = level(j/n),level((j+1)/n)
            e.span(f,u,v,w,.015,self.pewter)
            for s in (-1,1):
                d = Vector((s*out.x*w*.462,s*out.y*w*.462,.006))
                e.span(f,u+d,v+d,.012,.009,e.alloy)
            for k in range(9):
                z = u.lerp(v,(k+.5)/9)+Vector((0.,0.,.009))
                d = Vector((out.x*w*.339,out.y*w*.339,0.))
                e.span(f,z-d,z+d,.018,.005,e.black)

    def carts(self,x,y,angle,n,spacing=.796,blue=False):
        f,e = Face(x,y,angle),self.e
        box = self.small
        for i in range(n):
            u = i*spacing
            p = f.point(u,0.,0.)
            z = e.ground(p.x,p.y)+.021
            col = self.blue if blue or not i%2 else e.steel
            v = [f.point(u+a*w,b*h,z+level)
                 for w,h,level in ((.279,.294,.117),(.33,.358,.983))
                 for a,b in ((-1,1),(1,1),(1,-1),(-1,-1))]
            box.add(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col)
            f.put(box,u,0.,z+1.014,.698,.752,.103,e.steel)
            f.put(box,u,.033,z+1.069,.651,.613,.029,col)
            for side in (-1.,1.):
                s = u+side*.268
                box.stem(f.point(s-.047,-.263,z+.117),f.point(s+.047,-.263,z+.117),.119,.119,e.black,12)
                box.stem(f.point(s-.051,-.263,z+.117),f.point(s+.051,-.263,z+.117),.047,.047,e.slate,10)
                box.stem(f.point(u+side*.222,.306,z+.266),
                         f.point(u+side*.231,.362,z+.954),.017,.017,col,6)
                f.put(box,u+side*.25,-.36,z+1.084,.103,.089,.082,e.steel)
            box.stem(f.point(u-.341,-.396,z+1.09),f.point(u+.341,-.396,z+1.09),.027,.027,e.black,8)
            f.put(box,u,.351,z+.781,.281,.035,.17,e.white)
            for k in range(3):
                f.put(box,u,.371,z+.753+.032*k,.13+k*.037,.008,.015,col)
            e.box('Cart',f.point(u,0.,z+.536),(.683,.749,1.076),f.R)

    def rail(self,a,b,height=.934,mid=1,mat=None,solid=True):
        e = self.e
        f = self.metal
        mat = mat or self.pewter
        p,q = Vector(a),Vector(b)
        n = max(1,ceil((p-q).xy.length/1.43))
        def z(h):
            return Vector((0.,0.,h))
        for i in range(n+1):
            v = p.lerp(q,i/n)
            f.stem(v-z(.095),v+z(height),.025,.025,mat,9)
            f.stem(v-z(.013),v+z(.034),.071,.071,mat,10)
        for j in range(mid+1):
            d = z(height*(j+1)/(mid+1))
            r = .024 if j==mid else .016
            f.stem(p+d,q+d,r,r,mat,10)
        if solid:
            from math import atan2, hypot
            from mathutils import Matrix
            axis = Matrix.Rotation(atan2(q.y-p.y,q.x-p.x),3,'Z')
            e.box('Handrail',(p+q)*.5+z(height*.5),(hypot(q.y-p.y,q.x-p.x),.052,height),axis)

    def wall_light(self,face,u,d,z):
        e = self.e
        face.put(self.small,u,d,z,.319,.168,.209,e.steel)
        face.put(self.small,u,d+.118,z-.024,.274,.126,.141,e.opal)
        face.put(self.small,u,d+.087,z+.081,.353,.237,.061,self.pewter)
        for i in range(4):
            face.put(self.small,u-.123+i*.082,d+.184,z-.019,.011,.018,.144,e.alum)

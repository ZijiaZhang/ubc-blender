"""Plank and canopy details shared by the two Wesbrook training sites."""
from math import ceil
from RecreationStudies_Fabric import Form


class Boards:
    def __init__(self,s,colour):
        self.s = s
        self.shades = [s.basic('Cedar '+str(i),tuple(k*t for k in colour),.769)
                       for i,t in enumerate((.673,.756,.842,.911,1.,1.043,1.141,1.231))]
        self.dark = s.basic('Knot',(.072,.033,.014),.846)
        self.b = Form()
        self.p = Form()
        s.stats.update(boards=0)

    def face(self,w,z0,z1,pitch=.162,d=.041):
        n = max(1,ceil(w.length/pitch))
        r,s = self.s.rng,self.s
        for j in range(n):
            u = w.length*(j+.5)/n
            h = z1-z0
            width = w.length/n
            k = r.choice(self.shades)
            w.box(self.b,d,u,(z0+z1)/2,.079,width-.005,h,k)
            s.stats['boards'] += 1
            for i in range(2):
                length = r.uniform(.022,.319)*h
                center = r.uniform(z0+length/2,z1-length/2)
                w.box(self.b,d+.041,u+r.uniform(-.3,.3)*width,center,.006,
                      r.uniform(.005,.012),length,r.choice(self.shades))
            if r.random()<.61:
                w.box(self.b,d+.042,u+.022,r.uniform(z0+.053,z1-.052),.007,.013,.036,self.dark)
        w.box(self.b,d+.004,w.length/2,z0,.105,w.length,.037,s.stain)

    def roof(self,x0,x1,y0,y1,h,thick=.278):
        x,y = (x0+x1)/2,(y0+y1)/2
        self.p.box((x,y,h-thick/2),(x1-x0,y1-y0,thick),self.s.roof)
        self.p.box((x,y,h-thick-.061),(x1-x0-.071,y1-y0-.071,.128),self.shades[0])
        for v in (y0,y1):
            self.p.box((x,v,h-.045),(x1-x0+.095,.112,.096),self.s.dark)
        for u in (x0,x1):
            self.p.box((u,y,h-.045),(.112,y1-y0,.096),self.s.dark)

    def put(self):
        self.s.put(self.b,'Weathered cedar and fasteners')
        self.s.put(self.p,'Roof and eaves')

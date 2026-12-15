"""Exterior sheet-metal details and pitched roofs for South Campus."""
from math import ceil
from RecreationStudies_Fabric import Form, Run


class Cladding:
    def __init__(self,s):
        self.s=s
        self.courses,self.ribs,self.weather,self.membrane,self.flash=(Form() for _ in range(5))
        self.slates=self.range('Zinc',(.225,.243,.242),.483,.371)
        self.dust=self.range('Run-off',(.168,.147,.123),.863)
        self.azure=self.range('Dusty grey',(.218,.274,.292))
        self.sand=self.range('Faded sand',(.416,.379,.313))
        self.silver=self.range('Mill finish',(.429,.449,.443),.432,.283)
        self.felt=self.range('Roof felt',(.114,.119,.121),.861)
        self.cedar=self.range('Weathered cedar',(.227,.132,.073),.823)
        self.s.stats.update(roof_sheets=0,cladding_panels=0)

    def range(self,title,rgb,rough=.664,metal=.127):
        return [self.s.basic(title+' '+str(i),tuple(x*t for x in rgb),rough,metal)
                for i,t in enumerate((.808,.896,.96,1.,1.056,1.084))]

    def wall(self,w,lo,hi,colour,pitch=.904,nrib=4,d=.056,worn=True):
        s=self.s
        r=s.rng
        L=w.length
        n=max(1,round(L/pitch))
        s.stats['cladding_panels']+=n
        for i in range(n):
            a,b=i*L/n,(i+1)*L/n
            k=r.choice(colour)
            w.box(self.courses,d,(a+b)/2,(lo+hi)/2,.082,b-a-.006,hi-lo,k)
            for j in range(nrib):
                u=a+(b-a)*j/nrib
                w.box(self.ribs,d+.051,u,(lo+hi)/2,.044,.032,hi-lo,r.choice(colour) if not j else k)
            if worn and b-a>.122:
                u=r.uniform(a+.037,b-.037)
                v=r.uniform(.011,.036)
                h=r.uniform(.083,.29)*(hi-lo)
                self.weather.add([w.p(d+.042,t,z) for t,z in
                                  ((u-v,hi),(u-v*.41,hi-h),(u+v,hi))],[(0,1,2)],r.choice(self.dust))
                if r.random()>.68:
                    w.panel(self.weather,a+.008,b-.009,lo,lo+r.uniform(.012,.132),
                            lo+r.uniform(.015,.103),d+.043,r.choice(colour[:2]))
        for z in (lo,hi):
            w.box(self.flash,d+.049,L/2,z,.147,L+.138,.077,s.stain)
        for u in (.019,L-.019):
            w.box(self.flash,d+.045,u,(lo+hi)/2,.139,.119,hi-lo+.043,colour[-2])

    def deck(self,p,x0,x1,y0,y1,z0,z1,colour=None,pitch=.805):
        s=self.s
        r=s.rng
        colour=colour or self.slates
        n=ceil((x1-x0)/pitch)
        s.stats['roof_sheets']+=n
        for i in range(n):
            a,b=(x0+(x1-x0)*t/n for t in (i,i+1))
            self.membrane.add([p.p(x,y,z+v) for v in (-.129,0.) for x,y,z in
                               ((a,y0,z0),(b,y0,z0),(b,y1,z1),(a,y1,z1))],
                              [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)],r.choice(colour))
            s.beam(p.p(a,y0,z0+.01),p.p(a,y1,z1+.01),.028,.031,colour[4],self.flash)
        for y,z in ((y0,z0),(y1,z1)):
            p.box(self.flash,(x0+x1)/2,y,z-.067,x1-x0+.065,.074,.177,colour[1])
        for x in (x0,x1):
            s.beam(p.p(x,y0,z0-.059),p.p(x,y1,z1-.059),.107,.183,colour[2],self.flash)

    def gable(self,p,L,W,eave,top,k=None,over=.261,surf=None):
        s=self.s
        k=k or self.silver
        for x,sgn in ((L,1),(0.,-1)):
            verts=[p.p(x,y,z) for y,z in ((0,eave-.168),(W,eave-.168),(W/2,top-.084))]
            self.membrane.add(verts,[tuple(range(3))[::sgn]],k[2])
            n=ceil(W/.193)
            for i in range(1,n):
                y=W*i/n
                z=eave+(top-eave)*min(y,W-y)*2/W-.089
                p.box(self.ribs,x+.039*sgn,y,(eave-.187+z)/2,.089,.037,z-eave+.187,k[3])
        h=eave-(top-eave)*2*over/W
        self.deck(p,-over,L+over,-over,W/2,h,top,surf)
        self.deck(p,-over,L+over,W/2,W+over,top,h,surf)
        p.box(self.flash,L/2,W/2,top+.037,L+over*2+.022,.279,.084,s.al)

    def downpipe(self,w,u,z,top,d=.182):
        s=self.s
        s.line(w.p(d,u,z+.211),w.p(d,u,top-.204),.054,s.al)
        s.line(w.p(d,u,top-.204),w.p(d+.136,u,top),.054,s.al)
        s.line(w.p(d,u,z+.233),w.p(d+.187,u,z+.107),.054,s.al)
        for h in (z+.409,(z+top)/2,top-.451):
            w.box(self.flash,d-.068,u,h,.231,.124,.037,s.rail)

    def finish(self):
        s=self.s
        s.put(self.courses,'Sheet cladding')
        s.put(self.ribs,'Battens and seams')
        s.put(self.weather,'Weather streaks')
        s.put(self.membrane,'Roof sheets')
        s.put(self.flash,'Drips and coping')


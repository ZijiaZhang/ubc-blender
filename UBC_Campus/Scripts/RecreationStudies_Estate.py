"""Joinery, ashlar and roof courses shared by the Green Park exteriors."""
from math import ceil
from mathutils import Vector
from RecreationStudies_Fabric import Run, Form


class Plan:
    """Local u along the street elevation and v positive into the site."""
    def __init__(self,a,b):
        self.w = Run(a,b)

    def p(self,x,y,z):
        return self.w.p(-y,x,z)

    def xy(self,x,y):
        return tuple(self.p(x,y,0.).xy)

    def edge(self,a,b):
        return Run(self.xy(*a),self.xy(*b))

    def box(self,f,x,y,z,width,depth,height,k):
        self.w.box(f,-y,x,z,depth,width,height,k)

    def mass(self,s,points,lo,hi,k,col=True):
        return s.volume([self.xy(*pt) for pt in points],lo,hi,k,col)

    def rectangle(self,s,x0,x1,y0,y1,lo,hi,k,col=True):
        return self.mass(s,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],lo,hi,k,col)


class Estate:
    def __init__(self,s):
        self.s = s
        self.tiles,self.stones,self.paints,self.sills,self.drain = (Form() for _ in range(5))
        self.cream = s.basic('Warm lime',(.592,.51,.372),.892)
        self.cream_light = s.basic('Light plaster',(.724,.658,.508),.897)
        self.frame = s.basic('Umber trim',(.113,.067,.044),.551)
        self.trim = s.basic('Brown joinery',(.062,.037,.023),.592)
        self.soap = s.basic('Painted timber',(.653,.62,.515),.633)
        self.zinc = s.basic('Flashing',(.187,.194,.204),.384,.729)
        self.iron = s.basic('Dark rain goods',(.052,.045,.033),.455,.541)
        self.felt = s.basic('Underlay',(.069,.047,.036),.761)
        self.rock = [s.basic('Rough granite '+str(i),rgb,.889)
                     for i,rgb in enumerate(((.192,.179,.169),(.269,.248,.218),(.237,.216,.196),
                                             (.311,.292,.264),(.154,.144,.132),(.228,.229,.222)))]
        self.shingle = [s.basic('Weathered roof '+str(i),(.141*t,.087*t,.056*t),.846)
                        for i,t in enumerate((.683,.815,.946,1.,1.09,1.223,1.32))]
        self.s.stats.update(stone_faces=0,roof_courses=0,casements=0)

    def ashlar(self,w,lo,hi,step=.286):
        # Slightly chipped corners, shallow relief and uneven lime joints.
        s = self.s
        r = s.rng
        count = ceil((hi-lo)/step)
        for i in range(count):
            a = lo+(hi-lo)*i/count+.009
            b = lo+(hi-lo)*(i+1)/count-.007
            n = max(1,round(w.length/r.uniform(.388,.697)))
            d = w.length/n
            cuts = [0.]+[(j+r.uniform(-.243,.243))*d for j in range(1,n)]+[w.length]
            for x,y in zip(cuts,cuts[1:]):
                e = min((y-x)*.115,.043)
                pts = ((x+e,a),(y-e,a),(y-.008,a+e),(y-.012,b-e),
                       (y-e,b),(x+e,b),(x+.007,b-e),(x+.009,a+e))
                verts = [w.p(r.uniform(.019,.053),u,z) for u,z in pts]
                verts.append(w.p(r.uniform(.062,.096),(x+y)/2,(a+b)/2))
                self.stones.add(verts,[(j,(j+1)%8,8) for j in range(8)],r.choice(self.rock))
                s.stats['stone_faces'] += 1
        w.box(self.stones,.038,w.length/2,hi,.187,w.length+.047,.087,s.stone)

    def timber(self,w,b,t,n):
        for h in (b,t):
            w.box(self.paints,.046,w.length/2,h,.128,w.length+.128,.167,self.frame)
        for j in range(n+1):
            w.box(self.paints,.037,j*w.length/n,(b+t)/2,.147,.151,t-b,self.frame)

    def window(self,w,u,b,width,height,n,divide=True,colour=None,d=.15):
        s = self.s
        k = colour or self.trim
        rows = (b+.696*height,) if divide else ()
        a,c = u-width/2,u+width/2
        s.window(w,a,c,b,b+height,n,rows,d,k,False)
        for t in (a-.048,c+.048):
            w.box(self.sills,d+.039,t,b+height/2,.128,.089,height+.148,k)
        w.box(self.sills,d+.067,u,b-.073,.297,width+.319,.101,k)
        w.box(self.sills,d+.039,u,b+height+.065,.175,width+.247,.087,k)
        if divide:
            for j in range(n):
                x = a+width*(j+.5)/n
                w.box(self.sills,d+.023,x,b+height*.848,.043,.019,height*.303,k)
        s.stats['casements'] += n

    def downpipe(self,w,u,b,t):
        k = self.iron
        for h in (b+.22,(b+t)/2,t-.437):
            w.box(self.drain,.138,u,h,.244,.061,.052,k)
        self.drain.stem(w.p(.186,u,b+.135),w.p(.186,u,t-.321),.051,.051,k,10)
        self.drain.stem(w.p(.186,u,t-.321),w.p(.367,u,t),.052,.052,k,10)
        self.drain.stem(w.p(.186,u,b+.135),w.p(.347,u,b+.071),.054,.059,k,10)

    def face(self,a,b,c,d,paint=None):
        """CCW roof face. c equals d for a triangular hip end."""
        s = self.s
        triangle = (c-d).length<.001
        self.tiles.add([a,b,c] if triangle else [a,b,c,d],[(0,1,2)] if triangle else [(0,1,2,3)],
                       self.felt)
        n = max(2,ceil(((a+b-c-d)*.5).length/.233))
        for j in range(n):
            t = j/n
            p = a.lerp(d,t)
            q = b.lerp(c,t)
            end = (j+1)/n
            x = a.lerp(d,end)
            y = b.lerp(c,end)
            m = max(1,ceil((p-q).length/1.069))
            if j+1==n and triangle:
                m = 1
            up = Vector((0.,0.,.028))
            for i in range(m):
                t0,t1 = i/m,(i+1)/m
                k = paint or s.rng.choice(self.shingle)
                v = [p.lerp(q,t0)+up,p.lerp(q,t1)+up,y.lerp(x,1-t1)+up*.347]
                if j+1==n and triangle:
                    self.tiles.add(v,[(0,1,2)],k)
                else:
                    self.tiles.add(v+[x.lerp(y,t0)+up*.347],[(0,1,2,3)],k)
            s.stats['roof_courses'] += 1

    def hip(self,plan,x0,x1,y0,y1,eave,peak,paint=None,amount=.467):
        s = self.s
        p = plan.p
        a,b,c,d = [p(x,y,eave) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        cx,cy = (x0+x1)/2,(y0+y1)/2
        if y1-y0>x1-x0:
            v = (x1-x0)*amount
            r,t = p(cx,y0+v,peak),p(cx,y1-v,peak)
            ridge = (r,r,t,t)
        else:
            v = (y1-y0)*amount
            r,t = p(x0+v,cy,peak),p(x1-v,cy,peak)
            ridge = (r,t,t,r)
        corners = (a,b,c,d)
        for i,q in enumerate(corners):
            j = (i+1)%4
            self.face(q,corners[j],ridge[j],ridge[i],paint)
            s.beam(q,ridge[i],.127,.119,paint or self.shingle[1],self.tiles)
            w = Run(tuple(q.xy),tuple(corners[j].xy))
            w.box(self.paints,-.066,w.length/2,eave-.112,.146,w.length+.104,.234,self.frame)
            w.box(self.drain,.061,w.length/2,eave-.058,.128,w.length+.121,.122,self.iron)
        s.beam(r,t,.132,.115,paint or self.shingle[1],self.tiles)
        self.paints.add(corners,[(3,2,1,0)],self.trim)

    def dormer(self,w,u,d,z,width,height,n,hip=False):
        # Convert a face station into a fresh local frame, with its glazed
        # wall parallel to the eave below.
        s = self.s
        a,b = [tuple(w.p(d,u+side*width/2,0).xy) for side in (-1,1)]
        plan = Plan(a,b)
        walls = plan.rectangle(s,0,width,0.,2.284,z-.42,z+height,self.cream,False)
        self.window(walls[0],width/2,z+.074,width-.332,height-.251,n,True,self.trim,.116)
        for side in (1,3):
            self.timber(walls[side],z-.115,z+height-.055,2)
        if hip:
            self.hip(plan,-.185,width+.185,-.286,2.536,z+height,z+height+.794)
        else:
            plan.box(self.tiles,width/2,1.093,z+height+.073,width+.397,2.715,.166,self.frame)
            plan.box(self.tiles,width/2,1.093,z+height+.181,width+.417,2.722,.053,self.zinc)

    def finish(self):
        for f,name in ((self.tiles,'Valleys and roof courses'),(self.stones,'Quarried stone faces'),
                       (self.paints,'Painted woodwork'),(self.sills,'Casement mouldings'),
                       (self.drain,'Gutters and downpipes')):
            self.s.put(f,name)

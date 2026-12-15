"""Green College housing. Shared timber gallery and steep dormer details."""
from math import ceil
from RecreationStudies_Estate import Estate, Plan
from RecreationStudies_Fabric import Run, Form


class Houses(Estate):
    def __init__(self,s):
        super().__init__(s)
        self.rough = s.basic('Roughcast',(.274,.249,.212),.918)
        self.sand = s.basic('Sand finish',(.461,.421,.331),.869)
        self.green = s.basic('Window enamel',(.023,.041,.033),.488,.164)
        self.fir = [s.basic('Fir beam '+str(i),(.231*t,.109*t,.047*t),.718)
                    for i,t in enumerate((.541,.696,.844,.924,1.081,1.267))]
        self.shingle = [s.basic('Slate '+str(i),(.084*t,.079*t,.074*t),.829)
                        for i,t in enumerate((.673,.818,.965,1.076,1.249))]
        self.lamp = s.basic('Frosted shade',(.803,.598,.329),.369,.019)
        self.frame = self.fir[1]
        self.trim = self.green
        self.tall,self.deck,self.post,self.rails = Form(),Form(),Form(),Form()
        self.s.stats.update(gables=0,walk_bays=0,dormers=0)

    def gable(self,f,x0,x1,y0,y1,z,h,k=None,margin=.275):
        s = self.s
        cy = (y0+y1)/2
        material = k or self.rough
        for x,side in ((x0,-1),(x1,1)):
            points = [f.p(x,y0,z-.013),f.p(x,y1,z-.013),f.p(x,cy,h)]
            self.tall.add(points,[(0,1,2) if side>0 else (0,2,1)],material)
            for y in (y0,y1):
                for m in (.032,margin):
                    s.beam(f.p(x+side*m,y,z),f.p(x+side*m,cy,h),.133,.186,self.fir[2],self.post)
        a,b = x0-margin,x1+margin
        p,q = f.p(a,cy,h),f.p(b,cy,h)
        for y in (y0,y1):
            start,end = f.p(a,y,z),f.p(b,y,z)
            if y==y0:
                self.face(start,end,q,p)
            else:
                self.face(end,start,p,q)
            f.box(self.post,(a+b)/2,y,z-.104,b-a,.14,.203,self.fir[2])
            f.box(self.drain,(a+b)/2,y+(.082 if y==y1 else -.082),z-.043,b-a,.156,.116,self.iron)
            # Timber soffit behind the edges of the pitch.
            face = [start,end,q,p]
            self.tall.add(face,[(3,2,1,0) if y==y0 else (0,1,2,3)],self.fir[3])
        s.beam(p,q,.146,.144,self.shingle[0],self.tall)
        s.stats['gables'] += 1

    def peaked(self,w,u,b,width,rise,n=3,d=.158):
        s = self.s
        a,c = u-width/2,u+width/2
        for j in range(n):
            x = a+j*width/n
            y = a+(j+1)*width/n
            cuts = [x,u,y] if x<u-.0001 and u<y-.0001 else [x,y]
            for l,r in zip(cuts,cuts[1:]):
                high = b+rise*(1-abs(l-u)*2/width)
                top = b+rise*(1-abs(r-u)*2/width)
                pts = [w.p(d,l,b),w.p(d,r,b)]
                if top>b+.001:
                    pts.append(w.p(d,r,top))
                if high>b+.001:
                    pts.append(w.p(d,l,high))
                s.glass.add(pts,[tuple(range(len(pts)))],s.rng.choice(s.daylight))
                s.stats['panes'] += 1
            if j:
                h = rise*(1-abs(x-u)*2/width)
                w.box(self.sills,d+.031,x,b+h/2,.092,.054,h,self.green)
        for t in (a,c):
            s.beam(w.p(d+.03,t,b),w.p(d+.03,u,b+rise),.072,.076,self.green,self.sills)

    def projecting(self,w,u,width,b,z,back=2.939):
        s = self.s
        front = Run(tuple(w.p(0,u-width/2,0).xy),tuple(w.p(0,u+width/2,0).xy))
        a,bp = tuple(front.p(0,0,0).xy),tuple(front.p(-back,0,0).xy)
        f = Plan(a,bp)
        # The local y axis is left of the dormer's centre, along -u.
        f.rectangle(s,0,back,-width,0,b,z,self.rough,False)
        self.gable(f,0,back,-width,0,z,z+width*.399,margin=.277)
        self.window(front,width/2,b+.159,width-.612,z-b-.262,3,False,self.green,.114)
        self.peaked(front,width/2,z-.1,width-.612,(width-.612)*.411,3,.114)
        s.stats['dormers'] += 1

    def balustrade(self,w,d,a,b,h):
        n = max(1,ceil((b-a)/.146))
        for j in range(n):
            u = a+(j+.5)*(b-a)/n
            w.box(self.rails,d,u,h+.574,.061,.064,.914,self.s.rng.choice(self.fir))
        for z in (.119,1.039):
            w.box(self.rails,d,(a+b)/2,h+z,.123,b-a,.087,self.fir[1])
        w.box(self.rails,d,(a+b)/2,h+1.113,.177,b-a+.043,.062,self.fir[4])
        self.s.solid('Gallery guard',w.p(d,(a+b)/2,h+.537),(.125,b-a,1.101),w.r)

    def gallery(self,w,n,h,depth=1.722):
        s = self.s
        step = w.length/n
        w.box(self.deck,depth/2,w.length/2,h-.137,depth,w.length,.266,self.fir[1])
        for j in range(11):
            w.box(self.deck,depth*(j+.5)/11,w.length/2,h-.011,depth/11-.007,w.length,.044,
                  s.rng.choice(self.fir))
        s.solid('Gallery deck',w.p(depth/2,w.length/2,h-.123),(depth,w.length,.249),w.r)
        for i in range(n+1):
            u = .121 if i==0 else w.length-.121 if i==n else i*step
            d = depth-.151
            g = s.ground(*w.p(d,u,0).xy)
            w.box(self.post,d,u,g+.207,.507,.549,.673,s.stone)
            w.box(self.post,d,u,g+.513,.573,.636,.148,s.tread)
            for shift in (-.088,.088):
                w.box(self.post,d,u+shift,(g+h+1.511)/2,.224,.151,h+.708-g,self.fir[3])
                for z in (g+.764,h-.591,h+.149):
                    self.post.stem(w.p(d+.094,u+shift,z),w.p(d+.146,u+shift,z),.024,.031,s.rail,8)
            for q in (-1,1):
                if 0<u+q*1.03<w.length:
                    s.beam(w.p(d,u,h-.913),w.p(d,u+q*1.03,h-.352),.133,.116,self.fir[4],self.post)
            w.box(self.post,d,u,h+1.13,.269,.384,.092,self.fir[2])
            s.solid('Cedar post',w.p(d,u,(g+h)/2),(.354,.463,h-g+.154),w.r)
        for i in range(n):
            a,b = i*step,(i+1)*step
            self.balustrade(w,depth-.105,a+.127,b-.127,h)
            for j in range(5):
                w.box(self.deck,depth*.5,a+step*j/5,h-.303,depth+.169,.108,.204,self.fir[2])
            w.box(s.lights,.181,a+step*.483,h-.556,.191,.276,.233,self.lamp)
            w.box(s.lights,.181,a+step*.483,h-.403,.244,.332,.078,self.iron)
        s.stats['walk_bays'] += n

    def row(self,f,a,b,depth,deck,ridge,count,pin=None):
        s = self.s
        eave = deck+2.764
        walls = f.rectangle(s,a,b,1.696,depth,deck-6.642,eave,self.rough)
        front,end,back,start = walls
        for w in walls:
            w.box(self.post,.033,w.length/2,deck-3.758,.118,w.length,2.092,s.stone)
            w.box(self.post,.065,w.length/2,deck-2.708,.096,w.length,.091,s.tread)
            w.box(self.post,.041,w.length/2,deck-.162,.117,w.length,.113,self.green)
        self.gable(f,a,b,.024,depth+.462,eave,ridge)
        self.gallery(front,count,deck)
        step = front.length/count
        edge = f.edge((a,.494),(b,.494))
        for i in range(count):
            width = min(2.974,step-.522)
            self.projecting(edge,(i+.5)*step,width,eave+.162,eave+1.826)
            for floor in (deck-2.876,deck):
                u = (i+.512)*step
                if i%2:
                    self.window(front,u,floor+.822,min(2.224,step-.651),1.529,3,True,self.green)
                else:
                    u = (i+.259)*step
                    s.door(front,tuple(front.p(0,u,0).xy),floor+.007,1,.133)
                    self.window(front,(i+.688)*step,floor+.777,step*.457,1.579,2,True,self.green)
            for j,z in enumerate((deck-2.279,deck+.644)):
                if i%4==1:
                    self.window(back,step*(i+.5),z+.317,.625,1.092,1,False,self.green)
                else:
                    span = min(2.585 if not j else 2.057,step-.511)
                    self.window(back,step*(i+.5),z,span,1.808 if not j else 1.688,3,True,self.green)
            if i%3==1:
                self.projecting(f.edge((b,depth-.157),(a,depth-.157)),(i+.5)*step,2.531,
                                eave+.331,eave+1.564,2.163)
        for w in (front,back):
            for u in (.171,w.length-.172):
                self.downpipe(w,u,s.ground(*w.p(.118,u,0).xy),eave-.028)
        if pin:
            u = (pin[0]-end.o.x)*end.r[0][1]+(pin[1]-end.o.y)*end.r[1][1]
            s.door(end,pin,s.ground(*pin)+.041,1)
            self.window(end,u,deck+.547,1.719,1.714,2,True,self.green)
        return walls

    def finish(self):
        super().finish()
        self.s.put(self.tall,'Steep gables')
        self.s.put(self.deck,'Gallery floorboards')
        self.s.put(self.post,'Twin posts and braces')
        self.s.put(self.rails,'Timber balustrades')

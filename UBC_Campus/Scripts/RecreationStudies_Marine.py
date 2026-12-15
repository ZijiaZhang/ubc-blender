"""Marine Drive tower corners and projecting brick bays, in Garden metres."""
from RecreationStudies_Fabric import Form, Run
from mathutils import Vector


class Marine:
    def __init__(self,s):
        self.s=s
        self.faces,self.caps,self.frames,self.joints=(Form() for _ in range(4))
        self.brick=[s.basic('Fired buff '+str(i),col,.829) for i,col in enumerate(
            ((.354,.167,.082),(.381,.194,.097),(.316,.138,.067),(.388,.206,.119)))]
        self.clay=s.basic('Ochre precast',(.398,.196,.097),.734)
        self.grey=s.basic('Warm grey precast',(.416,.409,.384),.841)
        self.zinc=s.basic('Zinc reveals',(.096,.104,.118),.43,.51)
        self.joint=s.basic('Recessed mortar',(.218,.172,.139),.876)
        self.timber=s.basic('Glulam',(.375,.194,.086),.791)
        s.stats.update(bay_windows=0,flying_slabs=0)

    def cap(self,w,d,z,thick=.216):
        s=self.s
        w.box(self.caps,d*.44,w.length/2,z-thick/2,d*1.12,w.length+.283,thick,s.stone)
        w.box(self.caps,d-.019,w.length/2,z-.061,.049,w.length+.308,.137,self.zinc)
        w.box(self.caps,d-.043,w.length/2,z+.018,.128,w.length+.311,.027,s.al)

    def ribbon(self,w,a,b,z,h,n,d=.13,k=None,mid=.656):
        # Individual panes leave the mullions solid at glancing angles.
        s=self.s
        frame=k or s.al
        pitch=(b-a)/n
        w.box(self.frames,d-.069,(a+b)/2,z+h/2,.126,b-a+.054,h+.061,s.black)
        for i in range(n):
            u=a+i*pitch
            w.panel(s.glass,u+.02,u+pitch-.02,z+.014,z+h-.014,z+h-.014,d,s.rng.choice(s.daylight))
        s.stats['panes']+=n
        for i in range(n+1):
            w.box(self.frames,d+.023,a+pitch*i,z+h/2,.109,.062,h+.024,frame)
        for x in ((0.,mid,h) if mid else (0.,h)):
            w.box(self.frames,d+.027,(a+b)/2,z+x,.117,b-a,.059,frame)

    def portal(self,w,pin,leaves=1,width=4.3,depth=1.747):
        s=self.s
        u=(w.r.transposed()@(Vector((*pin,0.))-w.o)).y
        z=s.ground(*w.p(.468,u,0.).xy)+.023
        s.door(w,pin,z,leaves,d=.39)
        w.box(self.caps,depth*.5,u,z+2.704,depth,width,.172,s.dark)
        w.box(self.caps,depth*.52,u,z+2.608,depth*.94,width-.062,.035,self.timber)
        for t in (-1,1):
            v=u+t*(width*.5-.23)
            w.box(self.frames,depth-.34,v,z+1.204,.111,.132,2.927,s.dark)
            s.solid('Entry canopy post',w.p(depth-.34,v,z+1.204),(.138,.146,2.927),w.r)
            w.box(s.lights,.843,u+t*.577,z+2.579,.178,.178,.024,s.white)

    def brickwork(self,w,z,h):
        # Course joints near eye level and intermittent flashed courses above.
        s=self.s
        w.box(self.faces,.033,w.length/2,z+h/2,.073,w.length,h,s.rng.choice(self.brick))
        n=round(h/.079)
        for j in range(n):
            if j<9 or j%6==0:
                w.panel(self.joints,0,w.length,z+h*j/n,z+h*j/n+.009,z+h*j/n+.009,.0715,self.joint)
            if j<4:
                count=round(w.length/.23)
                for i in range(1,count):
                    u=(i+j%2*.5)*w.length/count
                    w.panel(self.joints,u,u+.008,z+h*j/n,z+h*(j+1)/n,z+h*(j+1)/n,.072,self.joint)

    def low(self,w,z,top,floors=5,kind='brick',door=False):
        s=self.s
        L=w.length
        h=(top-z)/floors
        if L<.724:
            return
        self.cap(w,.47,top+.063)
        if kind=='return':
            if L>1.627:
                self.ribbon(w,.18,L-.18,top-h+.218,h-.519,max(1,round(L/1.13)),.139,s.dark)
            return
        if kind=='link':
            for j in range(floors):
                self.ribbon(w,.044,L-.044,z+h*j+.16,h-.295,max(1,round(L/1.063)),.153,s.dark)
                w.box(self.frames,.102,L/2,z+j*h,.205,L,.25,self.zinc)
            return
        split=kind=='end'
        p=L/2
        self.brickwork(w,z+.136,(floors-1)*h-.174)
        self.ribbon(w,.105,L-.105,top-h+.188,h-.513,round(L/1.064),.146,s.dark)
        w.box(self.caps,.131,p,top-h,.444,L+.052,.196,s.dark)
        if split:
            self.ribbon(w,p-1.719,p+1.719,z+.158,(floors-1)*h-.189,3,.164,s.dark)
        if door or kind=='arcade':
            self.ribbon(w,.192,L-.192,z+.198,h-.44,round(L/1.079),.138,s.dark)
            for x in (.144,L-.144):
                w.box(self.frames,.144,x,z+h/2,.422,.266,h,s.stain)
        for j in range(1 if (door or kind=='arcade') else 0,floors-1):
            bottom=z+j*h
            for x in (L*.166,L*.834):
                if x>1.115:
                    self.ribbon(w,x-.771,x+.771,bottom+.779,h-1.108,1,.169,s.dark,.526)
                    w.box(self.frames,.161,x,bottom+.736,.292,1.702,.081,self.zinc)
            if split:
                w.box(self.frames,.19,p,bottom,.19,3.409,.327,self.zinc)
                continue
            depth=.551 if 0<j<floors-2 else .168
            if depth>.4:
                s.stats['bay_windows']+=1
                w.box(self.frames,.254,p,bottom+h/2,.46,3.031,h,s.dark)
                w.box(self.frames,.326,p,bottom+.032,.702,3.201,.14,self.zinc)
                for t in (-1,1):
                    w.box(self.frames,.339,p+t*1.492,bottom+h/2,.566,.093,h,self.zinc)
            self.ribbon(w,p-1.438,p+1.438,bottom+.161,h-.352,3,depth,s.dark,.714)

    def high(self,w,z,deck,n,kind,start=0):
        s=self.s
        L=w.length
        h=(deck-z)/n
        if L<.32:
            return
        self.cap(w,1.049 if kind in ('ochre','rib') else .677,deck+.209)
        if kind=='return':
            return
        if kind in ('rib','ochre'):
            base=z+h*start
            w.box(self.faces,.044,L/2,(deck+base)/2,.095,L,deck-base,self.clay)
            for u in (L*.048,L*.931):
                w.box(self.faces,.114,u,(deck+base)/2,.262,.153,deck-base,self.clay)
        for j in range(start,n):
            b=z+j*h
            if j==0:
                self.ribbon(w,.155,L-.155,b+.175,h-.363,max(1,round(L/1.26)),.141,s.dark,1.768)
                continue
            if kind=='corner':
                self.ribbon(w,.069,L-.068,b+.197,h-.416,max(2,round(L/1.106)),.223,s.al,.528)
                w.box(self.caps,.223,L/2,b+.035,.771,L+.248,.173,s.tread)
                w.box(self.caps,.586,L/2,b-.038,.058,L+.279,.048,self.zinc)
                s.stats['flying_slabs']+=1
            elif kind in ('rib','ochre'):
                a,c=(.241,.685) if kind=='ochre' else (.316,.716)
                self.ribbon(w,a*L-1.146,a*L+1.146,b+.413,h-.793,2,.181,s.pearl,.637)
                self.ribbon(w,c*L-1.487,c*L+1.487,b+.131,h-.259,3,.175,s.pearl,.733)
                w.box(self.frames,.118,c*L,b,.187,3.026,.244,s.pearl)
                w.box(self.joints,.095,L/2,b+.029,.017,L,.019,self.joint)
            elif kind=='slit':
                self.ribbon(w,.295,L-.295,b+.133,h-.276,max(1,round(L/1.141)),.144,s.pearl,.836)
                w.box(self.frames,.062,L/2,b,.163,L,.249,s.pearl)
            else:
                count=max(1,round(L/3.55))
                for k in range(count):
                    u=(k+.5)*L/count
                    self.ribbon(w,u-1.15,u+1.15,b+.535,h-.816,2,.132,s.pearl,.625)
                w.box(self.joints,.036,L*.5,b,.082,L,.023,s.stain)

    def head(self,x,y,width,depth,z,top):
        s=self.s
        s.volume([(x-width/2,y-depth/2),(x+width/2,y-depth/2),(x+width/2,y+depth/2),
                  (x-width/2,y+depth/2)],z-.037,top-.139,s.stain,False)
        self.caps.box((x,y,top-.086),(width+.331,depth+.392,.172),s.roof)
        for i in range(3):
            self.caps.box((x+(i-1)*width*.264,y+depth*.731,z+.256),(1.351,1.46,.517),s.al)

    def finish(self):
        s=self.s
        s.put(self.caps,'Slab ends and overhangs')
        s.put(self.faces,'Buff brick and ochre panels')
        s.put(self.joints,'Fired brick joints')
        s.put(self.frames,'Oriel frames')


"""Pacific Residence masonry panels, deep window linings and glazed entries."""
from math import ceil
import bpy
import Garden_Materials as gm
from RecreationStudies_Fabric import Run, Form, scan_table
from RecreationStudies_Estate import Plan


def scans(code):
    data = scan_table(code)
    data[code+' | Chalk brick'] = ('Architecture/concrete_wall_007_base.jpg',[2.344,2.425,2.497])
    data[code+' | Charcoal brick'] = ('Architecture/concrete_wall_008_base.jpg',[.244,.259,.309])
    return data


class Salt:
    def __init__(self,s):
        self.s = s
        self.joints,self.face,self.lining,self.cedar,self.deck = (Form() for _ in range(5))
        self.chalk,self.coal = s.key('Chalk brick'),s.key('Charcoal brick')
        for name in (self.chalk,self.coal):
            path,tint = scans(s.code)[name]
            m = bpy.data.materials[s.tread if name==self.chalk else s.stone].copy()
            m.name = name
            n = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY'
                     and not n.inputs[2].is_linked)
            n.inputs[2].default_value = (*tint,1.)
            m.diffuse_color = (*[x*.21 for x in tint],1)
            gm.materials[name] = m
            gm.meters[name] = 2.287
        self.powder = s.basic('Charcoal enamel',(.018,.023,.029),.311,.366)
        self.lime = s.basic('Limestone mortar',(.264,.281,.286),.937)
        self.slate = s.basic('Dark mortar',(.09,.104,.135),.87)
        self.ash = s.basic('Ash lining',(.573,.586,.609),.357,.292)
        self.ink = s.basic('Pitch lining',(.041,.051,.068),.357,.332)
        self.wood = [s.basic('Fir soffit '+str(i),(.45*t,.247*t,.117*t),.687)
                     for i,t in enumerate((.634,.712,.835,.963,1.128))]
        self.opal = s.basic('Light strip',(.788,.707,.558),.341)
        self.s.stats.update(canted_jambs=0,curtain_modules=0)

    def wall_tile(self,w,a,b,z,h,k):
        if b-a<.0001 or h-z<.0001:
            return
        w.panel(self.face,a,b,z,h,h,0,k)
        # Readable joints at the pavement. Higher courses use the scan alone.
        if z<96.08:
            mortar = self.lime if k==self.chalk else self.slate
            y = ceil(z/.079)*.079
            while y<min(h,96.08):
                end=min(y+.006,h)
                if end>y+.0001:
                    w.panel(self.joints,a,b,y,end,end,.004,mortar)
                x = a+(.116 if round(y/.079)%2 else .231)
                while x+.006<b and y<93.83 and y+.007<h-.002:
                    w.panel(self.joints,x,x+.006,y+.006,min(y+.079,h),min(y+.079,h),.004,mortar)
                    x+=.231
                y+=.079

    def light(self,w,a,b,z,h,reverse=False,wide=False):
        s = self.s
        # The small sash has a divided lower vent and the large sash runs clear.
        u = a+(b-a)*(.282 if not reverse else .718)
        mid = z+.257*(h-z)
        for j,(l,r) in enumerate(((a,u),(u,b))):
            cuts = (z,mid,h) if j==int(reverse) else (z,h)
            for low,high in zip(cuts,cuts[1:]):
                w.panel(s.glass,l+.022,r-.022,low+.023,high-.024,high-.024,-.168,s.rng.choice(s.daylight))
                s.stats['panes'] += 1
            if len(cuts)==3:
                w.box(self.lining,-.132,(l+r)*.5,mid,.079,r-l,.048,self.powder)
        for x in (a,u,b):
            w.box(self.lining,-.133,x,(z+h)*.5,.096,.071,h-z+.033,self.powder)
        for y in (z,h):
            w.box(self.lining,-.136,(a+b)*.5,y,.094,b-a,.063,self.powder)
        if wide:
            w.box(self.lining,-.124,(a+b)*.5,z+.054,.136,b-a,.051,s.al)

    def room(self,w,a,b,low,high,level,index,last):
        s = self.s
        k = self.brick
        # The visual rhythm reverses on alternating levels. Side folds bring
        # the metal lining flush with the brick at its outer margin.
        wide = (level*5+index*3+(index//4))%7 in (0,2,3,5)
        sign = -1 if (level+index)%2 else 1
        u = (a+b)/2+sign*.127
        height = min(1.94,(high-low)*.701)
        x0,x1 = u-.878,u+.878
        z0,z1 = low+.388,low+.388+height
        f0,f1 = x0-(.582 if wide and sign==1 else 0),x1+(.582 if wide and sign==-1 else 0)
        knee = high-.027 if last else z1+(.298 if wide else .034)
        self.wall_tile(w,a,f0,low,high,k)
        self.wall_tile(w,f1,b,low,high,k)
        self.wall_tile(w,f0,f1,low,z0,k)
        self.wall_tile(w,f0,f1,knee,high,k)
        for (i,j) in ((0,1),(1,2),(2,3),(3,0)):
            front = [(f0,z0),(f1,z0),(f1,knee),(f0,knee)]
            back = [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
            points = [w.p(.003,*front[i]),w.p(.003,*front[j]),w.p(-.172,*back[j]),w.p(-.172,*back[i])]
            self.lining.add(points,[(0,1,2,3)],self.paint)
        self.light(w,x0,x1,z0,z1,sign<0,wide)
        w.box(self.lining,-.063,u,z0-.008,.237,1.818,.034,self.powder)
        s.stats['canted_jambs']+=int(wide)

    def elevation(self,w,bays,rows,slits=(),skip=(),first=0):
        s = self.s
        for j in range(bays):
            a,b=w.length*j/bays,w.length*(j+1)/bays
            for i in range(first,rows):
                bottom,top=self.levels[i:i+2]
                if (j,i) in skip:
                    self.wall_tile(w,a,b,bottom,top,self.brick)
                elif j in slits:
                    lo,hi=(a+b)*.5-.793,(a+b)*.5+.793
                    self.wall_tile(w,a,lo,bottom,top,self.brick)
                    self.wall_tile(w,hi,b,bottom,top,self.brick)
                    self.slot(w,lo,hi,bottom,top)
                else:
                    self.room(w,a,b,bottom,top,i,j,i==rows-1)
        for x in (0,w.length):
            w.box(self.face,-.116,x,(self.levels[first]+self.levels[-1])/2,
                  .246,.086,self.levels[-1]-self.levels[first],self.brick)

    def slot(self,w,a,b,lo,hi):
        s = self.s
        w.panel(s.glass,a,b,lo,hi,hi,-.021,s.daylight[1])
        s.stats['panes']+=1
        for x in (a,b):
            w.box(self.lining,-.086,x,(lo+hi)/2,.205,.044,hi-lo,self.powder)
        w.box(self.lining,-.046,(a+b)/2,lo+.017,.157,b-a,.057,self.powder)

    def end(self,w,pattern):
        s = self.s
        for i,(base,high) in enumerate(zip(self.levels,self.levels[1:])):
            if pattern=='slot':
                a,b = w.length*.5-.746,w.length*.5+.746
                self.wall_tile(w,0,a,base,high,self.brick)
                self.wall_tile(w,b,w.length,base,high,self.brick)
                self.slot(w,a,b,base,high)
            elif pattern=='blank':
                self.wall_tile(w,0,w.length,base,high,self.brick)
            elif pattern=='offset':
                a = w.length*(.372 if i%4 in (0,3) else .531)
                self.wall_tile(w,0,a-.516,base,high,self.brick)
                self.wall_tile(w,a+1.804,w.length,base,high,self.brick)
                w.box(self.face,-.088,a+.644,(base+high)*.5,.172,2.319,high-base,self.paint)
                self.slot(w,a,a+1.327,base+.381,high-.437)
            else:
                a,b=2.315,w.length-2.316
                self.wall_tile(w,0,a,base,high,self.brick)
                self.wall_tile(w,b,w.length,base,high,self.brick)
                for j in range(3):
                    self.room(w,a+j*(b-a)/3,a+(j+1)*(b-a)/3,base,high,i,j,i+2==len(self.levels))

    def block(self,pts,pale,z,rows,deck,peak,plant):
        s = self.s
        self.brick = self.chalk if pale else self.coal
        self.paint = self.ash if pale else self.ink
        self.levels=[z+(deck-z-.388)*i/rows for i in range(rows)]+[deck]
        self.p = p = Plan(pts[0],pts[1])
        self.length = u = p.w.length
        self.depth = v = Run(pts[1],pts[2]).length
        edge = [Run(a,b) for a,b in zip(pts,pts[1:]+pts[:1])]
        # Quiet backing surface behind all of the inset thermal frames.
        centre = tuple(sum(a)/4 for a in zip(*pts))
        back = [(x+(centre[0]-x)*.039,y+(centre[1]-y)*.039) for x,y in pts]
        s.volume(back,z+.004,deck-.094,s.black,False)
        s.volume(pts,z-.269,z+.01,self.brick,False)
        s.volume(pts,deck-.077,deck+.024,self.brick,False)
        for w in edge:
            w.box(self.deck,-.031,w.length*.5,deck+.048,.249,w.length+.112,.066,s.al)
        # Penthouse offset follows each individual B1–B5 roof plan.
        a,b,c,d=plant
        plantwalls = p.rectangle(s,a,b,c,d,deck,peak-.084,s.stone,False)
        for j,w in enumerate(plantwalls):
            n = max(1,round(w.length/.693))
            for i in range(n):
                w.box(self.deck,.055,w.length*(i+.5)/n,(peak+deck)/2,.138,w.length/n-.022,
                      peak-deck-.104,s.pearl if i%6 else s.al)
            w.box(self.deck,.058,w.length/2,peak-.052,.315,w.length+.139,.104,s.al)
            if j in (0,2) and w.length>5.311:
                for i in range(10):
                    w.box(self.deck,.137,2.127,deck+.756+i*.083,.115,2.712,.053,s.rail)
        for j in range(4):
            x=u*(j+.5)/4
            p.box(self.deck,x,v*.852,deck+.184,.503,.592,.335,s.stone)
            p.box(self.deck,x,v*.852,deck+.387,.659,.652,.089,s.al)
        return edge

    def shop(self,w,low,high,pins=(),grilles=False):
        s = self.s
        slots=[]
        for pin,n in pins:
            u=(pin[0]-w.o.x)*w.r[0][1]+(pin[1]-w.o.y)*w.r[1][1]
            slots.append((u-n*.495-.083,u+n*.495+.083))
            z=s.ground(*pin)+.033
            s.door(w,pin,z,n,.076)
            if high>z+2.487:
                s.window(w,*slots[-1],z+2.397,high,1,(),.073,self.powder,False)
        a = .035
        for b,end in sorted(slots)+[(w.length-.035,w.length)]:
            if b-a>.177:
                count=max(1,round((b-a)/1.472))
                s.window(w,a,b,low,high,count,(high-.692,),.068,self.powder,False)
                if grilles:
                    for j in range(1,count,5):
                        for m in range(6):
                            w.box(self.lining,.131,a+(b-a)*(j+.5)/count,high-.606+m*.101,
                                  .087,(b-a)/count-.078,.057,s.dark)
                s.stats['curtain_modules']+=count
            a=end

    def soffit(self,p,a,b,c,d,z):
        n=max(1,round((b-a)/.182))
        for i in range(n):
            x=a+(i+.5)*(b-a)/n
            p.box(self.cedar,x,(c+d)/2,z,(b-a)/n-.006,d-c,.072,self.s.rng.choice(self.wood))
            if i%8==3:
                p.box(self.cedar,x,(c+d)/2,z-.041,.139,(d-c)*.665,.045,self.powder)
                p.box(self.cedar,x,(c+d)/2,z-.067,.041,(d-c)*.63,.018,self.opal)

    def column(self,x,y,top):
        p=self.p
        z=self.s.ground(*p.xy(x,y))
        self.deck.stem(p.p(x,y,z-.252),p.p(x,y,top),.287,.287,self.s.stone,18)
        self.s.solid('Concrete column',p.p(x,y,(z+top)/2),(.529,.529,top-z+.057),p.w.r)

    def finish(self):
        s=self.s
        s.put(self.joints,'Running bond joints')
        s.put(self.face,'Masonry piers and spandrels')
        s.put(self.lining,'Canted metal reveals')
        s.put(self.cedar,'Cedar soffits')
        s.put(self.deck,'Plant screens and columns')


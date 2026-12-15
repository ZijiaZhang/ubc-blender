"""Shared Iona Drive stone coursing, balcony glass and timber soffits."""
from math import ceil
from RecreationStudies_Fabric import Form, Run
from RecreationStudies_Estate import Plan


class Flats:
    def __init__(self,s):
        self.s=s
        self.joints,self.guards,self.lumber,self.ems,self.details=(Form() for _ in range(5))
        self.oak=[s.basic('Western cedar '+str(i),(.341*t,.129*t,.042*t),.69)
                  for i,t in enumerate((.713,.867,.957,1.023,1.157))]
        self.rocks=[s.basic('Granite '+str(i),(.35*t,.349*t,.341*t),.869)
                    for i,t in enumerate((.721,.852,.971,1.014,1.096,1.235))]
        self.sand=s.basic('Sand stucco',(.568,.49,.384),.828)
        self.clay=s.basic('Light render',(.622,.617,.569),.834)
        self.paint=s.basic('Steel paint',(.063,.068,.064),.338,.417)
        self.tint=s.basic('Smoke glass',(.102,.139,.147),.193,.472)
        self.joint=s.basic('Sealant',(.158,.154,.143),.694)
        self.ice=s.basic('Light green spandrel',(.153,.236,.231),.321,.223)
        self.light=s.basic('Downlight',(.751,.655,.535),.267)
        self.frame=s.pearl
        s.stats.update(granite_blocks=0,terraces=0)

    def stone(self,w,z0,z1,d=.071):
        s=self.s
        n=ceil((z1-z0)/.351)
        for i in range(n):
            a=z0+i*(z1-z0)/n+.008
            b=z0+(i+1)*(z1-z0)/n-.008
            m=max(1,round(w.length/s.rng.uniform(.502,.691)))
            cuts=[0]+[(j+s.rng.uniform(-.245,.245))*w.length/m for j in range(1,m)]+[w.length]
            for x,y in zip(cuts,cuts[1:]):
                r=s.rng.uniform(.012,.024)
                outline=[(x+r,a),(y-r,a),(y-.008,a+r),(y-.009,b-r),(y-r,b),(x+r,b),(x+.008,b-r),(x+.007,a+r)]
                v=[w.p(d+s.rng.uniform(-.007,.007),u,z) for u,z in outline]
                v.append(w.p(d+s.rng.uniform(.012,.042),(x+y)/2,(a+b)/2))
                self.joints.add(v,[(j,(j+1)%8,8) for j in range(8)],s.rng.choice(self.rocks))
                s.stats['granite_blocks']+=1
        w.box(self.details,d-.021,w.length/2,z1,.218,w.length+.126,.082,s.stone)

    def bay(self,w,a,b,z,h,n=3,tall=False,d=.17):
        s=self.s
        s.window(w,a,b,z,h,n,(z+.671,) if tall else (),d,self.frame,False)
        if tall:
            w.box(self.details,d+.028,(a+b)/2,z+.293,.053,b-a-.063,.508,self.ice)
        else:
            x=a+(b-a)*.294
            w.box(self.details,d+.034,x,(z+h)*.5,.094,.052,h-z,self.frame)
            w.box(self.details,d+.034,(a+x)/2,z+.518,.094,x-a,.036,self.frame)
        w.box(self.details,d+.014,(a+b)/2,z-.061,.213,b-a+.115,.073,self.frame)

    def floor(self,w,n,z,h,sill=.716,space=.633,tall=False,omit=()):
        pitch=w.length/n
        for j in range(n):
            if j in omit:
                continue
            left=j*pitch+space*.5
            right=(j+1)*pitch-space*.5
            self.bay(w,left,right,z+sill,z+h-.233,max(2,round((right-left)/1.126)),tall)

    def edge(self,w,d,a,b,z,glass=False):
        if b-a<.096:
            return
        n=ceil((b-a)/1.491)
        for i in range(n+1):
            x=a+(b-a)*i/n
            w.box(self.guards,d,x,z+.544,.041,.044,1.074,self.frame)
            if i<n and glass:
                w.box(self.guards,d,x+.5*(b-a)/n,z+.598,.027,(b-a)/n-.061,.868,self.tint)
        for h in ((.127,1.097) if glass else (.128,.377,.651,.872,1.086)):
            w.box(self.guards,d,(a+b)/2,z+h,.069 if h>1 else .032,b-a,.055 if h>1 else .032,self.frame)

    def balcony(self,w,a,b,z,depth=1.748,glass=False,col=False):
        s=self.s
        w.box(self.guards,depth/2-.021,(a+b)*.5,z-.101,depth+.042,b-a,.193,s.tread)
        w.box(self.guards,depth-.024,(a+b)*.5,z-.056,.088,b-a,.119,self.frame)
        self.edge(w,depth-.093,a+.101,b-.101,z,glass)
        for x in (a+.097,b-.097):
            g=Run(tuple(w.p(.065,x,0).xy),tuple(w.p(depth-.097,x,0).xy))
            self.edge(g,0,.014,g.length,z,glass)
        w.box(s.lights,.707,a+.846,z-.207,.204,.204,.037,self.paint)
        w.box(s.lights,.707,a+.846,z-.228,.161,.163,.021,self.light)
        if col:
            s.solid('Balcony',w.p(depth/2,(a+b)/2,z-.098),(depth,b-a,.196),w.r)
            s.solid('Balcony guard',w.p(depth-.09,(a+b)/2,z+.537),(.102,b-a,1.093),w.r)
        s.stats['terraces']+=1

    def awning(self,w,a,b,depth,z,k=None):
        s=self.s
        w.box(self.lumber,depth*.5,(a+b)*.5,z,depth,b-a,.288,k or s.al)
        n=max(1,round((b-a)/.126))
        for i in range(n):
            x=a+(i+.5)*(b-a)/n
            w.box(self.lumber,depth*.492,x,z-.171,depth-.179,(b-a)/n-.007,.061,s.rng.choice(self.oak))
        for i in range(max(2,round((b-a)/2.252))):
            x=a+(i+.5)*(b-a)/max(2,round((b-a)/2.252))
            w.box(self.lumber,depth*.42,x,z-.205,depth*.478,.151,.054,self.paint)
            w.box(self.lumber,depth*.42,x,z-.239,depth*.394,.113,.025,self.light)

    def marker(self,w,u,d,z,width,words,address):
        s=self.s
        w.box(self.details,d,u,z+.495,.424,width,1.241,s.stone)
        w.box(self.details,d,u,z+1.142,.497,width+.137,.103,s.tread)
        w.box(self.details,d+.228,u,z+.617,.116,width-.148,.788,s.roof)
        s.sign(w,u,z+.744,d+.299,width*.814,words,self.paint)
        s.sign(w,u,z+.442,d+.307,min(width*.751,2.32),address,self.paint)
        s.solid('Residence marker',w.p(d,u,z+.522),(.532,width+.076,1.267),w.r)

    def finish(self):
        s=self.s
        s.put(self.joints,'Split granite')
        s.put(self.details,'Spandrels and trims')
        s.put(self.guards,'Private terrace slabs and rails')
        s.put(self.lumber,'Cedar soffits and canopies')
        s.put(self.ems,'Rooftop screens')

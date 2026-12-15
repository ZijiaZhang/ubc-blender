"""Housing details. Geographic frames, materials and window cadence follow Boulevard."""
from UniversityStudies_Focal import Boulevard,SCANS


class House(Boulevard):
    def __init__(self,scene,title,groupname,tag,uid,source):
        from Maquette import Form
        super().__init__(scene,title,groupname,tag,uid,(0.,0.),(1.,0.))
        self.col['sources']=source
        self.roof,self.wall,self.trim,self.glass,self.rail,self.plant,self.path,self.decor=(
            Form() for _ in range(8))
        self.lights=(self.trim,self.glass)
        self.ivy=[self.paint('Laurel '+str(k),t,.738,0.) for k,t in enumerate(
            ((.038,.107,.012),(.074,.149,.021),(.042,.084,.017)))]
        self.shingle=self.paint('Roof shingle',(.071,.067,.062),.799,.016)

    def complete(self):
        for title,f in (('Ridges and folds',self.roof),('Cladding',self.wall),
                        ('Architectural trim',self.trim),('Window assembly',self.glass),
                        ('Guard panels',self.rail),('Entry greens',self.plant),
                        ('Approach joints',self.path),('Entry details',self.decor)):
            if f.v:self.put(title,f)
        return self.finish()

    def volume(self,label,block,bottom,eave,wall,rise=0.):
        from Maquette import Form
        rings,verts,faces=block
        if len(rings)==1:
            self.shell(label,rings[0],bottom,eave,wall,self.finishes[4],self.finishes[5])
        else:
            # The UBC courtyard stays empty. Offset eave triangles preserve
            # the inner ring, including its curved corner bays.
            f=Form()
            for ring in rings:
                n=len(ring)
                f.add([(x,y,z) for z in (bottom,eave) for x,y in ring],
                      [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],wall)
            f.add([(x,y,eave) for x,y,h in verts],faces,self.finishes[4])
            self.put(label,f,True)
        if rise:
            self.roof.add([(x,y,eave+rise*h+.011) for x,y,h in verts],faces,self.shingle)

    def fronts(self,block):
        for r,ring in enumerate(block[0]):
            for j,a in enumerate(ring):
                b=ring[(j+1)%len(ring)]
                L,P,B,R=self.edge(a,b)
                if L>.015:yield r,j,L,P,B,R

    def courses(self,P,L,d,lo,hi,count,depth,mat):
        for k in range(count):
            z=lo+(hi-lo)*(k+.5)/count
            self.wall.add([P(x,d,z+h) for x,h in ((0.,0.),(L,0.),(L,depth),(0.,depth))],
                          [(0,1,2,3)],mat)

    def terrace(self,B,c,w,z,d,mat,deck,gauge=.145):
        B(self.wall,c,d*.5,z-.11,w,d,.22,deck)
        B(self.trim,c,d,z-.112,w+.066,.086,.234,mat)
        for rise in (.122,1.057):
            B(self.trim,c,d,z+rise,w,.074,.061,mat)
            for side in (-1.,1.):
                B(self.trim,c+side*w*.5,d*.5,z+rise,.063,d,.057,mat)
        n=max(1,round(w/gauge))
        for i in range(n+1):
            B(self.trim,c+w*(i/n-.5),d,z+.561,.027,.029,.977,mat)
        for side in (-1.,1.):
            for i in range(1,max(2,round(d/.18))):
                B(self.trim,c+side*w*.5,d*i/max(2,round(d/.18)),z+.561,.03,.03,.988,mat)
        self.stats['balconies']+=1

    def doors(self,P,B,c,w,frame,z=None,n=2):
        if z is None:z=self.grade(*P(c,.274,0.).xy)+.025
        self.window(self.lights,B,c,.163,w,z+.046,z+2.561,n,frame,z+2.208)
        for d in (-1.,1.):
            B(self.decor,c+d*.099,.248,z+1.15,.036,.041,.572,self.al)
            B(self.trim,c+d*(w*.5+.12),.143,z+1.298,.132,.328,2.646,frame)
        B(self.decor,c,.219,z,w+.308,.422,.046,self.finishes[5])
        self.stats['shop_doors']+=min(2,n)
        return z

    def hedge(self,P,B,R,u,v,d,w,h,base=0.):
        count=max(2,round((v-u)/.255))
        for j in range(count):
            c=u+(j+.5)*(v-u)/count
            z=self.grade(*P(c,d,0.).xy)
            if base:B(self.decor,c,d,z+base*.5-.087,(v-u)/count,w+.069,base+.176,self.finishes[5])
            self.plant.crown(P(c,d,z+base+h*.432),(.351,w*.58,h*self.rng.uniform(.56,.656)),
                             self.rng.choice(self.ivy),self.rng,1)

    def gable(self,P,c,d,span,z,rise,mat,trim,depth=2.54):
        self.wall.add([P(c-span,d,z),P(c+span,d,z),P(c,d,z+rise)],[(0,1,2)],mat)
        for direction in (-1.,1.):
            points=[P(c,d+.231,z+rise),P(c+span*direction,d+.231,z),
                    P(c+span*direction,-depth,z),P(c,-depth,z+rise)]
            self.roof.add(points,[(0,1,2,3) if direction==1 else (3,2,1,0)],self.shingle)
            self.trim.stem(points[0],points[1],.116,.116,trim,5)
            self.trim.stem(points[1],points[2],.079,.079,trim,5)

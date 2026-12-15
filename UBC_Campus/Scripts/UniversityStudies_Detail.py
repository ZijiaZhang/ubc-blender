"""Additive exterior metalwork and fixture helpers. Geometry is in Garden metres."""
from UniversityStudies_Focal import Boulevard,SCANS


class Detail(Boulevard):
    def __init__(self,scene,title,groupname,tag,uid,source):
        import bpy
        import Garden_Materials as gm
        from Maquette import Form
        super().__init__(scene,title,groupname,tag,uid,(0.,0.),(1.,0.))
        self.col['sources']=source
        self.trim,self.glass,self.wall,self.lenses,self.lantern,self.accents,self.plants=(
            Form() for _ in range(7))
        self.black=self.paint('Gasket',(.019,.021,.024),.462,.188)
        self.amber=self.paint('Safety yellow',(.804,.459,.027),.511,.103)
        self.leaf=[self.paint('Foliage '+str(i),t,.753,0.) for i,t in enumerate(
            ((.039,.097,.023),(.071,.17,.014),(.043,.126,.038),(.131,.212,.061)))]
        self.sconce=title+'_Sconce'
        self.globe=title+'_Globe'
        for key,name in ((self.sconce,'IBLC | Sconce'),(self.globe,'Southern | Opal globe')):
            gm.materials[key]=bpy.data.materials[name]
            gm.meters[key]=1.
        self.stats.update(sconces=0,downlights=0,drains=0,bolts=0)
        self.lights=self.trim,self.glass

    def complete(self):
        for name,f in (('Edge metalwork',self.trim),('Exterior glazing',self.glass),
                       ('Cladding and paving',self.wall),('Canopy diffusers',self.lenses),
                       ('Entry rails and lanterns',self.lantern),('Hardware',self.accents),
                       ('Edge planting',self.plants)):
            if f.v:self.put(name,f)
        return self.finish()

    def down(self,P,c,d,z,radius=.089,small=True):
        self.trim.stem(P(c,d,z-.018),P(c,d,z+.023),radius+.017,radius+.017,self.black,16)
        self.trim.stem(P(c,d,z-.027),P(c,d,z-.015),radius+.007,radius+.019,self.al,16)
        f,key=(self.lantern,self.sconce) if small else (self.lenses,self.globe)
        f.stem(P(c,d,z-.033),P(c,d,z-.025),radius,radius,key,16)
        self.stats['sconces' if small else 'downlights']+=1

    def lamp(self,P,B,c,d,z):
        B(self.trim,c,d,z,.223,.174,.479,self.black)
        B(self.lantern,c,d+.096,z,.164,.066,.331,self.sconce)
        for side in (-1.,1.):B(self.trim,c,d+.104,z+side*.179,.224,.144,.029,self.zinc)
        self.stats['sconces']+=1

    def bolt(self,P,c,d,z,r=.016):
        self.accents.stem(P(c,d,z),P(c,d+.007,z),r*1.512,r*1.512,self.al,12)
        self.accents.stem(P(c,d+.007,z),P(c,d+.021,z),r,r,self.zinc,6)
        self.stats['bolts']+=1

    def bollard(self,P,c,d,g,colour):
        self.accents.stem(P(c,d,g-.123),P(c,d,g+1.013),.074,.073,colour,16)
        self.accents.stem(P(c,d,g+.997),P(c,d,g+1.033),.076,.067,self.zinc,16)
        self.accents.stem(P(c,d,g+.689),P(c,d,g+.786),.076,.076,self.finishes[1],16)
        self.accents.stem(P(c,d,g-.044),P(c,d,g+.029),.14,.14,self.dark,16)
        self.proxy('Bollard',P(c,d,g+.506),(.141,.141,1.04))

    def channel(self,P,B,u,v,d,z):
        # Shallow transverse slotted cover. The top surface supplies
        # the datum z. No additional height collision on a path.
        c=(u+v)*.5
        B(self.trim,c,d,z+.005,v-u,.131,.009,self.black)
        for side in (-1.,1.):B(self.trim,c,d+side*.061,z+.012,v-u,.009,.011,self.zinc)
        n=max(1,round((v-u)/.053))
        for i in range(n):
            B(self.trim,u+(i+.5)*(v-u)/n,d,z+.011,.023,.119,.008,self.zinc)
        self.stats['drains']+=1

    def pullplate(self,P,B,u,d,z,w):
        B(self.accents,u,d,z+.148,w-.122,.019,.132,self.zinc)
        for side in (-1.,1.):
            self.bolt(P,u+side*(w*.5-.091),d+.01,z+.152,.008)
        B(self.accents,u,d,z+2.154,w-.124,.017,.019,self.al)
        B(self.accents,u,d+.017,z+1.359,w-.103,.016,.028,self.finishes[0])

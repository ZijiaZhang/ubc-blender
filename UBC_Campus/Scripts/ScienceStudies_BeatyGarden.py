"""Beaty Biodiversity courtyard, west meadow and north seating.

OSPlantingBed 2184, 2200, 11953, south edge of 3318. The VWF10064
watercourse and campus tree survey belong to separate collections.
"""
from math import cos,sin,tau
import numpy as np
from mathutils import Vector
from Maquette import Form
from Mall_Beaty import SCANS
from Mall_North import _mesh
from ScienceStudies_Biomedical import Exterior

UID='VBL10086'
MODULE='BeatyGardenMall'
VIEWS=('BeatyRoof','BeatyCourt')
IRIS=((.071,.141,.033),(.133,.185,.048),(.087,.138,.042),(.234,.211,.077))
LEAF=((.031,.084,.027),(.039,.129,.041),(.087,.149,.038),(.116,.183,.066))
REED=((.277,.214,.063),(.321,.251,.083),(.153,.189,.046),(.371,.295,.109))
FLOWER=((.526,.135,.201),(.182,.182,.551),(.684,.636,.573),(.374,.183,.488))
UP=Vector((0.,0.,1.))


class Planting:
    """Build small local strips with shared summer foliage vertex colours."""
    def __init__(self,e):
        self.e=e
        self.r=e.rng
        self.v=[]
        self.faces=[]
        self.tint=[]

    def leaf(self,root,along,wide,rise,tone):
        mid=root+along*.49+UP*rise
        n=len(self.v)
        self.v.extend((root,mid-wide,root+along,mid+wide))
        self.faces.extend(((n,n+1,n+2),(n,n+2,n+3)))
        v=np.asarray(tone)*self.r.uniform(.78,1.206)
        self.tint.extend((v*.385,v*.83,v*1.18,v))

    def tuft(self,x,y,z,h,tones=IRIS,count=11,reed=False):
        p=Vector((x,y,z))
        for j in range(count):
            angle=self.r.uniform(0,tau)
            d=Vector((cos(angle),sin(angle),0.))
            across=Vector((-d.y,d.x,0.))
            base=p+d*h*self.r.uniform(.01,.098)
            outward=h*self.r.uniform(.101,.353 if reed else .679)
            up=h*self.r.uniform(.47,1.01)
            tip=d*outward+UP*up
            col=self.r.choice(tones)
            self.leaf(base,tip,across*h*self.r.uniform(.018,.057),h*.17,col)
            if reed and j%4==0:
                self.leaf(base+tip,UP*h*.27+d*.065,across*.024,.009,(.515,.381,.119))

    def bloom(self,x,y,z,h):
        p=Vector((x,y,z))
        d=Vector((self.r.uniform(-.08,.08),self.r.uniform(-.08,.08),h))
        self.leaf(p,d,Vector((.004,.002,0)),.011,LEAF[1])
        tone=self.r.choice(FLOWER)
        for i in range(5):
            a=tau*i/5
            self.leaf(p+d,Vector((.037*cos(a),.037*sin(a),.008)),
                      Vector((-.016*sin(a),.016*cos(a),.003)),.008,tone)

    def bush(self,wood,x,y,z,h,k):
        p=Vector((x,y,z))
        for j in range(5):
            a=self.r.uniform(0,tau)
            tip=p+Vector((cos(a)*.322,sin(a)*.322,self.r.uniform(.587,1.021)))*h
            wood.stem(p,tip,.015*h,.005*h,k,5)
            for i in range(9):
                a+=2.4
                d=Vector((cos(a),sin(a),self.r.uniform(-.152,.69)))
                across=Vector((-d.y,d.x,.05))
                self.leaf(p.lerp(tip,.292+i*.086),d*self.r.uniform(.14,.313),
                          across*self.r.uniform(.043,.089),.045,self.r.choice(LEAF))

    def finish(self,name,source):
        o=_mesh(self.e.col,self.e.frame,name,np.asarray(self.v),np.asarray(self.faces,'i'),
                'Wells | Summer foliage',{'Patina':np.asarray(self.tint)})
        o.name=o.data.name=self.e.label(name)
        o['ground_source']=source
        return len(self.faces)


def build(scene):
    e=Exterior(scene,'BETY',UID,'459 | Main Mall · Beaty meadow and courtyard',MODULE)
    e.code='BBMG'
    e.col['sources']='UBC Biodiversity Research Centre courtyard map, PFS Studio and Patkau photographs'
    stone=e.use('Beaty | Board finish',3.155)
    walk=e.use('Garden | Coping',3.4)
    grey=e.use('Beaty | Runoff',2.822)
    cedar=e.use('Beaty | Sun grey cedar',2.5)
    bark=e.use('Garden | Cedar',1.3)
    soil=e.use('Garden | Earth',.84)
    iron=e.use('Garden | Slate')
    silver=e.use('Garden | Aluminium')
    rope=e.paint('Hemp',(.334,.246,.124),.9,.015)
    path,bench,frame=Form(),Form(),Form()
    g=e.ground
    r=e.rng
    # UBC route 6420 bends around the east of the meadow and returns
    # to the museum. Preserve the mapped grade under the concrete joints.
    tones=(walk,stone,walk)
    left,right=-26.537,14.613
    dx=(right-left)/15
    for i in range(15):
        x=left+i*dx
        e.paving(path,x+.079,x+dx-.079,-476.428,-471.912,2,4,tones)
        e.paving(path,x-.058,x+.058,-476.427,-471.931,1,4,(soil,))
    e.paving(path,-35.354,-26.624,-497.315,-471.82,6,17,tones)
    e.paving(path,14.68,15.821,-494.194,-474.454,1,17,tones)
    e.paving(path,-26.602,14.658,-497.462,-495.12,30,2,tones)
    e.paving(path,14.682,23.515,-499.84,-494.263,7,4,tones)
    e.paving(path,14.683,23.45,-474.377,-471.947,7,2,tones)
    e.asset('Perimeter · concrete units and green joints',path)

    # Long slatted benches face the meadow. Each section follows grade
    # individually to avoid floating feet on the stepped north frontage.
    north=Planting(e)
    for i in range(8):
        x=-27.43+(i+.5)*5.907
        y=-471.492
        z=g(x,y)
        for t in range(12):
            bench.box((x,y+(t-5.5)*.058,z+.419),(5.741,.048,.104),cedar)
        for a in (-2.54,-.79,.79,2.54):
            low=g(x+a,y)-.148
            frame.box((x+a,y,(low+z+.332)/2),(.228,.562,z+.332-low),grey)
            frame.box((x+a,y,z+.35),(.156,.66,.053),iron)
            for t in (-5.5,5.5):
                bench.stem((x+a,y+t*.058,z+.464),(x+a,y+t*.058,z+.474),.006,.006,silver,7)
        e.collider('Seat '+str(i+1),(x,y,z+.267),(5.742,.682,.408))
        for j in range(91):
            xx=x+r.uniform(-2.918,2.918)
            yy=r.uniform(-471.006,-469.759)
            north.tuft(xx,yy,g(xx,yy),r.uniform(.797,1.28),REED,10,True)
    for i in range(15):
        for j in range(21):
            x=left+dx*i+r.uniform(-.048,.048)
            y=-476.389+j*.21
            north.tuft(x,y,g(x,y)+.011,r.uniform(.051,.131),IRIS,5)
    leaves=north.finish('Feather reed grass and paving joints','Landscape 3318 south and route 6420')
    e.asset('Northern plinths and rails',frame,.004)
    e.asset('Weathered cedar seating',bench,.003)

    meadow=Planting(e)
    # Keep the large east portion mown. Clumps are concentrated in a
    # taller roped rectangle on the west edge of the green roof.
    for i in range(1390):
        x=r.uniform(-25.65,-15.4)
        y=r.uniform(-494.08,-477.41)
        h=r.uniform(.197,.514)*(.943+.19*sin(.7*x+1.29*y))
        z=g(x,y)
        meadow.tuft(x,y,z,h,REED if sin(x*.79+y*.283)>.23 else IRIS,9)
        if i%6==0:meadow.bloom(x,y,z,h*1.18)
    for i in range(413):
        x=r.uniform(-15.129,14.468)
        y=r.uniform(-494.885,-476.669)
        meadow.tuft(x,y,g(x,y),r.uniform(.058,.133),IRIS,5)
    leaves+=meadow.finish('Camas, clover and summer meadow','Landscape 2184')
    posts=Form()
    for a,b,n in (((-25.78,-494.26),(-15.255,-494.26),4),
                  ((-15.255,-494.26),(-15.255,-477.28),6),
                  ((-15.255,-477.28),(-25.78,-477.28),4),
                  ((-25.78,-477.28),(-25.78,-494.26),6)):
        previous=None
        for i in range(n+1):
            x=a[0]+(b[0]-a[0])*i/n
            y=a[1]+(b[1]-a[1])*i/n
            z=g(x,y)
            if i<n:posts.box((x,y,z+.282),(.057,.057,.655),cedar)
            top=Vector((x,y,z+.55))
            if previous is not None:
                start=previous
                for j in range(1,9):
                    end=previous.lerp(top,j/8)-UP*(.153*sin(j*tau/16))
                    posts.stem(start,end,.009,.009,rope,6)
                    start=end
            previous=top
    e.asset('Mowing boundary · temporary rope',posts)
    # East forest island has a bowed walk on the Centre courtyard map.
    # The winding path is flush with the underlying crown in the terrain.
    gardens=Planting(e)
    branches,signs,gravel=Form(),Form(),Form()
    def center(y):
        t=(y+494.166)/19.69
        return 16.819+3.215*sin(t*tau/2)+1.219*t
    for i in range(40):
        y1=-494.166+i*19.69/40
        y2=y1+19.69/40
        q=[]
        for y,o in ((y1,-.746),(y1,.746),(y2,.746),(y2,-.746)):
            x=center(y)+o
            q.append((x,y,g(x,y)+.031))
        gravel.add(q,[(0,1,2),(0,2,3)],walk)
    for i in range(277):
        south=i<111
        x=r.uniform(-20.691,14.433) if south else r.uniform(16.073,23.207)
        y=r.uniform(-499.474,-497.844) if south else r.uniform(-493.865,-474.706)
        if not south and abs(x-center(y))<1.065:continue
        z=g(x,y)
        h=r.uniform(.481,1.421 if south else 1.721)
        gardens.bush(branches,x,y,z,h,bark)
        for j in range(4):
            xx,yy=x+r.uniform(-.391,.391),y+r.uniform(-.279,.279)
            gardens.tuft(xx,yy,g(xx,yy),r.uniform(.237,.52),LEAF,8)
            if j==1:gardens.bloom(xx,yy,g(xx,yy),.484)
    for x,y in ((-17.7,-497.703),(-4.772,-497.721),(6.62,-497.662),
                (16.156,-480.4),(16.205,-486.8)):
        z=g(x,y)
        signs.stem((x,y,z-.022),(x,y,z+.472),.011,.011,silver,7)
        signs.box((x,y,z+.502),(.216,.018,.134),iron)
        for i in range(3):
            signs.box((x-.019,y+.011,z+.541-i*.032),(.132-i*.02,.004,.007),stone)
    e.asset('East · curving fine aggregate path',gravel)
    e.asset('Forest edge · stems',branches)
    e.asset('Botanical labels',signs)
    leaves+=gardens.finish('Salal and woodland planting','Landscape 2200 and 11953')

    picnic=Form()
    for i,x in enumerate((16.631,20.852)):
        y=-496.702
        z=g(x,y)
        for j in range(6):
            picnic.box((x,y+(j-2.5)*.129,z+.756),(2.294,.119,.051),cedar)
        for sign in (-1,1):
            for j in (-1,1):
                picnic.box((x,y+sign*.781+j*.081,z+.442),(2.266,.147,.053),cedar)
            t=x+sign*.826
            picnic.box((t,y,z+.385),(.088,1.837,.071),iron)
            for j in (-1,1):
                picnic.stem((t,y+j*.694,g(t,y+j*.694)-.052),(t,y+j*.208,z+.699),
                            .041,.041,iron,9)
            picnic.box((t,y,z+.696),(.091,.786,.068),iron)
        e.collider('Picnic table '+str(i+1),(x,y,z+.266),(2.268,1.867,.461))
        e.collider('Tabletop '+str(i+1),(x,y,z+.66),(2.293,.774,.241))
    e.asset('Southeast picnic tables',picnic,.005)
    return e.finish([('BeatyRoof',-28.407,-489.571,(-14.342,-475.62,94.08),22.2),
                     ('BeatyCourt',12.391,-474.286,(-10.711,-474.788,94.344),23.4)],
                    plant_triangles=leaves,seats=8,picnic_tables=2)

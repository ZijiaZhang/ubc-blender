"""War Memorial Gymnasium. Stair glass, fascia joints and landing details."""
from math import sin
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Form, Run, scan_table
from RecreationStudies_Lamps import Lamps


MODULE='MemorialArrivalMall'
VIEWS=('MemorialCanopy','MemorialEave')
SCANS=scan_table('Memorial return')


def memorial_glass(s):
    # Thin and slightly irregular highlights in the two deep returns,
    # between the original vertical separators at the stairwell.
    f=Form()
    shades=[s.basic('Cast glass '+str(i),(.164*v,.246*v,.269*v),.253,.264)
            for i,v in enumerate((.612,.838,1.138,1.321))]
    for w in (Run((312.773,-268.908),(315.748,-268.908)),
              Run((315.748,-256.996),(312.749,-256.996))):
        for i in range(23):
            for k in (1,2):
                a=.21+i*.111+k*.036
                line=[]
                for j in range(25):
                    u=a+.003*sin(.917*j+i*1.792)
                    line.extend((w.p(.153,u-.004,92.395+j*.364),w.p(.157,u+.007,92.395+j*.364)))
                    if j:
                        f.add(line[-4:],[(0,1,3,2)],s.rng.choice(shades))
        for z in (92.345,95.321,98.293,101.211):
            w.box(s.trim,.157,w.length/2,z,.119,w.length-.171,.082,s.rail)
    s.put(f,'Scalloped stair glass highlights')
    # The entrance hall apron has a thin projecting perimeter closure.
    for y in (-275.729,-247.605):
        for j in range(8):
            x=315.743+j*1.61
            s.trim.box((x,y,103.412),(.056,.288,.353),s.rail)
        s.trim.box((321.398,y,103.198),(11.57,.493,.164),s.stain)
    for x in (315.507,326.954):
        for i in range(11):
            s.trim.box((x,-274.416+i*2.552,103.521),(.218,.043,.405),s.rail)


def eaves(s,light):
    # Six structural bays under the cantilevered slab on both long sides.
    for side in (-1,1):
        y=-287.589 if side<0 else -238.363
        w=Run((327.1,y),(387.244,y)) if side<0 else Run((387.244,y),(327.1,y))
        pitch=w.length/6
        for j in range(6):
            a=j*pitch
            for k in range(5):
                u=a+k*pitch/5
                w.box(s.trim,1.738,u,110.168,2.683,.024,.034,s.stain)
            for d in (.817,1.716,2.612):
                w.box(s.trim,d,a+pitch/2,110.172,.027,pitch-.018,.039,s.stain)
            w.box(s.trim,1.485,a,110.142,2.451,.192,.097,s.pearl)
            for d in (.491,.633):
                w.box(s.trim,d,a,109.959,.061,.448,.379,s.rail)
            for t in (a+.498,a+pitch-.498):
                w.box(s.trim,.268,t,100.178,.147,.246,.291,s.rail)
                for dx in (-.065,.065):
                    s.line(w.p(.33,t+dx,100.202),w.p(.371,t+dx,100.202),.023,s.al)
            # Board-form impressions below the high curtain.
            for t in (.181,.372,.591,.782):
                w.box(s.trim,.093,a+pitch*t,96.155,.024,.023,.784,s.stone)
            for q in (1,2):
                u=a+pitch*q/3
                w.box(s.trim,.126,u,90.706,.369,.531,.111,s.dark)
                light.box(w,.284,u,90.656,.361)
    s.stats['lined_bays']=12


def flights(s,light):
    blue=s.basic('Painted rail plate',(.016,.096,.278),.412,.391)
    for a,b,z,h,width,n in (((312.245,-281.47),(317.948,-281.47),88.161,91.184,4.562,18),
                            ((324.317,-235.496),(324.317,-240.661),89.467,91.184,4.284,10)):
        w=Run(a,b)
        for i in range(n):
            v=z+(h-z)*(i+1)/n
            u=w.length*i/n
            w.box(s.trim,0,u+.093,v+.005,width-.324,.017,.008,s.stain)
            for sign in (-1,1):
                d=sign*(width/2-.084)
                if i%4==1:
                    w.box(s.trim,d,u+.128,v+.024,.126,.183,.049,blue)
                    w.box(s.lights,d,u+.126,v+.051,.074,.109,.013,light.lens)
                    s.stats['additional_lenses']+=1
        for sign in (-1,1):
            d=sign*(width/2+.053)
            s.beam(w.p(d,0,z-.201),w.p(d,w.length,h-.201),.148,.086,s.stain)
    for y in (-278.71,-247.52):
        for i in range(12):
            s.trim.box((388.985,y+(i-5.5)*.502,93.758),(3.673,.034,.049),s.al)
        for x in (387.881,389.717):
            for v in (-1.482,1.482):
                light.disc(x,y+v,93.718,.131)
        for v in (-2.952,2.952):
            x=390.509
            for z in (91.237,93.684):
                s.trim.stem((x,y+v,z-.058),(x,y+v,z+.071),.106,.104,blue,12)
            s.trim.box((388.963,y+v,93.927),(3.806,.139,.289),s.pearl)
        s.trim.box((390.823,y,93.89),(.122,6.339,.263),s.pearl)
        for j in range(4):
            u=y+(j-1.5)*1.164
            s.trim.box((387.501,u,91.314),(.054,.974,.237),s.al)
            for height in (93.055,93.397):
                s.trim.box((387.51,u,height),(.066,.456,.059),s.pearl)


def build(scene):
    s=Addition(scene,'Memorial return','VBL10161',525,'Memorial · Landing and stair glazing',MODULE,
               'MemorialMall and UBC Statement of Significance pp 5–6. 2014 eastern elevation',
               (347.626,-264.442,94.722))
    light=Lamps(s)
    memorial_glass(s)
    eaves(s,light)
    flights(s,light)
    s.eye('MemorialCanopy',397.281,-253.817,(388.631,-247.886,92.684),23.625)
    s.eye('MemorialEave',314.653,-289.754,(321.593,-275.721,96.318),22.338)
    return s.finish()


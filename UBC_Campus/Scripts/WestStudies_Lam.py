"""David Lam rear dock and stair. Preserve v016 rotunda, logo and loggia."""
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span
from WestStudies_Angus import Returns, SCANS


VIEWS = ('LamCourt','LamLane')
POINTS = [(-142.005,-114.005),(-142.011,-121.558),(-145.309,-121.554),
          (-146.508,-123.1),(-146.504,-154.245),(-145.562,-155.143),
          (-141.423,-155.229),(-141.424,-165.302)]


def build(scene):
    k = Returns(scene,'DLAM','VBL10278','Lam service court','LamCourtMall')
    k.col['source'] = 'VBL10278, UBC Studios July 2019 CIHM0ogKEICAgIDanYeSvAE. Retain BusinessMall.'
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.pal
    gm.basic('lam_block',(.281,.448,.441),.191,.346,'Lam | Glass block')
    gm.basic('lam_buff',(.494,.403,.329),.657,.103,'Lam | Sand precast')
    faces = [span(a,b) for a,b in zip(POINTS,POINTS[1:])]
    west = faces[3]
    grilles,dock,rails = Form(),Form(),Form()
    for i,f in enumerate(faces):
        k.base(f,'lam_buff')
        if i in (2,4):
            continue
        n = 8 if i==3 else (2 if f.span>6.5 else 1)
        for j in range(n):
            u = f.span*(j+.5)/n
            width = f.span/n-.911
            for floor in range(5):
                z = 96.035+floor*4.672
                k.window(f,u,z,width,1.767,3,k.rng.choice([blue[0],blue[2],blue[3]]),mullion)
                f.box(k.trim,.264,u,z+2.517,.137,f.span/n-.01,1.376,pale[1])
                f.box(k.trim,.263,u,z-.243,.142,width+.182,.134,cast)
                if i==3:
                    f.box(k.trim,.294,u,z+1.886,.186,width+.183,.163,grey)
            f.box(k.trim,.272,u-f.span/(2*n),105.681,.161,.133,23.212,cast)
        for z in (93.674,94.058,104.761,114.115):
            f.box(k.cap,.309,f.span/2,z,.269,f.span+.128,.112,pale[1])
    # The two dock doors occupy the service bands at 978 and 1449.
    for u,idx in ((9.69,978),(14.08,1449)):
        h = k.grade(west.p(.702,u,0).xy)+.04
        k.stats['entries'][str(idx)] = list(west.p(.411,u,h))
        west.box(dock,.28,u,h+2.052,.224,3.846,4.217,mullion)
        for j in range(9):
            west.box(dock,.421,u,h+.237+j*.442,.121,3.533,.421,al)
            if j==3:
                for r in range(4):
                    v = u+(r-1.5)*.864
                    west.sheet(dock,.486,v-.376,v+.376,h+1.391,h+1.738,blue[5])
        for s in (-1,1):
            west.box(dock,.456,u+s*1.891,h+1.238,.257,.149,2.449,grey)
            west.box(dock,.642,u+s*1.79,h+.566,.384,.223,.711,black)
        west.box(dock,.837,u,h+4.316,1.562,4.313,.179,grey)
        west.box(dock,1.317,u,h+4.207,.127,1.337,.092,letter)
    for a,n in ((3.387,16),(16.371,12),(23.047,16)):
        h = k.grade(west.p(.543,a,0).xy)+.532
        west.box(dock,.296,a+n*.231/2,h+1.564,.116,.231*n+.102,3.181,al)
        for i in range(n):
            for j in range(13):
                x = a+.231*i
                west.sheet(dock,.364,x,x+.212,h+.241*j,h+.241*j+.224,
                           'lam_block' if k.rng.random()>.214 else blue[4])
    for a,b in ((.317,2.814),(19.889,22.671),(26.956,28.186)):
        west.box(grilles,.327,(a+b)/2,91.953,.147,b-a,2.177,mullion)
        for j in range(16):
            west.box(grilles,.424,(a+b)/2,90.955+.128*j,.154,b-a-.023,.051,al)
    k.door(west,29.186,1450)
    # Narrow concrete stair on the north return, facing Agricultural Road.
    north = faces[1]
    u = 1.838
    low = k.grade(north.p(3.536,u,0).xy)
    top = low+1.127
    k.door(north,u,634,top)
    north.box(k.blocks,.893,u,top-.632,1.889,2.143,1.263,cast)
    for j in range(7):
        d = 1.891+j*.29
        h = top-(j+1)*.161
        north.box(k.blocks,d,u,h-.513,.291,2.031,1.018,pave)
        north.box(k.trim,d+.121,u,h+.005,.041,2.019,.017,grey)
    for sign in (-1,1):
        v = u+sign*.935
        path = [(1.981,top-.161),(2.715,top-.624),(3.524,low)]
        pts = []
        for d,h in path:
            p = north.p(d,v,h+.921)
            rails.stem(north.p(d,v,h-.165),p,.022,.022,mullion,8)
            pts.append(p)
        pts = [north.p(.589,v,top+.924),north.p(1.727,v,top+.924),*pts]
        for p,q in zip(pts,pts[1:]):
            rails.stem(p,q,.027,.027,al,8)
    return k.publish([(VIEWS[0],-159.407,-133.287,(-146.513,-135.145,95.811),22.672),
                      (VIEWS[1],-149.332,-115.863,(-143.852,-121.556,91.944),19.352)],
                     [(dock,'Overhead doors and glass blocks'),(grilles,'Service grilles'),
                      (rails,'Landing railings')])

"""NRC Institute for Fuel Cell Innovation, 4250 Wesbrook Mall.

The front walk and wall are oblique in the campus Garden frame. Align
the entrance plaza to their measured angle instead of snapping it north.
"""
from math import atan2, cos, sin, hypot, pi
from mathutils import Vector, Matrix
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face

MODULE='FuelMall'
UID='VBL10243'
VIEWS=('FuelFront','FuelLane')
TINTS={'Stone':(1.466,1.444,1.392),'Walk':(1.234,1.211,1.164),
       'Base':(.877,.872,.848),'Concrete':(1.673,1.648,1.595)}
SCANS={**ESB_SCANS,**{'NRC | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((231.318,-2878.900),(224.323,-2861.092),(200.729,-2870.359),(200.520,-2869.829),
      (199.967,-2870.047),(203.064,-2877.930),(173.333,-2889.609),(177.324,-2899.769),
      (176.741,-2899.998),(178.163,-2903.619),(178.820,-2903.361),(184.577,-2918.021),
      (186.211,-2917.379),(202.702,-2959.365),(209.048,-2956.872),(211.230,-2962.426),
      (215.158,-2960.883),(213.904,-2957.690),(218.049,-2956.063),(217.231,-2953.980),
      (225.488,-2950.736),(209.011,-2908.787),(238.631,-2897.151),(232.736,-2882.142),
      (235.023,-2881.244),(233.730,-2877.952))


class Axis:
    """Local site alignment measured from two outline controls."""
    def __init__(self,e,origin,a,b):
        self.e=e
        self.o=Vector((*origin,0))
        self.angle=atan2(b[1]-a[1],b[0]-a[0])
        self.r=Matrix.Rotation(self.angle,3,'Z')

    def v(self,x,y,z):
        return self.o+self.r@Vector((x,y,z))

    def xy(self,x,y):
        return tuple(self.v(x,y,0).xy)

    def box(self,f,x,y,z,b,d,h,k):
        f.box(self.v(x,y,z),(b,d,h),k,self.r)

    def ground(self,x,y):
        return self.e.ground(*self.xy(x,y))

    def collider(self,name,x,y,z,b,d,h):
        self.e.collider(name,self.v(x,y,z),(b,d,h),self.angle)

    def view(self,name,x,y,tx,ty,tz,lens):
        return (name,*self.xy(x,y),tuple(self.v(tx,ty,tz)),lens)


def build(scene):
    e=Exterior(scene,'NRC',UID,'255 | Wesbrook Mall · NRC Fuel Cell Innovation',MODULE)
    e.col['sources']='UBC Vancouver, RJC Engineers, Western Mechanical and NRCan DSM'
    p,high=e.survey(RING)
    ax=Axis(e,(198.4618,-2879.8501),p[6],p[5])
    stone,walk,base,pale=[e.scan(k,v) for k,v in TINTS.items()]
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    broom=e.use('Earth | Broom finish',3.33)
    opal=e.use('Barber | Opal')
    white=e.use('IBLC | Porcelain')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    silver=e.paint('Metallic frames',(.534,.556,.573),.31,.669)
    pewter=e.paint('Flat panels',(.328,.339,.332),.461,.372)
    sand=e.paint('Champagne',(.434,.418,.367),.418,.299)
    louvre=e.paint('Louvre',(.119,.167,.189),.385,.573)
    teal=e.paint('Glazed panels',(.051,.153,.162),.199,.401)
    green=e.paint('Vision glass',(.019,.078,.081),.179,.472)
    roof=e.paint('Membrane',(.216,.228,.229),.704,.078)
    charcoal=e.paint('Dark letters',(.029,.031,.039),.366,.341)
    low,upper,plant=Form(),Form(),Form()
    q=p[:6]+[ax.xy(1.851,.106),ax.xy(1.851,-.154),ax.xy(-1.81,-.155),
       ax.xy(-1.81,.105),ax.xy(-25.306,.105),ax.xy(-25.306,-1.579),
       ax.xy(-26.956,-1.579)]+p[7:]
    e.body(low,q,52.534,58.486,pewter,slate,stone)
    e.body(upper,p,58.469,63.884,pewter,roof,pale)
    e.asset('Ground wall and corner rebate',low,solid=True)
    e.asset('Upper laboratory block',upper,solid=True)
    for a,b in zip(p,p[1:]+p[:1]):
        w=Face(a,b)
        w.box(plant,w.length/2,.031,63.979,w.length+.118,.338,.264,zinc)
        w.box(plant,w.length/2,.059,64.133,w.length+.154,.383,.066,alu)
    # The tall narrow roof strip above the long southern wing contrasts
    # with the lower spine crossing the entrance bar.
    for x,y,w,d,h in [(-14.774,-51.419,10.582,48.633,high),
                      (.246,-10.914,52.191,3.663,65.514)]:
        ax.box(plant,x,y,(63.864+h)/2,w,d,h-63.864,zinc)
        ax.box(plant,x,y,h-.026,w+.213,d+.169,.117,roof)
        for s in (-1,1):
            for k in range(round((h-64.057)/.297)):
                ax.box(plant,x+s*(w/2+.039),y,64.197+k*.297,.156,d-.339,.152,louvre)
            for j in range(max(1,round(d/2.836))):
                ax.box(plant,x+s*(w/2+.124),y-d/2+.327+2.836*j,
                       (h+64.067)/2,.131,.129,h-64.067,silver)
    e.asset('Roof louvres and fascia metal',plant)

    def cladding(f,w,a,b,z,h):
        n=max(1,round((b-a)/3.881))
        cnt=max(1,round(h/.117))
        for k in range(cnt):
            w.box(f,(a+b)/2,.127,z+(k+.5)*h/cnt,b-a,.163,h/cnt-.013,metallic)
        for j in range(n+1):
            w.box(f,a+(b-a)*j/n,.224,z+h/2,.047,.064,h,alu)

    def light(f,w,u,b,z,h,awning):
        w.box(f,u,.081,z,b,.164,h,gap)
        w.box(f,u,.137,z,b-.066,.097,h-.071,e.rng.choice(glass+[teal,green]))
        w.box(f,u-b/2,.173,z,.057,.131,h,silver)
        for side in (-1,1):
            w.box(f,u,.172,z+side*(h/2-.023),b,.154,.054,silver)
        if awning:
            for dh in (-.161,.183):
                w.box(f,u,.216,z+dh*h,b-.047,.103,.064,silver)
            w.box(f,u,.25,z+.173*h,b-.031,.111,.052,zinc)
        e.stats['windows']+=1

    # Wrap two almost horizontal window bands around the street elevations.
    metallic=e.paint('Ribbed aluminium',(.426,.461,.479),.518,.476)
    for i,j in [(5,6),(6,7),(10,11),(1,2),(0,1),(22,23),(21,22)]:
        w=Face(p[i],p[j])
        f=Form()
        cladding(f,w,0,w.length,58.331,1.812)
        cladding(f,w,0,w.length,62.187,1.789)
        n=max(1,round(w.length/1.794))
        step=w.length/n
        for k in range(n):
            u=(k+.5)*step
            light(f,w,u,step,61.165,2.041,k%3==1)
            if i==5 and (u<6.797 or u>w.length-2.432):
                continue
            if k%3==2 or (i==6 and k==0):
                for r in range(4):
                    w.box(f,u,.167,55.147+r*.898,step-.033,.352,.879,sand)
            else:
                light(f,w,u,step,56.531,3.529,k%3==1)
        w.box(f,w.length/2,.184,58.318,w.length,.269,.074,slate)
        e.asset('Office curtain and spandrel '+str(i),f)
    for i,j in [(12,13),(13,14),(19,20),(20,21)]:
        w=Face(p[i],p[j])
        f=Form()
        n=max(1,round(w.length/5.519))
        for k in range(n):
            b=w.length/n
            u=(k+.5)*b
            w.box(f,u-b/2,.242,59.273,.284,.518,9.328,pale)
            cladding(f,w,u-b*.463,u+b*.463,54.777,5.19)
            cladding(f,w,u-b*.463,u+b*.463,61.541,2.377)
            for s in (-1,1):
                light(f,w,u+s*.219*b,.438*b,60.728,1.545,False)
            w.box(f,u,.214,55.079,b,.142,.361,base)
        e.asset('Side elevation '+str(i),f)

    # Portal landmark facing the plaza. Offset the vertical panel joints
    # on alternate rows and wrap them across the narrow blade return.
    portal,canopy,walkway,hardware=Form(),Form(),Form(),Form()
    w=Face(p[4],p[5])
    n=round(w.length/2.773)
    for j in range(13):
        b=w.length/n
        for k in range(n+1):
            a=max(0,(k-.5*(j%2))*b)
            t=min(w.length,(k+1-.5*(j%2))*b)
            if t>a+.041:
                w.box(portal,(a+t)/2,.061,54.992+.721*j,t-a-.019,.139,.704,sand)
    w.box(portal,w.length*.5,.063,64.051,w.length+.116,.321,.177,zinc)
    e.text('NRC · CNRC',*w.pt(4.785,.231,62.589),5.611,charcoal,w.angle)
    ax.box(portal,0,-.097,56.344,3.711,.157,3.303,gap)
    for i in range(3):
        x=1.122*(i-1)
        ax.box(portal,x,.023,56.031,1.097,.112,2.478,silver)
        ax.box(portal,x,.113,56.075,.986,.073,2.263,glass[(i+1)%5])
        ax.box(portal,x,.094,57.617,1.068,.066,.594,teal)
        ax.box(portal,x,.141,55.817,1.062,.057,.071,alu)
    ax.box(portal,.412,.217,55.899,.061,.078,.632,alu)
    ax.box(portal,0,.181,54.808,1.228,.312,.064,alu)
    ax.box(portal,0,.134,58.068,3.691,.367,.106,silver)
    e.stats['doors'][711]=[198.4618,-2879.8501,54.808]
    e.asset('Panel blade and main entrance',portal)
    for x in (-2.607,4.199):
        z=ax.ground(x,3.194)
        canopy.stem(ax.v(x,3.194,z),ax.v(x,3.194,58.19),.108,.108,slate,16)
        canopy.stem(ax.v(x,3.194,z),ax.v(x,3.194,z+.463),.192,.192,stone,16)
        ax.collider('Entrance column',x,3.194,(58.19+z)/2,.258,.258,58.19-z)
        ax.box(canopy,x,1.941,58.269,.171,4.666,.219,slate)
    ax.box(canopy,.855,3.209,58.314,8.176,.197,.217,zinc)
    for j in range(12):
        x=-3.106+j*.693
        ax.box(canopy,x,1.932,58.433,.068,3.816,.121,alu)
        ax.box(canopy,x+.339,1.895,58.374,.639,3.783,.056,teal)
    for x in (-22.749,-18.374,-13.985,-9.614):
        ax.box(canopy,x,.33,58.259,.318,.317,.063,opal)
    e.asset('Steel canopy and recessed downlights',canopy)

    # Ground beneath the bays is continuously graded. Use narrow joints,
    # shallow curbs and protective hoops around the planted island.
    def pavers(x0,x1,y0,y1,dx,dy):
        i=0
        y=y0
        while y<y1-.029:
            x=x0-(i%2)*dx*.5
            while x<x1-.022:
                a,b=max(x,x0)+.004,min(x1,x+dx)-.004
                c,d=y+.004,min(y1,y+dy)-.004
                pts=[ax.v(u,v,ax.ground(u,v)+.024) for u,v in [(a,c),(b,c),(b,d),(a,d)]]
                walkway.add(pts,[(0,1,2),(2,3,0)],e.rng.choices([walk,stone,pale,broom],[6,3,1,5])[0])
                e.stats['pavers']+=1
                x+=dx
            y+=dy
            i+=1
    pavers(-4.566,4.798,.172,6.777,.362,.192)
    pavers(-2.591,2.565,6.789,16.118,.381,.179)
    pavers(-27.413,-4.575,6.764,10.77,.389,.192)
    pavers(-27.413,-23.921,.156,6.761,.381,.192)
    for a,b in [((-22.955,6.534),(-4.849,6.534)),((-22.951,1.038),(-4.859,1.038)),
                ((-22.932,1.043),(-22.932,6.532)),((-4.844,1.043),(-4.844,6.534))]:
        w=Face(ax.xy(*a),ax.xy(*b))
        n=max(1,round(w.length/.914))
        for k in range(n):
            u=w.length*(k+.5)/n
            z=e.ground(*w.pt(u,0,0).xy)
            w.box(walkway,u,0,z+.043,w.length/n-.012,.174,.173,stone)
    e.asset('Paved walk and planted island',walkway)
    for x in (-19.331,-13.274,-7.171):
        y=6.965
        z=ax.ground(x,y)
        ax.box(hardware,x,y,z+.484,3.156,.118,.119,silver)
        for s in (-1,1):
            ax.box(hardware,x+s*1.518,y,z+.247,.117,.121,.493,silver)
        ax.collider('Plaza rail',x,y,z+.25,3.168,.119,.511)
    for x,y in [(-4.11,6.331),(-10.334,6.973),(-16.345,6.969),(3.852,6.368)]:
        z=ax.ground(x,y)
        hardware.stem(ax.v(x,y,z),ax.v(x,y,z+1.017),.13,.12,alu,14)
        hardware.stem(ax.v(x,y,z+.786),ax.v(x,y,z+1.024),.128,.127,opal,14)
        for j in range(5):
            a=z+.784+.051*j
            hardware.stem(ax.v(x,y,a),ax.v(x,y,a+.022),.134,.134,slate,14)
        ax.collider('Walk light',x,y,z+.513,.269,.269,1.027)
    e.asset('Silver guard rails and shielded lamps',hardware)
    foliage=[e.paint('Shrub '+str(i),v,.689,.022) for i,v in enumerate(
        [(.024,.053,.019),(.049,.103,.034),(.076,.126,.043),(.169,.148,.059)])]
    bed=Form()
    for j in range(75):
        x=e.rng.uniform(-22.347,-5.329)
        y=e.rng.uniform(1.493,6.054)
        z=ax.ground(x,y)
        h=e.rng.uniform(.164,.524)
        bed.crown(ax.v(x,y,z+.32*h),(.431,.436,h*.769),e.rng.choice(foliage[:2]),e.rng,1)
        for k in range(11):
            a=e.rng.random()*pi*2
            r=e.rng.uniform(.123,.414)
            bed.crown(ax.v(x+cos(a)*r,y+sin(a)*r,z+h-r*r),(.094,.091,.112),e.rng.choice(foliage),e.rng,0)
    e.asset('Low courtyard planting',bed)
    return e.finish([ax.view('FuelFront',-7.241,14.775,1.638,1.217,58.285,20.249),
                     ax.view('FuelLane',-37.263,8.486,-23.293,-6.524,58.517,22.165)],
                    roof_m=63.884,high_m=round(high,4),azimuth_rad=ax.angle)

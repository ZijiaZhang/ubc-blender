"""ESB southwest court and Pacific Museum of Earth outdoor rock gallery.

Retains the EarthMall entrance colonnade and OceanMall south elevation.
"""
from math import cos,sin,pi
from Maquette import Form
from Garden_Materials import materials
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='EarthLaneMall'
UID='VBL10072'
VIEWS=('EarthWest','EarthSouth')
RING=((-138.255,-455.303),(-138.312,-519.489),(-110.275,-519.479),(-110.290,-434.820),
      (-170.195,-434.777),(-170.219,-455.374))
# Rock numbers follow PME's route around the exterior in the
# visitor's direction of travel. Base tint and veining are original work.
ROCK=(
    (1.38,.878,.761),(1.17,1.042,.938),(.42,.326,.269),
    (1.022,.48,.369),(1.587,1.349,.949),(.758,.908,.846),
    (.147,.144,.149),(.086,.085,.072),(.517,.584,.569),
    (1.484,1.451,1.356),(.441,.569,.445),(.92,.808,.677),
    (1.216,.947,.509),(.256,.197,.173),(1.03,1.009,1.012),
    (1.468,1.248,.927),(1.293,.655,.484),(1.496,1.393,1.248),
    (1.133,1.173,1.235),(.96,.841,.721),(1.697,1.414,.988))
TINTS={'Sample %02d'%i:c for i,c in enumerate(ROCK,1)}
SCANS={**ESB_SCANS,**{'EROCK | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}


def minerals(w,f,u,number,width,polished,r):
    """Bookmatched pairs. Keep the saw cuts clear of the mineral ribbons."""
    a=width*.5-.028
    b=1.076
    def pt(x,y):
        return w.pt(u+x,.572+number*.00005,95.441+y)
    if number in (7,8,11,12,19):
        coarse=number in (11,12)
        for i in range(139 if coarse else 176):
            rx=r.uniform(.033,.137) if coarse else r.uniform(.004,.021)
            ry=rx*r.uniform(.41,.95)
            x=r.uniform(-a+rx,a-rx)
            y=r.uniform(-b+ry,b-ry)
            if abs(x)<rx or abs(y)<ry:continue
            n=7 if coarse else 4
            k=r.choice((2,6,9,11,15,18,20) if coarse else (1,3,8,13,18,19))
            q=[]
            for j in range(n):
                angle=2*pi*j/n
                h=r.uniform(.72,1)
                q.append(pt(x+cos(angle)*h*rx,y+sin(angle)*h*ry))
            f.add(q,[tuple(range(n))],polished[k])
        return
    marble=number in (1,3,4,9,10,13,14,17)
    count=13 if marble else 19
    phase=r.uniform(-pi,pi)
    for i in range(count):
        z0=b*(i+.5)/count
        thin=r.uniform(.002,.021) if marble else r.uniform(.002,.009)
        offset=r.uniform(-.028,.028)
        k=r.choice((5,10,13,16,20) if number in (13,14) else (2,6,9,15,16,18,20))
        points=[]
        for j in range(20):
            t=j/19
            x=.012+t*(a-.012)
            sway=.49*sin(3.2*t+phase+z0*2.4)+.19*sin(8.23*t+phase*2-z0*4.2)
            z=z0+offset+(.319 if marble else .055)*sway+r.uniform(-.009,.009)
            z=max(.037,min(b-.031,z))
            points.append((x,z,thin*r.uniform(.15,1.28)))
        for sx in (-1,1):
            for sy in (-1,1):
                strip=[pt(x*sx,(y+d*th)*sy) for x,y,th in points for d in (-1,1)]
                faces=[(j,j+2,j+3,j+1) for j in range(0,len(strip)-2,2)]
                if sx*sy<0:faces=[q[::-1] for q in faces]
                f.add(strip,faces,polished[k])


def build(scene):
    e=Exterior(scene,'ESB',UID,'449 | Main Mall · Earth Sciences west galleries',MODULE)
    e.col['sources']='UBC Vancouver GIS, PME outdoor rock walls guide, UBC Studios 2022'
    p,high=e.survey(RING)
    e.code='EROCK'
    facade=Facade(e)
    white=e.use('Earth | Pearl',2.91)
    steel=facade.silver
    ash=facade.ash
    iron=facade.iron
    dark=facade.gap
    honey=e.use('Earth | Honey',2.54)
    cast=e.use('Earth | Broom finish',3.33)
    slate=e.use('Garden | Slate')
    polished={i:e.scan('Sample %02d'%i,tint) for i,tint in enumerate(ROCK,1)}
    for k in polished.values():
        bs=next(n for n in materials[k].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Coat Weight'].default_value=.322
        bs.inputs['Coat Roughness'].default_value=.244
    nw=Face(p[3],p[4])
    end=Face(p[4],p[5])
    court=Face(p[5],p[0])
    lane=Face(p[0],p[1])
    for title,w,lo,hi,count,first in (
        ('North I',nw,46.501,52.767,3,1),('North II',nw,53.338,nw.length-.281,3,4),
        ('West',end,.294,end.length-.251,9,7),('South',court,.189,13.51,6,16)):
        plinth,slabs,pattern=Form(),Form(),Form()
        width=(hi-lo)/count
        center=(hi+lo)/2
        w.box(plinth,center,.317,93.387,hi-lo,.494,1.744,slate)
        w.box(plinth,center,.421,94.278,hi-lo+.074,.466,.142,cast)
        w.box(plinth,center,.355,95.468,hi-lo,.317,2.267,dark)
        w.box(plinth,center,.459,96.568,hi-lo+.058,.284,.065,steel)
        for i in range(count):
            u=lo+width*(i+.5)
            n=first+i
            for dx in (-1,1):
                for dz in (-1,1):
                    w.box(slabs,u+dx*width*.25,.526,95.441+dz*.547,
                          width*.5-.019,.091,1.081,polished[n])
            minerals(w,pattern,u,n,width,polished,e.rng)
            w.box(plinth,u,.603,94.227,.246,.114,.144,iron)
            e.text(str(n),*w.pt(u,.664,94.231),.041 if n<10 else .101,white,w.angle)
            for d in (-1,1):
                w.box(plinth,u+d*width*.384,.576,94.339,.116,.098,.061,steel)
        e.asset(title+' · plinth and labels',plinth,.004)
        e.asset(title+' · geological specimens',slabs,.003)
        e.asset(title+' · veins and aggregate',pattern)
        e.collider(title+' · gallery',w.pt(center,.366,94.78),(.516,hi-lo,3.644),w.angle)

    for w,bays,label in ((end,3,'West gallery'),(court,5,'Court return'),(lane,10,'Lane')):
        glass,ceramic,metal=Form(),Form(),Form()
        b=w.length/bays
        rise=(high-99.44)/4
        h=rise-1.593
        w.box(ceramic,w.length/2,.133,(high+92.33)*.5,w.length,.178,high-92.33,dark)
        w.box(metal,w.length/2,.258,high-.031,w.length+.55,.416,.149,steel)
        for i in range(bays):
            u=b*(i+.5)
            facade.ribbon(glass,w,u,b-.025,95.801,5.74,5,False,ash)
            for z in (96.603,97.19,98.667):
                w.box(metal,u,.368,z,b,.085,.072,steel)
            w.box(metal,u-b/2,.373,95.917,.123,.139,5.814,iron)
            w.box(ceramic,u,.236,99.023,b-.021,.292,.639,white)
            for level in range(4):
                base=99.44+rise*level
                z=base+h/2
                facade.ribbon(glass,w,u,b-.018,z,h,5,False,iron)
                for j in range(3):
                    for row in range(2):
                        w.box(ceramic,u+(j-1)*b/3,.319,base+h+.436+.761*row,
                              b/3-.021,.163,.741,white)
                w.box(metal,u,.386,base+rise-.063,b,.119,.082,steel)
                if (i+level)%3==1:
                    x=u+((2*i+level)%5-2)*b*.2
                    w.box(metal,x,.379,base+.671,b*.2,.107,.054,steel)
                    w.box(metal,x,.397,base+.062,b*.2-.069,.136,.041,iron)
                # Three horizontal banks of aluminium shades on each run.
                if level>2:continue
                for j in range(6):
                    x=u+b*(j-2.5)/5
                    if i>0 and j==0:continue
                    a=w.pt(x,.36,base+h-.033)
                    c=w.pt(x,1.368,base+h-.486)
                    metal.stem(a,c,.026,.026,steel,8)
                    w.box(metal,x,.853,base+h-.512,.041,1.082,.113,ash)
                for j in range(5):
                    w.box(metal,u,.538+j*.192,base+h-.447,b-.018,.136,.043,steel)
                w.box(metal,u,1.381,base+h-.475,b-.015,.087,.164,facade.pale)
        e.asset(label+' · clerestory and curtain wall',glass)
        e.asset(label+' · pearl spandrels',ceramic)
        e.asset(label+' · projecting sun control',metal)
        e.collider(label+' · skin',w.pt(w.length/2,.197,95.321),(.404,w.length,5.787),w.angle)
    entries,cover=Form(),Form()
    for uid,y,n in ((572,-464.11,2),(964,-480.87,2),(378,-511.54,1),(379,-515.53,2)):
        u=(p[0][1]-y)*lane.length/(p[0][1]-p[1][1])
        grade=e.ground(*lane.pt(u,.416,0).xy)
        e.stats['doors'][str(uid)]=n
        lane.box(entries,u,.448,grade+1.633,n*1.099+.273,.162,3.329,iron)
        for j in range(n):
            x=u+(j+.5-n/2)*1.071
            lane.box(entries,x,.537,grade+1.251,.997,.059,2.289,facade.glass[2])
            lane.box(entries,x,.546,grade+2.867,.997,.057,.657,facade.glass[1])
            for d in (-.509,.509):
                lane.box(entries,x+d,.574,grade+1.638,.064,.097,3.293,iron)
            for z,h in ((.144,.249),(.968,.086),(2.46,.137),(3.236,.087)):
                lane.box(entries,x,.578,grade+z,1.061,.09,h,ash)
            handle=x+(.389 if j==0 else -.389)
            lane.post(entries,handle,.711,grade+.779,grade+1.352,.019,steel)
            for dz in (.822,1.293):
                lane.box(entries,handle,.659,grade+dz,.026,.119,.031,steel)
        if uid==572:
            lane.box(cover,u,1.639,98.917,6.494,3.181,.27,iron)
            for j in range(26):
                lane.box(cover,u+(j-12.5)*.248,1.698,98.755,.243,3.032,.077,honey)
            for x in (u-3.069,u+3.069):
                lane.box(cover,x,1.723,98.661,.127,2.978,.124,steel)
                cover.stem(lane.pt(x,.317,100.291),lane.pt(x,3.11,98.992),.023,.023,steel)
            lane.box(cover,u,3.22,98.96,6.555,.096,.349,steel)
    e.asset('Four west thresholds',entries,.003,True)
    e.asset('Entry soffit and ties',cover)
    walk=Form()
    e.paving(walk,-173.014,-170.942,-458.337,-435.278,2,21,[cast])
    e.paving(walk,-170.914,-156.512,-458.401,-456.156,13,2,[cast])
    e.paving(walk,-145.014,-138.836,-465.583,-462.723,6,3,[cast])
    e.asset('Outdoor gallery · expansion cuts',walk)
    return e.finish([('EarthWest',-185.627,-449.44,(-170.228,-445.112,98.714),19.5),
                     ('EarthSouth',-146.104,-466.024,(-159.961,-455.514,97.126),20.5)],
                    slabs=21,specimen_quarters=84)

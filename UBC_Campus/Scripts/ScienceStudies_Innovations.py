"""FPInnovations wood products site at 2665 East Mall, VBL10021.

Keep the two surveyed courtyards open, including their re-entrant corners.
The western laboratory plate is stepped down from the office block.
"""
from math import atan2, sin, cos, pi, hypot
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face
from ScienceStudies_Feric import Cedar

UID='VBL10021'
MODULE='InnovationMall'
VIEWS=('InnovationFront','InnovationSouth')
TINTS={'Piers':(1.411,1.358,1.268),'Aggregate':(1.551,1.467,1.368),
       'Curb':(1.096,1.073,1.028),'Stain':(.683,.662,.611)}
SCANS={**ESB_SCANS,**{'FPIN | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((70.721,-1350.490),(70.705,-1294.488),(63.400,-1294.490),(63.400,-1294.298),
      (32.333,-1294.307),(32.334,-1295.076),(22.791,-1295.079),(22.791,-1296.930),
      (4.020,-1296.935),(4.032,-1336.547),(1.628,-1336.548),(1.632,-1352.739),
      (-10.653,-1352.736),(-10.676,-1363.087),(4.235,-1363.157),(4.240,-1377.717),
      (0.702,-1377.719),(0.704,-1382.413),(4.451,-1382.411),(4.455,-1393.605),
      (0.066,-1394.473),(0.065,-1390.787),(-9.066,-1390.790),(-9.133,-1403.020),
      (0.038,-1403.017),(0.038,-1402.622),(4.377,-1402.620),(4.377,-1403.096),
      (23.221,-1403.089),(23.222,-1404.875),(32.565,-1404.872),(32.567,-1405.909),
      (33.252,-1405.908),(33.252,-1405.378),(63.643,-1405.369),(63.643,-1405.106),
      (70.785,-1405.105),(70.770,-1358.083),(71.249,-1358.083),(71.247,-1350.490),
      (70.721,-1350.490),(62.025,-1338.298),(48.031,-1338.325),(48.030,-1337.610),
      (43.443,-1333.029),(39.330,-1333.037),(39.309,-1321.848),(40.688,-1321.845),
      (40.682,-1320.168),(58.148,-1320.162),(58.176,-1334.886),(62.020,-1334.879),
      (62.025,-1338.298),(48.196,-1355.290),(58.378,-1355.289),(58.372,-1379.193),
      (39.654,-1379.216),(39.645,-1365.357),(41.212,-1365.356),(41.209,-1359.077),
      (48.200,-1359.086))


def body_with_courts(f,rings,z0,z1,mat,roof):
    paths=[[Vector((*xy,0)) for xy in row] for row in rings]
    pts=[v for path in paths for v in path]
    top=[]
    for i,j,k in tessellate_polygon(paths):
        d=(pts[j]-pts[i]).cross(pts[k]-pts[i]).z
        top.append((i,j,k) if d>0 else (i,k,j))
    f.add([(v.x,v.y,z1) for v in pts],top,roof)
    f.add([(v.x,v.y,z0) for v in pts],[(k,j,i) for i,j,k in top],mat)
    for ring in rings:
        n=len(ring)
        f.add([(x,y,z) for z in (z0,z1) for x,y in ring],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat)


def build(scene):
    e=Exterior(scene,'FPIN',UID,'244 | East Mall · Wood Products',MODULE)
    e.col['sources']='UBC buildings with two courtyard rings, routes and beds, NRCan DSM, University Archives'
    p,high=e.survey(RING[:40])
    court1,court2=list(RING[41:52]),list(RING[53:])
    pier,pale,curb,drip=[e.scan(k,v) for k,v in TINTS.items()]
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    broom=e.use('Earth | Broom finish',3.33)
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    c=Cedar(e)
    pine=e.paint('Douglas fir',(.423,.211,.089),.634,.014)
    dark=e.paint('Dark stain',(.111,.043,.021),.652,.033)
    metal=e.paint('Aluminium faces',(.374,.393,.391),.514,.283)
    roof=e.paint('Roof',(.36,.359,.338),.718,.028)
    iron=e.paint('Dark metal',(.038,.047,.051),.286,.656)
    navy=e.paint('Directory',(.017,.061,.098),.439,.243)
    glass=c.glass
    office,workshop,trim,plant=Form(),Form(),Form(),Form()
    main=p[:6]+p[30:]
    low=[(70.718,-1344.316)]+main[1:]+[p[0],(66.148,-1350.471),(66.149,-1344.318)]
    body_with_courts(office,[low,court1,court2],88.343,95.916,curb,curb)
    body_with_courts(office,[main,court1,court2],95.891,99.303,metal,roof)
    e.asset('Two-storey offices and open courtyards',office,solid=True)
    e.body(workshop,p[5:31],87.743,97.023,curb,roof,curb)
    e.body(workshop,[(1.628,-1336.548),(1.632,-1352.739),(4.229,-1352.746),
                     (4.237,-1356.626),(32.501,-1356.626),(32.406,-1336.548)],
           96.911,99.213,metal,roof,curb)
    e.body(workshop,[p[22],p[23],p[24],p[21]],96.957,97.991,metal,roof,curb)
    e.asset('Lower laboratory halls and west sheds',workshop,solid=True)
    for r,z in [(main,99.323),(court1,99.323),(court2,99.323),(p[5:31],97.056)]:
        for a,b in zip(r,r[1:]+r[:1]):
            w=Face(a,b)
            w.box(trim,w.length/2,0,z-.104,w.length+.041,.262,.361,zinc)
            w.box(trim,w.length/2,0,z+.089,w.length+.101,.294,.044,alu)
    e.asset('Roof edges and courtyard coping',trim)
    # Longitudinal roof monitors on the entry hall and two outer banks.
    for a,b,y,d,h in [(39.238,61.847,-1307.483,6.026,102.886),
                       (39.726,63.965,-1392.872,6.047,102.834),
                       
                       (39.483,68.487,-1344.591,10.751,103.218)]:
        x=(a+b)*.5
        plant.box((x,y,100.199),(b-a,d,1.913),slate)
        for sign in (-1,1):
            u=y+sign*d*.504
            plant.box((x,u,100.215),(b-a,.064,1.574),glass[2])
            for j in range(round((b-a)/1.414)):
                plant.box((a+j*1.414,u,100.231),(.069,.117,1.629),zinc)
            r=Matrix.Rotation(-sign*atan2(h-101.072,d/2),3,'X')
            plant.box((x,y+sign*d*.25,(h+101.072)/2),
                      (b-a+.576,hypot(d/2,h-101.072)+.364,.166),roof,r)
            for j in range(round((b-a)/.791)):
                plant.box((a+.791*j,y+sign*d*.25,(h+101.072)/2+.098),
                          (.043,hypot(d/2,h-101.072)+.351,.057),alu,r)
        for u in (a,b):
            plant.add([(u,y-d/2,101.044),(u,y+d/2,101.044),(u,y,h)],
                      [(0,1,2) if u==b else (2,1,0)],pine)
    plant.box((47.164,-1343.101,(103.065+high)/2),(1.295,1.646,max(.088,high-103.065)),zinc)
    for z,z1,a,b,k in [(99.269,100.375,4.971,4.971,metal),(100.365,102.898,4.971,.194,glass[2])]:
        plant.stem((44.398,-1376.057,z),(44.398,-1376.057,z1),a,b,k,8)
    for i in range(8):
        t=i*pi/4
        plant.stem((44.398+4.97*cos(t),-1376.057+4.97*sin(t),100.367),
                   (44.398,-1376.057,102.957),.057,.057,alu,8)
    e.asset('Raised roof monitors and metal seams',plant)

    # Contractor's entrance photograph shows two forms of timber support.
    # Diagonal struts carry the long overhang south of the main approach.
    for a,b,n,slant in [(p[36],p[37],12,True),((70.72,-1344.209),p[1],13,False),
                        (p[3],p[4],8,False),(p[33],p[34],8,False)]:
        w=Face(a,b)
        f=Form()
        dx=w.length/n
        for j in range(n):
            u=dx*(j+.5)
            base=e.ground(*w.pt(u,0,0).xy)
            c.boards(f,w,u,.089,dx-.086,92.741,95.604)
            w.box(f,u,.153,96.817,dx-.059,.312,2.602,dark)
            c.window(f,w,u,.192,94.064,dx*.773,1.223,2)
            if a[0]>70.6 and not slant:
                w.box(f,u,.207,97.021,dx-.037,.173,2.611,metal)
                c.window(f,w,u,.288,97.166,dx*.332,2.031,1)
                w.box(f,u,.331,96.271,dx-.046,.039,.027,slate)
            else:
                c.window(f,w,u,.264,97.021,dx*.782,1.947,3)
            w.box(f,u,.081,98.617,dx,.216,1.031,iron)
            w.box(f,u,.527,95.221,dx,.897,.191,pine)
            w.box(f,u,.192,95.066,dx,.473,.082,dark)
            w.box(f,u,.114,92.529,dx,.238,.422,slate)
            if slant:
                v0=w.pt(dx*j,.283,95.223)
                v1=w.pt(dx*j,1.835,99.032)
                r=w.R@Matrix.Rotation(atan2(1.552,3.809),3,'Y')
                f.box((v0+v1)/2,(.286,.248,(v1-v0).length),pine,r)
                for q in (v0,v1):
                    f.box(q,(.319,.283,.209),zinc,w.R)
            else:
                for s in (-1,1):
                    w.box(f,u-dx/2+s*.126,1.482,(99.045+base)/2,.129,.335,99.045-base,c.posts)
                w.box(f,u-dx/2,1.482,base+.329,.393,.439,.688,pier)
                w.box(f,u-dx/2,1.482,98.867,.383,.439,.129,dark)
                e.collider('Timber pier',w.pt(u-dx/2,1.482,(99.045+base)/2),
                           (.341,.294,99.045-base),w.angle)
            for h in range(5):
                w.box(f,u,.417+h*.317,98.974,dx,.291,.171,dark)
        w.box(f,w.length/2,.989,99.213,w.length+.357,2.324,.253,metal)
        w.box(f,w.length/2,2.163,99.237,w.length+.416,.062,.169,alu)
        e.asset('Timber gallery '+str(round(a[1])),f)
    for r,name in [(court1,'North'),(court2,'South')]:
        f=Form()
        for a,b in zip(r,r[1:]+r[:1]):
            w=Face(a,b)
            if w.length<1:
                continue
            n=max(1,round(w.length/3.467))
            for j in range(n):
                u=w.length*(j+.5)/n
                c.boards(f,w,u,.054,w.length/n-.05,92.524,95.598)
                for z in (93.955,97.512):
                    c.window(f,w,u,.148,z,w.length/n*.749,1.946,2)
                w.box(f,u-.5*w.length/n,.154,95.823,.173,.371,6.917,pine)
                w.box(f,u,.209,95.912,w.length/n,.438,.262,dark)
        e.asset(name+' garden elevations',f)
    for i in (8,10,12,14,17,18,23,27,7):
        w=Face(p[i],p[i+1])
        f=Form()
        n=max(1,round(w.length/4.347))
        for j in range(n):
            u=w.length*(j+.5)/n
            width=w.length/n
            w.box(f,u,.081,94.006,width-.036,.192,5.467,metal)
            for k in range(5):
                w.box(f,u+width*(k-2)/5,.187,94.016,.036,.039,5.428,zinc)
            w.box(f,u-width*.5,.184,94.102,.267,.476,5.842,dark)
            c.window(f,w,u,.212,95.596,width*.674,1.207,2)
        e.asset('Workshop return '+str(i),f)
    porch,doors,pave=Form(),Form(),Form()
    porch.box((70.967,-1354.289,96.024),(.857,7.603,6.567),slate)
    for j in range(34):
        porch.box((71.418,-1357.948+.227*j,96.071),(.086,.029,6.384),metal)
    porch.box((71.514,-1354.273,95.897),(.226,3.845,1.913),pier)
    e.text('FPInnovations',71.654,-1354.268,95.992,3.246,navy,0)
    e.text('2665',71.654,-1354.274,95.417,1.023,navy,0)
    for y in (-1350.106,-1344.803):
        porch.box((70.782,y,96.065),(.491,.413,6.684),pine)
        e.collider('Canopy pier',(70.782,y,96.065),(.491,.413,6.684))
    porch.box((68.724,-1347.474,96.016),(5.693,6.229,.268),dark)
    for j in range(13):
        porch.box((68.724,-1350.207+j*.441,95.851),(5.644,.254,.148),pine)
    for x in (67.068,69.618):
        porch.box((x,-1347.497,95.737),(.467,.221,.094),opal)
    e.asset('Recessed entry and directory',porch)
    x,y=66.293,-1347.588
    foot=e.ground(73.139,y)
    z=foot+.711
    for j in range(5):
        h=foot+.1422*(j+1)
        doors.box((72.971-.366*j,y,h-.244),(.371,4.618,.488),pier)
        doors.box((73.122-.366*j,y,h-.016),(.083,4.611,.037),pale)
    doors.box((68.813,y,z-.575),(5.077,4.629,1.15),pier)
    e.collider('Landing',(68.813,y,z-.575),(5.077,4.629,1.15))
    e.collider('Five treads',(72.239,y,(z+foot)/2-.051),(1.969,4.618,.113),.371,'Y')
    for s in (-1,1):
        a,b=(73.095,y+s*2.184,foot+1.051),(71.295,y+s*2.184,z+.967)
        doors.stem(a,b,.026,.026,iron,12)
        for pt in [a,b]:
            doors.stem(pt,Vector(pt)-Vector((0,0,1.091)),.026,.026,iron,12)
    for v in (-1350.302,-1348.603,-1346.465,-1344.774):
        d=e.ground(76.882,v)
        doors.stem((76.882,v,d),(76.882,v,d+.744),.109,.109,slate,14)
        e.collider('Bollard',(76.882,v,d+.372),(.218,.218,.744))
    doors.box((x,y,z+1.457),(.266,5.407,2.939),iron)
    for j in range(5):
        u=y+(j-2)*1.063
        doors.box((x+.163,u,z+1.166),(.105,.994,2.278),alu)
        doors.box((x+.244,u,z+1.208),(.043,.909,2.067),glass[j])
        doors.box((x+.166,u,z+2.632),(.082,.988,.539),glass[(j+2)%5])
        doors.box((x+.303,u,z+1.006),(.052,1.034,.053),iron)
    doors.box((x+.367,y+.376,z+1.053),(.086,.047,.523),zinc)
    doors.box((x+.177,y,z+.039),(.393,1.162,.076),alu)
    e.stats['doors'][477]=[x,y,round(z,3)]
    e.asset('East door with side lights',doors)
    for a,b,y0,y1,n,m in [(66.315,71.239,-1349.737,-1345.324,5,4),
        (71.253,77.642,-1350.203,-1345.751,6,4),(75.274,79.493,-1352.343,-1350.216,4,2)]:
        e.paving(pave,a,b,y0,y1,n,m,[broom,broom,pale,pier])
    e.asset('Door apron joints',pave)
    green=[e.paint('Foliage '+str(i),colour,.747,.016) for i,colour in enumerate([
        (.023,.046,.019),(.034,.073,.022),(.061,.112,.038),(.129,.143,.046)])]
    for j,(x,y,w,d) in enumerate([(49.245,-1326.64,14.779,9.54),(49.308,-1370.65,12.251,11.717),
                                  (73.93,-1359.231,1.417,6.932),(73.231,-1341.623,1.636,4.037)]):
        f=Form()
        for k in range(round((w+d)*1.862)):
            az=2*pi*k/round((w+d)*1.862)
            a=x+cos(az)*w*.444+e.rng.uniform(-.346,.356)
            b=y+sin(az)*d*.489+e.rng.uniform(-.329,.31)
            h=e.ground(a,b)
            f.crown((a,b,h+.357),(.729,.715,.671),e.rng.choice(green[:2]),e.rng,1)
            for i in range(9):
                t=e.rng.random()*pi*2
                r=e.rng.uniform(.159,.712)
                f.crown((a+r*cos(t),b+r*sin(t),h+.991-r*r),
                        (.193,.178,.187),e.rng.choice(green),e.rng,0)
        e.asset('Garden courts and approach '+str(j+1),f)
    return e.finish([('InnovationFront',83.728,-1341.904,(69.368,-1348.594,95.912),18.792),
                     ('InnovationSouth',56.751,-1415.661,(62.774,-1404.838,95.284),17.631)],
                    highest_m=round(high,4),office_roof_m=99.303,workshop_roof_m=97.023)

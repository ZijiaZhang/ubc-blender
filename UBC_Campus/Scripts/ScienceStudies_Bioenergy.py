"""2337 Lower Mall. Bioenergy Research and Demonstration Facility."""
from math import pi, atan2, hypot, cos, sin
from mathutils import Matrix
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='BioenergyMall'
UID='VBL10069'
VIEWS=('BioenergyFront','BioenergyWest')
TINTS={'Concrete':(1.251,1.222,1.168),'Moss':(.837,.824,.756),
       'Plinth':(1.481,1.466,1.421),'Walk':(1.588,1.579,1.541)}
SCANS={**ESB_SCANS,**{'BRDF | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((-462.545,-661.399),(-462.510,-653.849),(-486.780,-654.046),(-486.708,-661.734),
      (-462.545,-661.399),(-398.053,-669.818),(-398.040,-648.874),(-455.585,-648.704),
      (-455.612,-651.782),(-460.671,-651.748),(-460.667,-653.812),(-460.627,-671.620),
      (-455.179,-671.570),(-455.114,-674.575),(-399.542,-674.143),(-399.554,-669.794))


def build(scene):
    e=Exterior(scene,'BRDF',UID,'350 | Lower Mall · Bioenergy',MODULE)
    e.col['sources']='UBC GIS, Campus Planning, Campus as a Living Lab and 2022 NRCan surface'
    p,datum=e.survey(RING)
    cast,moss,plinth,walk=[e.scan(k,v) for k,v in TINTS.items()]
    f=Facade(e)
    light=e.use('Barber | Opal')
    white=e.use('IBLC | Porcelain')
    silver=e.paint('Satin panels',(.397,.431,.451),.491,.472)
    bright=e.paint('Roof membrane',(.594,.611,.637),.618,.156)
    dark=e.paint('Graphite reveals',(.053,.061,.067),.389,.427)
    fir=e.paint('Douglas fir',(.434,.223,.108),.527,.041)
    honey=e.paint('Glulam',(.518,.321,.171),.549,.038)
    cedar=e.paint('Boardwalk',(.289,.172,.094),.614,.011)
    blue=e.paint('UBC blue',(.017,.107,.261),.499,.132)
    warm=e.paint('Warm reflection',(.201,.139,.073),.259,.556)
    foliage=[e.paint('Woodland '+str(i),c,.719,.009) for i,c in enumerate(
            [(.043,.084,.017),(.076,.143,.041),(.157,.199,.073),(.259,.214,.047)])]
    def level(x):
        return 89.978+(-398.044-x)*.167
    # DSM slope is nearly constant along the hall. Leave the end lobby
    # recessed to the measured door on the Lower Mall footpath.
    plan=p[5:15]+[(-399.542,-673.842),(-403.469,-673.842),(-403.469,-669.817),p[15]]
    mass=Form()
    n=len(plan)
    mass.add([(x,y,81.176) for x,y in plan]+[(x,y,level(x)-.158) for x,y in plan],
             [(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],silver)
    mass.add([(x,y,level(x)-.158) for x,y in plan],[tuple(range(n))],bright)
    mass.add([(x,y,81.176) for x,y in plan],[tuple(range(n-1,-1,-1))],cast)
    e.asset('Sloping hall envelope',mass,solid=True)
    cover=Form()
    e.body(cover,p[:4],81.281,86.537,cast,bright,moss)
    e.asset('Low western return',cover,solid=True)
    roof=Form()
    for i,a in enumerate(p[5:]):
        b=p[5+(i+1)%11]
        w=Face(a,b)
        z0,z1=level(a[0]),level(b[0])
        L=w.length
        phi=atan2(z1-z0,L)
        roof.box(w.pt(L/2,.063,(z0+z1)/2-.106),(.364,hypot(L,z1-z0)+.117,.291),
                 bright,w.R@Matrix.Rotation(phi,3,'X'))
        if i in (8,9,10):
            continue
        skin=Form()
        count=max(1,round(L/.186))
        for j in range(count):
            t=L*(j+.5)/count
            top=z0+(z1-z0)*t/L
            w.box(skin,t,.047,(top+83.631)/2,.053,.151,top-83.872,silver)
        w.box(skin,L/2,.093,82.586,L,.253,2.398,cast)
        e.asset('Silver ribs '+str(i),skin)
    for i in range(28):
        y=-674.01+.916*i
        a=-455.171
        b=-399.812
        if y>-669.701:
            b=-398.133
        roof.stem((a,y,level(a)-.131),(b,y,level(b)-.131),.024,.024,f.pale,6)
    for x,y,r,h in [(-425.296,-661.863,1.169,7.315),(-439.362,-660.721,.572,6.553),
                    (-448.127,-656.313,.426,4.763)]:
        z=level(x)
        roof.box((x,y,z+.137),(2*r+.943,2*r+.937,1.083),silver)
        roof.stem((x,y,z+.366),(x,y,z+h),r,r,bright,24)
        roof.stem((x,y,z+h-.076),(x,y,z+h+.071),r+.061,r+.061,f.silver,24)
        roof.stem((x,y,z+h+.073),(x,y,z+h+.089),r-.087,r-.087,dark,24)
    e.asset('Raked edge, standing seams and stack silhouettes',roof)
    # The slant of the siding is visible alongside the forest glazing.
    w=Face(p[13],p[14])
    L=w.length
    clad=Form()
    for j in range(351):
        u=(j+.5)*L/351
        t=level(w.pt(u,0,0).x)-.286
        u1=min(L,u+(t-84.561)*.244)
        if u1<L-.031:
            clad.stem(w.pt(u,.064,84.566),w.pt(u1,.064,level(w.pt(u1,0,0).x)-.321),
                      .044,.044,f.silver,5)
    w.box(clad,L/2,.069,83.118,L,.243,2.922,cast)
    w.box(clad,L/2,.148,84.524,L,.274,.112,plinth)
    for j in range(13):
        w.box(clad,32.362,.187,84.726+j*.091,13.521,.173,.049,f.ash)
    e.asset('Diagonal ribs and low slatted plinth',clad)
    # A honey-coloured reveal runs behind the outer glass and its point fixings.
    for j,(u,b,lo,h) in enumerate([(6.851,9.719,84.271,8.931),
                                  (29.423,7.936,86.154,6.183),
                                  (41.455,14.299,84.035,6.641)]):
        wall=Form()
        n=round(b/1.384)
        dx=b/n
        w.box(wall,u,.221,lo+h/2,b,.316,h,dark)
        for i in range(n):
            a=u+dx*(i+.5-n/2)
            rows=2 if h>7 else 1
            for k in range(rows):
                w.box(wall,a,.407,lo+(k+.5)*h/rows,dx-.023,.088,h/rows-.036,
                      warm if (i+j)%3==1 else f.glass[(i+j+k)%4])
                e.stats['windows']+=1
            if i%3==0:
                w.box(wall,a-dx/2,.434,lo+h/2,.317,.219,h,honey)
            for t in (.212,h*.361,h*.638,h-.197):
                w.post(wall,a-dx/2,.524,lo+t-.037,lo+t+.037,.041,f.silver,8)
        for s in (-1,1):
            w.box(wall,u+s*b/2,.319,lo+h/2,.194,.463,h+.042,fir)
            w.box(wall,u,.384,lo+h/2+s*h/2,b+.222,.422,.118,f.silver)
        e.asset('Forest glazing '+str(j),wall)
    mall=Form()
    w=Face(p[5],p[6])
    z=e.ground(-403.463,-671.836)
    for u in (4.692,10.268,15.855):
        w.box(mall,u,.183,z+2.189,5.395,.266,4.442,dark)
        for j in range(36):
            w.box(mall,u,.315,z+.073+j*.119,5.149,.063,.108,silver)
        for s in (-1,1):
            w.box(mall,u+s*2.669,.366,z+2.197,.118,.173,4.401,f.pale)
        w.box(mall,u,.349,z+4.426,5.409,.159,.113,f.pale)
        w.box(mall,u+2.257,.424,z+4.918,.254,.288,.121,light)
    for u in (7.402,7.759,13.061,13.392):
        w.post(mall,u,.808,z-.041,z+.897,.089,dark)
    w=Face((-403.469,-673.842),(-403.469,-669.817))
    f.ribbon(mall,w,2.013,3.895,z+1.796,3.617,4,frame=dark)
    f.ribbon(mall,w,2.013,3.895,z+4.752,1.929,4,frame=dark)
    for s in (-1,1):
        w.box(mall,2.013+s*.141,.487,z+1.117,.041,.137,.827,f.pale)
    w.box(mall,2.013,2.631,z+3.693,4.198,5.821,.194,f.silver)
    for j in range(24):
        w.box(mall,.094+.168*j,2.634,z+3.562,.151,5.718,.081,honey)
    e.stats['doors']['750']=2
    e.asset('Recessed entry and three roll-up doors',mall)
    w=Face(p[6],p[7])
    rear=Form()
    for u,b,t,h in ((14.989,7.285,87.287,3.481),(32.947,3.633,89.387,4.211),
                    (44.558,3.217,88.621,9.138),(49.025,3.127,92.212,3.215)):
        f.ribbon(rear,w,u,b,t,h,max(2,round(b/1.627)))
    for u in (20.013,36.688):
        w.box(rear,u,.191,84.734,3.288,.253,3.931,dark)
        for j in range(28):
            w.box(rear,u,.331,82.929+j*.133,3.136,.092,.117,f.silver)
    for i in range(14):
        a=16.819+i*.298
        h=85.524-.175*i
        w.box(rear,a,1.109,h,.319,1.588,.126,f.silver)
        for d in (.351,1.866):
            w.post(rear,a,d,h,h+1.015,.024,f.silver,8)
    for d in (.351,1.866):
        rear.stem(w.pt(16.819,d,86.543),w.pt(20.691,d,84.261),.039,.039,f.silver,8)
    e.asset('Court ribbons and galvanized landing',rear)
    e.stats['doors']['231']=1
    w=Face(p[8],p[9])
    end=Form()
    f.ribbon(end,w,2.178,1.225,83.526,2.328,1)
    for j in range(4):
        v=Face(p[j],p[(j+1)%4])
        v.box(end,v.length/2,.041,86.537,v.length+.143,.273,.161,f.pale)
        for i in range(1,round(v.length/2.367)):
            v.box(end,i*v.length/round(v.length/2.367),.037,84.582,.027,.087,3.783,moss)
    e.asset('West concrete joints',end)
    # Timber boardwalk follows the south edge without flattening the terrain.
    w=Face(p[13],p[14])
    planks=Form()
    for j in range(281):
        a=1.162+j*.171
        t=e.ground(*w.pt(a,1.746,0).xy)
        w.box(planks,a,1.746,t+.081,.164,1.963,.107,e.rng.choice([cedar,cedar,honey]))
    e.asset('Woodland boardwalk',planks,solid=True)
    sign=Form()
    x,y=-393.194,-668.136
    h=e.ground(x,y)
    sign.box((x,y,h+1.194),(.107,1.986,1.073),blue)
    for s in (-1,1):
        sign.stem((x,y+s*.997,h-.094),(x,y+s*.997,h+1.781),.078,.078,f.pale,14)
    for words,t,span in [('Bioenergy Research',1.521,1.498),('Demonstration',1.293,1.131),
                         ('Facility (BRDF)',1.093,1.073),('2337 Lower Mall',.797,1.088)]:
        e.text(words,x+.067,y-.781+span/2,h+t,span,white,0.)
    e.asset('Lower Mall directory',sign)
    e.collider('Directory',(x,y,h+.877),(.189,2.091,1.844))
    fern=Form()
    for j in range(213):
        a=e.rng.uniform(1.229,50.037)
        b=e.rng.uniform(2.916,4.281)
        z=e.ground(*w.pt(a,b,0).xy)
        for i in range(19):
            theta=e.rng.random()*pi*2
            r=e.rng.uniform(.197,.478)
            h=e.rng.uniform(.159,.401)
            patch=[w.pt(a,b,z-.033),
                   w.pt(a+cos(theta)*r*.49-.037,b+sin(theta)*r*.49,z+h),
                   w.pt(a+cos(theta)*r,b+sin(theta)*r,z+h*.459),
                   w.pt(a+cos(theta)*r*.49+.037,b+sin(theta)*r*.49,z+h)]
            fern.add(patch,[(0,1,2),(0,2,3)],e.rng.choice(foliage))
    e.asset('Low forest verge',fern)
    return e.finish([('BioenergyFront',-386.374,-674.893,(-399.345,-668.297,86.355),22.984),
                     ('BioenergyWest',-443.373,-681.051,(-423.711,-674.303,88.531),20.193)],
                    western_edge_m=round(level(p[7][0]),3))

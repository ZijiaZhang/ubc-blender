"""Lower Mall Research Station, low west office and three Header House volumes."""
from math import pi, sin, cos
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='LowerResearchMall'
UID='VBL10100'
HOUSE='VBL10097'
VIEWS=('LowerResearchFront','LowerResearchGrove')
TINTS={'Ivory':(1.753,1.693,1.558),'Sill':(1.527,1.494,1.428),
       'Warm aggregate':(1.276,1.129,.899),'Wet edge':(.793,.782,.749)}
SCANS={**ESB_SCANS,**{'LMRS | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((-460.454,-649.661),(-460.388,-568.638),(-479.763,-568.623),(-479.766,-572.341),
      (-488.931,-572.333),(-488.928,-569.716),(-517.192,-569.693),(-517.203,-583.191),
      (-489.123,-583.215),(-489.119,-579.340),(-479.803,-579.348),(-479.861,-649.645))
HEADER=((-445.034,-639.286),(-445.042,-626.898),(-453.561,-626.941),(-453.604,-639.247),
      (-445.034,-639.286),(-427.556,-639.259),(-427.582,-629.930),(-442.577,-629.621),
      (-442.524,-639.254),(-427.556,-639.259),(-412.585,-626.568),(-412.585,-616.658),
      (-442.549,-616.660),(-442.577,-626.564))


def build(scene):
    e=Exterior(scene,'LMRS',UID,'359 | Lower Mall · Research Station and Header House',MODULE)
    e.col['sources']='UBC GIS, UBC Campus Planning site photographs and 2022 NRCan DSM'
    e.col['header_house_uid']=HOUSE
    p,high=e.survey(RING)
    e.code,e.uid='LMHH',HOUSE
    q,top=e.survey(HEADER)
    e.code,e.uid='LMRS',UID
    ivory,sill,aggregate,wet=[e.scan(k,v) for k,v in TINTS.items()]
    f=Facade(e)
    white=e.use('IBLC | Porcelain')
    paving=e.use('Earth | Broom finish',3.33)
    grey=e.paint('Weathered cap',(.429,.451,.454),.652,.069)
    brick=e.paint('Taupe brick',(.312,.243,.171),.711,.034)
    dark=e.paint('Dark frames',(.069,.083,.089),.327,.491)
    blue=e.paint('Campus blue',(.012,.074,.178),.479,.274)
    bronze=e.paint('Bronze spandrel',(.177,.132,.096),.481,.336)
    butter=e.paint('Pale yellow',(.599,.505,.304),.616,.033)
    opal=e.paint('Translucent light',(.342,.428,.419),.347,.361)
    brown=e.paint('Rust felt',(.171,.118,.098),.756,.037)
    moss=e.paint('Roof planting',(.116,.163,.049),.829,.013)
    # Only the centre penthouse reaches the register height.
    for label,outline,h,m,r in [
        ('Long research block',[p[0],p[1],p[2],p[11]],94.117,ivory,grey),
        ('Entrance hall',[p[3],p[4],p[9],p[10]],85.917,sill,grey),
        ('West offices',p[5:9],89.541,aggregate,grey),
        ('Header House west',q[:4],86.148,ivory,grey),
        ('Header House south',q[5:9],87.479,sill,grey),
        ('Header House north',q[10:14],87.988,aggregate,moss)]:
        shell=Form()
        e.body(shell,outline,81.113,h-.093,m,r,wet)
        e.asset(label,shell,solid=True)
        edges=Form()
        for i,a in enumerate(outline):
            w=Face(a,outline[(i+1)%len(outline)])
            w.box(edges,w.length/2,.041,h-.227,w.length,.256,.454,sill)
            w.box(edges,w.length/2,.032,h+.061,w.length+.173,.371,.073,f.pale)
            w.box(edges,w.length/2,.029,82.413,w.length,.169,.961,wet)
        e.asset(label+' copings',edges)
    for i in (0,10):
        w=Face(p[i],p[(i+1)%12])
        for k in range(3):
            skin=Form()
            lo=.589+k*(w.length-1.178)/3
            b=(w.length-1.178)/3
            n=5
            d=b/n
            for j in range(n):
                u=lo+(j+.5)*d
                for r in range(3):
                    h=84.366+3.604*r
                    f.ribbon(skin,w,u,d-.213,h,2.072,7,frame=f.silver)
                    w.box(skin,u,.409,h+.291,d-.228,.079,.049,f.silver)
                    w.box(skin,u,.369,h-1.101,d-.169,.244,.133,ivory)
                    w.box(skin,u,.107,h+1.537,d-.013,.276,.819,brick)
                w.box(skin,u-d/2,.212,88.061,.154,.326,11.147,ivory)
            e.asset('Station ribbon '+str(i)+' '+str(k),skin)
    for i in (1,):
        w=Face(p[i],p[i+1])
        panel=Form()
        f.panels(panel,w,w.length/2,w.length,82.819,93.524,8,9,aggregate)
        for r in range(3):
            for side in (-1,1):
                f.ribbon(panel,w,w.length/2+side*4.478,4.629,84.281+r*3.614,2.019,3,frame=f.silver)
        e.asset('Station end windows',panel)
    w=Face(p[11],p[0])
    panel=Form()
    f.panels(panel,w,w.length/2,w.length,83.011,93.653,7,9,aggregate)
    for k in range(3):
        f.ribbon(panel,w,w.length/2,15.017,84.373+3.602*k,2.027,12,frame=f.silver)
    e.asset('Station south return',panel)
    roof=Form()
    roof.box((-470.137,-609.071,(high+93.933)/2),(10.172,76.521,high-93.933),sill)
    roof.box((-470.137,-609.071,high+.047),(10.429,76.792,.147),grey)
    for s in (-1,1):
        for j in range(13):
            x=-470.137+s*5.174
            y=-643.458+j*5.733
            roof.box((x,y,high-1.332),(.181,5.391,1.154),dark)
            for k in range(6):
                roof.box((x+s*.117,y,high-1.804+k*.172),(.145,5.421,.092),f.silver)
    for y in (-635.327,-622.314,-597.613,-583.719):
        roof.box((-470.713,y,high+.351),(1.172,1.373,.704),f.silver)
        roof.stem((-470.713,y,high+.689),(-470.713,y,high+1.098),.249,.346,f.pale,14)
    roof.box((-503.981,-576.243,89.936),(4.232,6.338,1.064),f.pale)
    e.asset('Recessed rooftop penthouse and metal shades',roof)
    for i in (4,5,6,7,8):
        w=Face(p[i],p[i+1])
        panel=Form()
        n=max(1,round(w.length/4.382))
        for j in range(n):
            u=(j+.5)*w.length/n
            for k in range(2):
                f.ribbon(panel,w,u,w.length/n-.359,84.288+3.239*k,1.789,3,frame=dark)
                w.box(panel,u,.098,83.073+3.239*k,w.length/n-.068,.247,.947,butter)
                w.box(panel,u,.342,83.282+k*3.239,w.length/n-.111,.329,.116,ivory)
            w.box(panel,u-w.length/n/2,.213,85.739,.181,.299,6.503,sill)
        e.asset('West offices '+str(i),panel)
    front=Form()
    w=Face(p[3],p[4])
    u=5.169
    f.ribbon(front,w,w.length/2,w.length-.231,84.047,2.719,6,frame=dark)
    w.box(front,w.length/2,.428,84.899,w.length-.214,.096,.071,dark)
    for s in (-1,1):
        w.box(front,u+s*.579,.491,83.753,1.143,.167,2.349,dark)
        w.box(front,u+s*.579,.592,83.846,1.043,.076,2.021,f.glass[3])
        w.box(front,u+s*.131,.677,83.382,.068,.176,.544,f.pale)
    w.box(front,u,1.264,85.391,6.588,2.781,.219,ivory)
    w.box(front,u,2.642,85.363,6.653,.093,.256,bronze)
    for s in (-1,1):
        w.post(front,u+s*2.961,2.233,82.144,85.285,.083,dark)
    landing=Form()
    w.box(landing,u,1.273,82.429,5.697,2.577,.349,paving)
    w.box(landing,u,2.743,82.339,5.683,.386,.242,paving)
    a,b=u-2.115,u-3.593
    landing.add([w.pt(v,t,h+dz) for dz in (-.144,0.) for v,t,h in
                 [(a,2.512,82.599),(b,2.512,82.599),(b,6.896,82.347),(a,6.896,82.347)]],
                 [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],paving)
    for v in (a,b):
        front.stem(w.pt(v,2.512,83.542),w.pt(v,6.896,83.289),.031,.031,f.silver,10)
        for j in range(4):
            t=82.584-j*.084
            w.post(front,v,2.512+j*1.461,t,t+.959,.024,f.silver,8)
    for j in range(4):
        v=u+3.429+j*.836
        for k in range(14):
            def rack(t):
                return w.pt(v,4.599+.414*cos(t),82.338+.846*sin(t))
            front.stem(rack(k*pi/14),rack((k+1)*pi/14),.038,.038,f.silver,8)
    e.asset('Two risers and side ramp',landing,solid=True)
    e.stats['doors']['765']=2
    w=Face(p[0],p[1])
    u=54.755
    w.box(front,u,.533,83.446,1.369,.383,2.354,bronze)
    w.box(front,u,.739,83.777,1.031,.119,1.246,f.glass[4])
    w.box(front,u,.935,84.723,2.177,1.827,.131,sill)
    e.stats['doors']['153']=1
    e.asset('Main and east thresholds',front,.006)
    sign=Form()
    x,y=-489.562,-565.862
    z=e.ground(x,y)
    sign.box((x,y,z+1.217),(2.152,.142,1.058),blue)
    for s in (-1,1):
        sign.stem((x+s*1.067,y,z-.078),(x+s*1.067,y,z+1.789),.069,.069,f.pale,14)
    for name,t,b in [('Lower Mall',1.477,1.278),('Research Station',1.226,1.774),('2259 Lower Mall',.861,1.235)]:
        e.text(name,x,y+.094,z+t,b,white,pi/2)
    e.asset('North directory',sign)
    e.collider('Directory',(x,y,z+.913),(2.238,.206,1.821))
    # Three adjacent structures on the Header House record: a low bay,
    # a translucent ridge and a planted roof around the north clerestory.
    upper=Form()
    upper.box((-427.659,-621.512,(top+87.771)/2),(28.587,5.646,top-87.771),ivory)
    upper.box((-427.659,-621.512,top+.017),(28.872,5.813,.151),brown)
    for s in (-1,1):
        for j in range(28):
            x=-441.346+j*1.016
            upper.box((x,-621.512+s*2.868,top-1.778),(.978,.093,2.115),opal)
            upper.box((x-.511,-621.512+s*2.941,top-1.778),(.042,.137,2.188),f.silver)
        for t in (-2.846,-.688):
            upper.box((-427.659,-621.512+s*2.928,top+t),(28.743,.119,.084),f.silver)
    for j in range(5):
        x=-439.407+j*5.773
        upper.stem((x,-621.512,top+.088),(x,-621.512,top+.429),.223,.282,f.silver,12)
        upper.stem((x,-621.512,top+.428),(x,-621.512,top+.492),.367,.337,f.pale,14)
    e.asset('North clerestory',upper)
    housings=Form()
    for i in range(3):
        ring=q[5*i:5*i+4]
        for j in range(4):
            w=Face(ring[j],ring[(j+1)%4])
            z=[86.148,87.479,87.988][i]
            f.panels(housings,w,w.length/2,w.length,82.829,z-.508,
                     max(2,round(w.length/1.819)),3,brick if i==2 else sill)
            if j==1 and i==2:
                u=26.754
                f.ribbon(housings,w,u,2.493,83.627,2.593,2)
                w.box(housings,u,.993,85.059,3.417,2.027,.166,f.silver)
                w.box(housings,w.length/2,.217,85.138,w.length,.311,.276,ivory)
                for v in (5.852,11.738,16.327,17.926,19.525):
                    f.ribbon(housings,w,v,1.201,86.328,1.214,1,frame=dark)
                w.box(housings,30.413,1.264,85.367,10.357,2.582,.161,ivory)
                for v in (25.756,30.191,35.172):
                    w.post(housings,v,2.481,82.217,85.297,.059,dark)
                e.stats['doors']['749']=1
            elif w.length>6.737:
                f.ribbon(housings,w,w.length/2,w.length-.866,z-1.382,.953,
                         max(1,round(w.length/1.139)),frame=f.silver)
    for j in range(18):
        x=-442.181+j*.832
        for s in (-1,1):
            housings.stem((x,-634.345,87.981),(x,-634.345+4.436*s,87.431),.043,.043,f.pale,8)
            housings.add([(x,-634.345,87.952),(x+.801,-634.345,87.952),
                          (x+.801,-634.345+4.436*s,87.403),(x,-634.345+4.436*s,87.403)],
                          [(0,1,2,3) if s>0 else (3,2,1,0)],opal)
    e.asset('Header House bands and shallow ridge',housings)
    patches=Form()
    greens=[e.paint('Sedum '+str(j),c,.722,.029) for j,c in enumerate(
           [(.126,.174,.063),(.224,.271,.101),(.176,.173,.067),(.239,.207,.067)])]
    for j in range(695):
        x=e.rng.uniform(-442.247,-413.016)
        y=-621.506+e.rng.choice([-1,1])*e.rng.uniform(3.042,4.578)
        patches.crown((x,y,87.973),(.275,.337,.127),e.rng.choice(greens),e.rng,0)
    for j in range(277):
        z=e.rng.uniform(82.316,87.993)
        x=-442.432+e.rng.random()*(.723+(87.993-z)*.371)
        patches.crown((x,-616.281,z),(.211,.191,.237),e.rng.choice(greens),e.rng,0)
    e.asset('Low sedum roof border',patches)
    return e.finish([('LowerResearchFront',-488.991,-557.477,(-484.938,-572.252,85.688),20.021),
                     ('LowerResearchGrove',-451.133,-605.471,(-438.745,-618.361,86.714),20.294)],
                    uids=[UID,HOUSE],penthouse_m=round(high,3),clerestory_m=round(top,3))

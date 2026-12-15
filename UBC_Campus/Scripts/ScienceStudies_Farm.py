"""Ross Drive. UBC Farm Centre and Harvest Hut, FRM1 and FRM2."""
from math import sin, cos, pi, atan2, hypot
from mathutils import Matrix
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='FarmMall'
UID='VBL10014'
MARKET='VBL10245'
VIEWS=('FarmFront','FarmLane')
TINTS={'White block':(1.942,1.883,1.778),'Walk':(1.226,1.179,1.097),
       'Rubble':(.979,.892,.753),'Cast':(1.378,1.337,1.219)}
SCANS={**ESB_SCANS,**{'FRM1 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((48.820,-2004.681),(44.803,-1999.018),(42.105,-2000.932),(46.122,-2006.594),
      (48.820,-2004.681),(49.754,-2015.642),(38.290,-1998.934),(28.564,-2005.608),
      (39.698,-2022.541))
HUT=((147.012,-2179.397),(142.642,-2173.249),(138.364,-2176.289),(142.734,-2182.438),
      (147.012,-2179.397),(144.762,-2165.978),(136.756,-2154.371),(126.892,-2161.174),
      (134.899,-2172.782))


def slope(f,ax,x0,x1,a,b,h0,h1,t,k):
    """Roof panel with its length along the measured ridge."""
    angle=atan2(h1-h0,b-a)
    f.box(ax.v((x0+x1)/2,(a+b)/2,(h0+h1)/2),
          (x1-x0,hypot(h1-h0,b-a),t),k,ax.r@Matrix.Rotation(angle,3,'X'))


def build(scene):
    e=Exterior(scene,'FRM1',UID,'323 | Ross Drive · UBC Farm Centre and market',MODULE)
    e.col['sources']='UBC buildings and routes, BCNET presentation, UBC Farm and BC Farmers Market Trail photos'
    e.col['market_uid']=MARKET
    p,high=e.survey(RING)
    e.code,e.uid='FRM2',MARKET
    q,top=e.survey(HUT)
    e.code,e.uid='FRM1',UID
    white,walk,rubble,cast=[e.scan(k,v) for k,v in TINTS.items()]
    f=Facade(e)
    paper=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    slate=e.use('Garden | Slate')
    red=e.paint('Red eaves',(.357,.062,.033),.527,.206)
    dark=e.paint('Walnut',(.109,.064,.033),.681,.027)
    cedar=e.paint('Cedar',(.269,.133,.072),.709,.011)
    pine=e.paint('Pine',(.471,.291,.162),.661,.019)
    grey=e.paint('Pewter roof',(.207,.211,.218),.627,.203)
    cream=e.paint('Cream',(.619,.554,.404),.625,.013)
    green=e.paint('Lettering',(.036,.139,.083),.541,.019)
    foliage=[e.paint('Leaf '+str(i),c,.779,.013) for i,c in enumerate(
        [(.086,.179,.033),(.217,.272,.069),(.059,.102,.041),(.163,.183,.063)])]
    ax=Axis(e,p[5],p[5],p[6])
    sx=Axis(e,q[5],q[5],q[6])
    z=ax.ground(.76,7.45)
    y=sx.ground(14.66,6.3)
    g=z+3.042
    a=Form()
    # Return the masonry behind the main threshold on the west gable.
    centre=p[5:]+[ax.xy(0,8.079),ax.xy(.766,8.079),ax.xy(.766,6.822),ax.xy(0,6.822)]
    e.body(a,centre,z-1.398,g,white,grey,cast)
    e.body(a,p[:4],z-.921,z+2.663,cream,grey,cast)
    e.asset('Farm Centre and detached outbuilding',a,solid=True)
    finish=Form()
    for i in range(4):
        w=Face(p[i],p[(i+1)%4])
        f.ribbed(finish,w,w.length/2,w.length,z+.119,z+2.596,cream)
        w.box(finish,w.length/2,.051,z+2.628,w.length+.111,.432,.181,dark)
        if i==2:
            w.box(finish,w.length/2,.184,z+1.221,2.788,.149,2.467,cedar)
            for s in (-1,1):
                w.box(finish,w.length/2+s*.169,.296,z+1.174,.038,.091,.287,f.iron)
    for i in range(4):
        w=Face(p[i+5],p[5+(i+1)%4])
        for j in range(17):
            t=z-.218+j*.198
            if i==3 and t<z+2.369:
                for a,b in [(0,w.length-8.105),(w.length-6.762,w.length)]:
                    w.box(finish,(a+b)/2,.013,t,b-a,.029,.008,cast)
            else:
                w.box(finish,w.length/2,.013,t,w.length,.029,.008,cast)
            for m in range(round(w.length/.402)):
                u=(m+.25+.5*(j%2))*.402
                if not (i==3 and 6.716<w.length-u<8.116 and t<z+2.365):
                    w.box(finish,u,.011,t+.099,.006,.027,.196,cast)
        if i in (0,2):
            for j in range(4):
                f.ribbon(finish,w,2.476+j*5.073,2.902,z+1.857,.942,3,frame=f.iron)
    e.asset('Painted block beds and window sills',finish)
    timber=Form()
    ridge=high-.081
    for s in (-1,1):
        a,b=(-.616,6.049) if s<0 else (6.049,12.714)
        h0,h1=(g-.153,ridge) if s<0 else (ridge,g-.153)
        slope(timber,ax,-.78,21.068,a,b,h0,h1,.163,grey)
        for x in (-.823,21.015):
            slope(timber,ax,x,x+.149,a,b,h0,h1,.241,red)
        for j in range(39):
            x=-.711+.556*j
            slope(timber,ax,x,x+.033,a,b,h0+.094,h1+.094,.044,f.ash)
    for x,side in [(-.014,-1),(20.281,1)]:
        timber.add([ax.v(x,.01,g),ax.v(x,12.182,g),ax.v(x,6.049,ridge)],
                   [(0,1,2) if side>0 else (0,2,1)],dark)
        for j in range(15):
            h=g+.049+j*(ridge-g-.137)/15
            span=11.73*(ridge-h)/(ridge-g)
            ax.box(timber,x+.058*side,6.049,h,.099,span,.112,e.rng.choice([dark,dark,cedar]))
        ax.box(timber,x+.172*side,6.049,g+.886,.191,.563,1.695,f.iron)
        for j in range(16):
            ax.box(timber,x+.282*side,6.049,g+.109+.101*j,.049,.514,.039,cedar)
    e.asset('Red rake, dark cedar gables and standing seams',timber)
    door=Form()
    for i,x,c in [(354,.709,7.451),(228,20.342,7.653)]:
        d=-1 if i==354 else 1
        ax.box(door,x,c,z+1.124,.199,1.229,2.248,dark)
        ax.box(door,x+d*.132,c,z+1.102,.081,1.067,2.174,green)
        ax.box(door,x+d*.177,c,z+1.489,.052,.781,.919,f.glass[3])
        ax.box(door,x+d*.233,c-.431,z+1.061,.093,.116,.047,f.silver)
        e.stats['doors'][str(i)]=1
    ax.box(door,.394,7.451,z+.042,.971,1.253,.147,walk)
    ax.box(door,.371,7.451,z+2.714,.824,1.277,.638,white)
    w=Face(p[8],p[5])
    f.ribbon(door,w,w.length-3.865,3.879,z+1.962,1.132,4,frame=dark)
    w.box(door,w.length-3.865,.374,z+1.953,3.879,.146,.054,f.silver)
    ax.box(door,-.162,6.354,z+2.501,.237,.399,.244,f.ash)
    ax.box(door,-.182,6.354,z+2.328,.222,.332,.178,opal)
    ax.box(door,-.091,10.024,z+2.049,.124,2.677,.936,paper)
    e.text('Farm Centre',*ax.v(-.164,10.024,z+2.156),2.041,f.iron,ax.angle+pi)
    e.text('ubcfarm',*ax.v(-.164,10.631,z+1.819),.739,green,ax.angle+pi)
    e.asset('Farm Centre entry 354 and return 228',door,.006)
    stones=Form()
    for j in range(31):
        x=e.rng.uniform(-1.217,-.547)
        v=e.rng.uniform(.218,5.967)
        h=ax.ground(x,v)
        stones.crown(ax.v(x,v,h+.113),(.228,.239,.197),e.rng.choice([walk,rubble,cast]),e.rng,1)
        for i in range(3):
            stones.crown(ax.v(x+.073,v+i*.151,h+.186),(.173,.181,.237),e.rng.choice(foliage),e.rng,1)
    e.asset('Stone and perennial border',stones)
    # Market roof projects across the open selling floor. Keep the mapped
    # approach centred at local y 6.30 clear of stands and columns.
    shell=Form()
    e.body(shell,[q[5],sx.xy(7.76,0),sx.xy(7.76,11.979),q[8]],y-1.141,top-.289,cream,grey,cast)
    e.body(shell,q[:4],y-.968,y+2.865,cream,grey,cast)
    e.asset('Market rear and separate field shed',shell,solid=True)
    truss=Form()
    sx.box(truss,7.066,5.991,top-.153,14.536,12.437,.246,grey)
    for j in range(66):
        sx.box(truss,7.066,-.118+j*.188,top-.028,14.571,.059,.083,f.silver)
    for j in range(5):
        v=.193+2.904*j
        for h in (top-.706,top-.289):
            sx.box(truss,10.875,v,h,6.295,.062,.072,f.pale)
        for i in range(14):
            a=7.801+i*.432
            truss.stem(sx.v(a,v,top-(.695 if i%2 else .287)),
                       sx.v(a+.432,v,top-(.287 if i%2 else .695)),.024,.024,f.pale,8)
    for v in (.237,3.111,8.871,11.765):
        h=sx.ground(13.776,v)
        sx.box(truss,13.776,v,(top+h-.496)/2,.149,.153,top-h-.484,f.silver)
        sx.box(truss,13.776,v,h+.124,.267,.269,.297,cast)
        sx.collider('Market post',13.776,v,(top+h)/2,.174,.174,top-h)
    for x in (8.033,10.952,13.771):
        sx.box(truss,x,5.996,top-.727,.132,11.987,.153,f.pale)
    for i in range(4):
        w=Face(q[i],q[(i+1)%4])
        f.ribbed(truss,w,w.length/2,w.length,y+.157,y+2.712,cream)
        w.box(truss,w.length/2,.057,y+2.754,w.length+.087,.336,.241,grey)
    e.asset('Open canopy and web joists',truss)
    # Simplified original sun, fields and small market tents painted in relief.
    art=Form()
    palette=[e.paint('Farm colour '+str(i),c,.782,.009) for i,c in enumerate(
        [(.522,.057,.024),(.706,.153,.041),(.871,.383,.039),(.974,.653,.114),
         (.095,.384,.319),(.058,.198,.156),(.141,.212,.282)])]
    sx.box(art,7.791,5.991,y+2.122,.083,11.929,4.312,palette[0])
    for j in range(3):
        r=2.109-j*.391
        ring=[sx.v(7.841+.013*j,6.294+r*cos(i*pi/32),y+1.829+r*sin(i*pi/32)) for i in range(33)]
        art.add(ring,[tuple(range(33))],palette[1+j])
    sx.box(art,7.869,5.989,y+.897,.057,11.932,1.897,palette[4])
    for j in range(9):
        a=j*1.281+.157
        h=e.rng.uniform(1.051,1.761)
        sx.box(art,7.947,a+.574,y+h/2,.081,1.118,h,palette[5 if j%3 else 1])
        art.add([sx.v(8.003,v,y+t) for v,t in [(a-.045,h),(a+1.191,h),(a+.574,h+.389)]],
                [(0,1,2)],paper if j%2 else palette[6])
        sx.box(art,8.009,a+.565,y+h*.449,.049,.491,h*.882,palette[6])
    e.text('UBC FARM',*sx.v(7.921,6.294,y+2.626),3.819,green,sx.angle)
    e.asset('Sunrise and farm stalls mural',art)
    goods=Form()
    for i,v in enumerate((1.695,10.323)):
        sx.box(goods,11.027,v,y+.864,1.162,2.499,.081,pine)
        sx.collider('Timber table',11.027,v,y+.464,1.137,2.463,.932)
        for d in (-1,1):
            for side in (-1,1):
                sx.box(goods,11.027+d*.448,v+side*1.079,y+.418,.091,.086,.861,cedar)
        for j in range(4):
            t=v+(j-1.5)*.594
            for s in (-1,1):
                sx.box(goods,11.029+s*.398,t,y+1.011,.035,.523,.224,cedar)
                sx.box(goods,11.029,t+s*.253,y+1.011,.818,.043,.218,cedar)
            for m in range(32):
                a=e.rng.uniform(10.714,11.351)
                b=e.rng.uniform(t-.177,t+.177)
                tone=e.rng.choice(foliage if i else palette[j%3:j%3+2])
                goods.crown(sx.v(a,b,y+e.rng.uniform(1.047,1.191)),(.079,.086,.093 if not i else .143),tone,e.rng,1)
    e.asset('Market tables, timber crates and produce',goods)
    return e.finish([ax.view('FarmFront',-11.219,8.189,.014,6.114,z+2.383,22.238),
                     sx.view('FarmLane',22.779,7.723,8.346,6.298,y+2.193,21.741)],
                    uids=[UID,MARKET],farm_high_m=round(high,3),market_high_m=round(top,3))

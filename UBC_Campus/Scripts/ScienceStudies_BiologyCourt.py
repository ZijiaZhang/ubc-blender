"""Inner and east elevations of Biological Sciences plus the east end of AERL.

The earlier BiologyMall west and north elevations remain in place.
Retire the BIOL survey shell and old campus envelope on assembly.
The courtyard can be approached from the east through the survey gap.
"""
from math import cos, sin, pi, hypot
from mathutils import Vector
from Maquette import Form
from Mall_Biology import SCANS as BIO_SCANS
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='BiologyCourtMall'
UID='VBL10409'
AERL='VBL10087'
VIEWS=('BiologyEast','BiologyCourt','AquaticEast')
TINTS={'Washed':(1.436,1.371,1.254),'Panel':(1.871,1.855,1.819),
       'White brick':(1.758,1.706,1.598),'Weathering':(.807,.772,.696)}
SCANS={**ESB_SCANS,**BIO_SCANS,**{'BIOC | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((46.438,-327.267),(46.446,-325.025),(46.443,-310.315),(46.439,-307.698),
      (-29.032,-307.726),(-29.019,-312.889),(-29.385,-312.898),(-29.384,-312.266),
      (-45.957,-312.176),(-45.958,-329.482),(-50.849,-329.471),(-50.724,-340.445),
      (-52.225,-341.379),(-52.206,-342.456),(-50.870,-343.424),(-50.973,-376.807),
      (-52.333,-377.907),(-52.316,-378.935),(-50.842,-380.113),(-50.942,-413.861),
      (-52.190,-414.545),(-52.174,-415.529),(-50.816,-416.888),(-50.854,-427.201),
      (-31.012,-427.206),(-31.011,-408.327),(-26.818,-408.336),(-26.818,-411.182),
      (31.183,-411.138),(31.184,-420.167),(41.867,-420.177),(41.930,-387.564),
      (31.242,-387.560),(31.250,-394.425),(29.710,-394.426),(29.710,-393.806),
      (23.577,-393.806),(20.261,-393.872),(-26.681,-393.854),(-26.681,-396.337),
      (-31.189,-396.337),(-31.215,-329.484),(-32.692,-329.476),(-32.694,-327.979),
      (-30.021,-325.263),(-28.667,-325.263),(-28.669,-327.070),(1.050,-327.080),
      (1.043,-344.979),(3.578,-344.980),(3.564,-383.859),(20.264,-383.865),
      (23.597,-383.734),(40.704,-383.742),(40.679,-331.966),(23.937,-331.975),
      (23.950,-326.431),(24.696,-326.431),(24.695,-327.328))
EAST=((-51.537,-454.169),(17.910,-454.141),(17.968,-444.893),(16.352,-444.893),
      (16.351,-433.553),(-49.857,-433.563),(-49.856,-444.791),(-51.527,-444.792))


def build(scene):
    e=Exterior(scene,'BIOL',UID,'431 | Biological Sciences · inner court and east returns',MODULE)
    e.col['second_uid']=AERL
    e.col['sources']='UBC Vancouver survey and renewal photographs, HDR, Diamond Schmitt, CEI and UBC project plans'
    p,high=e.survey(RING)
    e.code,e.uid='AERL',AERL
    q,lower=e.survey(EAST)
    e.code,e.uid='BIOC',UID
    cast,white,brick,rain=[e.scan(k,v) for k,v in TINTS.items()]
    f=Facade(e)
    porcelain=e.use('IBLC | Porcelain')
    wood=e.use('Biology | Cedar',2.91)
    opal=e.use('Barber | Opal')
    dark=e.use('Garden | Slate')
    silver=e.use('Garden | Aluminium')
    glass=e.paint('Jade',(.148,.263,.289),.193,.559)
    shadow=e.paint('Ink',(.014,.021,.029),.287,.518)
    frit=e.paint('Ceramic',(.518,.572,.579),.423,.273)
    silvered=e.paint('Silvered panel',(.493,.531,.564),.433,.334)
    grey=e.paint('Blue grey',(.246,.294,.319),.359,.359)
    foliage=[e.paint('Leaves '+str(i),c,.714,.023) for i,c in enumerate([
        (.068,.116,.029),(.142,.184,.052),(.043,.078,.023),(.249,.177,.058),
        (.357,.041,.032),(.219,.019,.008),(.496,.068,.036)])]
    def side(i,j=None):
        return Face(p[i],p[(i+1)%len(p) if j is None else j])
    # The old survey maximum backed every wing. Preserve support behind
    # BiologyMall's two façades and its filled northwest entrance. The
    # southern laboratory and its workshop step down in the 2022 surface.
    clay=e.paint('Salmon masonry',(.396,.207,.162),.692,.041)
    oxide=e.paint('Wet steel',(.237,.131,.076),.503,.327)
    for label,pts,h,k in [
        ('North, west and teaching wing backing',p[:26]+p[40:],high,cast),
        ('Zoology backing',p[25:29]+p[33:41],105.864,brick),
        ('Workshop backing',p[28:34],97.117,clay)]:
        backing=Form()
        e.body(backing,pts,86.073,h,k,grey,rain)
        obj=e.asset(label,backing,solid=True)
        obj['replaces_uid']=UID
    def screen(w,label):
        top=Form()
        L=w.length
        w.box(top,L/2,.209,111.619,L,.159,high-109.475,dark)
        n=max(1,round(L/.256))
        for j in range(n):
            w.box(top,(j+.5)*L/n,.334,111.716,.047,.146,high-109.722,grey)
        w.box(top,L/2,.267,high-.017,L+.111,.453,.127,f.silver)
        e.asset(label+' roof screen',top)

    def pattern(batch,w,t,d,z,r):
        # Small branching frit clusters, each formed of four tapered strokes.
        for j in range(4):
            phi=r+j*1.577
            u=cos(phi)*.066
            v=sin(phi)*.067
            batch.add([w.pt(t-v*.197,d,z+u*.197),w.pt(t+u,d,z+v),
                       w.pt(t+v*.197,d,z-u*.197)],[(0,1,2)],frit)

    def newer(w,label,wide=0,projected=False,lower_glass=True):
        L=w.length
        skin,seams=Form(),Form()
        lo=90.317 if projected else 89.234
        w.box(skin,L/2,.193,(lo+108.978)/2,L,.196,108.978-lo,shadow)
        # Ground clerestory and black soffit. Paving remains on the original TIN.
        count=max(1,round(L/1.294))
        for j in range(count):
            t=(j+.5)*L/count
            finish=e.rng.choice(f.glass) if lower_glass or j%4==1 else cast
            w.box(skin,t,.346,(lo+93.717)/2,L/count-.043,.079,93.721-lo,finish)
            w.box(skin,t,.404,93.013,L/count-.026,.044,.061,silver)
        w.box(skin,L/2,.681,93.981,L,.946,.464,dark)
        d=.752 if projected else .437
        n=16 if label=='East teaching elevation' else max(1,round((L-wide)/3.317))
        pitch=(L-wide)/n
        for j in range(n):
            a=j*pitch
            t=a+pitch/2
            if not projected:
                w.box(skin,a+pitch*.346,d,101.857,pitch*.681,.248,15.387,white)
                for k in range(16):
                    w.box(skin,a+pitch*.346,d+.131,94.468+k*.936,pitch*.674,.019,.017,silvered)
                t=a+.844*pitch
            b=pitch if projected else pitch*.296
            for k in range(4):
                z=94.289+k*3.782
                pieces=2 if projected else 1
                for r in range(pieces):
                    u=t+b*((r+.5)/pieces-.5)
                    w.box(skin,u,d+.027,z+1.865,b/pieces-.038,.127,3.757,
                          glass if (j+r+k)%3 else f.glass[2])
                    w.box(skin,u+b/(2*pieces),d+.099,z+1.856,.047,.144,3.814,f.silver)
                    e.stats['windows']+=1
                    if projected and (j+r)%3==1:
                        w.box(skin,u,d+.115,z+1.851,b/pieces-.088,.047,3.638,silvered)
                    for seg in range(6 if projected else 4):
                        for line in range(5):
                            x=u+(seg+.5-(3 if projected else 2))*.205
                            pattern(seams,w,x,d+.168,z+.172+line*.197,e.rng.random()*pi)
                w.box(skin,t,d+.121,z+.996,b,.044,.049,silver)
            if projected:
                w.box(skin,t,d+.151,107.781,b,.095,3.618,f.glass[1])
        if wide>0:
            end=L-wide/2
            for k in range(4):
                f.ribbon(skin,w,end,wide-.039,96.114+k*3.819,3.771,max(2,round(wide/1.242)),frame=silver)
        if projected:
            for u in (0,L):
                w.box(skin,u,.992,100.257,.343,2.137,12.516,dark)
            for z in (94.224,106.278):
                w.box(skin,L/2,.989,z,L+.278,2.154,.346,dark)
            for j in range(round(L/.157)):
                w.box(skin,(j+.5)*.157,1.024,94.021,.146,1.918,.121,wood)
        w.box(skin,L/2,.354,109.481,L+.063,.652,.188,porcelain)
        e.asset(label+' panels and glazed bands',skin)
        e.asset(label+' printed patterns',seams)
        screen(w,label)

    newer(side(47),'Projecting glass box',projected=True)
    newer(side(49),'White teaching wing',wide=4.931)
    newer(side(53),'East teaching elevation',wide=5.718,lower_glass=False)
    newer(side(54),'Upper return',wide=3.249,lower_glass=False)
    newer(side(50,53),'South teaching elevation',wide=7.446,lower_glass=False)

    def old(w,label):
        L=w.length
        n=max(1,round(L/3.572))
        pitch=L/n
        form=Form()
        w.box(form,L/2,.177,99.909,L,.174,22.162,shadow)
        w.box(form,L/2,.394,109.657,L+.057,1.023,1.791,cast)
        w.box(form,L/2,.573,110.584,L+.143,1.421,.073,silver)
        w.box(form,L/2,.346,112.129,L,.447,3.197,silvered)
        for j in range(n):
            t=(j+.5)*pitch
            w.box(form,t,.431,99.396,pitch-1.149,.341,18.841,cast)
            w.box(form,t,.431,89.829,pitch-1.187,.317,.359,rain)
            for k in range(11):
                w.box(form,t,.615,90.318+1.654*k,pitch-1.188,.029,.012,rain)
            for s in (-1,1):
                v=t+s*(pitch/2-.298)
                for k in range(4):
                    h=89.744+k*4.737
                    w.box(form,v,.283,h+2.317,.492,.082,4.618,e.rng.choice(f.glass))
                    w.box(form,v,.332,h+.651,.501,.067,1.203,grey)
                    w.box(form,v,.396,h+1.258,.489,.095,.046,silver)
                    w.box(form,v,.396,h+3.644,.489,.095,.046,silver)
                    e.stats['windows']+=1
                w.box(form,v+.256*s,.457,99.348,.042,.169,18.721,silver)
                w.box(form,v,.941,108.831,.154,1.088,.214,rain)
            w.box(form,t-pitch/2,.589,112.114,.026,.101,3.129,f.silver)
        e.asset(label,form)

    old(side(40),'Historic courtyard piers')
    old(side(46),'Northern courtyard slots')
    old(side(23),'West wing south end')
    old(side(24),'Research lane corner')
    old(side(0,3),'North wing east end')
    def ribbon_return(w,label,rows,top=105.864,balcony=False):
        form=Form()
        L=w.length
        w.box(form,L/2,.108,(88.02+top)/2,L,.186,top-88.02,brick)
        n=max(1,round(L/5.687))
        pitch=L/n
        for j in range(n):
            u=(j+.5)*pitch
            for r in range(rows):
                z=91.249+r*3.789
                f.ribbon(form,w,u,pitch-.347,z,1.873,6,frame=f.silver)
                w.box(form,u,.393,z+.313,pitch-.342,.134,.054,f.silver)
                w.box(form,u,.211,z-1.337,pitch-.041,.158,.614,white)
            w.box(form,u-pitch/2,.223,97.301,.217,.168,15.931,white)
        w.box(form,L/2,.231,top-.194,L,.417,.393,white)
        w.box(form,L/2,.198,top+.028,L+.148,.564,.076,f.silver)
        if balcony:
            for z in (93.194,96.982):
                w.box(form,L/2,.889,z,L,1.673,.166,cast)
                w.box(form,L/2,1.691,z,L,.151,.269,white)
                for j in range(n*3+1):
                    w.post(form,L*j/(n*3),1.663,z,z+.987,.023,f.silver,8)
                for j in range(3):
                    w.box(form,L/2,1.663,z+.967-j*.29,L,.049,.049,f.silver)
        e.asset(label,form)

    ribbon_return(side(27),'Zoology · south facade',4,balcony=True)
    ribbon_return(side(35,38),'Zoology · court facade',3)
    for i,j,name in [(55,56,'Eastern inset'),(58,0,'North link')]:
        newer(side(i,j),name,lower_glass=False)
    returns=Form()
    for i in (25,26,33,34,38,39,41,42,43,44,45,48,56,57):
        w=side(i)
        top=105.864 if i<40 else high
        w.box(returns,w.length/2,.197,(top+88.013)/2,w.length+.063,.234,top-88.013,rain if i==48 else cast)
        for j in range(round((top-89.496)/2.022)):
            w.box(returns,w.length/2,.325,89.496+2.022*j,w.length,.038,.016,grey)
    e.asset('Inset reveals and short returns',returns)
    workshop=Form()
    for i in (28,29,30,31,32):
        w=side(i)
        L=w.length
        w.box(workshop,L/2,.122,93.052,L,.301,7.983,clay)
        w.box(workshop,L/2,.094,97.071,L+.084,.406,.283,f.silver)
        w.box(workshop,L/2,.193,89.118,L,.239,1.539,rain)
        for j in range(75):
            w.box(workshop,L/2,.278,89.973+j*.093,L,.024,.008,cast)
        if i==30:
            for j in range(5):
                u=(j+.5)*L/5
                f.ribbon(workshop,w,u,L/5-1.256,94.939,1.277,5,frame=f.silver)
    e.asset('Pink service wing',workshop)
    w=side(30)
    stairs=Form()
    t0=e.ground(*w.pt(12.792,1.104,0).xy)
    stair_end=t0+2.127
    for j in range(13):
        u=12.792+j*.308
        t=t0+(j+1)*2.127/13
        w.box(stairs,u,1.409,t-.052,.314,1.626,.104,oxide)
        for v in (.644,2.171):
            w.post(stairs,u,v,t,t+1.021,.022,f.silver,8)
    for v in (.644,2.171):
        stairs.stem(w.pt(12.792,v,t0+1.179),w.pt(16.488,v,stair_end+1.022),.037,.037,f.silver,10)
        stairs.stem(w.pt(12.792,v,t0+.014),w.pt(16.488,v,stair_end-.145),.094,.094,oxide,8)
        w.post(stairs,18.577,v,t0-.249,stair_end,.083,oxide,8)
    w.box(stairs,17.679,1.309,stair_end-.102,2.076,2.246,.204,oxide)
    w.box(stairs,17.618,.376,stair_end+1.139,1.343,.163,2.278,f.iron)
    e.asset('Workshop steel steps and landing',stairs,solid=True)
    # The elevated glazed crossing at the court exit has an open soffit.
    bridge=Form()
    for z in (94.504,98.026):
        bridge.box((21.943,-388.862,z),(3.412,10.223,.184),silvered)
    for x in (20.364,23.523):
        for j in range(8):
            y=-393.179+j*1.234
            bridge.box((x,y,96.264),(.083,1.206,3.369),f.glass[(j+2)%5])
            bridge.box((x,y-.606,96.264),(.144,.057,3.412),f.silver)
        bridge.box((x,-388.863,96.385),(.135,10.097,.073),silver)
    e.asset('South link over court opening',bridge,solid=True)
    # Standalone east wall on AERL closes the end between the original
    # northern ribbon and the deep solar bays along the shared arcade.
    end=Form()
    for i in (1,2,3):
        w=Face(q[i],q[i+1])
        L=w.length
        w.box(end,L/2,.186,(90.472+lower)/2,L,.221,lower-90.472,brick)
        w.box(end,L/2,.277,92.661,L,.232,.981,rain)
        w.box(end,L/2,.238,lower-.092,L+.123,.473,.241,white)
        for j in range(1,round((lower-92.884)/.093)):
            w.box(end,L/2,.301,92.892+j*.093,L,.016,.006,cast)
        if i==3:
            for s in (-1,1):
                for j in range(4):
                    f.ribbon(end,w,L-.921-(s+1)*.571,1.019,95.341+j*4.478,2.252,1,frame=f.silver)
        if i==2:
            for j in range(4):
                f.ribbon(end,w,L/2,L-.083,95.214+j*4.529,4.478,2,frame=f.silver)
    e.asset('AERL · east end masonry and vertical screen',end)
    # The central paved area ends well before the west garden bank. Keep
    # branches, benches and planting strips off routes 5512 and 5518–5520.
    beds=[(-6.377,-340.287,4.421,1.788),(-6.961,-349.521,4.877,1.922),
          (-13.827,-361.83,5.639,1.906),(-19.211,-354.316,1.787,6.013)]
    def garden(x,y):
        return any(abs(x-a)<c/2+.421 and abs(y-b)<d/2+.382 for a,b,c,d in beds)
    court=Form()
    tones=[e.use('Earth | Broom finish',3.33),cast,white]
    for i in range(23):
        for j in range(41):
            x=-21.381+i*1.003
            y=-370.018+j*.992
            if garden(x+.502,y+.496) or (x<-19 and y<-360):
                continue
            uv=[(x,y),(x+.991,y),(x+.991,y+.979),(x,y+.979)]
            court.add([(a,b,e.ground(a,b)+.017) for a,b in uv],
                      [(0,1,2),(0,2,3)],e.rng.choice([tones[0],tones[0],tones[0],tones[1]]))
            e.stats['pavers']+=1
    e.asset('Court paving saw cuts',court)
    trim,plant=Form(),Form()
    for i,(x,y,a,b) in enumerate(beds):
        for j in range(2):
            for s in (-1,1):
                h=((a if j else b)*.5)
                n=max(2,round(h/.372))
                for k in range(n):
                    t=h*((2*k+1)/n-1)
                    u,v=(x+t,y+s*b/2) if j else (x+s*a/2,y+t)
                    trim.box((u,v,e.ground(u,v)+.051),
                             (2*h/n+.017,.071,.176) if j else (.071,2*h/n+.017,.176),dark)
        for j in range(91):
            u=x+e.rng.uniform(-.451,.451)*a
            v=y+e.rng.uniform(-.451,.451)*b
            z=e.ground(u,v)
            plant.crown((u,v,z+.106),(.228,.214,.213),e.rng.choice(foliage[:4]),e.rng,1)
        if i<3:
            z=e.ground(x,y)
            start=Vector((x,y,z-.086))
            fork=Vector((x+.105,y-.076,z+1.352))
            plant.stem(start,fork,.092,.063,wood,10)
            for k in range(11):
                angle=k*2.399+.781*i
                length=e.rng.uniform(.413,.896)
                tip=fork+Vector((length*cos(angle),length*sin(angle),e.rng.uniform(.361,1.911)))
                plant.stem(fork,tip,.043,.019,wood,7)
                for n in range(5):
                    a0=e.rng.uniform(0,pi*2)
                    tip2=tip+Vector((.384*cos(a0),.384*sin(a0),.396))
                    plant.stem(tip,tip2,.017,.007,wood,5)
                    plant.crown(tip2,(.431,.395,.471),e.rng.choice(foliage[4:]),e.rng,1)
                    for k0 in range(31):
                        a1=e.rng.uniform(0,pi*2)
                        r=e.rng.uniform(.199,.498)
                        pt=tip2+Vector((r*cos(a1),r*sin(a1),e.rng.uniform(-.317,.368)))
                        plant.add([pt+Vector(v) for v in [(-.081,0,.027),(.039,-.051,.078),
                                   (.108,.021,-.016),(.011,.074,-.013)]],[(0,1,2),(0,2,3)],e.rng.choice(foliage[4:]))
    e.asset('Thin steel planter edges',trim)
    e.asset('Three red maples and low drifts',plant)
    seats=Form()
    for x,y in [(-6.377,-341.647),(-6.961,-350.971),(-13.827,-363.224)]:
        h=e.ground(x,y)
        for j in range(7):
            seats.box((x,y-.287+j*.096,h+.464),(3.287,.087,.071),wood)
        for s in (-1,1):
            seats.box((x+s*1.193,y,h+.172),(.267,.497,.517),cast)
        e.collider('Timber bench',(x,y,h+.256),(3.299,.637,.517))
    for x,y in [(-3.079,-346.147),(-17.142,-361.285)]:
        h=e.ground(x,y)
        seats.stem((x,y,h-.041),(x,y,h+4.051),.073,.051,dark,10)
        seats.stem((x,y,h+4.037),(x,y,h+4.166),.271,.278,opal,18)
        seats.stem((x,y,h+4.153),(x,y,h+4.237),.329,.318,dark,18)
    e.asset('Court timber seats and low luminaires',seats,.004)
    return e.finish([('BiologyEast',48.324,-346.957,(40.664,-355.428,96.617),17.251),
                     ('BiologyCourt',-24.719,-344.137,(1.174,-351.613,98.041),19.318),
                     ('AquaticEast',22.841,-455.385,(16.989,-442.729,99.172),17.673)],
                    uids=[UID,AERL],garden_maples=3)

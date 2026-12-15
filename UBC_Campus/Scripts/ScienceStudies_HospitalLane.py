"""Hospital Lane between the south wall of IRC and the KPAV receiving apron."""
from math import pi
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_StormGarden import hydrant,strip
from ScienceStudies_Volkoff import wheeler

MODULE='HospitalLaneProps'
UID='VBL10102'
KPAV='VBL10318'
VIEWS=('HospitalService','HospitalApron')


def screen(e,x,wall,rail,mesh,zinc):
    """Freestanding end panel, clipped expanded metal inside the welded rails."""
    frame,wire=Form(),Form()
    y=wall-1.454
    z=max(e.ground(x,y),e.ground(x,wall))
    width=1.416
    height=1.915
    for i in range(4):
        v=y+i*width/3
        h=z+.108+i*height/3
        edge=i in (0,3)
        t=.049 if edge else .024
        frame.box((x,v,z+1.063),(.06,t,1.958),rail)
        frame.box((x,y+width*.5,h),(.054,width,t),rail)
        if edge:
            b=e.ground(x,v)
            frame.box((x,v,b+.049),(.158,.133,.18),rail)
            for q in (-.053,.053):
                frame.stem((x+q,v,b+.13),(x+q,v,b+.153),.014,.013,zinc,6)
    # Clip both diagonal families before making individual metal strands.
    for side in (-1,1):
        for j in range(-37,38):
            k=j*.048
            lo=max(.012,(-height/2-k)/1.23+width/2)
            hi=min(width-.012,(height/2-k)/1.23+width/2)
            if hi-lo<.013:continue
            def strand(u):
                return (x+side*.0026,y+u,z+.108+height/2+side*(k+(u-width/2)*1.23))
            wire.stem(strand(lo),strand(hi),.0033,.0033,mesh,5)
    e.asset('Service screen frame',frame,.003)
    e.asset('Expanded steel diamonds',wire)
    e.collider('Panel',(x,y+.708,z+1.007),(.099,1.459,2.05))


def rolloff(e,x,y,tone,lip,steel,dark,rust,inner,white):
    """Open skip standing longitudinally, north end gate facing the lane."""
    f,w=Form(),Form()
    z=e.ground(x,y)
    def box(u,v,h,a,b,c,k):
        f.box((x+u,y+v,z+h),(a,b,c),k)
    box(0,0,.298,2.266,5.68,.106,dark)
    box(0,0,.363,2.11,5.48,.031,inner)
    for s in (-1,1):
        box(.872*s,0,.238,.147,5.731,.163,steel)
        box(1.103*s,0,1.116,.065,5.655,1.593,tone)
        box(1.063*s,0,1.132,.02,5.488,1.541,inner)
        box(1.108*s,0,1.94,.145,5.817,.129,lip)
        for h in (.423,.914,1.414):
            box(1.148*s,0,h,.092,5.654,.116,tone)
        for v in (-2.738,2.738):
            box(1.142*s,v,1.093,.122,.127,1.644,lip)
        for v in (-2.468,2.463):
            a=x+s*.872
            b=y+v
            c=e.ground(a,b)+.143
            f.stem((a-.134,b,c),(a+.134,b,c),.146,.146,dark,14)
            f.stem((a-.146,b,c),(a+.146,b,c),.087,.087,steel,12)
        box(0,2.786*s,1.126,2.15,.074,1.577,tone)
        box(0,2.738*s,1.115,2.103,.027,1.529,inner)
        box(0,2.822*s,1.948,2.103,.147,.116,lip)
        box(0,2.823*s,.382,2.172,.101,.143,lip)
        for i in range(-3,4):
            box(i*.285,2.832*s,1.124,.099,.073,1.359,tone)
        # Scabbed paint and bare patches under the upper lip.
        for _ in range(42):
            v=e.rng.uniform(-2.653,2.654)
            h=z+e.rng.uniform(1.889,1.995)
            q=e.rng.uniform(.007,.081)
            a=x+s*1.182
            w.add([(a,y+v-q,h),(a,y+v+q,h),(a,y+v,h+.014)],
                  [(0,1,2) if s>0 else (2,1,0)],e.rng.choice((rust,steel,inner)))
    for u in (-.994,.994):
        f.stem((x+u,y+2.912,z+.456),(x+u,y+2.912,z+1.919),.028,.028,steel,9)
        for h in (.558,1.207,1.788):
            box(u,2.873,h,.127,.131,.094,lip)
        box(u*.814,2.923,.794,.395,.058,.066,dark)
    box(0,2.878,1.315,.732,.038,.368,dark)
    for u in (-.309,.309):
        for h in (1.175,1.455):
            box(u,2.902,h,.024,.016,.025,steel)
    for u in (-.694,.694):
        box(u,2.904,1.945,.292,.025,.062,white)
    e.asset('Receiving apron container',f,.007)
    e.asset('Exposed metal on skip rim',w)
    e.collider('Apron container',(x,y,z+1.015),(2.399,5.839,1.997))


def build(scene):
    e=Exterior(scene,'IRC',UID,'636 | Hospital Lane · IRC and Koerner service aprons',MODULE)
    e.code='HOSP'
    e.col['sources']='UBCV routes 3783 and 7327, hardscape 560, Google May 2023 and July 2018'
    e.col['kpav_uid']=KPAV
    g=e.ground
    iron=e.use('Street | Graphite')
    steel=e.use('Garden | Aluminium')
    zinc=e.use('Garden | Pewter')
    dark=e.use('IBLC | Shadow')
    white=e.use('IBLC | Porcelain')
    pale=e.use('Science | Pale aggregate',1.79)
    cast=e.use('Science | Patched concrete',1.97)
    weather=e.use('Garden | Coping',2.329)
    masonry=e.use('Garden | Cast',2.981)
    opal=e.use('Southern | Opal globe')
    yellow=e.paint('Worn curb',(.672,.411,.035),.608,.089)
    red=e.paint('Enamel',(.439,.039,.021),.418,.218)
    bright=e.paint('Reflective yellow',(.819,.803,.052),.399,.047)
    blue=e.paint('Blue cart',(.018,.081,.342),.514,.023)
    green=e.paint('Green cart',(.023,.158,.109),.558,.014)
    rubber=e.paint('Tyre',(.022,.025,.028),.733,.036)
    rust=e.paint('Oxidized edges',(.182,.068,.022),.696,.265)
    navy=e.paint('Receiving blue',(.009,.038,.147),.431,.215)
    lime=e.paint('Citron',(.427,.671,.046),.496,.227)
    faded=e.paint('Faded citron',(.498,.692,.092),.581,.208)
    inner=e.paint('Abraded steel',(.079,.092,.051),.693,.355)
    # Match the grade, slab edges and gutter of Woodward's 1039 at its
    # eastern end. Stop before 487 sweeps round the corner to 6797.
    path,wear=Form(),Form()
    for a,b,n,tones,h in ((-.791,.596,2,(pale,pale,cast),.025),
                           (-.984,-.801,1,(yellow,yellow,cast),.056),
                           (-1.342,-.991,1,(weather,masonry),.019)):
        strip(e,path,(273.682,-516.136+a),(308.29,-516.157+a),
              (308.29,-516.157+b),(273.682,-516.136+b),28,n,tones,h)
    for _ in range(249):
        x=e.rng.uniform(273.76,308.21)
        y=e.rng.uniform(-517.088,-516.981)
        z=g(x,y)+.063
        a=e.rng.uniform(.006,.041)
        wear.add([(x-a,y,z),(x+a,y-.004,z),(x+a*.17,y+.023,z+.002)],
                 [(0,1,2)],e.rng.choice((cast,weather,masonry)))
    e.asset('IRC sidewalk and gutter',path)
    e.asset('Curb flakes',wear)
    def wall(x):return -513.821+(x-285.015)*.034/24.502
    for x in (287.31,308.826):
        screen(e,x,wall(x),iron,iron,zinc)
    bins=Form()
    for x,k in ((287.886,blue),(288.645,blue),(289.385,green)):
        wheeler(e,bins,x,-514.482,k,k,rubber,white)
    e.asset('IRC collection carts',bins,.003)
    lamps=Form()
    for x,h in ((286.852,4.112),(297.544,4.029),(306.732,4.121)):
        y=wall(x)
        z=g(x,y-.19)+h
        def p(u,v,d):return (x+u,y-v,z+d)
        lamps.box(p(0,.078,-.199),(.169,.167,.224),iron)
        lamps.box(p(0,.168,-.199),(.142,.022,.173),zinc)
        lamps.stem(p(0,.073,-.19),p(0,.073,1.488),.016,.016,zinc,8)
        lamps.stem(p(0,.073,1.472),p(-1.86,.073,1.472),.016,.016,zinc,8)
        lamps.stem(p(-1.86,.073,1.472),p(-1.86,-.021,1.472),.016,.016,zinc,8)
        for u,d in ((0,.621),(0,1.382),(-.589,1.472),(-1.696,1.472)):
            lamps.box(p(u,.052,d),(.062,.109,.057),steel)
        lamps.stem(p(0,.063,.016),p(0,.327,.016),.039,.039,iron,9)
        lamps.stem(p(0,.327,-.094),p(0,.327,.084),.228,.103,zinc,16)
        lamps.stem(p(0,.327,-.128),p(0,.327,-.089),.235,.235,iron,16)
        lamps.stem(p(0,.327,-.191),p(0,.327,-.126),.149,.209,opal,16)
    e.asset('IRC conduits and shaded lamps',lamps,.002)
    fixtures=Form()
    hydrant(e,fixtures,305.24,-514.94,red,yellow,zinc,cast)
    x,y=309.284,-515.009
    z=g(x,y)
    fixtures.stem((x,y,z-.085),(x,y,z+2.862),.036,.036,zinc,10)
    fixtures.stem((x,y,z-.017),(x,y,z+.074),.112,.092,zinc,10)
    fixtures.box((x-.048,y,z+2.526),(.031,.586,.701),steel)
    fixtures.box((x-.066,y,z+2.526),(.009,.571,.683),dark)
    fixtures.box((x-.073,y,z+2.526),(.009,.544,.661),bright)
    def badge(u,h):return (x-.087,y+u,z+2.526+h)
    fixtures.stem((x-.081,y-.056,z+2.723),(x-.095,y-.056,z+2.723),.047,.047,dark,14)
    for chain,radius in ((((-.042,.121),(.008,-.025)),.04),
                         (((-.159,.016),(-.105,.089),(.081,.052),(.156,-.024)),.019),
                         (((-.154,-.204),(-.068,-.127),(.006,-.019),(.064,-.131),(.168,-.184)),.024)):
        for a,b in zip(chain,chain[1:]):
            fixtures.stem(badge(*a),badge(*b),radius,radius,dark,8)
    e.collider('Pedestrian post',(x,y,z+1.431),(.123,.123,2.874))
    e.asset('Pedestrian marker and fire hydrant',fixtures)
    # KPAV exterior only. The sign faces north and the cabinet and pipe sit
    # above the existing paired yellow leaves, not in their approaches.
    receiving=Form()
    receiving.box((299.27,-539.108,93.656),(2.603,.184,.972),zinc)
    receiving.box((299.27,-539.006,93.656),(2.562,.039,.931),navy)
    e.text('UBC Hospital',299.27,-538.978,93.833,1.951,white,pi/2)
    e.text('Receiving',299.27,-538.978,93.446,1.393,white,pi/2)
    receiving.box((290.741,-539.099,93.292),(.346,.231,.298),iron)
    for x in (289.298,292.196):
        receiving.stem((290.741,-539.029,93.273),(x,-539.029,93.273),.029,.029,iron,9)
        receiving.stem((x,-539.029,93.273),(x,-539.029,92.716),.028,.028,iron,9)
        receiving.box((x,-539.044,92.663),(.271,.292,.137),iron)
        receiving.box((x,-538.955,92.591),(.211,.108,.041),opal)
    e.asset('Hospital receiving plaque and door fixtures',receiving,.005)
    # Keep the pair fully on polygon 560 between the apron cut at x=297.8
    # and the start of the eastern planting at x=306.7.
    rolloff(e,299.561,-532.481,lime,faded,zinc,dark,rust,inner,white)
    rolloff(e,302.602,-532.259,faded,lime,zinc,dark,rust,inner,white)
    return e.finish([('HospitalService',278.224,-517.566,(294.384,-513.868,g(294.384,-513.868)+1.538),24.65),
                     ('HospitalApron',293.487,-520.366,(300.819,-532.816,g(300.819,-532.816)+1.497),25.17)],
                    uids=[UID,KPAV],screen_count=2,collection_carts=3,roll_offs=2)

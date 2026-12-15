"""Orca and Sturgeon House along Student Union Boulevard."""
from RecreationStudies_Fabric import Site
from RecreationStudies_Saltwater import Salt, scans

MODULE = 'SaltwaterSouthMall'
VIEWS = ('SaltwaterOrca','SaltwaterSturgeon')
SCANS = scans('QLCN')


def orca(c):
    s=c.s
    pts=[(304.842,-1.214),(363.095,-1.316),(363.086,14.233),(304.827,14.370)]
    walls=c.block(pts,True,92.345,7,113.164,116.37,(30.224,53.711,4.192,11.757))
    c.elevation(walls[0],17,7)
    c.elevation(walls[2],17,7,(2,14))
    c.end(walls[1],'slot')
    c.end(walls[3],'blank')
    p=c.p
    # Eastern two bays are recessed behind a sheltered pavement and columns.
    podium=p.mass(s,[(.154,.113),(51.217,.113),(51.217,7.316),(55.729,7.316),
                     (55.729,14.966),(.154,15.481)],85.54,92.044,s.tread)
    pin=(355.347,-1.302)
    # Keep the shop entrance clear of the return jamb.
    c.shop(podium[0],86.489,92.033,(((354.813,-1.302),2),),True)
    c.shop(podium[1],88.071,92.033)
    c.shop(podium[4],87.041,92.033,(((312.908,14.351),1),),True)
    s.stats['orca_corner_offset_m']=round(pin[0]-354.813,3)
    c.soffit(p,51.107,58.223,.042,7.611,92.051)
    c.soffit(p,55.715,58.223,7.61,15.534,92.048)
    for x,y in ((56.972,1.902),(56.921,12.775)):
        c.column(x,y,92.088)
    w=podium[0]
    red=s.basic('Cafe lettering',(.556,.021,.025),.416,.089)
    w.box(c.deck,.303,48.088,91.473,.443,4.036,.746,red)
    s.sign(w,48.088,91.477,.533,3.67,'Tim Hortons')
    w.box(c.deck,.135,44.576,91.371,.139,1.136,.316,s.dark)
    s.sign(w,44.576,91.37,.211,.861,'5965')
    for j in range(10):
        podium[3].box(c.deck,.038,3.456,89.914+.132*j,.107,2.171,.08,s.al)
    s.eye('SaltwaterOrca',368.027,-9.337,(348.762,-.397,96.581),21.2)


def canopy(c):
    s=c.s
    frame=s.basic('Pearl canopy frame',(.591,.618,.609),.36,.219)
    glass=[s.basic('Blue frit '+str(i),rgb,.223,.192) for i,rgb in enumerate(
           ((.284,.546,.628),(.372,.598,.645),(.136,.414,.523),(.227,.504,.613)))]
    x,y,z=392.318,-.494,93.808
    for j in range(5):
        v=y+1.096+j*2.952
        g=s.ground(397.393,v)
        for a in (-.14,.14):
            c.deck.box((397.393,v+a,(g+z)/2),(.267,.079,z-g+.148),frame)
        c.deck.box((397.397,v,(g+z)/2),(.178,.208,z-g+.073),s.pearl)
        s.solid('Frit canopy post',(397.393,v,(g+z)/2),(.27,.36,z-g+.087))
        c.deck.box((397.228,v,z-.908),(.12,.181,.227),s.al)
        c.deck.box((397.159,v,z-.904),(.025,.134,.177),c.opal)
        c.deck.box((395.057,v,z+.051),(5.64,.175,.151),frame)
        for u in (393.099,394.809,396.519):
            c.deck.stem((u,v,z-.166),(u,v,z+.038),.056,.056,s.rail,8)
    for i in range(4):
        for j in range(10):
            a,b=x+1.356*i,y+1.423*j
            points=[(u,v,z-.08) for u,v in ((a,b),(a+1.342,b),(a+1.342,b+1.411),(a,b+1.411))]
            for face in ((0,1,2),(0,2,3)):
                c.deck.add(points,[face,tuple(reversed(face))],s.rng.choice(glass))
    for i in range(5):
        c.deck.box((x+1.356*i,y+7.114,z-.047),(.044,14.23,.116),frame)
    for j in (0,10):
        c.deck.box((395.021,y+1.423*j,z-.032),(5.476,.07,.141),frame)
    # Seat slats run across the depth of a single curved-back concrete bench.
    g=s.ground(396.691,6.977)
    c.deck.box((396.992,6.977,g+.161),(.767,11.923,.503),s.tread)
    c.deck.box((397.302,6.977,g+.616),(.166,11.946,.601),s.tread)
    s.solid('Seat',(397.011,6.977,g+.35),(.778,11.923,.813))
    for j in range(136):
        y=1.106+.086*j
        k=s.rng.choice(c.wood)
        c.cedar.box((396.942,y,g+.451),(.657,.079,.069),k)
        s.beam((397.153,y,g+.459),(397.272,y,g+.948),.064,.078,k,c.cedar)


def sturgeon(c):
    s=c.s
    walls=c.block([(399.096,-1.483),(455.756,-1.477),(455.74,14.106),(399.096,13.915)],
                  False,94.584,9,119.238,122.07,(5.784,24.144,4.347,11.698))
    c.elevation(walls[0],17,9,(14,))
    c.elevation(walls[2],17,9,(12,14))
    c.end(walls[3],'triple')
    c.end(walls[1],'offset')
    p=c.p
    podium=p.rectangle(s,.818,55.938,1.255,15.387,88.819,94.283,s.stain)
    c.shop(podium[0],89.645,94.243,(((416.254,-.232),2),),True)
    c.shop(podium[1],90.641,94.248)
    c.shop(podium[2],89.759,94.246,(((406.464,14.108),1),((429.748,14.055),1),((442.66,14.161),1)),True)
    c.shop(podium[3],89.289,94.239)
    c.soffit(p,0,56.585,0,1.255,94.271)
    c.soffit(p,0,.842,1.255,15.463,94.27)
    c.soffit(p,55.928,56.57,1.255,15.443,94.271)
    w=podium[0]
    u=16.338
    w.box(c.deck,1.088,u,93.271,2.181,6.067,.125,s.pearl)
    w.box(c.deck,1.088,u,93.194,2.029,5.964,.043,c.opal)
    for i in range(6):
        w.box(c.deck,1.071,u-3.01+i*1.201,93.383,2.141,.047,.156,s.al)
    w.box(c.deck,.136,14.108,92.883,.128,1.316,.33,s.dark)
    s.sign(w,14.108,92.881,.208,1.051,'5955')
    for x in (19.814,20.989,22.164,23.339,24.514):
        y=-3.052
        z=s.ground(*p.xy(x,y))
        k=s.basic('Seat '+str(x),s.rng.choice(((.03,.27,.48),(.28,.461,.523),(.126,.392,.557))),.46)
        c.deck.stem(p.p(x,y,z-.027),p.p(x,y,z+.483),.291,.291,k,14)
        s.solid('Blue stool',p.p(x,y,z+.231),(.521,.519,.502))
    canopy(c)
    s.eye('SaltwaterSturgeon',390.225,-7.998,(410.475,1.598,97.942),20.9)


def build(scene):
    s=Site(scene,'QLCN','VBL10381',275,'Saltwater · Orca and Sturgeon',MODULE,
           'VBL10381 VBL10378. Hotson Architecture and Ryder DP19001. UBC 2023. Facade and landscape photos')
    s.stats.update(roof_peak_m=116.37,sturgeon_uid='VBL10378',sturgeon_top_m=122.07)
    c=Salt(s)
    orca(c)
    sturgeon(c)
    c.finish()
    return s.finish()


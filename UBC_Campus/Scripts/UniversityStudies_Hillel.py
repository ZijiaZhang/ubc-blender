"""Hillel House · 6145 Student Union Boulevard. Production pending testing."""
from math import cos,sin,pi
from UniversityStudies_Focal import Boulevard,SCANS


OUTLINE=((220.404,24.81),(220.396,64.31),(216.815,64.306),
         (216.783,57.942),(209.922,57.976),(209.895,24.862))


def build(scene):
    from Maquette import Form
    from mathutils import Matrix
    s=Boulevard(scene,'Hillel','278 | Student Union Boulevard · Hillel House',
                'HillelMall','VBL10361',(0.,0.),(1.,0.))
    s.col['sources']='UBC HILL · 720 · route 6746 · Acton Ostry HIL front, parkade, plaza, roof courtyard, north beacon'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    pear=s.paint('Lime edge',(.402,.664,.024),.411,.297)
    sepia=s.paint('Coffee plaque',(.084,.068,.051),.481,.131)
    bronze=s.paint('Bronze',(.069,.063,.051),.281,.554)
    moss=s.paint('Moss',(.064,.117,.027),.875,.0)
    clay,glass,trim,metal,wood,sign,paving,plant=(Form() for _ in range(8))
    views=trim,glass
    z0=86.218
    terrace=95.103
    top=101.009
    # Entry 720 is behind the 4.64 m southwest undercut.
    lower=(*OUTLINE[:5],(209.899,29.492),(211.997,29.482),(211.994,24.851))
    south=(OUTLINE[0],(220.402,34.58),(209.903,34.601),OUTLINE[5])
    north=((220.398,47.897),*OUTLINE[1:5],(209.913,47.927))
    s.shell('Lower masonry',lower,83.21,89.864,mortar,cast,cast)
    s.shell('South overhang',south,89.864,top-.061,mortar,pearl,cedar)
    s.shell('Terrace base',((220.402,34.58),(220.398,47.897),
                            (209.913,47.927),(209.903,34.601)),
            89.864,terrace,mortar,pave,cedar)
    s.shell('Upper north block',north,89.864,top-.061,mortar,pearl,cast)
    brick=(white,pearl,pearl,pearl)
    _,P,B,R=s.edge(OUTLINE[5],OUTLINE[0])
    # Front blade, sunshade and double stack of stair glass.
    for u,v,z,h in ((.021,2.085,89.865,100.823),(2.105,3.227,85.679,100.823),
                    (6.286,7.486,85.679,100.823),(7.486,10.507,85.679,89.853),
                    (3.227,6.286,85.679,87.022)):
        s.brick(clay,P,u,v,.039,z,h,brick)
    B(metal,5.239,.024,100.921,10.567,.233,.167,s.al)
    s.window(views,B,4.749,.081,2.952,87.12,100.641,2,s.al,94.197)
    for j in range(42):
        z=87.211+j*.322
        B(metal,4.746,.211,z,2.967,.281,.055,s.enamel if j%7 else s.al)
    for x in (3.253,4.747,6.248):B(metal,x,.239,93.952,.047,.189,13.576,s.al)
    B(sign,1.061,.148,90.95,2.094,.181,2.139,sepia)
    s.lettering(sign,'Hillel House',P(1.061,.251,90.218),R,1.527,s.opal)
    B(sign,2.659,.087,89.698,1.087,.094,.224,bronze)
    s.lettering(sign,'6145',P(2.66,.141,89.707),R,.507,s.opal)
    def stair_glass(a,b,w,lo,hi):
        L,Q,A,S=s.edge(a,b)
        levels=(lo,lo+(hi-lo)*.288,lo+(hi-lo)*.661,hi)
        for z,t in zip(levels,levels[1:]):
            s.window(views,A,w*.5,.064,w-.071,z+.042,t-.024,2 if w>1.96 else 1,bronze)
            A(metal,w*.5,.148,z+.021,w,.051,.06,s.enamel)
        A(trim,w*.5,.032,hi+.084,w+.011,.224,.166,s.al)
    stair_glass((217.386,24.825),OUTLINE[0],3.018,89.86,100.812)
    stair_glass(OUTLINE[0],OUTLINE[1],1.608,89.86,100.812)
    stair_glass(OUTLINE[1],OUTLINE[2],3.578,89.792,100.812)
    stair_glass((220.397,62.975),OUTLINE[1],1.335,89.792,100.812)
    stair_glass(OUTLINE[2],OUTLINE[3],1.284,89.792,100.812)
    # Recessed glass vestibule, timber leaf and the thin canopy edging.
    _,P,B,R=s.edge((209.899,29.492),(211.997,29.482))
    s.window(views,B,1.047,.062,2.003,z0,89.768,2,s.enamel,88.699)
    B(wood,1.327,.132,87.416,1.037,.079,2.392,cedar)
    B(metal,1.003,.224,87.448,.061,.068,1.227,bronze)
    s.stats['shop_doors']=1
    for x,y in ((210.284,25.277),(210.274,28.835)):
        wood.stem((x,y,z0-.278),(x,y,89.891),.165,.165,cast,16)
        s.proxy('Portico column',(x,y,87.94),(.373,.373,3.894))
        if y>26:
            for j in range(14):
                angle=j*2*pi/14
                wood.box((x+.196*cos(angle),y+.196*sin(angle),87.973),(.078,.036,2.973),
                         cedar,Matrix.Rotation(angle,3,'Z'))
    for j in range(33):
        wood.box((210.953,24.944+j*.137,89.843),(2.072,.131,.044),cedar if j%4 else teak)
    for j in range(4):
        glass.box((209.334,25.453+j*1.136,89.961),(1.109,1.124,.018),s.clear)
        metal.box((209.338,24.946+j*1.136,89.921),(1.147,.052,.097),pear)
    metal.box((209.915,27.188,89.897),(.097,4.631,.172),pear)

    # Parkade side, Brock Hall side and narrow north beacon return.
    for a,b,intervals in ((OUTLINE[0],OUTLINE[1],((1.633,9.738),(23.118,38.109))),
                          (OUTLINE[4],OUTLINE[5],((.028,9.954),(23.376,33.068))),
                          (OUTLINE[3],OUTLINE[4],((.031,6.821),)),
                          (OUTLINE[2],OUTLINE[3],((1.327,6.352),))):
        L,P,B,R=s.edge(a,b)
        for u,v in intervals:
            low=89.875 if a==OUTLINE[4] and u>20 else 84.366
            s.brick(clay,P,u,v,.027,low,100.834,brick)
            B(trim,(u+v)*.5,.031,100.918,v-u,.207,.149,s.al)
    for a,b in (((220.402,34.58),(220.398,47.897)),((209.913,47.927),(209.903,34.601))):
        L,P,B,R=s.edge(a,b)
        for z,t in ((86.337,89.665),(90.157,94.114)):
            s.window(views,B,L*.5,.06,L-.135,z,t,9,s.al,t-.756)
        B(trim,L*.5,.042,89.899,L,.114,.434,s.enamel)
        B(trim,L*.5,.059,94.581,L,.154,.807,s.enamel)
        # Lime welded wire edge on the central roof terrace.
        for j in range(13):B(metal,j*L/12,-.326,95.697,.047,.047,1.148,pear)
        for j in range(17):B(metal,L*.5,-.327,95.267+j*.063,L,.011,.011,pear)
        for j in range(154):B(metal,j*L/154,-.327,95.77,.009,.011,.96,pear)
        B(metal,L*.5,-.327,96.283,L,.052,.041,pear)
        s.proxy('Roof guard',P(L*.5,-.327,95.69),(L,.071,1.173),R)
    for a,b,n in (((220.402,34.58),(209.903,34.601),4),
                  ((209.913,47.927),(220.398,47.897),6)):
        L,P,B,R=s.edge(a,b)
        s.window(views,B,5.312,.073,7.563,terrace+.067,99.238,n,s.enamel)
        for u,v,z in ((0.,1.479,terrace),(9.151,L,terrace),(1.479,9.151,99.329)):
            s.brick(clay,P,u,v,.018,z,100.832,brick)
    for j in range(11):
        for k in range(14):
            paving.box((210.409+j*.95,35.079+k*.948,95.113),(.942,.939,.019),pave if k%4 else mortar)
    for a,b in ((OUTLINE[1],OUTLINE[2]),(OUTLINE[0],(220.404,26.453))):
        L,P,B,R=s.edge(a,b)
        s.brick(clay,P,0,L,.036,84.789,89.771,brick)

    # Irregular large pavers over moss, timber-capped concrete benches.
    s.strip(paving,209.983,211.923,9.515,29.447,2,17,pave,pearl)
    for j in range(10):
        x=212.68+j*.765
        for k in range(6):
            y=19.413+k*.925
            z=s.grade(x,y)
            paving.box((x,y,z-.011),(.766,.926,.086),moss)
            dx=s.rng.uniform(.021,.104)
            dy=s.rng.uniform(.027,.156)
            paving.box((x,y,z+.024),(.765-dx,.925-dy,.073),pearl if (j+k)%3 else pave)
    for a,b in (((212.368,19.591),(212.375,24.687)),((215.61,18.966),(220.34,18.964)),
                ((220.32,19.16),(220.324,21.885)),((209.461,24.59),(209.458,18.874))):
        L,P,B,R=s.edge(a,b)
        z=s.grade(*P(L*.5,0,0).xy)
        B(paving,L*.5,0,z+.166,L,.563,.491,cast)
        if a[0]>210:
            n=round(L/.112)
            for j in range(n):B(wood,(j+.5)*L/n,0,z+.437,L/n-.006,.511,.052,cedar if j%5 else teak)
        else:
            for j in range(4):B(metal,(j+.5)*L/4,.287,z+.208,.241,.039,.079,s.dark)
        s.proxy('Seat wall',P(L*.5,0,z+.202),(L,.571,.492),R)
    plant.crown((217.241,21.283,s.grade(217.241,21.283)+.233),
                (.791,.65,.612),drip,s.rng,2)
    for j in range(24):
        x=220.939+s.rng.uniform(-.268,.274)
        y=18.984+j*.327
        plant.crown((x,y,s.grade(x,y)+.292),(.359,.44,.371),moss,s.rng,1)
    for title,f in (('Pale brick',clay),('Stair beacons and terrace glass',glass),
                   ('Window framing',trim),('Sunbreak and green rails',metal),
                   ('Cedar and entrance',wood),('Front lettering',sign),
                   ('Pavers and seat walls',paving),('Moss garden',plant)):s.put(title,f)
    s.view('HillelEntry',211.496,11.227,(215.437,25.341,91.732),25.)
    s.view('HillelLane',223.242,69.075,(218.109,58.056,92.398),21.)
    return s.finish()

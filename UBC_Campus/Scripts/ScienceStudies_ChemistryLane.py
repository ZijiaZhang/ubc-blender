"""Chemistry B, C and E and the rear of D, with Hennings return elevations.

Archive the CHEM survey and distant bay study. Preserve ChemMall, the
Hennings survey, the original entrance and the glazed bridge from Hebb.
"""
from math import pi, hypot, cos, sin
from Maquette import Form
from Mall_Chem import SCANS as CHEM_SCANS
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='ChemistryLaneMall'
UID='VBL10328'
HENN='VBL10359'
VIEWS=('ChemistryLane','ChemistrySouth','HenningsLane')
TINTS={'White brick':(1.896,1.879,1.796),'Warm grey':(1.433,1.314,1.189),
       'Pale cast':(1.621,1.576,1.518),'Runoff':(.647,.631,.599)}
SCANS={**ESB_SCANS,**CHEM_SCANS,**{'CLAN | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
STORE=((-1.558,-183.702),(-1.565,-172.752),(-7.919,-172.700),(-7.899,-174.578),
      (-7.938,-174.645),(-9.883,-174.598),(-9.786,-183.788))
SOUTH=((15.275,-245.120),(15.246,-226.776),(-52.200,-226.759),(-52.159,-245.269))
MAIN=((-28.809,-120.431),(-5.295,-120.380),(-5.331,-103.632),(-38.147,-103.705),
      (-38.110,-120.495),(-32.033,-120.482),(-32.022,-125.832),(-35.994,-125.840),
      (-37.632,-127.209),(-37.627,-129.926),(-41.032,-129.934),(-41.006,-154.393),
      (-41.848,-154.396),(-41.804,-168.320),(-40.880,-168.318),(-40.879,-192.813),
      (-39.134,-192.811),(-39.128,-195.675),(-37.840,-196.930),(-34.893,-196.923),
      (-34.880,-202.960),(-31.550,-202.953),(-28.549,-202.989),(-28.541,-206.919),
      (-24.512,-206.910),(-24.508,-208.977),(-7.338,-208.939),(-7.344,-206.464),
      (-2.975,-206.455),(-2.968,-209.655),(30.623,-209.581),(30.615,-206.582),
      (34.507,-206.573),(34.474,-192.031),(30.815,-192.039),(30.812,-190.507),
      (-3.098,-190.581),(-3.095,-192.472),(-7.371,-192.481),(-7.372,-191.763),
      (-23.601,-191.799),(-23.653,-168.251),(-18.238,-168.238),(-18.268,-154.556),
      (-23.648,-154.569),(-23.656,-150.710),(-22.130,-150.706),(-22.126,-152.127),
      (-9.283,-152.098),(-9.325,-133.171),(-22.154,-133.198),(-22.151,-134.530),
      (-23.653,-134.529),(-23.661,-125.817),(-28.798,-125.828))
PHYSICS=((87.716,-126.994),(87.686,-116.265),(53.523,-116.362),(53.530,-118.578),
      (37.921,-118.597),(37.921,-116.353),(4.544,-116.378),(4.563,-161.031),
      (27.072,-160.968),(27.067,-159.467),(32.712,-159.451),(32.721,-162.347),
      (36.372,-162.337),(36.368,-161.019),(50.220,-160.979),(50.226,-163.096),
      (53.620,-163.086),(53.609,-159.432),(57.369,-159.422),(57.379,-162.992),
      (62.543,-162.976),(62.534,-159.734),(64.959,-159.726),(64.963,-161.211),
      (87.434,-161.147),(87.403,-150.332),(86.629,-150.335),(86.620,-146.973),
      (87.523,-146.971),(87.475,-130.275),(86.536,-130.277),(86.527,-126.997))


def build(scene):
    e=Exterior(scene,'CHEM',UID,'440 | Main Mall · Chemistry and Hennings returns',MODULE)
    e.col['sources']='UBC building sections, 2022 NRCan surface, UBC Facilities, UBC Physics and Google public views'
    e.col['physics_uid']=HENN
    p,high=e.survey(MAIN)
    b,_=e.survey(SOUTH)
    a,_=e.survey(STORE)
    e.code,e.uid='HENN',HENN
    q,ht=e.survey(PHYSICS)
    e.code,e.uid='CLAN',UID
    white,grey,pale,wet=[e.scan(k,v) for k,v in TINTS.items()]
    f=Facade(e)
    granite=[e.use('CHEM | Granite '+str(i),2.86) for i in range(5)]
    bronze=e.use('CHEM | Oxidized bronze')
    tint=e.use('CHEM | Verdigris')
    light=e.use('Barber | Opal')
    timber=e.use('IBLC | Oak',1.35)
    ash=e.use('IBLC | Ashlar',2.34)
    dark=e.use('Garden | Slate')
    opal=e.paint('Ribbed spandrel',(.353,.393,.416),.426,.316)
    sky=e.paint('Tint',(.163,.239,.263),.191,.497)
    roof=e.paint('Weathered roofing',(.272,.261,.231),.771,.072)
    enamel=e.paint('Off white',(.647,.636,.592),.463,.146)
    ochre=e.paint('Buff brick',(.324,.223,.142),.679,.068)
    # The public subbuilding boundaries split the connected mass at the
    # two constrictions. D retains the old west wall's full height.
    north=p[:7]+[p[54]]
    east=p[27:39]
    middle=p[6:21]+p[22:28]+p[38:46]+p[52:55]
    back=p[45:53]
    for label,outline,h,material in [
            ('North E',north,103.719,white),('East C',east,104.591,grey),
            ('South B',b,104.169,white),('Historic D',middle,high,ash),
            ('D east return',back,102.418,grey),('Storage',a[:3]+a[4:],97.336,grey)]:
        mass=Form()
        e.body(mass,outline,84.501,h,material,roof,wet)
        obj=e.asset('Chemistry · '+label,mass,solid=True)
        obj['replaces_uid']=UID
    def glasswall(name,w,bottom,top,n,style,levels=4):
        L=w.length
        wall=Form()
        step=(top-bottom-.221)/levels
        pitch=L/n
        trim=f.iron if style=='historic' else f.silver
        w.box(wall,L*.5,.074,(top+bottom-1.461)/2,L,.201,top-bottom+1.461,
              ash if style=='historic' else white)
        for j in range(n):
            t=(j+.5)*pitch
            h=step*.548
            for k in range(levels):
                z=bottom+(k+.582)*step
                d=pitch-({'historic':1.068,'north':.189,'east':.449,'south':.247}[style])
                f.ribbon(wall,w,t,d,z,h,3 if d>2.72 else 2,frame=trim)
                w.box(wall,t,.387,z+.239*h,d,.105,.052,trim)
                if style=='historic':
                    w.box(wall,t,.221,z+h/2+.121,d+.541,.411,.206,pale)
                    for s in (-1,1):
                        w.box(wall,t+s*(d/2+.089),.263,z,.191,.304,h+.294,pale)
                    w.box(wall,t,.321,z-h/2-.173,d+.479,.527,.178,pale)
                else:
                    depth=step-h
                    w.box(wall,t,.229,z-h/2-depth*.42,pitch-.136,.153,depth*.671,
                          opal if style=='north' else grey)
                    for l in range(1,5):
                        w.box(wall,t+pitch*(l/5-.5),.331,z-h/2-depth*.419,.021,.066,depth*.667,f.silver)
            w.box(wall,j*pitch,.234,(bottom+top)/2,.167,.319,top-bottom,
                  enamel if style=='north' else pale)
        for k in range(levels+1):
            w.box(wall,L/2,.253,bottom+k*step,L+.068,.521,.173 if style=='historic' else .267,pale)
        w.box(wall,L*.5,.059,top-.067,L+.077,.614,.184,f.silver)
        e.asset(name,wall)
    def blank(name,w,top,base=86.114,stone=False):
        L=w.length
        if L<.114:
            return
        face=Form()
        w.box(face,L/2,.071,(base+top)/2,L,.157,top-base,grey if stone else white)
        if stone:
            for row in range(round((top-base)/.396)):
                t=-.367 if row%2 else 0.
                while t<L-.037:
                    d=e.rng.uniform(.588,.941)
                    a0,a1=max(0,t),min(L,t+d)
                    if a1-a0>.034:
                        w.box(face,(a0+a1)/2,.179,base+.194+row*.396,a1-a0-.014,.101,.384,
                              e.rng.choice(granite))
                    t+=d
        else:
            for k in range(1,round((top-base)/.102)):
                w.box(face,L/2,.159,base+k*.102,L,.026,.006,grey)
        w.box(face,L/2,.155,top-.039,L+.082,.412,.164,pale)
        w.box(face,L/2,.147,base+.249,L,.224,.558,wet)
        e.asset(name,face)
    def entry(i,w,u,n=1,width=1.164,offset=.0):
        z=e.ground(*w.pt(u,.678,0).xy)+offset
        form=Form()
        w.box(form,u,.437,z+1.393,n*width+.322,.341,2.816,dark)
        for j in range(n):
            t=u+(j+.5-n*.5)*width
            w.box(form,t,.631,z+1.199,width-.057,.133,2.368,f.silver)
            w.box(form,t,.709,z+1.378,width-.171,.049,1.861,f.glass[3])
            w.box(form,t+(width*.383 if j%2==0 else -width*.383),.802,z+1.081,.039,.134,.462,f.pale)
        w.box(form,u,.647,z+2.606,n*width-.061,.134,.329,sky)
        w.box(form,u,.996,z+2.841,n*width+.783,1.981,.138,f.silver)
        w.box(form,u,.976,z+2.761,n*width+.701,1.872,.049,timber)
        e.asset('Threshold '+str(i),form,.005)
        e.stats['doors'][str(i)]=n
    # The North Wing has a pale grid, dark mullions, ribbed spandrels
    # and large white brick ends. Its four levels sit below the tall D roof.
    for i in (0,2):
        w=Face(p[i],p[i+1])
        glasswall('E · '+('court' if i==0 else 'garden'),w,86.582,103.719,7 if i==0 else 10,'north')
    for i in (1,3,4,5,54):
        blank('E · brick '+str(i),Face(p[i],p[(i+1)%len(p)]),103.719)
    entry(254,Face(p[1],p[2]),10.292)
    entry(894,Face(p[0],p[1]),3.749)
    entry(895,Face(p[0],p[1]),12.612)
    glasswall('B · north',Face(b[1],b[2]),88.154,104.169,24,'north')
    # 2019 Science Road view: the three levels above the plinth have an
    # alternating three–two–three pattern in the pale screen panels.
    w=Face(b[3],b[0])
    L=w.length
    d=L/24
    for group in range(3):
        screens=Form()
        for j in range(group*8,group*8+8):
            u=(j+.5)*d
            w.box(screens,u,.096,90.116,d-.011,.249,3.688,grey)
            if j not in (3,4):
                w.box(screens,u,.253,90.148,d-.402,.143,1.447,dark)
                for i in range(16):
                    w.box(screens,u,.376,89.532+.082*i,d-.419,.119,.037,f.silver)
            for k in range(3):
                t=92.002+4.016*k
                w.box(screens,u,.217,t+1.988,d-.027,.433,3.991,white)
                for r,m in enumerate((3,2,3)):
                    for i in range(m):
                        x=u+(i+.5-m/2)*d*.306
                        v=t+.741+r*1.241
                        w.box(screens,x,.443,v,.287,.028,1.059,dark)
                        w.box(screens,x,.467,v,.216,.029,.969,f.glass[(j+k+r)%4])
                        w.box(screens,x,.511,v-.512,.313,.146,.052,f.silver)
                        e.stats['windows']+=1
                w.box(screens,u,.257,t+3.971,d-.014,.494,.081,pale)
        e.asset('B · slotted precast '+str(group),screens)
    metal=Form()
    w.box(metal,11.257,.316,90.529,5.552,.322,2.761,dark)
    for j in range(5):
        w.box(metal,9.104+j*1.077,.526,90.491,1.011,.138,2.456,f.glass[j])
    w.box(metal,11.257,1.298,91.958,6.414,2.843,.227,f.silver)
    for t in (8.689,13.801):
        ground=e.ground(*w.pt(t,2.201,0).xy)
        for j in range(4):
            w.post(metal,t,1.071+j*.743,ground,ground+.964,.028,f.silver)
        metal.stem(w.pt(t,1.071,ground+.964),w.pt(t,3.303,ground+.964),.041,.041,f.silver,10)
    for j in range(9):
        u=16.423+j*1.154
        t=e.ground(*w.pt(u,1.739,0).xy)
        def hoop(v):
            return w.pt(u,1.738+.432*cos(v),t+.156+.743*sin(v))
        for k in range(14):
            metal.stem(hoop(k*pi/14),hoop((k+1)*pi/14),.033,.033,f.silver,8)
        for v in (1.306,2.17):
            w.post(metal,u,v,t-.073,t+.161,.033,f.silver,8)
    e.asset('B · canopy, stainless rails and nine hoops',metal)
    blank('B · west end',Face(b[2],b[3]),104.169,87.83)
    entry(298,Face(b[1],b[2]),44.971)
    entry(299,Face(b[1],b[2]),7.697)
    for i in (29,35):
        w=Face(p[i],p[i+1])
        glasswall('C · '+('south' if i==29 else 'north'),w,88.118,104.591,9,'east')
    for i in (27,28,30,31,32,33,34,36,37):
        blank('C · stair and returns '+str(i),Face(p[i],p[i+1]),104.591,87.586)
    entry(296,Face(p[32],p[33]),5.869)
    entry(898,Face(p[37],p[38]),.823)
    entry(900,Face(p[35],p[36]),3.297)
    entry(902,Face(p[29],p[30]),8.376)
    for i in (6,7,8,9,15,16,17,18,19,22,23,24,26,38,41,43,44,52,53):
        blank('D · coursed return '+str(i),Face(p[i],p[i+1]),high,88.173,True)
    blank('D · lane stone',Face(p[20],p[22]),high,88.174,True)
    for i,n in [(25,4),(39,4),(40,5),(42,4)]:
        glasswall('D · historic bay '+str(i),Face(p[i],p[i+1]),88.264,high,n,'historic',5)
    for i,n in [(47,3),(48,4),(49,3)]:
        glasswall('D · short return '+str(i),Face(p[i],p[i+1]),88.134,102.418,n,'historic',3)
    entry(253,Face(p[8],p[9]),1.262)
    entry(297,Face(p[47],p[48]),5.497)
    entry(662,Face(p[40],p[41]),1.761)
    entry(896,Face(p[49],p[50]),9.052)
    entry(897,Face(p[42],p[43]),6.987)
    entry(903,Face(p[16],p[17]),1.516)
    for j in (0,1,5,6):
        blank('Storage · '+str(j),Face(a[j],a[(j+1)%len(a)]),97.336,87.614)
    entry(274,Face(a[5],a[6]),2.057)
    entry(899,Face(a[6],a[0]),5.989)
    # Raised roof profiles cast distinct shadows over the long blocks.
    crown=Form()
    for x,y,w,d,z in [(-21.467,-111.124,17.751,6.461,103.719),
                      (-21.192,-235.836,48.217,7.242,104.169),
                      (9.503,-199.861,20.681,8.824,104.591)]:
        size=.472 if y>-120. else 2.496
        crown.box((x,y,z+size/2),(w,d,size),f.pale)
        crown.box((x,y,z+size),(w+.133,d+.174,.141),grey)
        for side in (-1,1):
            for k in range(2 if size<1 else 11):
                crown.box((x,y+side*(d/2+.053),z+.097+k*.152),(w-.333,.144,.062),f.silver)
        for k in range(5):
            u=x+w*(.063*k-.121)
            crown.stem((u,y,z+size-.083),(u,y,z+5.126),.133,.133,f.pale,12)
            crown.stem((u,y,z+5.119),(u,y,z+5.236),.168,.168,f.silver,12)
    for i in (25,39,40,42):
        w=Face(p[i],p[i+1])
        w.box(crown,w.length*.5,.247,high-.416,w.length,.296,.339,tint)
        for s in (-1,1):
            w.post(crown,w.length*.5+s*(w.length/2-.417),.554,88.073,high-.424,.081,bronze,12)
    e.asset('Chemistry roofline and copper leaders',crown)
    # Hennings retains its original mass, detailed entry and lifted crossing.
    # Project return skins just beyond the earlier context rails.
    def physics(w,title,n,stone=False,street=False):
        L=w.length
        box=Form()
        base=86.149
        w.box(box,L/2,.173,(base+ht)/2,L,.137,ht-base,ash if stone else pale)
        w.box(box,L/2,.292,ht-.294,L+.151,.611,.472,grey)
        w.box(box,L/2,.302,ht-.074,L+.227,.694,.111,f.pale)
        d=L/n
        for k in range(n):
            u=(k+.5)*d
            wid=d-(.866 if stone else .561)
            if stone:
                w.box(box,u,.209,92.631,d-.071,.238,12.222,e.rng.choice(granite))
                w.box(box,u,.411,92.621,wid,.376,8.627,bronze)
                for r in range(2):
                    for c in range(3):
                        t=u+(c-1)*(wid-.149)/3
                        w.box(box,t,.631,90.416+r*4.224,(wid-.229)/3-.084,.115,3.617,
                              f.glass[(r+k+c)%5])
                        w.box(box,t-(wid-.229)/6,.716,90.417+r*4.224,.086,.129,3.813,pale)
                        for i in range(4):
                            w.box(box,t,.723,89.095+r*4.224+i*.859,(wid-.133)/3,.064,.037,f.silver)
                        e.stats['windows']+=1
                for s in (-1,1):
                    w.box(box,u+s*wid/2,.477,92.686,.146,.619,8.784,pale)
                for t in (88.383,92.571,96.923):
                    w.box(box,u,.452,t,wid+.392,.812,.245,pale)
                w.box(box,u,.357,97.269,wid+.494,.627,.354,grey)
            else:
                count=(4,4,5)[k%3] if street else 3
                for r in range(3):
                    t=87.754+r*3.691
                    f.ribbon(box,w,u,wid,t,2.196 if r else 1.341,count,frame=dark)
                    w.box(box,u,.429,t+.342,wid,.095,.057,dark)
                    w.box(box,u,.357,t-1.207,wid+.282,.386,.193,white)
                w.box(box,u-d/2,.273,92.551,.164,.239,12.307,white)
                if street:
                    w.box(box,u,.634,89.024,wid+.198,1.161,.132,grey)
                    for s in (-1,1):
                        w.box(box,u+s*wid*.343,.599,88.894,.051,.916,.199,f.silver)
            w.box(box,u,.223,99.924,d-.034,.164,2.944,pale)
            for i in range(4):
                w.box(box,u,.311,98.789+i*.687,d-.039,.033,.019,grey)
        e.asset('Hennings · '+title,box)

    physics(Face(q[6],q[7]),'west courtyard',11,street=True)
    physics(Face(q[7],q[8]),'Volkoff west',4,street=True)
    physics(Face(q[23],q[24]),'Volkoff east',4,street=True)
    physics(Face(q[13],q[14]),'bridge return',3,street=True)
    physics(Face(q[24],q[25]),'east south pair',2,stone=True)
    physics(Face(q[28],q[29]),'east centre three',3,stone=True)
    physics(Face(q[0],q[1]),'east north pair',2,stone=True)
    for i in (1,5):
        w=Face(q[i],q[i+1])
        L=w.length
        near=Face(tuple(w.pt(.031,0.,0.).xy),tuple(w.pt(8.417,0.,0.).xy))
        main=Face(tuple(w.pt(8.417,0.,0.).xy),tuple(w.pt(L-8.417,0.,0.).xy))
        far=Face(tuple(w.pt(L-8.417,0.,0.).xy),tuple(w.pt(L-.031,0.,0.).xy))
        physics(near,'north left '+str(i),2,stone=True)
        physics(main,'north ribbon '+str(i),4)
        physics(far,'north right '+str(i),2,stone=True)
    # Recessed link under the glazed Hebb crossing and east-end infills.
    short=Form()
    for i in (8,9,10,11,12,14,15,16,17,18,19,20,21,22,25,26,27,29,30,31):
        w=Face(q[i],q[(i+1)%len(q)])
        L=w.length
        if L<.164:
            continue
        w.box(short,L/2,.211,(ht+85.423)/2,L,.219,ht-85.423,ash if i in (15,16,19,20) else pale)
        for j in range(1,24):
            w.box(short,L/2,.327,86.124+j*.697,L,.027,.016,grey)
    e.asset('Hennings · link and stair returns',short)
    for i,j,u in [(216,14,.462),(904,15,.956),(905,16,.411),(906,19,.466),
                  (907,19,3.821),(908,11,1.321),(909,7,19.303),(549,26,1.155)]:
        entry(i,Face(q[j],q[j+1]),u)
    fence=Form()
    for i in (7,23):
        w=Face(q[i],q[i+1])
        for j in range(7):
            u=1.611+2.412*j
            z=e.ground(*w.pt(u,1.353,0).xy)
            w.post(fence,u-1.167,1.363,z,z+1.099,.027,f.iron,8)
            for t in (.191,.968,1.123):
                w.box(fence,u,1.363,z+t,2.414,.056,.057,f.iron)
            for k in range(18):
                w.box(fence,u-1.174+k*.134,1.361,z+.587,.013,.023,.761,f.iron)
    e.asset('Volkoff · dark basement railings',fence)
    # The upper return lights use shallow segmental stone heads.
    def arcades(w,u0,width,t):
        arches=Form()
        for j in range(4):
            u=u0+(j+.5)*width/4
            a=width*.088
            w.box(arches,u,.463,t-1.191,2*a,.294,2.384,dark)
            for k in range(3):
                x=u+(k-1)*a*.624
                w.box(arches,x,.644,t-1.177,a*.592,.074,2.256,f.glass[(j+k)%4])
                for m in range(4):
                    w.box(arches,x,.709,t-2.104+.573*m,a*.629,.063,.031,bronze)
            for k in range(14):
                v0=pi*k/14
                v1=pi*(k+1)/14
                def head(v,r,d):
                    return w.pt(u+(a+r)*cos(v),d,t+(.489+r)*sin(v))
                arches.add([w.pt(u,.624,t),head(v0,0,.624),head(v1,0,.624)],[(0,1,2)],sky)
                arches.add([head(v0,0,.754),head(v0,.22,.754),head(v1,.22,.754),head(v1,0,.754),
                            head(v0,0,.291),head(v0,.22,.291),head(v1,.22,.291),head(v1,0,.291)],
                           [(0,1,2,3),(3,7,4,0),(1,5,6,2),(2,6,7,3),(0,4,5,1)],pale if k%3 else grey)
            for s in (-1,1):
                w.box(arches,u+s*(a+.106),.497,t-1.206,.212,.516,2.424,pale)
            w.box(arches,u,.532,t-2.426,2*a+.711,.629,.189,pale)
        e.asset('Arched return lights',arches)
    arcades(Face(p[42],p[43]),.049,13.583,106.098)
    arcades(Face(q[6],q[7]),.227,16.071,96.419)
    # Stone bookends frame the existing four-leaf approach.
    w=Face(q[3],q[4])
    upper=Form()
    w.box(upper,w.length/2,.237,97.678,w.length,.271,11.936,pale)
    for k in range(4):
        u=w.length*(k+.5)/4
        f.ribbon(upper,w,u,2.676,94.168,2.476,3,frame=dark)
        w.box(upper,u,.413,94.228,2.679,.126,.104,bronze)
        w.box(upper,u,.343,92.856,2.892,.226,.164,white)
    w.box(upper,w.length/2,.339,95.964,w.length+.091,.379,.196,pale)
    e.asset('Plaster and upper sash over earlier approach',upper)
    return e.finish([('ChemistryLane',-2.948,-161.719,(-18.237,-161.812,96.133),16.966),
                     ('ChemistrySouth',-14.672,-262.676,(-15.941,-245.217,95.228),18.771),
                     ('HenningsLane',32.639,-174.322,(38.077,-161.016,92.657),20.055)],
                    uids=[UID,HENN],new_roof_datums_m=[103.719,104.591,104.169,102.418,97.336])

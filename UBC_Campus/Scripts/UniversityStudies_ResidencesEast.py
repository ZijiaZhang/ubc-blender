"""BCR 5/6 · Verve, Symphony and Theory. Exterior production pending testing."""
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import VERV,SYMY,THRY


def verve(s,claret,stone,graphite):
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    base=71.294
    lobby=75.873
    roof=125.646
    pitch=(roof-lobby)/17
    s.volume('Verve · tower',VERV[0],68.461,roof,claret)
    for r,j,L,P,B,R in s.fronts(VERV[0]):
        c=L*.5
        pale=j in (1,5,6,7,10,14,15,16)
        wrap=j in (0,1,3,4,9,13)
        if pale:B(s.wall,c,.041,(roof+lobby)*.5,L,.162,roof-lobby,stone)
        B(s.trim,c,.306,lobby-.173,L+.262,.991,.267,pearl)
        B(s.trim,c,.098,roof-.058,L+.099,.384,.139,stone)
        if L<1.229:continue
        n=max(1,round(L/3.471))
        w=L/n
        B(s.wall,c,.058,base+1.843,L,.168,5.423,s.carbon)
        for t in range(n):
            u=(t+.5)*w
            if j==6 and t==n-1:
                u=7.414
                z=s.doors(P,B,u,2.81,graphite)
                s.window(s.lights,B,u,.178,2.896,z+2.693,lobby-.384,3,graphite)
                s.window(s.lights,B,(9.075+L)*.5,.182,L-9.187,base+.226,lobby-.384,2,graphite)
            elif j==6:
                s.window(s.lights,B,1.542+2.933*t,.181,2.726,base+.206,lobby-.384,2,graphite)
            else:
                lo=max(base+.086,s.grade(*P(u,.269,0.).xy)+.129)
                if lo+.322<lobby-.281:
                    s.window(s.lights,B,u,.154,w-.209,lo,lobby-.281,max(1,round(w/1.29)),graphite)
            for k in range(17):
                z=lobby+k*pitch
                width=w-(.303 if wrap or j==6 else 1.109)
                if width<.695:width=w*.626
                lo=z+(.243 if wrap else .523)
                hi=z+2.552
                s.window(s.lights,B,(t+.5)*w,.221,width,lo,hi,
                         max(1,round(width/1.386)),graphite,lo+.499)
                B(s.trim,(t+.5)*w,.139,z+.051,w,.081,.033,drip)
        if j==6:
            for u in (.293,L-.293):
                B(s.wall,u,.467,(roof+lobby)*.5,.553,1.296,roof-lobby+1.271,stone)
            B(s.wall,c,.558,roof-.514,L,1.132,2.346,stone)
            B(s.trim,c,1.258,lobby-.198,L+.318,2.361,.259,pearl)
            s.lettering(s.decor,'VERVE',P(7.414,.269,base+2.921),R,1.395,white)
        if wrap:
            for k in range(17):
                z=lobby+k*pitch
                depth=1.537 if j in (0,3,4) else 1.348
                B(s.wall,c,depth*.5,z-.107,L+.025,depth,.227,pearl)
                B(s.trim,c,depth,z-.094,L+.016,.066,.16,s.zinc)
                s.guard((s.trim,s.rail),P,B,.019,L-.019,depth-.044,z)
                s.stats['balconies']+=1
            for u in (.181,L-.181):
                g=s.grade(*P(u,1.161,0.).xy)
                if lobby-g>.61:
                    s.trim.stem(P(u,1.161,g-.123),P(u,1.161,lobby-.041),.144,.144,s.enamel,10)
    _,P,B,R=s.edge((532.498,-2365.177),(542.182,-2367.943))
    B(s.roof,0.,0.,126.429,14.772,14.322,1.704,cast)
    B(s.roof,0.,0.,127.319,15.022,14.491,.147,pearl)


def wings(s,block,theory,blush,cream,onyx,frame):
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    height=18.761
    floor=70.565 if theory else 74.242
    roof=floor+height
    pitch=height/6
    s.volume('Theory · eastern court' if theory else 'Symphony · western court',
             block,65.061 if theory else 70.213,roof,cream)
    drops=(6,7,8,9,10,16,23,24,26,30)
    for r,j,L,P,B,R in s.fronts(block):
        c=L*.5
        dark=j in ((7,11,17) if theory else (5,8,16,22,28,30))
        warm=j in ((1,2,4,5,6,9,10,13,14) if theory else (1,2,3,6,9,10,11,12,18,19,24,25,26))
        panel=onyx if dark else (blush if warm else cream)
        B(s.wall,c,.026,floor+8.502,L,.145,20.681,panel)
        B(s.trim,c,.083,roof+.079,L+.091,.268,.116,pearl)
        B(s.trim,c,.116,floor+6.164,L+.031,.051,.022,drip)
        if L<1.581:continue
        # Opposed slopes meet a slightly lower charcoal link.
        incline=theory and j in (0,3,4,5,6,8,9,10,12,13,14,15)
        if incline or not theory and j in (10,25):
            ridge=.536+min(1.373,L*.066)
            x=0. if j in (0,5,8,10,14) else L
            h=roof+.134
            verts=[P(u,d,z) for d in (.115,-3.212)
                   for u,z in ((0.,h),(L,h),(L,h+(ridge if x==L else .236)),(0.,h+(ridge if x==0. else .236)))]
            s.roof.add(verts,[(0,1,2,3),(4,7,6,5),(0,3,7,4),(1,5,6,2)],panel)
            s.roof.add(verts,[(3,2,6,7)],pearl)
        if L<3.346:continue
        n=max(1,round(L/(6.117 if not dark else 5.44)))
        pitch_x=L/n
        door=8 if theory else 7
        for i in range(n):
            start=i*pitch_x
            u=start+pitch_x*.5
            broad=dark or (i+j)%3!=2
            doorbay=j==door and i==0
            for f in range(6):
                z=floor+f*pitch
                g=s.grade(*P(u,.19,0.).xy) if f==0 else z
                if f==0 and doorbay:
                    z=s.doors(P,B,3.027 if theory else 3.141,2.51,frame)
                    B(s.decor,u,.952,z+2.845,pitch_x,2.107,.192,onyx)
                    B(s.decor,u,.91,z+2.725,pitch_x-.161,2.013,.051,cedar)
                    if theory and z+3.217<floor+pitch:
                        s.window(s.lights,B,u,.174,pitch_x-.123,z+3.092,floor+pitch-.051,4,frame)
                    continue
                if broad:
                    lo=max(g+.121,z+.124)
                    hi=z+2.798
                    w=min(3.347,pitch_x*.598)
                    if hi-lo>.21:s.window(s.lights,B,u,.176,w,lo,hi,3,frame,hi-.616 if hi-lo>1.033 else None)
                    if f>0:
                        bw=pitch_x*.817
                        d=1.317 if not dark else 1.019
                        rim=onyx if dark else white
                        B(s.wall,u,d*.5,z-.253,bw,d,.474,rim)
                        B(s.trim,u,d,z-.254,bw,.064,.541,rim)
                        s.guard((s.trim,s.rail),P,B,u-bw*.5,u+bw*.5,d-.026,z)
                        B(s.trim,u,d-.011,z+1.128,bw+.063,.054,.053,frame)
                        for side in (-1.,1.):
                            B(s.rail,u+side*bw*.5,d*.5,z+.596,.02,d,.994,s.clear)
                            B(s.trim,u+side*bw*.5,d*.5,z+1.123,.039,d,.041,frame)
                            B(s.trim,u+side*bw*.5,d,z+.535,.046,.044,1.114,frame)
                        s.stats['balconies']+=1
                    elif not dark and g+.461<hi:
                        B(s.decor,u+w*.233,.232,lo+1.137,.928,.081,2.239,s.blue if (i+j)%2 else cedar)
                else:
                    for side in (-1.,1.):
                        x=u+side*pitch_x*.239
                        w=pitch_x*(.147 if side<0 else .192)
                        lo=max(g+.228,z+.267)
                        if lo<z+2.574:s.window(s.lights,B,x,.153,w,lo,z+2.773,1,frame)
                        if f in (2,3,4):B(s.trim,x,.132,z-.029,w,.101,.511,onyx)
                if g+.491<z and f==0:B(s.wall,u,.073,(z+g)*.5,pitch_x,.157,z-g,cast)
            if not doorbay and (i+j)%2:s.hedge(P,B,R,start+.219,start+pitch_x-.353,1.064,.885,.638,.183)
        if L>14. and j in drops:
            B(s.roof,c,-5.219,roof+.523,6.911,3.924,1.124,cast)
            for k in range(8):B(s.roof,c,-3.084,roof+.143+k*.154,7.118,.092,.073,frame)


def court(s,frame):
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    # Two separate public-facing paths. Ground heights are sampled for
    # each corner across the undulating site. Leave existing trees intact.
    for a,b in (((505.671,-2336.655),(559.616,-2351.62)),
                ((558.292,-2350.817),(581.172,-2328.442))):
        L,P,B,R=s.edge(a,b)
        n=round(L/.651)
        for i in range(n):
            for j in range(6):
                points=[]
                for u,v in ((0,0),(1,0),(1,1),(0,1)):
                    x,y=P((i+u)*L/n+.006*(1-2*u),1.817-(j+v)*.606-.006*(1-2*v),0.).xy
                    points.append((x,y,s.grade(x,y)+.021))
                s.path.add(points,[(0,1,2),(0,2,3)],s.rng.choice((mortar,pave,band,pave)))
        for k in range(1,4):
            x=k*L/4
            d=3.451 if k%2 else -3.45
            s.hedge(P,B,R,x-2.134,x+2.127,d,1.026,.539,.306)
            z=s.grade(*P(x,d,0.).xy)
            for t in range(4):
                offset=.681+.103*t
                B(s.decor,x,d-(offset if d>0 else -offset),z+.484,2.611,.091,.081,cedar)
            B(s.decor,x,d-(.756 if d>0 else -.756),z+.038,2.688,.493,.758,cast)
            g=s.grade(*P(x+2.572,d,0.).xy)
            B(s.decor,x+2.572,d,g+1.887,.088,.123,3.872,frame)
            B(s.decor,x+2.572,d-.315,g+3.799,.141,.713,.083,frame)
            B(s.decor,x+2.572,d-.353,g+3.742,.099,.613,.022,s.opal)


def build(scene):
    s=House(scene,'Residences East','448 | Binning Avenue · Verve, Symphony, Theory',
            'ResidencesEastMall','VBL10453','UBC VERV, SYMY, THRY, UBC Properties 2024–25, Wesbrook Properties')
    s.col['additional_uids']='VBL10454 VBL10455'
    claret=s.paint('Oxide brown',(.179,.066,.052),.562,.131)
    stone=s.paint('Sandstone',(.582,.433,.321),.731,.007)
    frame=s.paint('Anodised dark',(.022,.028,.029),.396,.412)
    cream=s.paint('Ivory',(.669,.574,.439),.756,.012)
    blush=s.paint('Terra cotta panel',(.57,.272,.157),.724,.013)
    verve(s,claret,stone,frame)
    wings(s,SYMY[0],False,blush,cream,s.carbon,frame)
    wings(s,THRY[0],True,blush,cream,s.carbon,frame)
    court(s,frame)
    s.view('ResidencesEastEntry',498.412,-2373.666,(532.62,-2367.449,88.316),21)
    s.view('ResidencesEastCourt',550.613,-2349.177,(532.061,-2324.011,80.273),25)
    return s.complete()

"""Brock Commons East · Tallwood House. Pending testing."""
from math import atan2
from UniversityStudies_Focal import Boulevard,SCANS


PLAN=((291.77,123.046),(291.778,138.374),(235.132,138.366),(235.134,123.037))
TOP=142.53
POD=91.064
FLOOR=86.226


def build(scene):
    from Maquette import Form
    s=Boulevard(scene,'Tallwood','298 | Walter Gage Road · Tallwood House',
                'TallwoodMall','VBL10212',(0.,0.),(1.,0.))
    s.col['sources']='BRCE · UBC 510 · 2362,2363,5664,5665 · Acton Ostry · UBC building profiles'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    birch=[s.paint('Birch '+str(i),rgb,.517,.037) for i,rgb in enumerate(
           ((.592,.448,.292),(.625,.466,.303),(.556,.398,.261),(.598,.429,.252)))]
    soot=s.paint('Anthracite panel',(.062,.067,.083),.421,.152)
    charcoal=s.paint('Frame',(.024,.029,.037),.381,.401)
    pale=s.paint('Translucent vent',(.327,.395,.413),.256,.131)
    veneer,frames,glass,cap,canopy,ground,trim,address,walk,rails=(Form() for _ in range(10))
    s.shell('Curtain base',PLAN,83.48,POD,s.shade,cast,white)
    s.shell('Residential exterior',PLAN,POD,TOP-.443,soot,pave,coal)
    storey=2.956
    s.stats.update(upper_rows=17,roof_m=TOP)

    def slot(P,B,c,w,z,flip,narrow=False):
        # Tall fixed light with smaller vent. Open casements tilt away
        # from the top hinge, creating a real shadow along both edges.
        lo=z+.299
        hi=z+2.412
        B(frames,c,.099,z+1.477,w,.186,2.911,soot)
        B(frames,c,.166,(lo+hi)*.5,w-.058,.113,hi-lo+.146,charcoal)
        panes=(w-.128,) if narrow else ((w-.157)*.358,(w-.157)*.642)
        pos=c-w*.5+.064
        for j,width in enumerate(panes[::flip]):
            mid=pos+width*.5
            if len(panes)>1 and j==(0 if flip==1 else 1):
                cross=lo+.714
                B(glass,mid,.227,lo+.346,width,.029,.692,s.day[s.rng.randrange(5)])
                B(frames,mid,.244,cross,width,.071,.059,charcoal)
                if s.rng.random()<.108:
                    u,v=mid-width*.5,mid+width*.5
                    a,b=P(u,.235,hi),P(v,.235,hi)
                    d,e=P(u,.429,cross+.05),P(v,.429,cross+.05)
                    glass.add([d,e,b,a],[(0,1,2,3)],s.day[1])
                    for p,q in ((a,d),(b,e),(d,e)):frames.stem(p,q,.024,.024,charcoal,5)
                else:
                    B(glass,mid,.225,(cross+hi)*.5+.017,width,.026,hi-cross-.035,
                      s.day[s.rng.choice((0,1,1,2,3,4))])
            else:
                B(glass,mid,.223,(lo+hi)*.5,width,.034,hi-lo,
                  pale if s.rng.random()<.097 else s.day[s.rng.randrange(5)])
            pos+=width+.029
            s.stats['panes']+=1
        B(frames,c,.222,lo-.049,w-.033,.118,.059,charcoal)

    for side,a in enumerate(PLAN):
        L,P,B,R=s.edge(a,PLAN[(side+1)%4])
        if side%2:
            # Alternating narrow and broad panel intervals as seen in
            # the architect's close view. Leave dark corner strips.
            lights=[(.843,1.639)]
            for j in range(13):lights.append((5.438+j*4.116+(.381 if j%2 else -.381),1.489))
            lights[-1]=(L-.846,1.639)
        else:
            lights=[(.599,1.057),(4.034,.77),(6.768,1.844),(8.708,1.844),(L-.598,1.057)]
            if side==2:lights=[(L-u,w) for u,w in reversed(lights)]
        for level in range(17):
            z=POD+level*storey
            for j,(c,w) in enumerate(lights):
                slot(P,B,c,w,z,1 if side in (0,1) else -1,w<1.16)
                if j+1==len(lights):continue
                u,v=c+.5*w,lights[j+1][0]-.5*lights[j+1][1]
                if v-u<.23:continue
                n=2 if v-u>3.12 else 1
                for k in range(n):
                    pitch=(v-u)/n
                    mid=u+pitch*(k+.5)
                    tone=birch[s.rng.choice((0,0,0,1,2,3))]
                    B(veneer,mid,.108,z+1.477,pitch-.021,.218,2.918,tone)
                    for h in (.983,1.968):
                        B(veneer,mid,.219,z+h,pitch-.023,.009,.013,umber)
            B(frames,L*.5,.194,z,L+.116,.145,.054,charcoal)
        # Cantilevered metal cornice above the continuous dark cap.
        B(cap,L*.5,-.067,TOP-.232,L+.241,.443,.403,soot)
        B(cap,L*.5,.298,TOP-.063,L+1.191,.945,.119,charcoal)
        n=round(L/1.257)
        for j in range(n):
            B(cap,(j+.5)*L/n,.418,TOP-.197,.049,.661,.167,s.zinc)
        # Concrete columns and the tall ground curtain.
        if side==1:
            cuts=(0.,5.132,10.263,15.394,20.525,25.656,30.787,33.984,38.572,43.783,48.994,54.205,L)
        else:
            n=round(L/5.115)
            cuts=tuple(L*i/n for i in range(n+1))
        for i,(u,v) in enumerate(zip(cuts,cuts[1:])):
            c=(u+v)*.5
            z=s.grade(*P(c,.246,0.).xy)
            B(ground,u,.083,(POD+z)*.5,.379,.326,POD-z+.522,mortar)
            sill=max(z+.151,FLOOR+.398) if side!=1 else max(z+.162,FLOOR+.031)
            if side==1 and u<36.27<v:
                s.window((trim,glass),B,c,.104,v-u-.497,FLOOR+.029,POD-.976,4,s.al,FLOOR+2.479)
                for off in (-.115,.115):B(trim,c+off,.248,FLOOR+1.13,.024,.058,.577,s.enamel)
                s.lettering(address,'Tallwood House',P(c+.495,.181,FLOOR+1.623),R,.768,s.opal)
                s.stats['shop_doors']+=2
            else:
                s.window((trim,glass),B,c,.064,v-u-.379,sill,POD-.976,
                         max(1,round((v-u)/1.442)),s.al)
            B(ground,c,.073,(sill+z)*.5-.28,v-u-.068,.218,sill-z+.497,cast)
            B(glass,c,.079,POD-.826,v-u-.047,.106,.246,s.day[2])
            B(ground,c,.084,POD-.332,v-u-.009,.207,.649,soot)
            if side!=1:continue
            # Projected CLT slab and clear break above the entrance.
            B(canopy,c,1.019,89.723,v-u-.039,2.024,.133,s.clear if u<36.27<v else cedar)
            B(trim,c,2.047,89.764,v-u-.021,.109,.216,s.zinc)
            B(trim,u,1.007,89.737,.086,2.111,.243,s.al)
            for d in (.28,1.924):
                trim.stem(P(u,.233,90.624),P(u,d,89.858),.019,.019,s.enamel,6)
            if not u<36.27<v:B(trim,c,1.29,89.646,.816,.059,.019,s.opal)

    # The construction-era surface model contains a depression of up to
    # 1.7 m under the entrance. Carry the landing between the two shoulders
    # at the documented door, keeping the broad entry clear.
    def strip(xs,ys,profile,form):
        for i,(xa,xb) in enumerate(zip(xs,xs[1:])):
            for j,(ya,yb) in enumerate(zip(ys,ys[1:])):
                points=[(x,y,profile(x,y)) for x,y in ((xa,ya),(xb,ya),(xb,yb),(xa,yb))]
                form.add(points,[(0,1,2),(0,2,3)],pave if (i+j)%7 else mortar)
    deck=Form()
    def grade(x,y):
        t=min(1.,max(0.,(y-141.881)/1.026))
        return (1.-t)*FLOOR+t*(s.grade(x,y)+.026)
    strip([238.85+i*1.036 for i in range(22)],[138.422,139.254,140.057,140.95,141.881,142.907],grade,deck)
    for x in (238.85,260.606):
        for y0,y1 in ((138.422,140.057),(140.057,141.881),(141.881,142.907)):
            walk.add([(x,y0,grade(x,y0)),(x,y1,grade(x,y1)),(x,y1,84.248),(x,y0,84.248)],
                     [(0,1,2,3)],cast)
    for j in range(4):
        x=237.273+j*.451
        z=FLOOR-(3-j)*.112
        deck.box((x,139.276,z-.209),(.452,1.709,.418),cast)
    for x in (237.362,238.641):
        rails.stem((x,138.554,85.709),(x,138.554,87.097),.026,.026,s.al,8)
    rails.stem((237.29,138.554,87.097),(238.713,138.554,87.097),.026,.026,s.al,8)
    for x in (260.716,262.095,263.474,264.853):
        z=s.grade(x,139.364)
        for y in (138.988,139.739):
            rails.stem((x,y,z-.101),(x,y,z+.827),.029,.029,s.al,8)
        rails.stem((x,138.988,z+.827),(x,139.739,z+.827),.029,.029,s.al,8)
        s.proxy('Bike stand',(x,139.363,z+.397),(.088,.792,.848))
    s.strip(walk,260.639,291.608,138.462,142.707,24,4,pave,band)
    s.put('West steps and raised entry',deck,True)
    for title,f in (('Laminate panels',veneer),('Sashes and horizontal joints',frames),
                    ('Glazing',glass),('Roof edge',cap),('Timber canopy',canopy),
                    ('Street piers',ground),('Mullions and stays',trim),('Door type',address),
                    ('Sidewalk',walk),('Handrail and stands',rails)):s.put(title,f)
    s.view('TallwoodNorth',250.889,141.782,(256.044,138.462,88.921),22.)
    s.view('TallwoodEast',305.268,141.872,(285.624,132.106,100.193),19.)
    return s.finish()

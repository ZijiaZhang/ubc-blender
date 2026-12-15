"""Wave roof and public exterior, 4004 Wesbrook Mall."""
from math import pi, sin, cos
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='AerialWingMall'
UID='VBL10025'
VIEWS=('AerialWingFront','AerialWingWest')
TINTS={'Panel':(1.644,1.679,1.687),'Sill':(1.115,1.143,1.129),
       'Paver':(1.314,1.291,1.252)}
SCANS={**ESB_SCANS,**{'TRF01 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((500.281,-2721.594),(501.457,-2716.420),(499.240,-2715.704),(494.223,-2711.145),
      (483.350,-2707.654),(482.491,-2709.235),(481.346,-2711.710),(480.600,-2714.180),
      (480.304,-2715.655),(480.025,-2717.178),(479.935,-2718.668),(479.884,-2720.180),
      (479.857,-2721.422),(479.892,-2724.217),(479.680,-2726.057),(479.298,-2728.191),
      (478.867,-2729.948),(478.429,-2731.314),(477.897,-2732.709),(477.400,-2734.126),
      (476.663,-2735.724),(475.930,-2736.963),(475.043,-2738.246),(474.173,-2739.516),
      (473.333,-2740.662),(472.462,-2741.849),(471.587,-2743.125),(471.128,-2744.065),
      (467.325,-2756.774),(486.685,-2762.865),(487.345,-2760.953),(501.400,-2765.295),
      (505.825,-2752.485),(491.778,-2747.631),(491.805,-2747.555),(492.377,-2747.753),
      (493.136,-2745.552),(492.394,-2745.295),(495.333,-2736.788))


def build(scene):
    e=Exterior(scene,'TRF01',UID,'368 | South campus · curved roof',MODULE)
    e.col['sources']='UBC Vancouver building survey, TRIUMF, RJC and Bush Bohlman exterior photographs'
    p,high=e.survey(RING)
    ax=Axis(e,p[28],p[28],p[29])
    panel,sill,paver=[e.scan(k,v) for k,v in TINTS.items()]
    f=Facade(e)
    zinc=e.paint('Silver cladding',(.447,.477,.487),.391,.436)
    cream=e.paint('Enamel',(.693,.719,.733),.385,.314)
    copper=e.paint('Copper panels',(.469,.184,.083),.487,.316)
    fir=e.paint('Soffit timber',(.512,.262,.107),.569,.023)
    cedar=[e.paint('Cedar '+str(j),c,.654,.034) for j,c in enumerate(
           [(.308,.097,.049),(.394,.129,.057),(.439,.158,.071),(.362,.114,.047)])]
    blue=e.paint('Azure glass',(.041,.169,.228),.231,.561)
    sea=e.paint('Reflection',(.161,.362,.324),.247,.483)
    opal=e.paint('Opal glass',(.316,.495,.459),.313,.348)
    grade=high-14.21
    # The surveyed curves describe the projection of the canopy. Keep the
    # cedar surface on a chord well behind the curved metal edge.
    outline=p[:5]+[ax.xy(4.112,49.129),ax.xy(4.112,13.258)]+p[27:30]+p[33:]
    mass,cover,wing=Form(),Form(),Form()
    e.body(mass,outline,grade-1.809,high-1.388,zinc,cream,sill)
    e.body(cover,p[:30]+p[33:],high-1.389,high-.065,cream,cream,fir)
    e.body(wing,p[30:34],grade-1.564,high-3.194,zinc,cream,sill)
    e.asset('Main exterior',mass,solid=True)
    e.asset('Curving roof profile',cover)
    e.asset('Lower east return',wing,solid=True)
    edge=Form()
    for i in list(range(29))+list(range(33,len(p))):
        w=Face(p[i],p[(i+1)%len(p)])
        L=w.length
        if L<.097:
            continue
        w.box(edge,L/2,.031,high-.077,L+.012,.113,.154,f.pale)
        w.box(edge,L/2,.014,high-.608,L,.062,.023,zinc)
        w.box(edge,0,.016,high-.751,.019,.049,1.232,zinc)
        if 4<=i<27:
            for j in range(7):
                y=w.pt(L*(j+.5)/7,0,0)
                x,t=(ax.r.transposed()@(y-ax.o)).xy
                d=4.118-x
                ax.box(edge,x+d/2,t,high-1.396,d,.037,.021,cedar[1])
    e.asset('Rake joints and underside slats',edge)
    # Shaped metal surrounds have separate reveals and recessed glass.
    timber=Form()
    ax.box(timber,4.069,31.175,grade+2.017,.214,35.837,4.071,panel)
    ax.box(timber,4.013,31.175,grade+7.132,.129,35.838,6.753,cedar[0])
    for j in range(66):
        ax.box(timber,3.907,31.137,grade+3.802+.103*j,.132,35.721,.079,e.rng.choice(cedar))
    for j in range(13):
        ax.box(timber,3.994,31.164,grade+10.636+.163*j,.226,35.789,.081,zinc)
    for j in range(9):
        ax.box(timber,3.947,15.156+j*3.873,grade+1.841,.059,.026,3.727,sill)
    e.asset('Cedar screen and architectural concrete',timber)
    oval=Form()
    for c,z,r,t,phi in [(18.183,8.779,1.181,.692,-.751),(22.126,6.128,1.464,.748,.746),
                        (25.108,8.457,1.487,.801,.198),(30.435,6.611,1.718,.912,-.414),
                        (35.556,8.619,1.308,.694,.609),(40.362,6.116,1.473,.716,.779),
                        (44.811,8.366,1.057,.669,-.383)]:
        def loop(x,d):
            ring=[]
            for j in range(44):
                a=2*pi*j/44
                u=(r+d)*cos(a)
                v=(t+d)*sin(a)
                ring.append(ax.v(x,c+u*cos(phi)-v*sin(phi),grade+z+u*sin(phi)+v*cos(phi)))
            return ring
        outer,inner,base=loop(3.521,.093),loop(3.521,0.),loop(3.804,0.)
        for j in range(44):
            k=(j+1)%44
            oval.add([outer[j],inner[j],inner[k],outer[k]],[(0,1,2,3)],cream)
            oval.add([inner[j],base[j],base[k],inner[k]],[(0,1,2,3)],f.pale)
            oval.add([outer[j],outer[k],base[k],base[j]],[(0,1,2,3)],zinc)
        oval.add(base,[tuple(range(43,-1,-1))],blue)
        e.stats['windows']+=1
    e.asset('Elliptical window surrounds',oval)
    main=Form()
    for i in (1,2,3):
        w=Face(p[i],p[i+1])
        L=w.length
        n=max(2,round(L/1.431))
        step=L/n
        h=high-1.548
        w.box(main,L/2,.112,(grade+h)/2,L,.247,h-grade,f.gap)
        for j in range(n):
            u=(j+.5)*step
            for k in range(6):
                a=grade+.148+k*2.032
                mat=[sea,opal,sea,blue,f.glass[(j+k)%5]][(j+2*k)%5]
                w.box(main,u,.257,a+1.016,step-.031,.093,1.994,mat)
                w.box(main,u,.319,a,step,.116,.042,f.silver)
                e.stats['windows']+=1
            w.box(main,u-step/2,.343,(grade+h)/2,.051,.148,h-grade,f.silver)
            if i==3 and j>n//2:
                for k in range(28):
                    w.box(main,u,.397,h-.226-k*.097,step-.111,.248,.054,f.pale)
            if i==2 and j==0:
                w.box(main,u,.413,(grade+h)/2,.498,.614,h-grade,cream)
        w.box(main,L/2,.426,h+.047,L,.996,.207,fir)
        w.box(main,0,.382,(grade+h)/2,.272,.494,h-grade,cream)
    e.asset('North faceted curtain wall',main)
    for i in (27,28,30,31,32):
        w=Face(p[i],p[i+1])
        L=w.length
        top=high-(1.397 if i in (27,28) else 3.135)
        skin=Form()
        n=max(1,round(L/3.612))
        w.box(skin,L/2,.081,(grade+top)/2,L,.191,top-grade,zinc)
        for j in range(round((top-grade)/.126)):
            w.box(skin,L/2,.178,grade+.031+.126*j,L,.061,.068,f.silver)
        for j in range(n+1):
            w.box(skin,j*L/n,.206,(grade+top)/2,.074,.129,top-grade,f.pale)
        if i==27:
            f.ribbed(skin,w,L*.724,L*.531,grade+4.092,top-.145,copper)
            w.box(skin,L*.724,.196,grade+8.346,L*.529,.168,8.529,copper)
            for j in range(41):
                w.box(skin,L*.46+.171*j,.277,grade+8.346,.044,.071,8.529,cedar[3])
            w.box(skin,L*.719,1.458,grade+3.838,L*.552,2.816,.264,f.iron)
            w.box(skin,L*.719,1.461,grade+3.699,L*.536,2.756,.062,fir)
        elif i==28:
            for h in (2.317,6.967):
                f.ribbon(skin,w,L*.467,L*.907,grade+h,1.153,13,frame=f.pale)
                w.box(skin,L*.467,.402,grade+h,L*.906,.133,.046,f.silver)
            w.box(skin,L*.592,.218,grade+10.861,6.341,.152,2.304,cream)
        elif i==31:
            f.ribbon(skin,w,L*.5,L*.877,grade+4.623,1.328,9,frame=f.silver)
        e.asset('Metal facade '+str(i),skin)
    return e.finish([ax.view('AerialWingFront',14.912,69.337,9.563,49.698,grade+6.058,20.841),
                     ax.view('AerialWingWest',-11.227,1.147,1.903,14.916,grade+6.401,17.586)],
                    crest_m=round(high,3))

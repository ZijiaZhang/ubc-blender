"""Friedman Building, 2177 Wesbrook Mall, VBL10120.

1961 Block B, 1967 lecture theatre and 2008 renewal. Exterior control
points from UBC GIS, geometry of returns from VHF case study p.4.
"""
from math import atan2, cos, sin, hypot, pi
from mathutils import Vector, Matrix
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face

UID='VBL10120'
MODULE='FriedmanMall'
VIEWS=('FriedmanNorth','FriedmanSouth')
TINTS={'Ivory':(1.949,1.914,1.838),'Weathered white':(1.637,1.616,1.586),
       'Additions':(1.386,1.271,1.168),'Rain stain':(.781,.695,.631),
       'Wet plinth':(.884,.918,.914)}
SCANS={**ESB_SCANS,**{'FRDM | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((411.216,-446.539),(411.217,-438.721),(392.896,-438.720),(392.896,-442.448),
      (391.905,-442.447),(391.905,-439.462),(323.919,-439.460),(323.919,-454.946),
      (346.980,-454.947),(346.981,-458.380),(365.176,-458.380),(365.176,-454.755),
      (391.763,-454.755),(391.764,-453.474),(392.991,-453.474),(392.992,-457.279),
      (396.144,-457.279),(396.144,-470.372),(408.022,-470.373),(408.023,-457.147),
      (411.216,-457.148),(411.217,-449.521),(412.169,-449.521),(412.169,-446.539))


def build(scene):
    e=Exterior(scene,'FRDM',UID,'184 | Wesbrook Mall · Friedman Building',MODULE)
    e.col['sources']='UBC GIS, VHF Friedman Building, UBC Learning Spaces, Faculty of Medicine'
    p,high=e.survey(RING)
    chalk,pale,cast,damp,wet=[e.scan(k,v) for k,v in TINTS.items()]
    broom=e.use('Earth | Broom finish',3.33)
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    ivory=e.paint('Porcelain white',(.552,.563,.552),.31,.215)
    silver=e.paint('Clear anodised',(.569,.584,.597),.286,.628)
    navy=e.paint('Wayfinding blue',(.009,.025,.212),.309,.174)
    membrane=e.paint('Membrane',(.166,.175,.173),.748,.023)
    green=e.paint('Bin green',(.022,.092,.031),.424,.098)
    enamel=[e.paint('Porcelain panel '+str(i),v,.269,.314) for i,v in enumerate(
        [(.253,.182,.159),(.226,.157,.138),(.266,.198,.176),(.283,.212,.196)])]
    # Public entries recessed into the north addition, original slab and
    # south facade. A 1967 low wing aligns with the lecture theatre.
    west=p[4:8]+[(383.283,-454.759),(383.283,-454.287),(385.629,-454.284),
            (385.629,-454.758)]+p[12:14]
    west[2:2]=[(367.185,-439.461),(367.185,-440.217),(365.481,-440.217),
               (365.481,-439.461),(360.311,-439.461),(360.311,-440.484),
               (358.778,-440.484),(358.778,-439.461)]
    block,add,hall,plant=Form(),Form(),Form(),Form()
    e.body(block,west,85.853,93.979,pale,damp,cast)
    e.body(block,p[4:8]+p[12:14],93.969,104.451,damp,membrane,pale)
    e.asset('1961 Block B and door recesses',block,solid=True)
    east=p[0:2]+[(409.016,-438.721),(409.016,-442.059),(405.984,-442.059),
        (405.984,-438.721),(404.815,-438.721),(404.815,-439.252),
        (398.061,-439.252),(398.061,-438.721)]+p[2:4]+p[14:17]+p[19:]
    e.body(add,east,85.311,93.286,cast,damp,pale)
    e.body(add,p[0:4]+p[14:17]+p[19:],93.259,104.532,cast,membrane,pale)
    add.box((392.443,-447.897,96.378),(1.351,11.004,16.028),slate)
    e.asset('East addition and short link',add,solid=True)
    q=p[16:18]+[(400.093,-470.372),(400.093,-469.473),(401.523,-469.473),
               (401.523,-470.372),p[18],(408.022,-463.571),(407.258,-463.571),
               (407.258,-461.929),(408.022,-461.929),p[19]]
    e.body(hall,q,85.293,93.06,cast,damp,cast)
    e.body(hall,p[16:20],93.017,101.537,cast,membrane,cast)
    e.asset('Lecture theatre and lower exits',hall,solid=True)
    for pts,z in [(p[4:8]+p[12:14],104.451),(p[:4]+p[14:17]+p[19:],104.532),
                  (p[16:20],101.537)]:
        for a,b in zip(pts,pts[1:]+pts[:1]):
            w=Face(a,b)
            w.box(plant,w.length/2,.038,z-.134,w.length+.159,.449,.681,chalk)
            w.box(plant,w.length/2,.038,z+.221,w.length+.178,.492,.067,zinc)
    for x,y,w,d,z,h in [(346.221,-446.015,25.333,6.861,104.439,106.658),
                       (404.076,-446.231,8.441,9.717,104.528,107.914)]:
        plant.box((x,y,(z+h)/2),(w,d,h-z),pale)
        plant.box((x,y,h),(w+.19,d+.176,.112),zinc)
        n=round(w/1.171)
        for j in range(n):
            plant.box((x-w*.5+w*(j+.5)/n,y-d*.5,(z+h)/2),(.039,.074,h-z),slate)
        for j in range(9):
            plant.box((x+w*.5,y,z+.426+.138*j),(.166,d-.613,.084),slate)
    plant.box((403.481,-445.144,(107.868+high)/2),(1.487,1.382,max(.141,high-107.868)),zinc)
    e.asset('Plant and perimeter caps',plant)

    # Case study photos show narrow five-light groups and shallow pillow
    # reflections from the glazed porcelain. Fold four faces around a
    # slightly offset centre to give the metal a gentle changing highlight.
    def panel(f,w,u,z,b,h):
        du,dz=b/2-.009,h/2-.009
        q=[w.pt(u+x,.102,z+y) for x,y in ((-du,-dz),(du,-dz),(du,dz),(-du,dz))]
        q.append(w.pt(u,.102+e.rng.uniform(.002,.013),z))
        f.add(q,[(i,(i+1)%4,4) for i in range(4)],e.rng.choices(enamel,[8,2,3,1])[0])

    def ribbon(f,w,u,z,b,h,n,metal=silver):
        dx=b/n
        w.box(f,u,.068,z,b,.133,h,gap)
        for j in range(n):
            x=u-b/2+dx*(j+.5)
            w.box(f,x,.149,z,dx-.044,.067,h-.093,e.rng.choice(glass))
            w.box(f,x-dx/2,.181,z,.037,.083,h,metal)
            if e.rng.random()<.119:
                w.box(f,x,.206,z-.081,dx-.04,.054,.048,metal)
            e.stats['windows']+=1
        for s in (-1,1):
            w.box(f,u,.194,z+s*(h/2-.022),b,.141,.048,metal)
        w.box(f,u,.201,z-h/2-.042,b,.244,.051,slate)

    for a,b,label in [(5,6,'North'),(7,12,'South')]:
        w=Face(p[a],p[b])
        step=w.length/15
        for lo,hi in [(0,7),(7,15)]:
            f=Form()
            for j in range(lo,hi):
                u=(j+.5)*step
                w.box(f,j*step,.161,98.831,.313,.386,10.952,chalk)
                w.box(f,u,.189,93.427,step+.019,.417,.434,pale)
                for row in range(3):
                    z=93.644+row*3.512
                    ribbon(f,w,u,z+1.709,step-.286,1.211,5)
                    for k in range(5):
                        for mid,h in [(z+.548,1.096),(z+2.902,1.209)]:
                            panel(f,w,u+(k-2)*(step-.299)/5,mid,(step-.299)/5,h)
                x=w.pt(u,0,0).x
                if (a==5 and (357<x<369)) or (a==7 and (346<x<365 or 382<x<387)):
                    continue
                ribbon(f,w,u,92.174,step-.292,1.367,5)
                w.box(f,j*step,.122,91.486,.293,.317,3.747,pale)
            if hi==15:
                w.box(f,w.length,.164,98.831,.293,.389,10.918,chalk)
            e.asset(label+' enamel bays '+str(lo+1)+' to '+str(hi),f)
    f=Form()
    w=Face(p[6],p[7])
    for lo,hi in ((.178,6.683),(9.035,15.22)):
        u=(lo+hi)/2
        w.box(f,u,.083,98.443,hi-lo,.158,10.906,ivory)
        for j in range(124):
            z=93.065+j*.0869
            w.box(f,u,.168,z,hi-lo,.017,.009,damp)
            for i in range(22):
                a=lo+.274*(i+.5*(j%2))
                if a<hi:
                    w.box(f,a,.169,z+.043,.009,.018,.078,damp)
    e.asset('West glazed brick and recessed mortar',f)
    f=Form()
    for a,b in [((323.919,-446.19),(322.668,-446.19)),
                ((322.668,-446.19),(322.668,-448.664)),
                ((322.668,-448.664),(323.919,-448.664))]:
        w=Face(a,b)
        for j in range(3):
            ribbon(f,w,w.length/2,93.627+3.873*j,w.length,3.744,
                   3 if w.length>2 else 2)
            w.box(f,w.length/2,.212,95.674+3.873*j,w.length+.073,.311,.147,alu)
        w.box(f,0,.178,97.508,.127,.181,12.697,silver)
    e.asset('Projecting western stair glazing',f)
    e.collider('Stair bay',(323.337,-447.427,97.566),(1.439,2.503,12.644))

    # Deeper cast fins distinguish the lecture addition and the blank
    # flanks of the theatre. Door 957 sits behind the returns on the north.
    for i,j,n in [(1,2,4),(14,15,1),(15,16,1),(16,17,3),
                  (17,18,3),(18,19,3),(19,20,1),(20,21,2),(0,1,2)]:
        w=Face(p[i],p[j])
        f=Form()
        step=w.length/n
        h=101.396 if i in (16,17,18) else 104.397
        for k in range(n):
            u=step*(k+.5)
            w.box(f,k*step,.187,(90.168+h)/2,.253,.433,h-90.168,cast)
            for floor in range(2 if i in (16,17,18) else 3):
                z=94.829+floor*3.335
                w.box(f,u,.061,z+1.598,step-.169,.133,1.197,pale)
                if i in (16,18) and k==1:
                    w.box(f,u,.079,z,step-.275,.152,2.121,cast)
                else:
                    ribbon(f,w,u,z,step-.393,2.041,4,zinc)
                    for s in range(3):
                        w.box(f,u+step*(s-1)*.213,.293,z,.114,.377,2.162,pale)
        e.asset('Hall return '+str(i),f)
    doors,pave,trim,signs=Form(),Form(),Form(),Form()
    def door(idx,x,y,a,z=None):
        if z is None:
            z=e.ground(x,y)+.022
        r=Matrix.Rotation(a,3,'Z')
        def unit(t,d,h,b,w,H,tone):
            doors.box(Vector((x,y,z))+r@Vector((d,t,h)),(w,b,H),tone,r)
        unit(0,0,1.236,1.307,.268,2.536,gap)
        unit(0,.136,1.092,1.071,.084,2.167,silver)
        unit(0,.194,1.221,.948,.051,1.782,glass[idx%5])
        unit(0,.213,1.071,1.025,.051,.078,alu)
        unit(0,.186,2.313,1.143,.063,.241,glass[3])
        unit(.421,.266,1.056,.052,.074,.537,zinc)
        unit(0,.214,.034,1.239,.293,.049,alu)
        e.stats['doors'][idx]=[x,y,round(z,3)]
    door(125,322.548,-447.451,pi,91.352)
    door(362,384.452,-454.317,-pi/2)
    door(795,401.347,-439.162,pi/2)
    door(814,366.36,-440.171,pi/2)
    door(815,359.501,-440.346,pi/2)
    door(816,352.138,-454.908,-pi/2,91.972)
    door(817,399.397,-470.441,-pi/2)
    door(818,400.799,-469.432,-pi/2)
    door(819,407.312,-462.786,0)
    door(820,411.263,-456.445,0)
    door(957,407.499,-441.984,pi/2)
    for x,b in [(399.367,2.568),(403.393,2.714)]:
        doors.box((x,-439.083,90.957),(b,.081,2.754),slate)
        for j in range(3):
            doors.box((x+b*(j-1)/3,-439.022,90.927),(b/3-.061,.059,2.625),glass[j])
    doors.box((401.075,-437.258,92.768),(8.526,4.232,.623),cast)
    doors.box((401.075,-435.109,92.435),(8.641,.151,.119),damp)
    doors.box((401.074,-435.012,92.719),(1.662,.083,.249),gap)
    e.text('2177',401.094,-434.958,92.741,.652,white,pi/2)
    for x in (398.816,401.269,403.493):
        doors.box((x,-436.987,92.439),(.263,.419,.071),opal)
    e.asset('Clinic and service portals',doors)

    # Short suspended west treads and a separate raised south veranda.
    def steps(x,y,angle,w,z,count,run):
        r=Matrix.Rotation(angle,3,'Z')
        o=Vector((x,y,0))
        foot=e.ground(x,y)
        for k in range(count):
            h=foot+(k+1)*(z-foot)/count
            t=run*(k+.5)/count
            trim.box(o+r@Vector((t,0,h-.074)),(run/count+.011,w,.148),pale,r)
            trim.box(o+r@Vector((t-run/count*.5,0,h-.041)),(.044,w,.081),chalk,r)
            e.collider('Riser',o+r@Vector((t,0,h-.352)),(run/count,w,.704),angle)
        for side in (-1,1):
            t=side*(w/2-.074)
            a=o+r@Vector((0,t,foot+.944))
            b=o+r@Vector((run,t,z+.944))
            trim.stem(a,b,.026,.026,alu,12)
            for k in range(count+1):
                u=a.lerp(b,k/count)
                trim.stem(u-Vector((0,0,.998)),u,.017,.017,alu,10)

    steps(320.794,-447.451,0,1.938,91.352,4,1.342)
    trim.box((322.526,-447.451,91.221),(.813,2.131,.263),pale)
    e.collider('West sill',(322.526,-447.451,91.221),(.813,2.131,.263))
    steps(352.134,-460.783,pi/2,2.708,91.972,7,2.415)
    trim.box((356.082,-456.672,91.788),(18.198,3.469,.364),cast)
    e.collider('South deck',(356.082,-456.672,91.788),(18.198,3.469,.364))
    trim.box((356.082,-456.672,95.034),(18.362,3.807,.313),chalk)
    for x in (347.214,355.904,364.947):
        trim.box((x,-458.133,92.501),(.259,.293,4.824),pale)
        e.collider('Porch post',(x,-458.133,92.501),(.259,.293,4.824))
    for a,b in [(346.986,350.831),(353.504,365.174)]:
        trim.box(((a+b)/2,-458.273,92.981),(b-a,.099,.078),silver)
        for i in range(round((b-a)/.137)):
            trim.box((a+i*.137,-458.273,92.474),(.021,.046,1.054),silver)
        e.collider('Guard',((a+b)/2,-458.273,92.483),(b-a,.099,1.071))
    e.asset('Stair treads and south veranda',trim)
    for x,X,y,Y,n,m in [(398.948,403.279,-439.185,-429.934,4,8),
                        (383.225,385.526,-457.543,-454.258,2,3),
                        (318.931,320.777,-448.543,-446.354,2,2),
                        (347.145,356.973,-463.841,-460.808,7,3)]:
        e.paving(pave,x,X,y,Y,n,m,[broom,broom,cast,broom])
    e.asset('Courts and approaches',pave)
    signs.box((397.144,-434.714,90.996),(2.539,.103,.992),navy)
    for x in (395.93,398.346):
        signs.box((x,-434.703,90.408),(.083,.104,2.29),alu)
    for s,z,n in [('Friedman',91.213,1.898),('Building',90.972,1.633),
                  ('PT & Vestibular Clinic',90.686,1.987)]:
        e.text(s,397.138,-434.639,z,n,white,pi/2)
    for x,k in [(404.307,green),(403.731,slate)]:
        signs.box((x,-436.442,90.038),(.521,.536,1.027),k)
        signs.box((x,-436.451,90.581),(.554,.584,.083),k)
        e.collider('Bin',(x,-436.442,90.038),(.521,.536,1.089))
    e.asset('Directory and waste stations',signs)
    foliage=[e.paint('Rhododendron '+str(i),c,.713,.038) for i,c in enumerate(
        [(.023,.047,.018),(.042,.097,.027),(.083,.141,.052),(.148,.176,.063)])]
    for a,b,y in [(394.233,398.885,-436.526),(404.809,408.706,-436.516),
                  (371.744,386.142,-437.628),(326.794,345.433,-456.524)]:
        f=Form()
        z=e.ground((a+b)/2,y)
        if y>-450:
            f.box(((a+b)/2,y,z+.346),(b-a,2.771,.962),wet)
            f.box(((a+b)/2,y,z+.802),(b-a+.117,2.861,.071),cast)
            e.collider('Planter',((a+b)/2,y,z+.356),(b-a,2.771,.962))
            z+=.822
        for i in range(round((b-a)*1.854)):
            x=a+.497+i*.483
            h=e.rng.uniform(.573,1.241)
            q=y+e.rng.uniform(-.598,.582)
            f.crown((x,q,z+.378*h),(.709,.667,h*.728),e.rng.choice(foliage[:2]),e.rng,1)
            for j in range(19):
                az=e.rng.uniform(0,2*pi)
                r=e.rng.uniform(.191,.679)
                f.crown((x+cos(az)*r,q+sin(az)*r,z+h*(1.021-r*r)),
                        (.196,.171,.168),e.rng.choice(foliage),e.rng,0)
        e.asset('Rhododendrons '+str(round(a)),f)
    return e.finish([('FriedmanNorth',401.746,-430.099,(401.013,-439.196,92.546),18.119),
                     ('FriedmanSouth',347.551,-465.762,(352.262,-455.236,94.738),16.846)],
                    highest_m=round(high,4),block_m=104.451,hall_m=101.537)

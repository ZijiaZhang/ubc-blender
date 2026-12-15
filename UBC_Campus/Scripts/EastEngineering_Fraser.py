"""Fraser Hall at 2550 Wesbrook Mall. The stepped U-plan defines the
planted residents' court and the paired projections on either side."""
from math import atan2, ceil, cos, pi, sin, tau

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'FraserMall'
UID = 'VBL10117'
VIEWS = ('FraserWest','FraserSouth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'FRAS | Umber': (CAST,[.711,.467,.351]),
    'FRAS | Kiln shade': (CAST,[.562,.328,.264]),
    'FRAS | Fawn': (CAST,[.884,.563,.405]),
    'FRAS | Mortar': (CAST,[1.011,.924,.812]),
    'FRAS | Split granite': (CAST,[1.353,1.397,1.417]),
    'FRAS | Pale cap': (CAST,[1.618,1.636,1.586]),
    'FRAS | Footway': (CAST,[1.112,1.147,1.183]),
    'FRAS | Asphalt shingle': (CAST,[.342,.339,.36]),
    'FRAS | Oiled wood': ('Architecture/fine_grained_wood_base.jpg',[2.216,1.277,.648]),
}
P = [
    (532.9070,-998.7521),(532.7919,-993.5725),(523.8612,-993.7700),(523.8742,-994.3708),
    (519.9290,-994.4583),(519.9015,-993.2215),(509.1526,-993.4611),(509.1653,-994.0311),
    (504.9372,-994.1243),(504.9979,-996.8478),(503.9412,-996.8707),(504.2345,-1010.0538),
    (505.2685,-1010.0311),(505.3271,-1012.6829),(509.6143,-1012.5876),(509.6305,-1013.3234),
    (517.3168,-1013.1528),(517.4387,-1018.6410),(505.4292,-1019.4574),(505.4768,-1022.1567),
    (504.5142,-1022.1738),(504.7483,-1035.6193),(505.8899,-1035.5993),(505.9317,-1037.9803),
    (510.3145,-1037.9039),(510.3236,-1038.4617),(520.6498,-1038.2819),(520.6283,-1037.0381),
    (524.8239,-1036.9648),(524.8335,-1037.4968),(525.6250,-1037.4825),(533.4740,-1037.4275),
    (533.3594,-1032.2743),(534.6146,-1032.2464),(534.3806,-1021.6905),(533.4135,-1021.7119),
    (533.1401,-1009.3872),(534.3954,-1009.3594),(534.1595,-998.7252),
]


def build(scene):
    e = Exterior(scene,'Fraser Hall',MODULE,UID,'FRAS',
                 'UBC VBL10117, HRDEM, UBC Properties and VanMar project photographs',SCANS)
    clay,dark,light,mortar,stone,pale,paving,roof,wood = e.scans
    warm = e.paint('Ivory siding',(.721,.684,.601),.513,.089)
    white = e.paint('Cream window trim',(.858,.834,.774),.379,.196)
    ash = e.paint('Pebble grey',(.37,.349,.307),.566,.148)
    reveal = e.paint('Warm grey mullion',(.31,.311,.283),.353,.388)
    pewter = e.paint('Pewter',(.073,.085,.078),.413,.472)
    bronze = e.paint('Warm bronze',(.127,.094,.064),.393,.415)
    gold = e.paint('Plaque brass',(.644,.434,.118),.352,.573)
    bark = e.paint('Tree bark',(.135,.102,.073),.786,.012)
    green = e.paint('Holly',(.041,.073,.012),.814,.034)
    leaf = e.paint('Spring leaves',(.112,.214,.036),.763,.022)
    bronzeleaf = e.paint('Laurel',(.083,.152,.031),.817,.031)
    bond = e.form('Brick veneer')
    trim = e.form('Corner posts and trim')
    soffit = e.form('Light soffits')
    eaves = e.form('Shingles and guttering')
    porch = e.form('Porch and brick piers',True)
    signwall = e.form('Street marker',True)
    furniture = e.form('Garden bench and stands')
    garden = e.form('Forecourt trees and hedges')
    rng = e.rng
    base = 95.607
    step = 2.831
    top = base+4*step
    e.prism(P,94.643,top,mortar)
    e.stats['brick_count'] = 0
    def brick(f,a,b,lo,hi,fine=True,d=.117):
        n = ceil((hi-lo)/.08)
        f.put(bond,(a+b)/2,d-.061,(lo+hi)/2,b-a,.107,hi-lo,mortar)
        for j in range(n):
            z = lo+j*(hi-lo)/n
            if not fine or z>102.741:
                f.put(bond,(a+b)/2,d,z+.037,b-a,.031,(hi-lo)/n-.008,clay if j%7 else dark)
                continue
            u = a-.114*(j%2)
            while u<b-.016:
                x,y = max(a,u)+.003,min(b,u+.229)-.004
                if y>x:
                    m = rng.choice((clay,clay,clay,dark,light))
                    bond.add((f.point(x,d,z+.004),f.point(y,d,z+.004),
                              f.point(y,d,z+.076),f.point(x,d,z+.076)),[(0,1,2,3)],m)
                    e.stats['brick_count'] += 1
                u += .229
    def window(f,u,z,w,h,style):
        a,b = u-w/2,u+w/2
        if style=='ribbon':
            e.window(f,a,b,z,z+h,2,3,.227,white)
        elif style=='corner':
            e.window(f,a,b,z,z+h,1,3,.227,white)
        else:
            e.window(f,a,b,z,z+h,[a+w*.293],1,.221,white)
            f.put(e.frames,a+w*.146,.291,z+.63*h,w*.294,.115,.065,white)
            if rng.random()<.193:
                e.frames.box(f.point(a+w*.146,.354,z+.818*h),(w*.279,.086,h*.327),
                             e.glass[3],f.R@Matrix.Rotation(-.201,3,'X'))
        f.put(trim,u,.276,z+h+.077,w+.179,.224,.126,pale)
        f.put(trim,u,.251,z-.046,w+.099,.22,.088,warm)
        if rng.random()<.368:
            t = rng.uniform(.139,.659)
            f.put(trim,u,.246,z+h-.063-t/2,w-.096,.019,t,ash if rng.random()<.55 else warm)
    # Bedrooms on the first three floors have a narrow operable leaf
    # beside a larger fixed pane. The top floor is a continuous clerestory.
    for i,n in ((0,2),(1,3),(3,1),(5,3),(7,1),(10,4),(13,1),
                (15,3),(17,4),(20,4),(23,1),(25,3),(27,1),(30,3),
                (31,2),(33,3),(35,4),(37,3)):
        f,L = edge(P,i)
        fine = 7<=i<=25
        brick(f,.03,L-.027,base-.623,base+3*step,fine)
        for k in range(n):
            x = (k+.5)*L/n
            w = min(1.526,L/n-.653)
            for j in range(3):
                window(f,x,base+j*step+.781,w,1.497,'room')
            f.put(trim,x,.041,base+3.5*step,L/n-.02,.153,step,warm)
            window(f,x,base+3*step+.577,L/n-.299,1.76,'ribbon')
        for j in range(1,4):
            f.put(trim,L/2,.139,base+j*step-.181,L,.131,.082,dark)
        if i in (10,20,5,25,33,37):
            for u in (L*.13,L*.87):
                f.put(soffit,u,.474,base+step*3.044,L*.267,1.271,.206,warm)
                f.put(eaves,u,1.111,base+step*3.089,L*.267,.171,.198,pewter)
            f.put(soffit,L*.5,.417,top-.079,L+.814,1.77,.143,warm)
        f.put(soffit,L*.5,.336,top-.043,L+.979,1.462,.201,warm)
        f.put(eaves,L*.5,1.082,top+.034,L+1.068,.154,.173,pewter)
        if L>7.:
            f.put(trim,L*.486,.253,101.043,.117,.127,11.862,pewter)
            e.span(eaves,f.point(L*.486,.229,106.656),f.point(L*.486,1.095,top+.061),
                   .101,.129,pewter)
    # Corner stacks in cream panels face each other across the entry.
    for i in (8,12,18,22):
        f,L = edge(P,i)
        f.put(trim,L/2,.066,101.102,L,.229,11.572,warm)
        for j in range(4):
            window(f,L/2,base+j*step+.768,1.496,1.563,'corner')
            f.put(trim,L/2,.197,base+j*step+.236,L,.057,.041,ash)
    for i in (2,4,6,9,11,14,19,21,24,26,28,29,32,34,36,38):
        f,L = edge(P,i)
        f.put(trim,L/2,.078,101.101,L,.211,11.608,warm if L<1.13 else dark)
    # Two shallow hip roofs are joined by the longitudinal east slope.
    def hip(x,y,w,l,h,axis):
        R = Matrix.Rotation(axis,3,'Z')
        def q(x0,y0,z):
            return Vector((x,y,z))+R@Vector((x0,y0,.0))
        a,b,c,d = (q(u*w/2,v*l/2,top+.045) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)))
        p,r = q(-(w-l)*.5,0.,h),q((w-l)*.5,0.,h)
        eaves.add((a,b,c,d,p,r),[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],roof)
        for left,right in ((a,p),(d,p),(b,r),(c,r),(p,r)):
            e.span(eaves,left,right,.143,.069,roof)
        for a1,b1,p1,p2 in ((a,b,p,r),(c,d,r,p),(d,a,p,p),(b,c,r,r)):
            e.span(soffit,a1,b1,.277,.197,warm)
            e.span(eaves,a1,b1,.302,.094,pewter)
            for k in range(1,39):
                e.span(eaves,a1.lerp(p1,k/39),b1.lerp(p2,k/39),.024,.017,pewter)
    hip(519.16,-1003.547,31.176,21.002,109.741,.0218)
    hip(519.65,-1028.396,30.977,20.664,109.794,.0174)
    hip(525.804,-1015.45,38.452,17.184,110.192,pi/2+.022)
    eaves.box((525.11,-1013.006,109.923),(1.868,1.78,2.346),warm)
    eaves.box((525.11,-1013.006,111.123),(2.069,1.99,.116),pewter)

    # Double-height portal on the actual centre of the survey notch.
    # The two flights of upper ribbon glazing remain visible above it.
    entry = Face(517.386,-1016.227,-pi/2+.0221)
    z = e.ground(517.386,-1016.227)+.023
    e.door(621,517.31,-1016.227,-pi/2+.0221,2,reveal,True,.938)
    for s in (-1,1):
        a,b = sorted((1.032*s,1.894*s))
        e.window(entry,a,b,z+.146,z+2.483,1,2,.134,reveal,True)
        entry.put(porch,s*2.223,1.747,z+2.846,.459,.49,5.768,clay)
        brick(entry,s*2.223-.234,s*2.223+.234,z,z+5.657,True,2.013)
        entry.put(trim,s*2.223,1.746,z+.197,.587,.573,.413,stone)
    entry.put(porch,.0,1.151,z+5.686,5.317,2.652,.189,ash)
    entry.put(soffit,.0,1.149,z+5.568,5.108,2.471,.084,wood)
    entry.put(eaves,.0,2.497,z+5.741,5.468,.144,.21,pewter)
    entry.put(trim,.0,.121,z+2.598,3.864,.179,.427,warm)
    e.letters(entry,'2550',.0,.221,z+2.612,.672,pewter)
    e.window(entry,-1.926,1.926,z+2.843,z+5.441,3,4,.098,reveal,True)
    for i in range(2):
        h = base+step*(i+2)
        entry.put(trim,.0,.113,h+.296,5.477,.243,.671,warm)
        e.window(entry,-2.651,2.754,h+.689,h+2.548,6,3,.223,white)
    entry.put(soffit,.0,.257,top-.053,6.773,1.927,.178,warm)
    # A draped approach follows route 2288 with a shallow skew from
    # the sidewalk to the entrance. Build the sign in the left wall.
    e.pavement(495.863,517.249,-1017.581,-1014.866,paving,.621)
    e.pavement(499.19,503.257,-1019.285,-1017.573,paving,.566)
    for a,b in ((-1014.711,-998.492),(-1038.872,-1017.836)):
        f = Face(497.291,b,-pi/2+.023)
        length = b-a
        for i in range(ceil(length/.573)):
            u = min(length-.203,(i+.5)*.573)
            x,y,_ = f.point(u,.0,.0)
            z = e.ground(x,y)
            for j in range(3):
                f.put(signwall,u,.0,z+.131+j*.259,.563,.354,.251,stone)
            f.put(signwall,u,.0,z+.851,.572,.443,.133,pale)
    plaque = Face(497.362,-1013.611,-pi/2+.023)
    h = e.ground(497.362,-1013.611)
    plaque.put(e.signs,.0,.296,h+.533,1.329,.064,.521,pale)
    e.letters(plaque,'FRASER HALL',.0,.334,h+.54,.946,reveal)
    e.letters(plaque,'2550  WESBROOK  MALL',.0,.334,h+.396,.956,pewter)
    for s in (-1,1):
        e.span(e.signs,plaque.point(.032*s,.346,h+.778),plaque.point(.123*s,.346,h+.648),.046,.044,gold)
    plaque.put(e.signs,.0,.346,h+.694,.143,.037,.043,gold)
    for y in (-1014.489,-1017.909):
        x = 504.041
        h = e.ground(x,y)
        signwall.box((x,y,h+.596),(.632,.613,1.214),clay)
        signwall.box((x,y,h+1.234),(.753,.735,.134),pale)
        for j in range(16):
            furniture.box((x,y,h+.036+j*.071),(.643,.621,.009),mortar)
        for i in range(5):
            x1 = 505.174+.922*i
            h1 = e.ground(x1,y)
            pts = [(x1,y+.387*cos(k*pi/12),h1+.431+.387*sin(k*pi/12)) for k in range(13)]
            for a,b in zip(pts,pts[1:]):
                furniture.stem(a,b,.027,.027,e.alloy,8)
            for s in (-1,1):
                furniture.stem((x1,y+s*.387,h1),(x1,y+s*.387,h1+.446),.028,.028,e.alloy,8)
        e.box('Bike stand row',(507.033,y,h+.415),(3.798,.814,.839))
    z = e.ground(501.221,-1018.329)
    for x in (500.528,501.903):
        furniture.box((x,-1018.329,z+.196),(.119,.591,.471),pewter)
    for i in range(7):
        furniture.box((501.221,-1018.624+i*.087,z+.443),(1.974,.074,.069),wood)
        furniture.box((501.221,-1018.637-i*.017,z+.539+i*.071),(1.974,.054,.062),wood)
    e.box('Court bench',(501.221,-1018.358,z+.476),(1.979,.784,.952))
    for y in (-1014.671,-1017.883):
        h = e.ground(499.044,y)
        furniture.box((499.044,y,h+.423),(.154,.155,.856),pewter)
        furniture.box((499.044,y,h+.79),(.139,.151,.087),e.opal)
        e.box('Path marker',(499.044,y,h+.428),(.157,.154,.856))
    # Tall narrow plantings beside the wings, and broad evergreens
    # around the entrance piers. Preserve a clear route in the court.
    for x,y in ((502.509,-998.499),(502.627,-1007.55),(503.433,-1024.264),
                (503.422,-1034.574),(512.192,-1014.112),(512.266,-1017.951)):
        p = Vector((x,y,e.ground(x,y)))
        height = 9.413 if x<507 else 4.014
        q = p+Vector((.134,.049,height*.874))
        garden.stem(p,q,.089,.031,bark,8)
        for i in range(17):
            angle = 2.399*i
            R = Matrix.Rotation(angle,3,'Z')
            u = p.lerp(q,.149+i*.049)
            r = (.37+sin(pi*i/17)*.481)*(.68 if x>507 else 1.)
            v = u+R@Vector((r,0.,.581))
            garden.stem(u,v,.023,.008,bark,5)
            garden.crown(v,(.482,.484,.736),green if i%3 else leaf,rng,1)
            for j in range(7):
                a = v+R@Vector((.258,.106*(j-3),.421*cos(j)))
                garden.crown(a,(.218,.176,.312),leaf if j%2 else bronzeleaf,rng,0)
    for a,b,c,d,n in ((498.284,502.993,-1014.355,-995.384,101),
                      (498.337,503.339,-1037.321,-1019.548,113),
                      (510.316,515.109,-1014.42,-1013.367,31),
                      (508.989,515.243,-1018.503,-1017.999,35),
                      (505.021,531.484,-1040.162,-1039.173,63)):
        for j in range(n):
            x,y = rng.uniform(a,b),rng.uniform(c,d)
            z = e.ground(x,y)
            p = Vector((x,y,z+rng.uniform(.194,.657)))
            garden.crown(p,(.423,.436,.392),green,rng,1)
            for k in range(7):
                garden.crown(p+Vector((.279*cos(k),.311*sin(k),.185)),
                             (.179,.184,.179),leaf if k==2 else bronzeleaf,rng,0)
    return e.finish((
        (VIEWS[0],495.831,-1016.451,(517.274,-1016.199,100.112),25.132),
        (VIEWS[1],494.947,-1038.944,(505.278,-1028.123,101.561),20.453)))

"""UBC Hospital, Detwiller Pavilion. The long low rear block and the
taller psychiatry wing have very different roof and terrain levels."""
from math import ceil, pi

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


UID = 'VBL10334'
MODULE = 'DetwillerMall'
VIEWS = ('DetwillerNorth','DetwillerWest','DetwillerEast')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'DPAV | Concrete piers': (CAST,[1.437,1.462,1.443]),
    'DPAV | Unfinished concrete': (CAST,[1.184,1.132,1.08]),
    'DPAV | Concrete damp': (CAST,[.729,.716,.652]),
    'DPAV | Precast sill': (CAST,[1.582,1.588,1.531]),
    'DPAV | Paving': (CAST,[1.27,1.221,1.146]),
    'DPAV | Tar and gravel': (CAST,[.734,.313,.236]),
    'DPAV | Rail timber': ('Architecture/fine_grained_wood_base.jpg',[1.98,1.323,.781]),
}
P = [
    (404.8976,-663.3899),(404.9338,-647.5294),(385.1407,-647.5346),(385.1359,-651.2005),
    (381.3981,-651.2017),(381.3981,-652.7241),(356.4373,-652.7170),(356.4339,-651.3503),
    (350.5886,-651.3254),(350.5893,-657.8650),(345.1557,-657.8675),(345.1484,-663.0688),
    (346.3003,-663.0618),(346.3033,-665.3103),(349.2222,-665.3090),(349.2165,-669.6367),
    (381.7376,-669.6399),(381.7376,-669.0131),(385.2595,-669.0110),(385.3796,-690.0289),
    (363.0387,-690.0123),(363.0388,-691.7942),(357.0030,-691.7827),(357.0062,-694.9199),
    (350.9958,-694.9344),(351.0082,-710.1475),(353.1843,-710.1511),(353.1862,-711.1719),
    (359.2513,-711.1738),(359.2581,-714.7650),(381.8533,-714.7390),(381.8538,-716.3608),
    (408.1538,-716.3910),(408.1465,-714.6311),(430.6767,-714.6617),(430.6760,-711.1376),
    (436.8786,-711.1336),(436.8825,-710.0210),(439.1328,-710.0263),(439.1339,-694.7677),
    (433.0728,-694.7382),(433.0660,-691.7679),(427.0360,-691.7453),(427.0347,-690.1432),
    (404.8946,-690.1779),(404.9239,-668.6205),(408.2393,-668.6207),(408.2448,-663.3802),
]


def build(scene):
    e = Exterior(scene,'Detwiller Pavilion',MODULE,UID,'DPAV',
                 'VBL10334, HRDEM, UBC Archives, VCH directory and UBC DCN Laboratory',SCANS)
    pier,cast,stain,sill,paving,gravel,wood = e.scans
    dark = e.paint('Deep reveal',(.044,.041,.034),.382,.413)
    sage = e.paint('Shaded blinds',(.217,.261,.238),.453,.113)
    light = e.paint('Pale blinds',(.483,.46,.392),.451,.107)
    bronze = e.paint('Dark aluminium',(.094,.089,.074),.367,.493)
    bark = e.paint('Wood stems',(.146,.087,.048),.791,.024)
    green = e.paint('Evergreen',(.025,.077,.034),.828,.013)
    lime = e.paint('New leaves',(.103,.212,.036),.81,.019)
    leaves = e.paint('Hedge',(.052,.148,.043),.836,.016)
    precast = e.form('Precast vertical shades')
    streaks = e.form('Board joints and splash stains')
    curtains = e.form('Partly closed blinds')
    roof = e.form('Flat roof and plant')
    canopy = e.form('East arrival',True)
    site = e.form('Site fittings')
    grounds = e.form('Beds and climbing plants')
    rng = e.rng
    low,high = 102.21,113.302
    # STEP returns to the recessed public doors between projecting
    # flanks. The high wing sits directly on the northern low roof.
    STEP = [(404.91,-662.053),(403.616,-662.06),(403.624,-658.044),(404.919,-658.041)]
    ring = [P[0]]+STEP+P[1:]
    e.prism(ring,90.979,low,cast)
    e.prism(P[3:19],low-.083,high,cast)
    e.prism(P[7:15]+[(356.431,-665.304)],high-.067,115.953,pier)
    e.prism(P[3:6]+[(381.533,-668.827),(385.261,-668.827)],high-.053,115.379,pier)
    # Stair and ventilation caps follow the high returns.
    roof.box((348.912,-660.522,116.173),(7.669,5.254,1.607),cast)
    roof.box((348.912,-660.522,117.013),(7.942,5.462,.168),sill)
    roof.box((384.879,-662.655,114.183),(6.798,8.611,2.196),cast)
    roof.box((384.879,-662.655,115.315),(7.044,8.843,.177),sill)

    def weather(f,x,d,z,w):
        for _ in range(rng.choice((1,2,2,3))):
            h = rng.uniform(.048,.581)
            f.put(streaks,x+rng.uniform(-w,w),d,z-h/2,rng.uniform(.008,.033),.009,h,stain)
    def fins(f,a,b,n,floors,base,step,offset=.11,blank=()):
        module = (b-a)/n
        cap = base+step*floors
        for i in range(n+1):
            u = a+i*module
            f.put(precast,u,.229+offset,(base+cap)*.5+.039,.208,.596,cap-base-.411,pier)
            f.put(precast,u,.529+offset,(base+cap)*.5+.038,.131,.085,cap-base-.439,sill)
            f.put(streaks,u,.556+offset,base+.235,.147,.056,.074,stain)
            for j in range(1,floors):
                f.put(streaks,u,.31+offset,base+step*j,.214,.545,.023,stain)
            if i==n:
                continue
            x = u+module/2
            for j in range(floors):
                z = base+j*step
                if (i,j) not in blank:
                    e.window(f,u+.121,u+module-.121,z+.899,z+step-.421,1,1,offset,dark)
                    f.put(e.frames,x,offset+.031,z+1.568,module-.216,.111,.049,bronze)
                    if rng.random()<.49:
                        h = rng.uniform(.244,1.304)
                        f.put(curtains,x,offset+.026,z+step-.453-h/2,module-.324,.018,h,
                              sage if rng.random()<.572 else light)
                        f.put(curtains,x,offset+.046,z+step-.453-h,module-.33,.042,.041,dark)
                    f.put(precast,x,offset+.18,z+.788,module-.121,.459,.184,pier)
                    weather(f,x,offset+.215,z+.696,module*.31)
                f.put(precast,x,offset+.057,z+.36,module-.173,.294,.701,cast)
                f.put(streaks,x,offset+.208,z+.092,module-.169,.017,.034,stain)
        f.put(precast,(a+b)*.5,offset+.091,cap-.093,b-a+.314,.637,.276,pier)
        f.put(e.flash,(a+b)*.5,offset+.092,cap+.081,b-a+.423,.701,.103,e.zinc)
    def bare(f,L,h):
        n = ceil(L/1.563)
        for i in range(n):
            u = (i+.5)*L/n
            f.put(precast,u,.046,(h+93.87)/2,L/n-.021,.176,h-93.87,pier)
            weather(f,u,.138,h-.112,.693*L/n)
        f.put(e.flash,L*.5,.052,h+.049,L+.096,.286,.123,e.zinc)
    # Full-height concrete mullions with a recessed bronze window per
    # bay. Ends of the tower are largely closed circulation shafts.
    for i,n in ((5,32),(15,45)):
        f,L = edge(P,i)
        blanks = ((0,0),(1,0)) if i==15 else ()
        step = (L-.447)/n
        groups = ((0,5),(5,13),(13,21),(21,29),(29,37),(37,45)) if i==15 else ((0,8),(8,16),(16,24),(24,32))
        for a,b in groups:
            fins(f,.307+step*a,.134+step*b,b-a,5,94.639,3.719,.116,blanks if a==0 else ())
    for i in (3,4,6,7,8,9,10,11,12,13,14,17):
        f,L = edge(P,i)
        bare(f,L,115.937 if i in (7,8,9,10,11,12,13) else 115.327 if i in (3,4) else high)
        if i in (8,10):
            fins(f,1.693,3.085,1,4,98.376,3.709,.216)
    # Three levels at the deep courtyard. The lower storey is partly
    # buried on the south and east as the terrain rises.
    doors = {21:((0,0),),31:((8,0),(9,0)),43:((0,0),),18:((2,0),)}
    for i,count in ((18,14),(19,15),(21,4),(23,4),(24,10),(27,4),
                    (29,15),(31,18),(33,15),(35,4),(38,10),(39,4),
                    (41,4),(43,15),(44,14)):
        f,L = edge(P,i)
        fins(f,.227,L-.22,count,3,91.317,3.612,.085,doors.get(i,()))
    for i in (20,22,25,26,28,30,32,34,36,37,40,42,45,46,47):
        f,L = edge(P,i)
        bare(f,L,low)
    f,L = edge(P,1)
    fins(f,.327,L-.333,13,2,94.494,3.828,.109,
         ((4,0),(5,0),(6,0),(9,0),(10,0),(11,0)))
    f,L = edge(P,2)
    bare(f,L,low)
    for x,y,width,length,h in ((395.5,-674.542,4.7,6.747,106.527),
                                (396.143,-698.554,10.236,6.044,106.897)):
        roof.box((x,y,(low+h)*.5),(width,length,h-low),cast)
        roof.box((x,y,h+.085),(width+.282,length+.337,.179),pier)
        for z,a in ((y-.5*length,0.),(y+.5*length,pi)):
            f = Face(x,z,a)
            for i in (-1,1):
                e.grille(f,i*width*.25,h-1.758,width*.5-.392,2.029,23)
    for x,y,w,l,h in ((395.048,-668.5,19.33,41.123,low),
                       (394.938,-702.327,63.196,23.77,low),
                       (356.921,-701.988,11.299,14.842,low),
                       (433.12,-701.963,11.41,14.97,low),
                       (368.617,-660.865,24.66,15.963,high)):
        roof.box((x,y,h+.021),(w,l,.076),gravel)
        for j in range(1,ceil(w/3.014)):
            roof.box((x-w*.5+j*3.014,y,h+.082),(.028,l,.046),e.zinc)

    # Red and ivory sun screens outside the low southern wing.
    red = e.paint('Oxide red',(.324,.042,.027),.443,.234)
    ivory = e.paint('Ivory',(.697,.626,.507),.444,.175)
    paver = e.paint('Red paving',(.219,.078,.052),.738,.039)
    rail = e.paint('Flashed tube',(.377,.372,.335),.309,.481)
    for side,n,mat in ((29,6,red),(33,5,ivory)):
        f,L = edge(P,side)
        bay = L/n
        for i in range(n):
            c = (i+.5)*bay
            for u in (c-bay*.46,c+bay*.46):
                f.put(precast,u,1.007,98.537,.103,.104,6.985,mat)
            for j in (0,1):
                z = 94.972+j*3.583
                f.put(precast,c,.668,z,bay-.082,1.244,.212,pier)
                f.put(site,c,1.236,z+1.021,bay-.064,.083,.08,mat)
                for k in range(22):
                    f.put(site,c+(k-10.5)*bay/23,1.239,z+.57,.031,.049,.924,mat)
                if side==29:
                    for k in range(15):
                        f.put(site,c+(k-7)*bay/16,1.171,z+2.183,.111,.097,2.304,red)
        f.put(precast,L*.5,.611,102.171,L+.104,1.531,.168,sill)
    # Exhausts and a pair of pyramidal vents on the lower roof.
    for x,y in ((363.327,-694.434),(428.775,-694.346)):
        roof.box((x,y,102.848),(2.249,2.286,1.361),pier)
        roof.add([(x+a,y+b,103.511) for a,b in ((-1.297,-1.297),(1.297,-1.297),
                  (1.297,1.297),(-1.297,1.297))]+[(x,y,104.189)],
                 [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],e.white)
    for i in range(12):
        x,y = 434.931+(i%3)*1.315,-704.099+(i//3)*1.578
        roof.box((x,y,102.538),(1.111,1.129,.61),e.zinc)
        roof.stem((x,y,102.828),(x,y,103.029),.481,.512,e.alloy,16)
        roof.stem((x,y,103.027),(x,y,103.052),.449,.449,e.black,16)
        for j in range(8):
            roof.box((x,y-.352+.101*j,103.083),(.539,.027,.04),e.alloy)
    # The address marker is inset in the front of the centre connector.
    for start,end in ((-663.39,-662.05),(-658.04,-647.538)):
        f = Face(404.919,start,pi/2)
        if end-start>2:
            fins(f,.198,end-start-.253,7,2,94.387,3.861)
        else:
            bare(f,end-start,low)
    f,h = e.door(476,403.642,-660.039,pi/2,1,bronze,True,1.218)
    for sign in (-1,1):
        a,b = sorted((.671*sign,1.986*sign))
        e.window(f,a,b,h+.04,h+2.523,1,1,.074,bronze,True)
    e.window(f,-1.983,1.99,h+2.551,h+3.736,3,1,.089,bronze)
    e.window(f,-1.983,1.99,h+4.733,101.813,4,1,.147,bronze)
    f.put(canopy,0.,2.284,h+3.888,5.814,4.884,.474,pier)
    f.put(e.flash,0.,2.284,h+4.161,5.917,5.04,.106,e.zinc)
    f.put(e.signs,0.,4.748,h+3.891,4.433,.119,.476,e.navy)
    e.letters(f,'Detwiller Pavilion',0.,4.829,h+3.895,2.994)
    for i in (-1,1):
        f.put(canopy,i*2.348,3.828,h+1.854,.289,.384,3.763,pier)
        f.put(e.flash,i*.989,2.461,h+3.634,.331,1.092,.075,e.opal)
    f.put(e.signs,2.22,1.575,h+2.248,.659,.111,.32,e.navy)
    e.letters(f,'2255',2.22,1.646,h+2.248,.492)
    for idx,x,y,a,n in ((134,351.826,-651.271,pi,2),(221,356.956,-693.379,-pi/2,1),
                         (1008,351.969,-710.169,0.,1),(1009,350.962,-709.253,-pi/2,1),
                         (1010,350.948,-700.381,-pi/2,1),(1028,394.964,-716.411,0.,1),
                         (1034,426.414,-690.097,pi,1),(1035,396.341,-647.515,pi,1),
                         (1036,394.941,-647.516,pi,1),(1037,389.433,-647.517,pi,1),
                         (1038,387.986,-647.52,pi,1),(1039,382.011,-651.19,pi,1),
                         (1040,346.281,-664.379,-pi/2,1),(1041,385.198,-672.902,-pi/2,1)):
        f = Face(x,y,a)
        p = f.point(0.,.728,0.)
        z = e.ground(p.x,p.y)+.013
        if idx==1010:
            z += .627
            for j in range(4):
                f.put(site,0.,1.975-j*.333,z-.563+.158*j,2.132,.346,.169,cast)
            f.put(canopy,0.,1.298,z+2.778,3.047,2.904,.415,pier)
            f.put(site,0.,1.041,z-.08,2.12,.647,.169,sill)
            # Walkable slope matching the short stair under the canopy.
            ramp = e.form('West entrance incline',True)
            ramp.add([f.point(u,v,t) for u,v,t in ((-1.066,2.188,z-.638),(1.066,2.188,z-.638),
                      (1.066,1.207,z),(-1.066,1.207,z),(-1.066,.648,z),(1.066,.648,z))],
                     [(0,1,2,3),(3,2,5,4)],cast)
        e.door(idx,p.x,p.y,a,n,e.alloy,idx in (134,221,1035,1036,1037,1038,1039),z=z)
    e.pavement(403.784,419.407,-662.006,-658.076,paving)
    e.pavement(418.724,420.166,-679.41,-643.181,paving)
    e.pavement(420.186,446.438,-667.829,-665.276,paving)
    e.pavement(380.699,383.107,-651.185,-643.212,paving)
    e.pavement(348.642,381.49,-644.384,-641.754,paving)
    e.pavement(341.651,356.116,-694.703,-692.614,paving)
    e.pavement(349.482,381.728,-682.251,-670.508,paver,.976)
    # Timber handrails on planted paths and a small paved chess square
    # with concrete seats in the sheltered court.
    for x in (380.23,383.558):
        for i in range(7):
            y = -644.862-i*.978
            h = e.ground(x,y)
            site.box((x,y,h+.46),(.108,.109,.992),wood)
            if i:
                e.span(site,q,(x,y,h+.918),.12,.081,wood)
            q = (x,y,h+.918)
    for i in range(8):
        for j in range(8):
            x,y = 361.512+i*.456,-680.388+j*.456
            site.box((x,y,e.ground(x,y)+.044),(.451,.451,.067),sill if (i+j)%2 else dark)
    for x,y in ((358.51,-679.778),(365.219,-681.275),(368.155,-676.097),(375.206,-674.635)):
        z = e.ground(x,y)
        for s in (-1,1):
            site.box((x+s*.718,y,z+.234),(.161,.567,.441),pier)
        for j in range(6):
            site.box((x,y-.228+j*.092,z+.486),(1.769,.081,.071),wood)
        e.box('Court bench',(x,y,z+.25),(1.769,.522,.507))
    for x0,x1,y0,y1,N in ((352.14,377.982,-650.916,-645.19,104),
                          (409.161,417.931,-678.71,-662.696,129),
                          (354.23,384.148,-689.028,-684.06,73),
                          (413.271,428.934,-689.007,-680.62,96),
                          (406.721,417.411,-657.413,-650.15,78)):
        for i in range(N):
            x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
            if y>-651.43 and x<353.177:
                continue
            z = e.ground(x,y)
            p = Vector((x,y,z))
            q = p+Vector((.083,.057,rng.uniform(.334,1.183)))
            grounds.stem(p,q,.022,.014,bark,6)
            grounds.crown(q,(.526,.541,.533),green if i%4 else leaves,rng,1)
            for j in range(11):
                R = Matrix.Rotation(2.399*j+i,3,'Z')
                a = q+R@Vector((.317,.12,j*.052-.22))
                b = a+R@Vector((.259,.051,.133))
                w = R@Vector((.011,.096,.024))
                grounds.add((a,(a+b)*.5-w,b,(a+b)*.5+w),[(0,1,2),(0,2,3)],lime if j>8 else leaves)
    return e.finish((
        (VIEWS[0],368.825,-643.008,(363.529,-652.74,101.711),17.63),
        (VIEWS[1],351.182,-679.434,(368.312,-669.636,101.982),21.197),
        (VIEWS[2],418.754,-659.838,(403.648,-660.013,96.141),24.813)))

"""Djavad Mowafaghian Centre for Brain Health and the Koerner link.

Two overhangs, a raised east emergency exit and the glazed main lobby
are outside the footprint of the lower research wing.
"""
from math import ceil, cos, pi, sin, tau

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'BrainHealthMall'
UID = 'VBL10103'
VIEWS = ('BrainHealthNorth','BrainHealthEast','BrainHealthWest')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'CBH | Pale brick': (CAST,[2.047,2.079,2.112]),
    'CBH | Bed joint': (CAST,[1.288,1.323,1.372]),
    'CBH | Concrete': (CAST,[1.426,1.452,1.514]),
    'CBH | Pavement': (CAST,[1.227,1.267,1.294]),
    'CBH | Low roof': (CAST,[.473,.492,.531]),
    'CBH | Covered wood': ('Architecture/fine_grained_wood_base.jpg',[2.523,1.742,.924]),
    'CBH | Oiled seats': ('Architecture/fine_grained_wood_base.jpg',[1.691,.743,.372]),
}
P = [
    (447.6769,-640.8389),(447.5173,-575.3844),(437.9371,-575.4074),(437.9399,-576.4928),
    (437.5743,-576.4944),(437.5794,-578.3828),(436.3795,-578.3858),(436.3767,-577.1918),
    (435.5137,-577.1938),(435.5114,-576.5187),(420.3107,-576.5558),(420.3550,-594.5951),
    (386.7996,-594.6774),(386.9030,-636.9116),(420.4866,-636.9388),(420.5169,-649.1374),
    (444.6303,-649.0780),(444.6106,-640.8462),
]


def build(scene):
    e = Exterior(scene,'Centre for Brain Health',MODULE,UID,'CBH',
                 'VBL10103, Stantec plans and elevations, UBC Properties, Columbia Glazing, NRCan DSM',SCANS)
    brick,joint,cast,paving,tar,wood,seat = e.scans
    white = e.paint('Snow white panels',(.796,.821,.849),.352,.263)
    silver = e.paint('Metallic panels',(.531,.611,.662),.339,.438)
    ice = e.paint('Ice blue panels',(.388,.492,.548),.301,.317)
    teal = e.paint('Dark aqua',(.041,.167,.232),.192,.468)
    ink = e.paint('Glazing bead',(.028,.045,.052),.383,.448)
    night = e.paint('Deep blue spandrels',(.017,.042,.071),.225,.379)
    frit = e.paint('White ceramic frit',(.841,.899,.916),.357,.081)
    water = e.paint('Reflection pool',(.024,.081,.095),.084,.434)
    bronze = e.paint('Bronze anodised',(.193,.164,.139),.387,.537)
    shrubs = e.paint('Evergreen',(.027,.07,.024),.776,.034)
    lime = e.paint('New shoots',(.119,.183,.039),.791,.014)
    soffit = e.form('Wood soffits and white piers')
    folded = e.form('Folded outer skin')
    fins = e.form('Extruded window fins')
    masonry = e.form('White brick and mortar')
    pattern = e.form('Ceramic dots on glass')
    pool = e.form('Entry pool',True)
    bench = e.form('Forecourt benches')
    plants = e.form('Raised beds')
    passage = e.form('Covered link',True)
    mechanical = e.form('Roof plant')
    rng = e.rng
    underside,top = 103.291,117.216
    # The north and south edges of the overhanging floor have open
    # space underneath. In particular keep route 5444 open to Wesbrook.
    upper = P[:11]+P[15:]
    podium = [(447.497,-640.811),(447.425,-602.44),(445.161,-602.444),
              (445.143,-594.887),(420.354,-594.833),(420.349,-594.609),
              P[12],P[13],(420.481,-636.929),(420.489,-640.823)]
    e.prism(upper,underside,top,night)
    e.prism(podium,92.175,underside-.044,brick)
    e.prism(P[11:15],underside-.056,108.188,night)
    e.prism([P[11],P[12],(386.827,-604.241),(420.365,-604.16)],108.151,110.487,teal)
    # The roof glass folds up to the service core.
    for y,side in ((-594.547,1),(-604.229,-1)):
        pts = [(416.512,y,110.353),(420.427,y,110.353),(420.427,y,119.302)]
        folded.add(pts,[(2,1,0) if side>0 else (0,1,2)],teal)
        e.span(fins,pts[0],pts[2],.113,.164,ink)
    for i in range(6):
        y = -604.229+i*1.613
        a,b = (416.476,y,110.413),(420.448,y,119.337)
        q = Vector((0,1.598,0))
        folded.add((a,Vector(a)+q,Vector(b)+q,b),[(0,1,2,3)],e.glass[i%4])
        e.span(fins,a,b,.105,.139,ink)
    # A run of closely spaced dots with tapered branches follows each
    # original procedural curve on the curtain wall. No raster decal.
    def fritfield(f,limit,z0,z1,centres):
        for cx,cz,radius in centres:
            for branch in range(8):
                angle = branch*tau/8+rng.uniform(-.159,.159)
                length = rng.uniform(5.94,12.24)
                turns = rng.uniform(-.91,.91)
                for i in range(1,int(length/.137)):
                    run = i*.137
                    bend = angle+turns*sin(run*.31)*.494
                    u = cx+cos(bend)*run
                    z = cz+sin(bend)*run*.78
                    if u<.19 or u>limit-.19 or z<z0+.163 or z>z1-.163:
                        break
                    r = .063*(1-.682*run/length)
                    band = 1+int(radius*max(0.,1-run/1.124)*5)
                    for col in range(-(band//2),band//2+1):
                        c = col*(r*1.86)
                        x,h = u-c*sin(bend),z+c*cos(bend)
                        points = [f.point(x+r*cos(tau*j/7),.165,h+r*sin(tau*j/7)) for j in range(7)]
                        pattern.add(points,[(0,1,2,3,4,5,6)],frit)
    north,N = edge(P,11)
    f,east_length = edge(P,0)
    east = f
    # Full-height public atrium, silver uprights and opaque floor band.
    for a,b in ((0.,4.977),(4.977,N)):
        e.window(north,a,b,94.002,110.466,3 if not a else 16,6,.097,ink,True)
    north.put(folded,N*.5,.113,101.004,N,.074,1.845,silver)
    for j in range(20):
        north.put(fins,j*N/19,.163,102.241,.063,.189,16.549,ink)
    fritfield(north,N,94.014,110.431,[(2.682,98.976,.734),(11.132,105.77,.836),(16.23,98.093,.848),
                                     (24.712,105.217,.664),(31.466,99.778,.77)])
    e.window(north,-24.625,-.116,93.911,103.19,14,4,-.139,ink,True)
    # Lobby vestibule in front of the line of glazing.
    f,h = e.door(434,418.0826,-594.464,pi,2,e.alloy,True,.991)
    for sign in (-1,1):
        a,b = sorted((1.033*sign,1.977*sign))
        e.window(f,a,b,h+.085,h+2.543,1,1,.073,ink,True)
        f.put(soffit,sign*2.112,.13,h+2.679,.291,.573,5.451,white)
    e.window(f,-1.964,1.964,h+2.571,h+5.326,3,1,.097,ink,True)
    f.put(passage,.0,1.118,h+5.424,4.671,2.719,.191,ink)
    f.put(soffit,.0,.225,h+2.588,4.269,.67,.217,night)
    e.letters(f,'2215',0.,.591,h+2.589,.421)
    # North support columns taper slightly. Their irregular clustering
    # follows the three lines under the large glazed cantilever.
    for x in (421.039,425.814,431.741,437.093,443.515):
        for y in (-578.447,-585.27,-591.703):
            for offset in ((-.587,.573) if y==-578.447 or x==421.039 else (.0,)):
                a,b = x+offset,y+.169*sin(x)
                z = e.ground(a,b)
                soffit.stem((a,b,z-.058),(a,b,underside),.151,.212,white,12)
                soffit.stem((a,b,z-.067),(a,b,z+.184),.182,.179,e.alloy,12)
                e.box('Round pier',(a,b,(z+underside)/2),(.344,.35,underside-z))
    for i in range(88):
        x = 420.58+i*.273
        soffit.box((x,-585.752,underside-.039),(.269,17.488,.079),wood)
        if i%9==1:
            for y in (-579.932,-585.73,-591.666):
                soffit.stem((x,y,underside-.113),(x,y,underside-.059),.114,.114,e.opal,10)
    # Projecting curtain wall units on the upper research block.
    for j in range(3):
        z = underside+j*4.628
        for k in range(14):
            u = (k+.5)*east_length/14
            w = east_length/14
            out = 1.159 if (j,k) in ((0,6),(0,11),(1,6),(1,9),(2,2),(2,9)) else .086
            if out>.3:
                east.put(folded,u,out/2,z+2.308,w-.029,out,4.596,night)
                east.put(folded,u,out/2,z+.013,w,out+.124,.102,ink)
            e.window(east,u-w/2+.04,u+w/2-.04,z+.884,z+4.568,3,2,out+.034,ink)
            east.put(folded,u,out+.047,z+.432,w-.034,.112,.835,night)
            if (j*3+k)%5==2:
                east.put(folded,u-.326*w,out+.162,z+2.31,w*.319,.097,4.552,
                         white if k%2 else silver)
        for idx,n in ((1,2),(15,5),(16,2)):
            g,L = edge(P,idx)
            e.window(g,.038,L-.044,z+.774,z+4.539,n*3,2,.086,ink)
            g.put(folded,L/2,.09,z+.35,L-.018,.124,.689,night)
    # Pale composite panels, small offset punched windows and dark
    # ventilation slots on the west and north faces.
    for idx,n in ((9,4),(10,5),(14,3)):
        g,L = edge(P,idx)
        w = L/n
        for j in range(3):
            z = underside+j*4.627
            for k in range(n):
                u = (k+.5)*w
                c = u+(k%2-.5)*.706
                for i in range(3):
                    a = u+(i-1)*w/3
                    material = white if rng.random()<.733 else rng.choice((silver,ice,teal))
                    g.put(folded,a,.043,z+2.277,w/3-.019,.137,4.596,material)
                e.window(g,c-.441,c+.441,z+.898,z+3.554,1,1,.147,bronze)
                if k%2:
                    g.put(folded,c+.537,.134,z+2.269,.159,.171,4.583,teal)
    # Koerner glass link crosses pedestrian route 3866 above grade.
    passage.box((382.748,-601.249,107.155),(8.398,3.882,6.379),night)
    for y,a in ((-599.286,pi),(-603.222,0.)):
        f = Face(382.74,y,a)
        e.window(f,-4.099,4.108,106.012,110.271,5,2,.104,ink,True)
        f.put(folded,.0,.102,105.012,8.229,.12,1.912,night)
        f.put(fins,.0,.156,110.372,8.39,.264,.148,silver)
    passage.box((382.77,-601.253,103.954),(8.408,4.069,.156),cast)

    def course(f,L,lo,hi):
        n = ceil((hi-lo)/.108)
        for j in range(n):
            z = lo+(hi-lo)*(j+.5)/n
            f.put(masonry,L/2,.058,z,L,.119,(hi-lo)/n-.009,brick)
            # Sparse vertical joints avoid excessive silhouette geometry
            # on the opaque walls at the back.
            if j%4==1:
                for i in range(ceil(L/1.163)):
                    f.put(masonry,(i+.5)*1.163,.12,z,.012,.011,.099,joint)
    # East side, white masonry wing. Raised service door on the short
    # north return and deep, thin metal fins screening the low windows.
    f,L = edge(podium,0)
    course(f,L,93.278,103.146)
    e.window(f,3.381,L-7.236,94.813,101.572,19,2,.196,ink,True)
    f.put(folded,(3.381+L-7.236)/2,.221,98.431,L-10.623,.114,1.734,night)
    for i in range(22):
        u = 3.217+i*(L-10.188)/21
        f.put(fins,u,.478,98.264,.112,.706,7.456,silver)
        f.put(fins,u,.838,98.264,.079,.076,7.461,white)
    e.letters(f,'DJAVAD MOWAFAGHIAN',L-3.812,.18,99.214,5.21,bronze)
    e.letters(f,'CENTRE FOR BRAIN HEALTH',L-3.593,.18,98.612,5.646,bronze)
    z = 93.867
    e.door(1099,446.311,-602.338,pi,1,e.alloy,True,z=z)
    e.door(1098,440.898,-594.749,pi,1,e.alloy,True)
    stairs = e.form('Raised landing and incline',True)
    steps = e.form('Steps and handrails')
    stairs.box((447.304,-600.971,93.343),(4.256,2.43,1.014),cast)
    x0,x1 = 449.419,453.824
    y0,y1 = -602.161,-599.839
    g0,g1 = e.ground(x1,y0),e.ground(x1,y1)
    stairs.add(((x0,y0,z-.013),(x1,y0,g0),(x1,y1,g1),(x0,y1,z-.013)),[(0,1,2,3)],cast)
    treads = 11
    rise = (z-(g0+g1)/2)/treads
    run = (x1-x0)/treads
    for j in range(treads):
        x = x0+run*(j+.5)
        steps.box((x,(y0+y1)/2,z-rise*(j+.52)),(run+.009,y1-y0,rise),cast)
        steps.box((x+run*.477,(y0+y1)/2,z-rise*j-.021),(.051,y1-y0,.038),joint)
    for y in (y0+.037,y1-.037):
        for i in range(5):
            x = x0+(x1-x0)*i/4
            h = z-rise*treads*i/4
            steps.box((x,y,h+.458),(.038,.038,1.022),ink)
        e.span(steps,(x0,y,z+.958),(x1,y,z+.958-rise*treads),.054,.058,ink)
        steps.box((447.927,y,z+.982),(3.023,.052,.067),ink)
        for i in range(24):
            steps.box((446.491+i*.124,y,z+.481),(.029,.038,.956),ink)
    # Return to the narrow walk along Koerner and the southern passage.
    for i,n in ((12,6),(13,8)):
        f,L = edge(P,i)
        course(f,L,93.14,103.034)
        for j in range(n):
            u = (j+.549)*L/n
            if (i==12 and u<12.66) or (i==13 and u>L-2.08):
                continue
            e.window(f,u-.677,u+.677,94.162,100.462,1,2,.192,bronze)
        e.window(f,.038,L-.039,103.284,108.128,ceil(L/1.584),2,.114,ink)
    f = Face(386.793,-594.672,-pi/2)
    f.put(folded,4.067,.123,102.199,8.144,.229,16.504,teal)
    e.grille(f,2.131,108.713,.611,1.343,14,.273)
    for j in range(7):
        f.put(fins,j*1.314,.257,102.189,.024,.035,16.519,ice)
    for idx,x,y,a in ((1095,386.874,-631.296,-pi/2),(1096,386.846,-621.832,-pi/2),
                       (1097,386.79,-602.818,-pi/2),(861,419.36,-636.963,0.),
                       (1100,437.567,-640.864,0.)):
        f = Face(x,y,a)
        p = f.point(0.,.268,0.)
        e.door(idx,p.x,p.y,a,1,e.alloy,True)
    for x in (421.84,430.229,440.183):
        z = e.ground(x,-646.371)
        soffit.stem((x,-646.371,z),(x,-646.371,underside),.174,.205,white,12)
        e.box('South column',(x,-646.371,(z+underside)/2),(.383,.383,underside-z))
    # Flat roof and rooftop atrium. Two narrow glazed wedges on the
    # lower wing and stacks toward the street end of the main roof.
    for x,y,w,l,h in ((432.176,-611.236,23.375,71.149,top),
                      (403.639,-620.411,32.791,31.667,108.182),
                      (402.402,-599.366,30.877,8.756,110.509)):
        mechanical.box((x,y,h+.071),(w,l,.096),tar)
        for i in range(ceil(w/1.549)):
            mechanical.box((x-w/2+.088+i*1.549,y,h+.138),(.036,l,.037),e.zinc)
    for x in (395.82,409.548):
        for j in range(6):
            u = x+(j-3)*1.389
            mechanical.add(((u,-612.55,108.298),(u+1.381,-612.55,108.298),
                            (u+1.381,-609.271,109.569),(u,-609.271,109.569)),[(0,1,2,3)],e.glass[j%3])
            e.span(mechanical,(u,-612.55,108.298),(u,-609.271,109.569),.104,.136,e.alloy)
        mechanical.box((x,-609.264,108.892),(8.354,.137,1.358),silver)
    mechanical.box((431.936,-616.527,118.529),(18.128,46.522,2.474),silver)
    mechanical.box((431.911,-597.672,119.638),(21.614,11.729,4.775),ice)
    for j in range(3):
        x = 434.611+j*1.776
        mechanical.stem((x,-584.671,117.25),(x,-584.671,120.672),.64,.614,e.alloy,16)
        mechanical.stem((x,-584.671,120.616),(x,-584.671,121.32),.7,.482,e.zinc,16)
        mechanical.stem((x,-584.671,121.321),(x,-584.671,121.339),.436,.436,e.black,16)
    for x in (428.344,437.513):
        mechanical.box((x,-635.007,120.68),(6.57,5.586,1.943),e.zinc)
        mechanical.stem((x,-635.007,121.517),(x,-635.007,122.076),1.944,1.945,ice,24)
        mechanical.stem((x,-635.007,122.074),(x,-635.007,122.107),1.839,1.839,ink,24)
    # North entrance, reflection pool and benches.
    e.pavement(416.104,420.332,-594.319,-574.021,paving,1.27)
    e.pavement(386.594,416.103,-586.191,-583.207,paving,1.32)
    e.pavement(420.391,445.157,-594.413,-581.086,paving,1.416)
    e.pavement(415.543,447.319,-644.307,-642.622,paving,1.247)
    for x,y,w,l in ((410.084,-591.96,10.227,2.236),(413.021,-588.992,4.292,2.916)):
        z = 94.034
        pool.box((x,y,z-.199),(w,l,.513),water)
        for s in (-1,1):
            pool.box((x,y+s*l/2,z+.038),(w+.196,.216,.221),cast)
            pool.box((x+s*w/2,y,z+.038),(.218,l+.152,.219),cast)
    for x,y,a in ((401.097,-582.429,.0),(404.577,-582.424,.0),(408.256,-582.4,.0),
                  (410.876,-581.367,pi/2),(398.143,-586.829,pi),(394.963,-586.823,pi)):
        f = Face(x,y,a)
        z = e.ground(x,y)
        for s in (-1,1):
            f.put(bench,s*.864,.0,z+.228,.124,.579,.447,ink)
        for j in range(7):
            f.put(bench,0.,(j-3)*.081,z+.452,2.214,.073,.072,seat)
        for j in range(5):
            f.put(bench,0.,-.281,z+.537+j*.084,2.218,.067,.073,seat)
        e.box('Seat',(x,y,z+.431),(2.211,.594,.86),f.R)
    for j in range(13):
        x,y = 393.344+j*1.719,-576.044
        h = e.ground(x,y)
        bench.box((x,y,h+.413),(.137,.14,.863),ink)
        bench.box((x,y,h+.826),(.142,.144,.049),e.alloy)
        e.box('Bollard',(x,y,h+.419),(.141,.143,.852))
    for xa,xb,ya,yb,n in ((388.38,403.818,-593.898,-587.674,64),
                            (448.988,452.788,-640.441,-603.156,109),
                            (420.771,435.777,-580.651,-578.548,59),
                            (448.27,452.849,-598.754,-590.71,36)):
        for j in range(n):
            x,y = rng.uniform(xa,xb),rng.uniform(ya,yb)
            h = e.ground(x,y)
            plants.crown((x,y,h+.291),(.53,.491,.473),shrubs,rng,1)
            for k in range(4):
                a = tau*k/4+j
                plants.crown((x+.24*cos(a),y+.24*sin(a),h+.526),(.178,.152,.194),
                             lime if k==2 else shrubs,rng,0)
    return e.finish((
        (VIEWS[0],409.793,-574.283,(407.211,-594.624,101.694),21.616),
        (VIEWS[1],455.632,-590.832,(447.817,-609.327,100.171),19.812),
        (VIEWS[2],381.816,-612.707,(384.277,-601.338,104.313),17.963)))

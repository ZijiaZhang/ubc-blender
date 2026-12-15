"""Vista Point in East Campus, 5828 Thunderbird Boulevard.
The low brick townhouses, two-level lobby, south-facing garden room
and tall apartment block have separate silhouettes."""
from math import ceil, cos, pi, sin

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'VistaMall'
UID = 'VBL10011'
VIEWS = ('VistaWest','VistaSouth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'VIST | White paint': (CAST,[1.916,1.979,2.016]),
    'VIST | Balcony soffit': (CAST,[1.535,1.571,1.618]),
    'VIST | Terracotta': (CAST,[1.112,.518,.328]),
    'VIST | Burnt brick': (CAST,[.796,.33,.219]),
    'VIST | Dry joints': (CAST,[.691,.642,.598]),
    'VIST | Walkway': (CAST,[1.192,1.198,1.236]),
    'VIST | Cedar': ('Architecture/fine_grained_wood_base.jpg',[2.463,1.475,.718]),
}
P = [
    (571.2215,-1002.2870),(571.2323,-997.5359),(556.5138,-997.5032),(556.5040,-1001.9331),
    (555.7305,-1001.9307),(555.7320,-1001.5679),(553.5764,-1001.5622),(553.5760,-1001.8463),
    (552.3950,-1001.8436),(552.3887,-1004.1495),(547.4896,-1004.1382),(547.4409,-1025.9924),
    (556.4658,-1026.0127),(556.4533,-1031.5466),(571.2514,-1031.5809),(571.2579,-1028.3565),
    (570.7976,-1028.3553),(570.8112,-1022.0077),(572.8300,-1022.0131),(572.8335,-1020.8348),
    (574.0753,-1020.8382),(574.1137,-1003.4827),(573.1680,-1003.4805),(573.1719,-1002.2911),
]


def build(scene):
    e = Exterior(scene,'Vista Point',MODULE,UID,'VIST',
                 'VBL10011, UBC DP11011, HRDEM, UBC Properties and Wesbrook Properties photos',SCANS)
    white,soffit,red,clay,mortar,paving,cedar = e.scans
    aqua = e.paint('Sage glass',(.223,.396,.361),.209,.439)
    fog = e.paint('Fritted grey',(.374,.456,.466),.316,.388)
    fern = e.paint('Lime glass',(.294,.452,.288),.22,.326)
    ink = e.paint('Charcoal',(.049,.067,.072),.329,.411)
    silver = e.paint('Satin grey',(.432,.478,.512),.359,.526)
    blind = e.paint('Ivory linen',(.661,.666,.593),.712,.039)
    pine = e.paint('Low evergreen',(.043,.084,.016),.815,.019)
    new = e.paint('Light foliage',(.16,.203,.053),.753,.016)
    laminated = e.use('Arrival | Laminated glass')
    shell = e.form('Tower bands')
    canopy = e.form('Canopies and stone returns',True)
    deck = e.form('Balconies')
    glass = e.form('Glass railings')
    brick = e.form('Brick veneer')
    plant = e.form('Mechanical and roof terrace')
    seats = e.form('Porch furniture')
    fences = e.form('Garden rails')
    beds = e.form('Edge beds')
    rng = e.rng
    base = 95.872
    step = 2.894
    top = base+step*14
    # Main tower, then the low projecting rooms. Leave room for
    # glazing and railings in the inset corner on both short sides.
    tower = [(570.769,-1025.816),(570.819,-1022.017),(572.826,-1022.004),
             (572.867,-1003.473),(571.22,-1003.47),(571.227,-1001.056),
             (568.177,-1001.06),(568.157,-997.551),(556.517,-997.52),
             (556.512,-1001.913),(552.394,-1001.869),(552.367,-1022.469),
             (556.431,-1022.496),(556.459,-1025.801)]
    e.prism(tower,95.226,top,ink)
    e.prism(P[8:12]+[(556.438,-1001.823)],95.016,base+3*step,mortar)
    e.prism([P[12],P[13],P[14],P[15],P[16],(570.784,-1025.917)],95.091,base+2*step,ink)
    e.prism([(568.134,-1001.089),P[0],P[1],(568.135,-997.523)],95.204,base+step*2,ink)
    e.prism([(572.813,-1020.843),P[20],P[21],(572.861,-1003.475)],95.217,base+step,ink)

    def pane(f,a,b,z,t,n,d=.123):
        w = (b-a)/n
        us = [a+i*w for i in range(1,n)]
        e.window(f,a,b,z,t,us,1,d,ink)
        for j in range(n):
            x = a+w*(j+.5)
            if j%3==1:
                f.put(e.frames,x,d+.037,z+.652,w-.042,.103,.053,ink)
            if rng.random()<.196:
                h = rng.uniform(.221,1.436)
                f.put(shell,x,d+.024,t-h/2-.044,w-.083,.021,h,blind)
    def balcony(f,a,b,z,d):
        f.put(deck,(a+b)/2,d*.5,z-.113,b-a,d+.164,.215,soffit)
        f.put(deck,(a+b)/2,d+.093,z-.134,b-a+.031,.074,.281,white)
        n = ceil((b-a)/1.444)
        for i in range(n):
            u = a+(i+.5)*(b-a)/n
            f.put(glass,u,d,z+.58,(b-a)/n-.042,.018,.96,laminated)
        for i in range(n+1):
            f.put(deck,a+i*(b-a)/n,d,z+.566,.034,.041,1.126,silver)
        f.put(deck,(a+b)/2,d,z+1.119,b-a+.116,.066,.041,silver)
        for u in (a,b):
            f.put(deck,u,d/2,z+.58,.022,d-.078,.957,laminated)
            f.put(deck,u,d/2,z+1.119,.051,d,.043,silver)
    # Horizontal white bands and narrow vertical windows on the north
    # and south. The east ends of both elevations have open balconies.
    for j in range(14):
        z = base+step*j
        for f,w in ((Face(562.341,-997.519,pi),11.662),(Face(562.299,-1025.824,0.),11.681)):
            if j<2:
                continue
            pane(f,-w/2+.056,w/2-.066,z+.647,z+step-.098,12)
            f.put(shell,.0,.146,z+.265,w,.395,.658,white)
            f.put(e.flash,.0,.363,z+.604,w+.038,.081,.088,silver)
        if j>=2:
            f = Face(569.69,-1001.041,pi)
            pane(f,-1.461,1.469,z+.077,z+step-.167,3)
            balcony(f,-1.486,1.488,z,3.381)
            f = Face(569.342,-1025.837,0.)
            balcony(f,-1.248,1.355,z,2.241)
            pane(f,-1.231,1.313,z+.063,z+step-.153,3)
        # Repeating east / west curtain modules in three tones.
        for west in (True,False):
            if west and j<3:
                continue
            f,L = edge(tower,10 if west else 2)
            if not west and j==0:
                f,L = edge(P,20)
            n = 14
            for i in range(n):
                u = (i+.5)*L/n
                a,b = u-.5*L/n,u+.5*L/n
                pane(f,a+.019,b-.021,z+.599,z+step-.049,1)
                m = (aqua,fog,aqua,fern,fog)[(i+j//3)%5]
                f.put(shell,u,.128,z+.271,b-a-.024,.094,.598,m)
                if i in ((0,4,8,12) if west else (1,9,13)):
                    f.put(shell,u-.211,.201,z+1.414,.598,.147,2.843,m)
            if west:
                balcony(f,4.811,8.114,z,1.171)
            elif j<13:
                balcony(f,6.051,12.709,z,1.191)
        # Cores and slim return windows wrap into both long walls.
        for x,y,angle,w,slot in ((554.449,-1001.856,pi,4.119,False),
                               (554.407,-1022.503,0.,4.078,False),
                               (571.269,-999.711,pi/2,4.427,True),
                               (570.838,-1025.21,pi/2,6.355,True)):
            f = Face(x,y,angle)
            f.put(shell,0.,.033,z+step/2,w,.211,step-.017,white)
            if slot:
                e.window(f,-.591,.59,z+1.221,z+1.732,2,1,.211,ink)
            else:
                pane(f,-.546,.566,z+.032,z+step-.053,1,.184)
    # West townhouses below the tower. Five bays with projecting brick
    # piers and a small glazed deck per upper room.
    f,L = edge(P,10)
    for j in range(110):
        z = base-.013+j*.079
        course = .229
        for i in range(ceil(L/course)+1):
            a = max(.0,(i-.5*(j%2))*course)
            b = min(a+course-.007,L)
            if a>=b:
                continue
            brick.add((f.point(a,.109,z),f.point(b,.109,z),f.point(b,.109,z+.072),
                       f.point(a,.109,z+.072)),[(0,1,2,3)],red if rng.random()<.689 else clay)
    for i in range(5):
        u = (i+.5)*L/5
        for j in range(3):
            z = base+j*step
            pane(f,u-1.462,u+1.461,z+.231,z+step-.266,3,.182)
            f.put(shell,u,.214,z+step-.13,3.021,.155,.243,fog)
            if j==2:
                balcony(f,u-1.416,u+1.416,z,1.113)
        f.put(shell,u-L/10+.264,.135,base+1.5*step,.648,.427,step*3,red)
    for i in (9,11):
        g,w = edge(P,i)
        g.put(shell,w*.5,.047,base+step*1.5,w,.131,3*step,red)
        for j in range(3):
            pane(g,w*.5-.699,w*.5+.719,base+j*step+.855,base+(j+1)*step-.231,2)
    deck.box((550.133,-1015.142,base+step*3+.016),(6.859,22.693,.271),white)
    for j in range(19):
        deck.box((546.959,-1026.248+1.224*j,base+step*3+.593),(.044,.048,1.128),silver)
    deck.box((546.959,-1015.226,base+step*3+1.166),(.056,22.182,.053),silver)
    for i in (12,13,14,16):
        g,w = edge(P,i)
        e.window(g,.067,w-.066,base+.192,base+step*2-.242,ceil(w/1.387),2,.089,ink,True)
    deck.box((563.962,-1028.977,base+step*2),(15.429,6.043,.338),white)
    for j in range(12):
        glass.box((557.006+j*1.259,-1031.704,base+step*2+.678),(1.236,.037,.97),laminated)
    deck.box((563.945,-1031.708,base+step*2+1.223),(15.31,.051,.063),silver)

    # White penthouse and the projecting roof decks above the balconies.
    plant.box((561.551,-1011.834,138.741),(9.267,11.312,4.711),white)
    plant.box((561.547,-1011.842,141.163),(9.551,11.55,.178),e.zinc)
    f = Face(561.527,-1006.133,pi)
    for i in range(4):
        e.grille(f,(i-1.5)*2.184,139.287,1.956,2.491,25)
    plant.box((563.683,-1011.812,top+.127),(15.694,28.907,.246),white)
    for y in (-999.174,-1024.724):
        plant.box((563.901,y,138.263),(15.043,4.947,.381),white)
        for x in (556.961,564.94,570.871):
            plant.box((x,y,137.18),(.218,3.834,2.027),white)
        for i in range(5):
            plant.box((563.889,y-1.672+.83*i,138.025),(14.702,.083,.11),cedar)
    # Double-height doorway framed by metal and white concrete.
    north = Face(559.54,-997.513,pi)
    z = e.ground(559.54,-997.448)+.024
    e.door(113,559.54,-997.409,pi,2,ink,True)
    for s in (-1,1):
        a,b = sorted((1.082*s,2.814*s))
        pane(north,a,b,z+.058,z+2.527,2,.103)
        north.put(canopy,s*2.947,.654,z+2.713,.277,1.836,5.692,white)
        north.put(e.flash,s*2.193,.277,z+1.863,.077,.093,.413,e.opal)
    pane(north,-2.818,2.809,z+2.632,z+5.475,5,.124)
    pane(north,-11.169,-3.373,z+.138,z+5.551,7,.139)
    north.put(canopy,.0,1.418,z+5.583,6.247,3.051,.239,white)
    north.put(e.flash,.0,1.461,z+5.438,6.116,3.144,.107,cedar)
    north.put(e.signs,.0,.263,z+2.579,2.439,.131,.264,ink)
    e.letters(north,'5828',0.,.341,z+2.578,.728)
    e.pavement(558.391,561.016,-997.437,-985.931,paving,.679)
    e.pavement(556.044,563.831,-997.348,-994.614,paving,.611)
    e.pavement(540.033,542.364,-1029.173,-989.556,paving,1.016)
    e.pavement(546.091,548.219,-1036.673,-1026.213,paving,.913)
    e.pavement(580.052,581.4,-1015.49,-988.381,paving,1.19)
    # Western private patios and the low south retaining wall.
    for x,y,a,L in ((544.232,-1004.308,-pi/2,21.479),(556.72,-1033.029,0.,13.947)):
        g = Face(x,y,a)
        for i in range(ceil(L/.109)):
            u = (i+.5)*L/ceil(L/.109)
            p = g.point(u,0.,0.)
            h = e.ground(p.x,p.y)
            g.put(fences,u,.0,h+.853,.027,.037,1.039,ink)
        for j in range(ceil(L/1.561)):
            u = (j+.5)*L/ceil(L/1.561)
            p = g.point(u,0.,0.)
            h = e.ground(p.x,p.y)
            g.put(canopy,u,.0,h+.179,L/ceil(L/1.561)+.014,.34,.428,soffit)
            g.put(fences,u,.0,h+1.386,L/ceil(L/1.561)+.061,.053,.048,ink)
            g.put(fences,u,.0,h+.821,.062,.067,1.214,ink)
    for a,b,c,d,n in ((542.832,546.822,-1028.161,-1001.351,88),
                      (553.561,557.181,-996.319,-990.468,31),
                      (571.616,578.221,-1030.934,-1023.134,56),
                      (564.996,570.645,-996.831,-987.143,64)):
        for i in range(n):
            x,y = rng.uniform(a,b),rng.uniform(c,d)
            z = e.ground(x,y)
            p = Vector((x,y,z+.312))
            beds.crown(p,(.597,.541,.529),pine,rng,1)
            for j in range(4):
                q = p+Vector((.361*cos(j*1.57),.389*sin(j*1.57),.187))
                beds.crown(q,(.238,.211,.184),new if j%2 else pine,rng,0)
    for j in range(133):
        x = rng.uniform(557.83,568.109)
        y = -1037.413+.94*sin(x*1.511)+rng.uniform(-.617,.691)
        h = e.ground(x,y)
        w = rng.uniform(.083,.333)
        seats.crown((x,y,h),(w,w*.77,w*.65),mortar if j%2 else soffit,rng,1)
    return e.finish((
        (VIEWS[0],540.425,-1027.954,(552.614,-1012.528,106.941),17.281),
        (VIEWS[1],561.709,-1040.522,(564.137,-1026.243,105.512),15.469)))

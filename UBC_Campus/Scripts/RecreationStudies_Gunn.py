"""Chan Gunn Pavilion. Charred timber, recessed glass base, sheltered entry."""
from math import ceil, cos, sin, pi
from RecreationStudies_Fabric import Site, Run, Form, scan_table

MODULE = 'GunnMall'
VIEWS = ('GunnPavilion','GunnWalk')
SCANS = scan_table('GUNN')


def build(scene):
    s = Site(scene,'GUNN','VBL10092',156,'Wesbrook · Chan Gunn Pavilion',MODULE,
             'VBST10094, DP15034 boards 2–7, HCMA Chan Gunn photographs')
    grade = s.ground(443.368,-1066.118)+.061
    top = 103.82
    split = min(grade+3.271,top-3.514)
    lo = min(grade-2.766,92.337)
    boards, punched, roof, canopy, joints = (Form() for _ in range(5))
    base = s.basic('Charred board joint',(.006,.007,.008),.86)
    black = [s.basic('Charred wood '+str(i),(.022*t,.019*t,.016*t),.789)
             for i,t in enumerate((.447,.664,.843,.924,1.045,1.262,1.634))]
    teak = [s.basic('Cedar soffit '+str(i),(.429*v,.209*v,.071*v),.675)
            for i,v in enumerate((.683,.844,.927,1.193))]
    ink = s.basic('Charcoal mullion',(.017,.026,.032),.334,.564)
    pearl = s.basic('White frame',(.641,.647,.613),.397,.273)
    frit = s.basic('Ceramic frit',(.27,.341,.352),.312,.177)
    lamp = s.basic('Soffit light',(.895,.722,.488),.287,.231)
    s.stats.update(roof_peak_m=top,grade_m=round(grade,3),boards=0,boxed_bays=0,cycle_hoops=0)
    # The upper lecture wing is skewed to match the existing plaza. A
    # two-storey slot separates it from the teaching wing to the north.
    wing = [(432.212,-1068.085),(446.393,-1065.584),
            (444.058,-1054.205),(430.142,-1056.739)]
    teaching = [(432.471,-1051.708),(443.959,-1051.705),
                (443.963,-1013.448),(432.474,-1013.431)]
    ground = [(422.189,-1070.177),(432.209,-1070.193),(432.212,-1068.085),
              (437.071,-1067.228),(437.071,-1066.112),(443.368,-1066.118),
              (443.368,-1061.606),(442.537,-1061.606),(442.537,-1051.708),
              (443.959,-1051.705),(443.963,-1013.448),(432.474,-1013.431),
              (432.471,-1015.655),(430.623,-1015.652),(430.631,-1010.858),
              (422.146,-1010.845)]
    def cladding(w):
        n = ceil(w.length/.152)
        for j in range(n):
            u = w.length*(j+.5)/n
            width = w.length/n
            k = s.rng.choice(black)
            w.box(boards,.056,u,(split+top)/2,.098,width-.006,top-split-.044,k)
            for q in range(3):
                h = s.rng.uniform(.16,1.126)
                z = s.rng.uniform(split+h*.5,top-h*.5)
                w.box(boards,.106,u+s.rng.uniform(-.046,.046),z,.009,.008,h,s.rng.choice((k,black[1],black[4])))
            s.stats['boards'] += 1
        for x,h,k in ((top-.022,.117,ink),(split+.013,.104,base)):
            w.box(roof,.069,w.length/2,x,.257,w.length+.098,h,k)
    def glazed(w,a,b,n):
        s.window(w,a,b,grade+.061,split-.115,n,(split-.777,),d=.15,tone=s.al,sill=False)
        for j in range(n):
            u = a+(j+.5)*(b-a)/n
            for k in range(7):
                w.box(joints,.157,u,grade+.874+k*.041,.011,(b-a)/n-.083,.015,frit)
    def bay(w,u,width,n,boxed=False):
        bottom = split+.624
        upper = top-.864
        s.window(w,u-width/2,u+width/2,bottom,upper,n,
                 (bottom+.532,upper-.334),d=.177,tone=ink,sill=False)
        depth,k = (1.164,pearl) if boxed else (.319,ink)
        thick = .172 if boxed else .088
        for h in (bottom,upper):
            w.box(punched,.17+depth/2,u,h,depth,width+thick+.133,thick,k)
        for side in (-1,1):
            w.box(punched,.17+depth/2,u+side*(width+.087)/2,(bottom+upper)/2,
                  depth,thick,upper-bottom+.039,k)
        if boxed:
            s.stats['boxed_bays'] += 1
            for i in range(1,n):
                w.box(punched,.57,u-width/2+i*width/n,(bottom+upper)/2,
                      .667,.061,upper-bottom,pearl)

    walls = s.volume(ground,lo,split,s.stone)
    s.door(walls[5],(443.368,-1066.118+1.017),grade,1)
    # The GIS point marks the corner of the entry recess. Place the
    # physical leaf one metre inside that return.
    s.stats['door_fits']['corner_to_leaf_m'] = 1.017
    glazed(walls[4],.087,6.121,4)
    glazed(walls[5],1.668,4.451,2)
    glazed(walls[7],.123,9.786,6)
    glazed(walls[9],1.294,36.787,22)
    glazed(walls[10],.247,10.765,6)
    for i in range(11):
        u = 1.803+3.361*i
        walls[9].box(joints,.198,u,(split+grade)/2,.167,.107,split-grade,s.pearl)
    for i in (0,2,3,8,11,12,13,14):
        wall = walls[i]
        n = ceil(wall.length/2.376)
        for k in range(1,n):
            wall.box(joints,.007,k*wall.length/n,(split+lo)/2,.019,.019,split-lo,s.stain)
    lecture = s.volume(wing,split,top,base,False)
    office = s.volume(teaching,split,top,base,False)
    for w in lecture+office:
        cladding(w)
    bay(lecture[0],1.971,2.619,2,True)
    bay(lecture[0],12.671,2.716,2,True)
    bay(lecture[1],2.191,3.889,3,True)
    s.sign(lecture[1],7.334,split+.521,.144,5.152,'CHAN GUNN PAVILION',s.white)
    for centre,width,n in ((4.116,1.131,1),(5.686,1.137,1),(8.725,1.687,2),
                           (11.136,1.312,1),(13.672,1.318,1),(16.461,1.432,1),
                           (19.784,3.597,3),(26.646,2.446,2),(33.675,2.477,2),
                           (36.887,1.295,1)):
        bay(office[1],centre,width,n)
    bay(office[2],5.834,6.748,5,True)
    bay(office[3],18.877,15.224,12)
    # Glass stair slot between the two upper wings. The roof is recessed
    # behind the two black parapets as shown on the planning sections.
    gap = Run((442.537,-1054.478),(442.537,-1051.692))
    s.window(gap,.027,2.766,split-.012,top-.218,2,
             (split+1.788,top-.677),d=.132,tone=s.al,sill=False)
    roof.box((436.388,-1053.219,top-.254),(12.334,3.172,.19),s.roof)
    roof.box((431.326,-1024.723,top+.346),(3.187,8.617,.814),s.pearl)
    roof.box((431.326,-1024.723,top+.782),(3.327,8.729,.105),s.al)
    for i in range(11):
        roof.box((432.958,-1024.723,top+.054+i*.052),(.125,8.004,.026),ink)
    for y in (-1058.849,-1048.124,-1026.221,-1018.663):
        roof.box((427.811,y,split+.689),(3.023,3.668,1.412),s.pearl)
        roof.box((427.811,y,split+1.426),(3.164,3.789,.114),s.al)
    # Bright timber reveals under dark cladding, a white support and
    # recessed downlights carry through the covered approach.
    front = lecture[0]
    for i in range(82):
        u = front.length*(i+.5)/82
        front.box(canopy,-2.031,u,split-.034,4.083,front.length/82-.005,.094,s.rng.choice(teak))
    for i in range(5):
        u = 1.501+i*2.772
        s.lights.stem(front.p(-1.041,u,split-.115),front.p(-1.041,u,split-.072),.082,.082,lamp,10)
    x,y = 445.314,-1065.369
    g = s.ground(x,y)
    canopy.box((x,y,(g+split)/2),(.297,.297,split-g+.079),pearl)
    s.solid('Corner post',(x,y,(g+split)/2),(.313,.313,split-g+.092))
    # The square outside the six-leaf arena doors remains in ArenaMall.
    for j in range(5):
        y = -1066.354+j*1.228
        s.strip((443.427,y,grade),(450.837,y,s.ground(450.837,y)+.022),
                1.219,seams=6)
    for j in range(6):
        x,y = 435.617+j*.733,-1069.079
        z = s.ground(x,y)
        for dy in (-.336,.336):
            s.line((x,y+dy,z-.026),(x,y+dy,z+.662),.029,s.al)
        for k in range(10):
            a,b = k*pi/10,(k+1)*pi/10
            s.line((x,y+.336*cos(a),z+.662+.242*sin(a)),
                   (x,y+.336*cos(b),z+.662+.242*sin(b)),.029,s.al)
        s.stats['cycle_hoops'] += 1
    s.solid('Cycle parking',(437.438,-1069.079,s.ground(437.438,-1069.079)+.41),
            (4.066,.741,.901))
    s.put(boards,'Charred timber boards')
    s.put(punched,'Window boxes')
    s.put(roof,'Terrace plant and parapets')
    s.put(canopy,'Cedar soffit')
    s.put(joints,'Concrete joints and frit')
    s.eye('GunnPavilion',457.361,-1055.092,(444.332,-1058.608,split+.497),21.4)
    s.eye('GunnWalk',449.689,-1075.221,(441.753,-1066.478,split-.24),19.8)
    return s.finish()

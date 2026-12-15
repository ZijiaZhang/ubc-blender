"""National Soccer Development Centre. North terraces and south arcade."""
from math import ceil
from RecreationStudies_Fabric import Site, Run, Form, scan_table
from RecreationStudies_Timber import Boards

MODULE = 'SoccerMall'
VIEWS = ('SoccerNorth','SoccerGate')
SCANS = scan_table('NSDC')


def build(scene):
    s = Site(scene,'NSDC','VBL10091',165,'Thunderbird Park · National Soccer Development Centre',
             MODULE,'VBST10093, UBC approved 2016 amendment 2, BBB and Acton Ostry Architects')
    b = Boards(s,(.441,.287,.165))
    navy = s.basic('Training blue',(.013,.054,.103),.53,.159)
    soft = s.basic('Ash blue',(.141,.202,.277),.596,.115)
    silver = s.basic('Guard wire',(.151,.177,.198),.473,.531)
    glass = s.basic('Sidelight',(.167,.241,.251),.226,.234)
    seat,wire,plant = Form(),Form(),Form()
    top,terrace,deck = 103.85,98.776,93.389
    g = s.ground(365.097,-1462.423)+.064
    s.stats.update(roof_peak_m=top,door_level_m=round(g,3),steps=0,bleacher_rows=4)
    a,c = 310.841,395.117
    # Ground wall returns beneath the overhanging middle floor. The
    # south walking route arrives under that overhang at the mapped door.
    main = s.volume([(a,-1462.423),(c,-1462.423),(c,-1453.664),
                     (a,-1453.681)],88.854,deck,navy)
    s.door(main[0],(365.097,-1462.423),g,1)
    u = 365.097-a
    for lo,hi,n in ((16.745,35.721,10),(u-3.645,u-.682,2),(u+.772,u+6.784,4)):
        s.window(main[0],lo,hi,g+.059,g+2.579,n,(g+2.251,),d=.147,sill=False)
    s.sign(main[3],4.517,91.923,.073,7.799,'THUNDERBIRDS',soft)
    s.strip((365.102,-1470.291,s.ground(365.102,-1470.291)+.032),
            (365.097,-1462.484,g),2.762,seams=5)
    # The concrete service-wing L meets the long bar from the south.
    service = s.volume([(311.355,-1504.806),(328.88,-1504.801),
                        (328.869,-1468.569),(328.145,-1468.570),
                        (328.144,-1462.415),(311.346,-1462.416)],88.726,94.691,s.stone)
    b.roof(310.814,329.433,-1505.377,-1466.856,94.899)
    for i in (1,5):
        w = service[i]
        n = int(w.length/5.692)
        for j in range(n):
            a0 = 1.066+j*5.696
            z = s.ground(*w.p(.208,a0+1.959,0).xy)
            s.window(w,a0,a0+3.926,z+.121,z+2.693,3,(z+2.186,),d=.141,sill=False)
            w.box(s.trim,.179,a0+4.696,z+1.199,.252,.92,2.399,navy)
    s.window(service[0],2.118,15.471,91.657,94.109,8,(93.686,),d=.121,sill=False)
    # Upper floors are offset, leaving exposed concrete at the field.
    bar = s.volume([(a,-1467.694),(c,-1467.667),(c,-1453.181),
                    (387.026,-1453.183),(387.026,-1453.665),(a,-1453.684)],
                   deck,terrace,s.stain,False)
    for i in (0,1,2,4,5):
        b.face(bar[i],deck+.038,terrace-.072)
    south = bar[0]
    s.window(south,9.647,47.138,95.947,96.834,24,d=.15,tone=s.al)
    for i in range(7):
        x = 368.772+i*4.116
        z = s.ground(x,-1467.589)
        s.site.box((x,-1467.605,(z+deck)/2),(.309,.394,deck-z+.139),s.stone)
        s.solid('Service post',(x,-1467.605,(z+deck)/2),(.339,.428,deck-z+.14))
        if i:
            for j in range(16):
                wire.box((x-2.059,-1467.607,z+.057+j*.121),(4.079,.027,.019),silver)
            for j in range(21):
                wire.box((x-.113-j*.193,-1467.611,(z+deck)/2),(.013,.044,deck-z),silver)
            s.solid('Grille',(x-2.059,-1467.607,(z+deck)/2),(4.116,.107,deck-z))
    roofline = s.volume([(316.471,-1464.481),(386.554,-1464.481),
                         (386.554,-1455.772),(316.471,-1455.772)],
                        terrace,102.431,s.stone,False)
    for w in roofline:
        b.face(w,terrace+.094,102.469,.242)
    s.window(roofline[2],.273,69.762,98.911,101.477,48,(100.377,),d=.139,sill=False)
    for lo,hi in ((3.244,13.131),(43.131,66.334)):
        s.window(roofline[0],lo,hi,99.129,101.362,ceil((hi-lo)/1.653),(100.923,),d=.147)
    for i in (1,3):
        s.window(roofline[i],.231,8.382,98.937,101.705,6,(100.987,),d=.138,sill=False)
    b.roof(315.381,387.719,-1465.382,-1454.531,102.625)
    for x,length in ((342.331,15.855),(362.793,12.919)):
        plant.box((x,-1460.614,103.161),(length,4.709,1.187),s.pearl)
        plant.box((x,-1460.614,103.803),(length+.172,4.87,.094),s.al)
        for j in range(9):
            plant.box((x,-1458.229,102.853+j*.086),(length-.37,.186,.052),s.dark)
    # The field facade uses the central glazed opening and four seat
    # courses of the built elevation. The connecting access ramps stay
    # outside the enclosed changing facilities.
    north = bar[4]
    s.window(north,20.273,39.244,deck+.074,96.759,12,(96.242,),d=.144,sill=False)
    for x in (326.875,332.079,334.101,340.206,342.687,371.619,375.196):
        u = 387.026-x
        s.window(north,u-.457,u+.457,deck+.301,96.598,1,(96.118,),d=.156,sill=False)
    for x in (339.121,374.361):
        north.box(s.trim,.163,387.026-x,deck+1.197,.118,1.515,2.426,s.dark)
        north.box(s.trim,.246,387.026-x,deck+1.403,.069,1.187,1.67,glass)
    for i in range(4):
        y = -1452.979+i*.935
        z = deck-i*.415
        seat.box((357.203,y,z-.314),(24.654,.937,.632),s.stone)
        seat.box((357.203,y+.429,z-.036),(24.731,.174,.065),s.tread)
        s.solid('Seating tier',(357.203,y,z-.37),(24.67,.934,.731))
        for j in range(9):
            seat.box((345.632+j*2.887,y,z+.001),(.016,.917,.005),s.stain)
    for x in (343.273,371.213):
        base = s.ground(x,-1449.036)+.032
        if deck>base+.144:
            n = max(6,ceil((deck-base)/.184))
            s.strip((x,-1449.036,base),(x,-1452.869,deck),2.942,stairs=n,rails=(-1,1),depth=.272)
            s.stats['steps'] += n
            for i in range(0,n,2):
                seat.box((x,-1449.036-3.833*i/n,base+(i+.51)*(deck-base)/n),(.588,.036,.058),s.al)
        s.strip((x,-1452.869,deck),(x,-1453.701,deck),2.942)
    for x,t in ((312.379,1),(393.518,-1)):
        p,q = x+t*5.677,x+t*25.68
        low = s.ground(p,-1451.941)+.087
        s.strip((p,-1451.941,low),(q,-1451.941,deck),1.862,rails=(-1,1),seams=13)
        s.strip((q,-1451.941,deck),(q+t*4.233,-1451.941,deck),1.862,rails=(t,),seams=3)
        s.strip((x,-1452.314,deck),(x+t*8.376,-1452.314,terrace),1.405,stairs=30,rails=(-1,1),depth=.322)
        s.stats['steps'] += 30
        s.strip((x+t*8.376,-1452.314,terrace),(x+t*8.376,-1455.762,terrace),1.426,rails=(-1,1))
    for x in (312.177,393.707):
        s.guard((x,-1467.581,terrace),(x,-1453.671,terrace))
    s.guard((316.046,-1453.652,terrace),(386.799,-1453.652,terrace))
    # Net and field-side curb stop short of the access aisles at the ends.
    x0,x1,y = 309.592,395.256,-1444.185
    for i in range(13):
        x = x0+(x1-x0)*i/12
        z = s.ground(x,y)
        wire.stem((x,y,z-.091),(x,y,z+6.091),.072,.048,s.dark,9)
        if i:
            for j in range(25):
                s.line((prev,y,base+.122+j*.242),(x,y,z+.122+j*.242),.004,s.dark)
            for j in range(28):
                t = (j+.5)/28
                u,gz = prev+(x-prev)*t,base+(z-base)*t
                wire.box((u,y,gz+3.052),(.007,.007,5.936),s.dark)
            s.solid('Field net',((prev+x)/2,y,(z+base)/2+2.926),(x-prev,.095,6.138))
        prev,base = x,z
    b.put()
    s.put(seat,'Coaching terrace')
    s.put(wire,'Pitch and service mesh')
    s.put(plant,'Upper plant screens')
    s.eye('SoccerNorth',377.657,-1428.724,(358.76,-1453.661,96.447),23.1)
    s.eye('SoccerGate',380.221,-1484.619,(359.331,-1467.634,95.075),21.7)
    return s.finish()

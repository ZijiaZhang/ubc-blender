"""War Memorial Gymnasium. Exterior only, Garden coordinates in metres."""
from RecreationStudies_Fabric import Form, Run, Site, scan_table


MODULE = 'MemorialMall'
VIEWS = ('MemorialNorth','MemorialCourt')
SCANS = scan_table('MGYM')


def build(scene):
    s = Site(scene,'MGYM','VBL10161',125,'University · War Memorial Gymnasium',MODULE,
             'UBCV VBL10161, UBC Heritage Statement of Significance, Recreation accessibility plan 6')
    assert len(s.pts)==24 and abs(s.peak-110.632)<.003
    sw,nw,ne,se = [s.point(xy) for xy in (
        (325.982,-290.710),(325.617,-235.378),(389.580,-235.245),(389.690,-290.578))]
    stone,stain,white,al = s.stone,s.stain,s.white,s.al
    painted = s.basic('Porcelain enamel',(.431,.457,.466),.721,.016)
    blue = s.basic('Blue handrails',(.014,.126,.349),.379,.357)
    navy = s.basic('Deep enamel',(.013,.046,.104),.461,.302)
    salmon = s.basic('Terra cotta',(.246,.071,.044))
    gold = s.basic('Varsity gold',(.742,.432,.032),.49,.185)
    frame = s.basic('Weathered steel',(.154,.172,.175),.45,.534)
    blocks = s.basic('Ribbed glazing',(.174,.254,.269),.265,.28)
    s.rail = blue
    eaves, clerestory, ends, flights, pier = (Form() for _ in range(5))
    west,east = 327.1,387.244
    south,north = -287.589,-238.363
    slab = 91.184
    spring = 100.017
    s.stats.update(main_bays=0,small_windows=0,roof_vents=0,stair_treads=0)

    # Broad, nearly flat roof plate with the light soffit standing clear
    # of the glass. Tie the edge flashings back to all four GIS corners.
    ring = (sw,se,ne,nw)
    for i,a in enumerate(ring):
        w = Run(a,ring[(i+1)%4])
        w.box(eaves,0,w.length/2,s.peak-.213,.227,w.length+.119,.429,s.pearl)
        w.box(eaves,.089,w.length/2,s.peak-.076,.122,w.length+.143,.117,frame)
        w.box(eaves,-.379,w.length/2,s.peak-.111,.511,w.length,.062,salmon)
        for j in range(1,28):
            w.box(eaves,-1.374,w.length*j/28,s.peak-.443,2.717,.019,.019,stain)
    eaves.add([(*p,s.peak-.172) for p in ring],[(0,1,2,3)],s.roof)
    eaves.add([(*p,s.peak-.437) for p in ring],[(3,2,1,0)],painted)
    for y in (-260.246,-265.998):
        for i in range(13):
            x = 333.852+3.907*i
            eaves.stem((x,y,s.peak-.199),(x,y,s.peak-.032),.296,.284,al,12)
            eaves.stem((x,y,s.peak-.119),(x,y,s.peak+.012),.352,.317,white,12)
            s.stats['roof_vents'] += 1
    eaves.box((330.897,-263.028,s.peak-.045),(2.553,2.469,.276),s.dark)
    eaves.box((330.897,-263.028,s.peak+.121),(2.397,2.284,.101),frame)

    # Long elevations have a concrete plinth, three steel-sash windows
    # per bay and a continuous upper grid crossed by external bracing.
    for sign in (-1,1):
        face = Run((west,south),(east,south)) if sign<0 else Run((east,north),(west,north))
        s.wall(face,86.625,s.peak-.402,stone)
        L = face.length
        face.box(pier,.045,L/2,95.339,.081,L,8.914,painted)
        face.box(pier,.022,L/2,89.208,.087,L,3.066,stain)
        for z in (90.788,95.431,99.808):
            face.box(pier,.168,L/2,z,.516,L+.397,.241,stone)
            face.box(pier,.228,L/2,z-.137,.198,L+.397,.041,stain)
        pitch = L/6
        for i in range(7):
            u = pitch*i
            face.box(pier,.17,u,94.075,.626,.595,12.025,stone)
            face.box(pier,.193,u,105.073,.544,.391,10.349,s.pearl)
            face.box(pier,.378,u,105.043,.288,.163,10.528,white)
            s.solid('Perimeter pier',face.p(.213,u,93.401),(.531,.601,11.833),face.r)
            if i==6:
                continue
            a,b = u+.358,u+pitch-.358
            s.window(face,a,b,spring,110.039,11,
                     tuple(spring+j*1.112 for j in range(1,9)),d=.188,tone=frame,sill=False)
            s.stats['main_bays'] += 1
            if i in (0,2,3,5):
                for ua,ub in ((a,b),(b,a)):
                    s.beam(face.p(.269,ua,100.064),face.p(.269,ub,109.989),.078,.068,frame,clerestory)
            for j in range(3):
                centre = u+(j+.5)*pitch/3
                s.window(face,centre-.953,centre+.953,92.118,94.681,3,
                         (92.754,93.399,94.046),d=.197,tone=frame)
                s.stats['small_windows'] += 1
                face.box(pier,.252,centre,94.734,.289,2.054,.096,stone)
            for j in range(10):
                x = a+(b-a)*(j+.5)/10
                h = s.rng.uniform(.063,.527)
                face.box(pier,.093,x,99.676-h/2,.009,s.rng.uniform(.017,.092),h,stone)
            if sign<0 and i==1:
                s.door(face,(341.725,-287.589),s.ground(341.725,-287.777)+.054,1,metal=True)
                continue
            s.window(face,a+.071,b-.071,89.722,90.587,8,d=.161,tone=frame,sill=False)
        if sign<0:
            s.sign(face,L/2,97.447,.136,33.267,'W A R   M E M O R I A L   G Y M',navy)
        else:
            face.box(ends,.585,L-2.28,95.229,.241,3.746,7.968,navy)
            for h in (91.41,98.982):
                face.box(ends,.726,L-2.28,h,.059,3.74,.168,gold)
            s.sign(face,L-2.28,96.372,.726,2.848,'UBC',white)
            s.sign(face,L-2.28,94.251,.726,3.225,'THUNDERBIRDS',gold)

    # High end clerestories sit above a largely solid concrete end panel.
    for a,b in (((east,south),(east,north)),((west,north),(west,south))):
        wall = Run(a,b)
        s.wall(wall,86.658,s.peak-.413,stone)
        L = wall.length
        for k in range(6):
            wall.box(ends,.038,L/2,94.032+k*1.939,.072,L-.022,1.922,painted)
        for k in range(7):
            u = L*k/7
            s.window(wall,u+.119,u+L/7-.119,104.448,109.978,8,
                     (105.548,106.657,107.767,108.871),d=.179,tone=frame,sill=False)
            wall.box(ends,.134,u,106.893,.363,.243,6.38,white)
    # Lower west memorial hall and its projecting blind concrete bay.
    # July 2019 UBC panorama places the north stair east of tree 19042.
    hall = s.volume([(315.647,-275.729),(327.145,-275.729),
                     (327.145,-247.605),(315.647,-247.605)],86.417,103.417,stone)
    for i in (0,2):
        w = hall[i]
        s.window(w,.183,w.length-.183,93.671,102.867,7,
                 (95.192,96.699,98.238,99.788,101.307),d=.151,tone=frame)
        for j in range(6):
            w.box(ends,.194,.771+j*1.951,98.262,.227,.121,9.177,white)
    s.door(hall[0],(320.501,-275.729),slab,3)
    s.door(hall[2],(324.317,-247.605),slab,4,label='North secondary')
    s.stats['door_fits']['North secondary'] = round(((324.317-321.864)**2+(-247.605+246.872)**2)**.5,3)
    s.stats['north_tree_clearance_m'] = round(((321.864-321.56)**2+(-246.872+246.82)**2)**.5,3)
    for w,c in ((hall[0],4.854),(hall[2],2.828)):
        for a,b in ((.174,c-2.217),(c+2.217,w.length-.174)):
            s.window(w,a,b,slab+.063,93.411,2,d=.156,sill=False)
        w.box(ends,1.119,w.length/2,93.579,2.574,w.length+.174,.164,al)
        w.box(ends,2.391,w.length/2,93.467,.142,w.length+.183,.226,s.pearl)
    s.window(hall[3],.192,27.911,94.126,102.912,17,(95.614,97.121,98.731,100.119,101.554))
    front = s.volume([(312.773,-268.908),(315.748,-268.908),(315.748,-256.996),
                      (312.749,-256.996)],88.322,101.934,stone)
    for i in (0,2):
        w = front[i]
        w.box(ends,.087,w.length/2,96.771,.112,w.length-.329,8.854,blocks)
        for j in range(24):
            w.box(ends,.171,.21+j*.111,96.771,.032,.023,8.831,al)
    w = front[3]
    w.box(ends,.067,w.length/2,97.517,.098,w.length,8.264,painted)
    for i in range(6):
        w.box(ends,.122,w.length/2,93.538+i*1.528,.014,w.length,.021,stain)
    w.box(ends,.166,w.length/2,96.404,.148,5.628,2.729,s.dark)
    s.window(w,3.334,8.519,95.128,97.662,6,(96.443,),d=.299,tone=al)
    w.box(ends,.078,w.length/2,90.843,.154,w.length,4.091,navy)
    w.box(ends,.189,w.length/2,91.654,.075,w.length-.296,.249,white)
    w.box(ends,.191,w.length/2,89.752,.074,w.length-.294,.147,white)
    s.sign(w,w.length/2,90.897,.171,8.863,'UBC THUNDERBIRDS',white)
    for y in (-275.546,-247.798):
        eaves.box((321.311,y,103.705),(11.697,.308,.637),s.pearl)
    eaves.box((315.578,-261.672,103.742),(.291,28.031,.694),white)
    eaves.box((318.141,-272.331,103.608),(2.173,2.19,.442),s.dark)
    eaves.box((318.141,-272.331,103.851),(2.032,2.017,.089),frame)

    # Thin precast treads, brick-red risers and painted steel rails.
    # The same graded contact used by the other studies spans the nosings.
    def stairs(a,b,width,n):
        s.strip(a,b,width,stairs=n,rails=(-1,1),depth=.313)
        run = Run(a[:2],b[:2])
        for i in range(n):
            h = (b[2]-a[2])/n
            z = a[2]+h*(i+.5)
            run.box(flights,0.,run.length*i/n-.003,z-.004,width-.041,.021,h-.03,salmon)
            run.box(flights,0.,run.length*i/n+.022,z+h/2-.015,width+.027,.108,.031,s.tread)
        for d in (width*.5,-width*.5):
            s.beam(run.p(d,0,a[2]-.257),run.p(d,run.length,b[2]-.251),.195,.35,stone,flights)
        s.stats['stair_treads'] += n

    s.strip((309.318,-281.47,88.141),(312.245,-281.47,88.161),4.562,seams=3)
    stairs((312.245,-281.47,88.161),(317.948,-281.47,slab),4.562,18)
    s.guard((312.245,-282.127,88.161),(317.948,-282.127,slab))
    s.strip((317.948,-281.47,slab),(324.491,-281.47,slab),4.562,seams=5,depth=.392)
    s.strip((321.193,-279.188,slab),(321.193,-275.724,slab),6.49,seams=3,depth=.373)
    s.guard((317.962,-283.681,slab),(324.484,-283.681,slab))
    for x in (318.067,324.397):
        s.guard((x,-279.226,slab),(x,-275.808,slab))
        s.site.box((x,-278.017,89.543),(.332,.497,3.041),stone)
        s.solid('Suspended landing support',(x,-278.017,89.543),(.332,.497,3.041))
    # Two north flights share a central rail. The west side abuts the
    # raised conifer bed instead of crossing the tree at the door pin.
    s.strip((324.317,-230.914,89.117),(324.317,-235.496,89.467),4.284,seams=4)
    stairs((324.317,-235.496,89.467),(324.317,-240.661,slab),4.284,10)
    s.guard((324.317,-235.496,89.467),(324.317,-240.661,slab))
    s.strip((324.317,-240.661,slab),(324.317,-247.609,slab),4.284,seams=5,depth=.334)
    for x in (322.248,326.386):
        s.guard((x,-240.691,slab),(x,-247.594,slab))
        s.site.box((x,-243.654,89.967),(.382,.376,2.034),stone)
        s.solid('North landing support',(x,-243.654,89.967),(.382,.376,2.034))
    for x in (318.674,322.054):
        s.site.box((x,-245.281,89.239),(.171,4.514,.641),stone)
        s.solid('Tree bed edge',(x,-245.281,89.239),(.171,4.514,.641))
    s.site.box((320.359,-243.019,89.274),(3.51,.184,.566),stone)
    # Both banks of east exits and their cantilevered awnings. The
    # accessible side route is held clear of the main north-south walk.
    eastface = Run((east,south),(east,north))
    for y0,xy in ((-278.71,(387.277,-282.482)),(-247.52,(387.217,-243.913))):
        s.door(eastface,xy,slab,1,metal=True)
        for i in range(4):
            u = y0-south+(i-1.5)*1.164
            eastface.box(ends,.139,u,slab+1.162,.173,1.124,2.341,blue)
            eastface.box(ends,.233,u,slab+1.195,.046,1.041,.093,al)
            eastface.box(ends,.232,u,slab+2.044,.034,.387,.299,blocks)
        low = max(s.ground(392.871,y0)+.049,89.832)
        s.strip((387.237,y0,slab),(389.942,y0,slab),6.053,seams=3,depth=.439)
        stairs((392.871,y0,low),(389.942,y0,slab),6.053,8)
        s.trim.box((388.942,y0,93.873),(3.781,6.251,.19),s.pearl)
        for dy in (-2.952,2.952):
            s.line((390.509,y0+dy,slab-.44),(390.509,y0+dy,93.836),.062,blue)
            s.solid('Exit support',(390.509,y0+dy,92.231),(.135,.135,3.107))
    s.strip((390.,-230.144,89.351),(390.,-242.642,slab),2.032,rails=(-1,1),seams=10)
    s.strip((389.084,-242.642,slab),(389.084,-244.498,slab),3.749,seams=2)
    s.strip((389.006,-281.694,slab),(389.006,-283.604,slab),3.547,seams=2)
    s.strip((389.828,-289.372,89.608),(389.828,-283.604,slab),1.837,rails=(-1,1),seams=5)
    s.put(eaves,'Cantilevered roofs')
    s.put(clerestory,'Cross braces')
    s.put(pier,'Concrete bands and piers')
    s.put(ends,'Entrance bays and ribbed glass')
    s.put(flights,'Risers and stair stringers')
    s.eye('MemorialNorth',311.44,-220.187,(337.528,-238.122,96.622),20.8)
    s.eye('MemorialCourt',304.967,-296.071,(321.044,-275.816,94.169),21.7)
    s.stats['controller_legs'] = [
        ['MGYM main stair',310.92,-281.47,320.47,-281.47,0.,88.152,slab],
        ['MGYM north stair',323.284,-233.44,323.284,-246.633,0.,89.311,slab]]
    return s.finish()

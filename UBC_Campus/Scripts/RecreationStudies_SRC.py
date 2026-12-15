"""Student Recreation Centre, 6000 Student Union Boulevard. Exterior only."""
import numpy as np
from RecreationStudies_Hedges import Clipped
from Mall_North import _mesh
from RecreationStudies_Fabric import Form, Run, Site, scan_table

MODULE = 'SrcMall'
VIEWS = ('SrcNorth','SrcEntry')
SCANS = scan_table('SRC')


def build(scene):
    s = Site(scene,'SRC','VBL10125',108,'Student Union · Student Recreation Centre',MODULE,
             'UBCV VBL10125, Recreation accessibility plans 1–2, Sport Facilities SRC, UBC Studios A20')
    assert len(s.pts)==76 and abs(s.peak-106.956)<.002
    stone,black,al,dark,white = s.stone,s.black,s.al,s.dark,s.white
    mortar = s.basic('Burnt mortar',(.092,.047,.032))
    oxidized = s.basic('Oxide louvre',(.192,.059,.033),.56,.27)
    red = [s.basic('Clay '+str(i),(.235*t,.044*t,.027*t)) for i,t in enumerate((.83,.94,1.,1.143))]
    bricks, roof, curved = Form(),Form(),Form()
    s.stats.update(bricks=0,columns=0)

    def brick(w,low,high,d=.008):
        w.panel(s.shell,0,w.length,low,high,high,d-.004,mortar)
        for row in range(round((high-low)/.084)):
            z = low+.084*row
            left = -.112*(row%2)
            while left < w.length:
                a,b = max(.001,left+.004),min(w.length-.001,left+.220)
                if b-a > .009:
                    w.panel(bricks,a,b,z,z+.076,z+.076,d,s.rng.choice(red))
                    s.stats['bricks'] += 1
                left += .224

    # The gym roof reads as two unequal arcs in the west elevation. The
    # transverse slope, highest point and front reveal are independent.
    x0,x1 = s.point((325.33,-48.682))[0],s.point((380.291,-48.828))[0]
    south,north = -85.399,-48.76
    lo,high,clerestory = 84.94,96.15,100.204
    def crown(t):
        return s.peak-2.078*(t-.30)**2/.09 if t < .30 else s.peak-6.978*(t-.30)**2/.49
    def edge(t):
        return 104.878-5.093*(1.-((t-.9)/.9)**2)+.13*t

    # The edge of each narrow roof strip also becomes the gable flashing.
    ys = [-46.837+(-86.482+46.837)*i/60 for i in range(61)]
    for i in range(60):
        a,b = ys[i],ys[i+1]
        za,zb = crown(i/60),crown((i+1)/60)
        for x in (x0-.278,x1+.278):
            z0,z1 = edge(i/60),edge((i+1)/60)
            face = [0,1,2,3] if x<x0 else [3,2,1,0]
            roof.add([(x,a,z0-.047),(x,b,z1-.047),(x,b,zb),(x,a,za)],[face],s.pearl)
            s.beam((x,a,za-.105),(x,b,zb-.105),.292,.21,al,roof)
            s.beam((x,a,z0-.04),(x,b,z1-.04),.304,.16,al,roof)
            if i%2==0 and za-z0>.23:
                roof.box((x,a,(za+z0)/2),(.045,.036,za-z0),al)
        xl,xr = x0-.262,x1+.262
        roof.add([(xl,a,za),(xl,b,zb),(xr,b,zb),(xr,a,za)],[(0,1,2,3)],s.roof)
        roof.add([(xl,a,za-.203),(xl,b,zb-.203),(xr,b,zb-.203),(xr,a,za-.203)],
                 [(3,2,1,0)],dark)
        if i%2==0:
            roof.box(((xl+xr)/2,a,za+.012),(xr-xl,.036,.031),al)
    for y,z in ((ys[0],crown(0)),(ys[-1],crown(1))):
        roof.box(((x0+x1)/2,y,z-.118),(x1-x0+.61,.139,.251),al)
    for x in (x0,x1):
        for i in range(60):
            a,b = ys[i],ys[i+1]
            if b>north or a<south:
                continue
            z0,z1 = edge(i/60),edge((i+1)/60)
            roof.add([(x,a,high),(x,b,high),(x,b,z1),(x,a,z0)],
                     [(0,1,2,3) if x==x0 else (3,2,1,0)],s.pearl)
            if i%2==0:
                roof.box((x,a,(z0+high)/2),(.11,.061,z0-high),al)
    span = x1-x0
    front = Run((x1,north),(x0,north))
    s.wall(front,high,105.27,dark,False)
    brick(front,high,clerestory)
    s.window(front,.087,span-.087,clerestory+.09,105.121,44,(102.315,),d=.136,tone=white)
    # Deep concrete arcade in front of the set-back masonry. The upper
    # gangway runs in front of the lower doors.
    back = Run((x1,-50.992),(x0,-50.992))
    for seg in [back.interval(0,x1-376.08),back.interval(x1-371.614,span)]:
        s.wall(seg,lo,high,mortar)
        brick(seg,86.847,high)
    niche = Run((376.08,-52.778),(371.614,-52.778))
    for seg in (niche,Run((376.08,-50.992),(376.08,-52.778)),
                Run((371.614,-52.778),(371.614,-50.992))):
        s.wall(seg,lo,high,stone)
    s.strip((373.847,-50.953,90.95),(373.847,-52.78,90.95),4.47)
    for x,sign in ((x0,-1),(x1,1)):
        a,b = (x,-82.34),(x,-50.992)
        s.wall(Run(a,b) if sign>0 else Run(b,a),lo,high,stone)
        s.shell.box((x,-49.769,95.37),(.38,2.535,1.624),stone)
    s.shell.box(((x0+x1)/2,-49.731,95.968),(span,2.853,.344),s.stain)
    for i in range(13):
        x = x0+span*i/12
        s.trim.box((x,-48.674,(lo+high)/2),(.523,.631,high-lo),stone)
        s.solid('North pier',(x,-48.674,(lo+high)/2),(.523,.631,high-lo))
        s.stats['columns'] += 1
        for j in range(4):
            s.trim.box((x,-48.674,86.6+2.862*j),(.531,.643,.018),s.stain)
    s.trim.box(((x0+x1)/2,-48.505,95.883),(span+.71,.827,.574),s.stain)
    for i in range(95):
        x = s.rng.uniform(x0,x1)
        h = s.rng.uniform(.037,.384)
        s.trim.box((x,-48.087,96.124-h/2),(s.rng.uniform(.013,.11),.016,h),stone)

    # Lower exits fall just in front of the main facade line on the GIS.
    recess = Run((341.597,-48.018),(335.704,-48.018))
    s.wall(recess,lo,90.38,dark)
    for x,y in ((337.233,-48.013),(338.721,-48.010),(340.128,-48.008)):
        s.door(recess,(x,y),86.62,1)
        s.window(recess,341.597-x-.54,341.597-x+.54,89.034,90.242,1,sill=False)
    s.shell.box((338.647,-49.54,88.41),(5.887,2.986,4.017),dark)
    s.strip((338.65,-45.864,86.521),(338.65,-47.984,86.62),5.98,seams=3)
    # The east bank is up to 4.4 m higher than the vestibule. These
    # projections maintain the upper external route above the lower one.
    gallery = ((335.32,90.944),(362.61,90.944),(380.318,90.951))
    for (a,z0),(b,z1) in zip(gallery,gallery[1:]):
        s.strip((a,-49.72,z0),(b,-49.72,z1),2.512,depth=.404,seams=10)
    for x,y in ((350.647,-50.905),(355.403,-50.93),(358.772,-51.015),(373.887,-52.778)):
        wall = niche if x>371 else back
        u = wall.o.x-x
        s.door(wall,(x,y),90.949)
        s.window(wall,u-1.134,u+1.134,93.382,95.214,2,(94.207,),d=.135,sill=False)
        wall.box(s.trim,.633,u,93.29,1.54,2.675,.131,dark)
    s.guard((335.32,-48.425,90.944),(357.222,-48.425,90.944))
    s.strip((326.686,-49.824,86.588),(335.32,-49.824,90.944),2.007,
            stairs=26,rails=(-1,1),depth=.328)
    s.strip((326.686,-49.824,86.588),(325.724,-49.824,86.548),2.007)
    s.strip((358.268,-46.931,90.888),(358.268,-48.51,90.944),1.832,seams=2)
    row = Run((359.288,-47.733),(357.245,-47.733))
    s.wall(row,90.927,93.337,dark,False)
    s.door(row,(358.257,-47.738),90.928,1,metal=True)
    s.solid('Gallery gate',(358.256,-47.811,92.175),(2.064,.172,2.493))
    # All western coordinates of the curved lecture wing come from the
    # archived shell, including the short reverse curve by the side door.
    west = [p for p in s.pts if p.z>106 and p.x<317.55 and p.y>-76.385]
    path = [tuple(p.xy) for p in sorted(west,key=lambda v:-v.y)]
    assert len(path)>=24
    curve = [(321.837,-52.519)]+path
    for a,b in zip(curve,curve[1:]):
        w = Run(a,b)
        s.wall(w,89.937,94.654,stone,False)
        w.box(curved,.022,w.length/2,94.663,.19,w.length+.023,.099,al)
        w.box(curved,-.392,w.length/2,89.937,.875,w.length+.012,.12,dark)
        if a[1]<-74.1:
            continue
        inset = Run(tuple(w.p(-.627,0,0).xy),tuple(w.p(-.627,w.length,0).xy))
        s.wall(inset,lo,89.916,black)
        s.window(inset,0,w.length,87.041,89.896,max(1,round(w.length/1.257)),
                 (87.65,),d=.088,tone=s.pearl)
    curved.add([(*p,94.642) for p in curve+[(325.369,-76.321),(325.369,-54.718)]],
               [tuple(range(len(curve)+2))],s.stain)
    s.stats['west_curve_stations'] = len(curve)
    # Stair end and two-storey glass junction at the southwest return.
    stair = s.volume([(317.674,south),(325.332,south),(325.332,-54.699),
                      (321.837,-54.699),(321.837,-74.947),(317.674,-74.947)],lo,96.092,stone)
    s.window(stair[0],.278,7.23,87.031,95.548,5,(89.82,91.073,93.875))
    s.window(stair[-1],.145,10.267,87.382,95.783,6,(90.43,93.692))
    for i in range(5):
        s.trim.box((317.49,-84.947+1.919*i,96.23),(.514,.22,.271),al)
        s.trim.box((321.588,-84.947+1.919*i,96.296),(8.53,.184,.188),stone)
    side = Run((314.847,-74.946),(318.215,-74.946))
    s.wall(side,lo,89.93,dark)
    s.door(side,(317.018,-74.960),86.539)
    s.strip((317.018,-78.735,86.454),(317.018,-74.953,86.539),2.158,seams=3)
    # Suspended blue identification panel viewed from Student Union Blvd.
    main = Run((325.334,-54.702),(321.83,-54.702))
    s.wall(main,lo,95.59,stone)
    s.door(main,(323.794,-54.702),86.538)
    s.window(main,.109,3.396,88.974,94.957,3,(90.969,93.383))
    for x in (321.786,325.273):
        s.trim.box((x,-51.368,90.082),(.368,.411,9.156),stone)
        s.solid('Entry pier',(x,-51.368,90.082),(.368,.411,9.156))
    s.trim.box((323.625,-51.616,89.832),(5.632,6.372,.194),s.pearl)
    for y in (-48.452,-51.424,-54.255):
        s.trim.box((323.625,y,89.727),(5.865,.183,.337),al)
    sign = Run((326.499,-48.366),(320.751,-48.366))
    sign.box(s.trim,0,2.874,90.739,.102,5.73,.873,s.blue)
    s.sign(sign,2.874,90.75,.069,5.345,'STUDENT RECREATION CENTRE')
    for x in (321.13,323.61,326.11):
        s.line((x,-48.493,89.94),(x,-48.493,91.523),.044,al)
        s.line((x,-48.493,91.523),(x,-47.981,91.523),.041,al)
        s.lights.box((x,-47.982,91.446),(.359,.246,.134),dark)
        s.lights.box((x,-47.982,91.376),(.343,.232,.019),white)
    for y in (-49.162,-51.572,-53.781):
        s.lights.box((323.771,y,89.716),(1.733,.263,.059),white)
    # The 692 hardscape polygon limits the width of the upper approach.
    s.strip((323.729,-35.484,87.308),(323.729,-38.498,87.298),3.997,seams=3)
    s.strip((323.729,-40.67,86.565),(323.729,-38.498,87.298),3.997,
            stairs=5,rails=(-1,1),depth=.269)
    s.strip((323.729,-40.67,86.565),(323.729,-54.711,86.538),3.997,seams=11)
    s.strip((312.403,-36.125,87.002),(314.189,-49.397,86.673),1.963,rails=(-1,1),seams=10)
    s.strip((314.189,-49.397,86.673),(321.762,-49.397,86.553),2.108,seams=6)
    for x in (321.651,325.786):
        w = Run((x,-41.023),(x,-46.979))
        w.box(s.site,0,w.length/2,86.458,.265,w.length,.623,stone)
        w.box(s.site,0,w.length/2,86.784,.313,w.length+.023,.087,s.tread)
        s.solid('Wing wall',(x,-44.,86.527),(.279,5.976,.597))
    # South gallery and the low bypass wing. Deep split with the upper
    # gym behind the gallery follows the accessibility diagram.
    rear = Run((325.315,-82.32),(383.261,-82.32))
    s.wall(rear,lo,96.187,stone)
    for x,y in ((327.975,-82.33),(343.034,-82.307)):
        s.door(rear,(x,y),max(86.438,s.ground(x,y)+.055),metal=True)
    s.shell.box((354.329,-83.886,90.617),(57.935,3.003,.564),stone)
    s.shell.box((354.329,-83.886,96.096),(57.935,3.003,.314),s.stain)
    southside = Run((325.319,south),(383.268,south))
    s.wall(southside,90.726,96.065,dark,False)
    for i in range(14):
        a,b = i*southside.length/14,(i+1)*southside.length/14
        s.window(southside,a+.317,b-.317,91.377,95.602,2,(93.464,),tone=s.pearl)
        x = 325.319+a
        s.trim.box((x,south,93.417),(.415,.451,5.633),stone)
    for x in (329.502,337.729,346.036,354.321,362.601,370.852,379.171):
        s.trim.box((x,south,88.261),(.48,.52,5.464),stone)
        s.solid('Gallery pier',(x,south,88.261),(.48,.52,5.464))
    upper = Run((325.32,-78.866),(380.305,-78.866))
    s.wall(upper,96.123,101.29,stone,False)
    brick(upper,96.13,100.87)
    # East service tower. Circular louvres and the six upright fins are
    # visible from the transit loop in UBC Studios' east panorama.
    tower = s.volume([(380.283,-81.816),(388.984,-81.816),(388.984,-62.565),
                      (383.013,-62.565),(383.013,-63.69),(380.283,-63.69)],lo,97.617,s.stain)
    for y in (-77.68,-74.616):
        s.trim.stem((388.972,y,95.024),(389.125,y,95.024),1.249,1.249,white,36)
        s.trim.stem((389.119,y,95.024),(389.145,y,95.024),1.121,1.121,dark,36)
        for j in range(-7,8):
            t = j*.145
            s.trim.box((389.192,y,95.024+t),(.13,2*(1.245-t*t)**.5,.061),s.pearl)
        roof.box((384.547,y,97.715),(3.31,2.185,.29),black)
        for j in range(12):
            roof.box((384.547,y-.984+j*.178,97.909),(3.22,.094,.134),oxidized)
    for i in range(6):
        s.trim.box((389.257,-69.859+i*.476,94.617),(.649,.139,6.228),white)
    addon = s.volume([(388.971,-73.231),(391.247,-73.231),(391.247,-65.664),
                      (388.971,-65.664)],lo,93.792,stone)
    s.door(addon[1],(391.270,-71.453),89.311)
    s.window(addon[1],3.118,7.335,89.528,91.622,3,sill=False)
    s.window(addon[1],.273,7.335,91.931,93.61,4,sill=False)
    s.trim.box((391.72,-69.398,91.792),(1.247,7.789,.194),stone)
    s.door(tower[0],(382.806,-81.809),89.556)
    for j in range(3):
        s.trim.box((382.82,-82.072-j*.498,92.239),(3.865,.321,.259),dark)
    s.strip((382.826,-84.169,89.457),(382.826,-81.827,89.556),3.49)
    service = s.volume([(380.29,-62.611),(388.946,-62.611),(388.946,-56.761),
                        (380.29,-56.761)],lo,93.172,s.stone)
    s.door(service[2],(385.828,-56.766),89.66,1,metal=True)
    s.trim.box((389.194,-60.037,91.089),(.594,5.421,2.964),mortar)
    brick(Run((389.492,-62.714),(389.492,-57.359)),89.607,92.536)
    # Low hedge runs on the planted bank, outside the measured public route.
    beds = Clipped()
    beds.r.seed(10125)
    for x,y,length,width,h in (
            (332.456,-42.866,10.934,1.33,.737),(343.262,-42.917,9.767,1.572,.864),
            (352.746,-42.839,7.884,1.319,.68),(318.632,-41.511,4.268,1.287,.792),
            (314.239,-52.083,5.396,1.154,.845)):
        start = len(beds.xyz)
        beds.run((16.,0.,h/2-.083),(width,length,h))
        for i in range(start,len(beds.xyz)):
            u,v,z = beds.xyz[i]
            a,b = x-v,y+u-16.
            beds.xyz[i] = (a,b,s.ground(a,b)+z)
    ob = _mesh(s.col,s.frame,'SRC bank',np.asarray(beds.xyz),np.asarray(beds.faces,'i'),
               'Wells | Summer foliage',{'Patina':np.asarray(beds.rgb)})
    ob.name = ob.data.name = 'SRC | Planted bank'
    s.stats.update(hedge_shoots=beds.sprays)
    # The western eye sees the projecting roof in profile. The central
    # eye is offset from the tree pits on the boulevard's traffic island.
    s.eye('SrcNorth',326.314,-12.074,(345.104,-48.592,96.271),21.4)
    s.eye('SrcEntry',304.824,-27.139,(325.526,-52.303,93.86),22.)
    s.put(bricks,'Running bond')
    s.put(roof,'Vault and service roof')
    s.put(curved,'Swept drum panels')
    s.stats['controller_legs'] = [
        ['SRC entrance',323.76,-36.51,323.76,-53.737,0.,87.305,86.54],
        ['SRC upper gallery',326.021,-49.824,346.08,-49.824,0.,86.56,90.944]]
    return s.finish()

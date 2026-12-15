"""UBC Baseball Rose Indoor Training Centre, exterior and west apron."""
from math import ceil
from RecreationStudies_Fabric import Site, Run, Form, scan_table
from RecreationStudies_Timber import Boards

MODULE = 'BaseballMall'
VIEWS = ('BaseballNorth',)
SCANS = scan_table('BTC')


def build(scene):
    s = Site(scene,'BTC','VBL10237',166,'Thunderbird Park · Baseball Rose Training Centre',MODULE,
             'UBCV VBST10289, UBC Properties Trust photographs, UBC Living Labs mass timber profiles')
    top = 100.545
    z = s.ground(314.551,-1549.398)+.077
    lo,split = 88.619,min(z+3.68,95.366)
    b = Boards(s,(.431,.239,.143))
    chalk = s.basic('Aluminium sheet',(.526,.551,.564),.367,.431)
    dark = s.basic('Charcoal rib',(.021,.027,.038),.438,.529)
    lamp = s.basic('Warm lamp',(.813,.744,.544),.297,.231)
    navy = s.basic('Thunderbird blue',(.009,.028,.077),.514,.197)
    ribs,slats,site = Form(),Form(),Form()
    s.stats.update(roof_peak_m=top,entry_m=round(z,3),fins=0,metal_ribs=0)
    # Broad dark metal enclosure beyond the timber-faced street corner.
    hall = s.volume([(319.809,-1605.116),(333.063,-1605.115),(333.057,-1554.436),
                     (323.519,-1554.437),(323.519,-1551.187),(319.817,-1551.187)],
                    lo,top-.229,dark)
    base = s.volume([(311.611,-1599.687),(319.842,-1599.686),
                     (319.842,-1549.398),(311.590,-1549.398)],lo,split,s.pearl)
    upper = s.volume([(311.611,-1599.687),(320.146,-1599.686),(320.137,-1548.674),
                      (311.590,-1548.674)],split,top-.219,dark,False)
    for w in hall[:5]:
        n = ceil(w.length/.237)
        for j in range(n):
            w.box(ribs,.046,(j+.5)*w.length/n,(lo+top-.221)/2,.094,.052,top-lo-.247,s.dark)
            s.stats['metal_ribs'] += 1
        w.box(ribs,.068,w.length/2,top-.235,.214,w.length+.087,.227,s.al)
    for w in (upper[0],upper[2],upper[3]):
        b.face(w,split,top-.162,.128)
    b.roof(311.487,320.184,-1599.732,-1548.643,top,.184)
    b.roof(319.771,333.143,-1605.147,-1554.396,top-.041,.18)
    b.roof(319.88,323.562,-1554.477,-1551.151,top-.081,.176)
    for i in range(25):
        y = -1555.38-i*1.979
        b.p.box((326.452,y,top-.027),(13.255,.033,.046),s.al)
    for i in range(4):
        x,y = 326.774,-1561.945-i*10.587
        b.p.box((x,y,top+.169),(1.756,2.286,.443),chalk)
        for j in range(4):
            b.p.box((x+.891,y,top+.027+j*.089),(.112,2.108,.057),s.dark)
    front,west = base[2],base[3]
    s.door(front,(314.551,-1549.398),z,1)
    s.window(front,.117,4.657,z+.073,z+2.362,4,d=.137,sill=False)
    s.window(front,5.931,8.084,z+.073,z+2.362,2,d=.137,sill=False)
    s.window(front,.117,8.085,z+2.426,split-.163,7,d=.135,sill=False)
    s.window(west,.101,10.143,z+.084,split-.154,7,(z+2.421,),d=.147,sill=False)
    s.window(west,11.825,13.123,z+.099,split-.204,1,(z+2.421,),d=.143,sill=False)
    for j in range(39):
        west.box(ribs,.048,13.411+j*.909,(split+z)/2,.125,.018,split-z,s.al)
    for j in range(7):
        s.lights.stem((312.087+j*1.263,-1549.073,split-.111),(312.087+j*1.263,-1549.073,split-.011),
                      .075,.069,lamp,10)
    # Upper offices are set between alternating clear and screened panes.
    for w,spans in ((upper[2],((.178,4.573,False),(4.573,8.372,True))),
                    (upper[3],((.196,3.571,True),(3.571,6.254,False),(6.254,11.626,True),
                               (11.626,16.032,False),(16.032,18.392,True)))):
        for a,c,screen in spans:
            low,high = split+.964,top-1.219
            s.window(w,a,c,low,high,ceil((c-a)/1.415),d=.167,tone=dark,sill=False)
            for h in (low,high):
                w.box(slats,.276,(a+c)/2,h,.318,c-a+.064,.087,dark)
            if screen:
                for j in range(ceil((c-a)/.101)):
                    w.box(slats,.327,a+.038+j*.101,(low+high)/2,.164,.052,high-low,b.shades[j%7])
                    s.stats['fins'] += 1
    # Sliding practice shutters are in their closed position. The recessed
    # upper guide, paired jambs and exposed timber post remain visible.
    for k in range(2):
        u = 22.107+k*11.688
        h = s.ground(*west.p(.237,u,0).xy)+.075
        west.box(slats,.156,u,h+1.886,.154,10.694,3.877,dark)
        for j in range(49):
            west.box(slats,.255,u+(j-24)*.212,h+1.804,.113,.203,3.569,chalk)
        west.box(slats,.317,u,h+1.793,.167,.274,3.677,b.shades[4])
        west.box(slats,.289,u,h+3.777,.476,10.814,.209,dark)
        for j in range(5):
            west.box(s.lights,.462,u+(j-2)*1.984,h+3.671,.191,.427,.069,lamp)
    label = hall[2]
    s.sign(label,4.793,97.805,.152,9.079,'UBC BASEBALL',chalk)
    s.sign(label,4.793,96.916,.156,8.836,'INDOOR TRAINING CENTRE',s.white)
    s.sign(front,2.403,z+2.679,.231,3.57,'ROSE INDOOR TRAINING CENTRE',navy)
    s.strip((314.551,-1544.052,s.ground(314.551,-1544.052)+.045),
            (314.551,-1549.386,z),4.633,seams=5)
    for x,y,n in ((310.319,-1555.493,9.82),(317.654,-1546.004,3.964)):
        g = s.ground(x,y)
        size = (.661,n,.529) if x<312 else (n,.661,.529)
        site.box((x,y,g+.157),size,s.stone)
        site.box((x,y,g+.432),(size[0]+.037,size[1]+.037,.078),s.tread)
        s.solid('Seating edge',(x,y,g+.203),(size[0],size[1],.529))
    for x in (311.772,318.262):
        y = -1546.793
        g = s.ground(x,y)
        site.stem((x,y,g-.089),(x,y,g+.814),.082,.076,s.rail,14)
        site.stem((x,y,g+.787),(x,y,g+.827),.083,.084,s.al,14)
        s.solid('Entry post',(x,y,g+.409),(.161,.161,.822))
    b.put()
    s.put(ribs,'Metal cladding and seams')
    s.put(slats,'Slats and practice shutters')
    s.put(site,'Approach furniture')
    s.eye('BaseballNorth',302.643,-1539.145,(314.785,-1548.964,split+.326),23.8)
    return s.finish()

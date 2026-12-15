"""Gerald McGavin UBC Rugby Centre. The field-facing terraces are exterior."""
from math import ceil
from RecreationStudies_Fabric import Site, Run, Form, scan_table

MODULE = 'RugbyMall'
VIEWS = ('RugbyCentre',)
SCANS = scan_table('RUGC')


def build(scene):
    s = Site(scene,'RUGC','VBL10412',155,'Thunderbird Park · Gerald McGavin Rugby Centre',
             MODULE,'UBCV VBST10514, PUBLIC Architecture, UBC Properties 01 22')
    top = 102.570
    s.stats.update(roof_peak_m=top,boards=0,terrace_rows=6)
    underside = top-.523
    entry = s.ground(384.793,-1182.)+.069
    deck = max(98.734,min(99.152,entry+2.879))
    x0,x1 = 365.107,402.026
    s.stats.update(north_door_m=round(entry,3),terrace_m=round(deck,3))
    timber = [s.basic('Rain silvered cedar '+str(i),(.158*t,.078*t,.042*t),.811)
              for i,t in enumerate((.496,.734,.876,1.024,1.146,1.36))]
    charcoal = s.basic('Blackened grain',(.024,.018,.013),.725)
    grey = s.basic('Zinc fascia',(.159,.178,.183),.42,.621)
    warm = s.basic('Overhang lining',(.454,.396,.285),.634)
    amber = s.basic('Warm lens',(.778,.581,.308),.291,.203)
    cedar,roof,seat,banks,metal = (Form() for _ in range(5))
    grass = s.basic('Field bank',(.087,.136,.029),.873)
    def boards(w):
        n = ceil(w.length/.139)
        for j in range(n):
            a,b = w.length*j/n,w.length*(j+1)/n
            k = s.rng.choice(timber)
            w.box(cedar,.056,(a+b)/2,(deck+underside)/2,.088,b-a-.005,underside-deck,k)
            for _ in range(3):
                h = s.rng.uniform(.115,.72)
                u = s.rng.uniform(a+.011,b-.011)
                z = s.rng.uniform(deck+.364,underside-.365)
                w.box(cedar,.104,u,z,.009,s.rng.uniform(.006,.014),h,s.rng.choice((charcoal,k,timber[2])))
            for z in (deck+.142,deck+1.446,underside-.124):
                w.box(cedar,.105,a+.031,z,.014,.011,.011,s.dark)
            s.stats['boards'] += 1
    wall = s.volume([(x0,-1189.043),(x1,-1189.043),(x1,-1181.891),(x0,-1181.891)],
                    92.415,underside,charcoal)
    south,east,north,west = wall
    for w in wall:
        w.box(s.trim,.043,w.length/2,(deck+92.625)/2,.177,w.length,deck-92.625,s.stone)
        w.box(s.trim,.078,w.length/2,deck-.126,.287,w.length+.023,.232,s.stain)
    # Unequal timber end screens flank a long recessed bank of sliding doors.
    L = south.length
    boards(south.interval(0,6.422))
    boards(south.interval(L-6.444,L))
    for side in (east,west):
        boards(side)
    s.window(south,6.458,L-6.462,deck+.037,underside-.109,14,
             (underside-.406,),d=.147,tone=s.al,sill=False)
    s.sign(south,L-3.32,deck+1.561,.123,4.964,'GERALD McGAVIN UBC RUGBY CENTRE')
    s.site.box((383.542,-1189.957,deck-.092),(36.953,1.994,.189),s.tread)
    s.solid('Viewing deck',(383.542,-1189.957,deck-.122),(36.953,1.994,.249))
    # Service side is lower on grade. The sole mapped door is towards
    # the arena. The suspended panelled return shelters the entry below.
    s.door(north,(384.793,-1181.891),entry,1)
    u = x1-384.793
    s.window(north,u-2.373,u-.655,entry+.078,entry+2.309,2,d=.169,sill=False)
    s.window(north,u+.643,u+2.557,entry+.078,entry+2.309,2,d=.169,sill=False)
    north.box(metal,.497,u,entry+2.465,1.322,5.417,.149,grey)
    north.box(metal,.089,L/2,(deck+underside)/2,.264,L,underside-deck,s.pearl)
    for j in range(10):
        north.box(metal,.229,L/2,deck+.112+(underside-deck-.252)*j/9,.057,L,.053,grey)
    for k in range(13):
        north.box(metal,.199,L*(k+.5)/13,(deck+underside)/2,.133,.029,underside-deck,s.al)
    s.strip((384.793,-1176.284,s.ground(384.793,-1176.284)+.035),
            (384.793,-1181.847,entry),2.197,seams=6)
    # Thin perimeter cap and deep projecting west and south soffit.
    roof.box((383.558,-1185.376,top-.185),(42.118,11.416,.246),s.roof)
    roof.box((383.558,-1185.376,underside+.134),(41.745,11.062,.273),warm)
    for y in (-1191.049,-1179.702):
        roof.box((383.558,y,top-.14),(42.148,.146,.287),grey)
        roof.box((383.558,y,top-.286),(42.162,.211,.054),s.dark)
    for x in (362.529,404.581):
        roof.box((x,-1185.376,top-.163),(.132,11.457,.327),grey)
    for j in range(20):
        x = 364.711+j*1.984
        roof.box((x,-1185.376,underside-.002),(.017,10.839,.013),grey)
        if j%2:
            s.lights.stem((x,-1189.979,underside-.135),(x,-1189.979,underside-.028),.11,.11,s.dark,12)
            s.lights.stem((x,-1189.979,underside-.161),(x,-1189.979,underside-.136),.086,.086,amber,12)
    # Six bleacher rows extend farther at each successive level. A narrow
    # central descent ends at the closed lower doorway beside the handrail.
    toe = s.ground(383.563,-1197.384)+.043
    s.stats['front_grade_m'] = round(toe,3)
    for i in range(6):
        y = -1190.909-(i+.5)*1.043
        z = deck-(i+1)*(deck-toe)/6
        reach = 12.863+i*2.327
        for side in (-1,1):
            x = 383.561+side*(reach/2+1.982)
            seat.box((x,y,z-.198),(reach,1.047,.391),s.stone)
            seat.box((x,y-.472,z-.028),(reach+.023,.084,.062),s.tread)
            seat.box((x,y-.515,z-.078),(reach,.022,.027),s.stain)
            s.solid('Terrace row',(x,y,z-.266),(reach,1.038,.534))
            for j in range(1,ceil(reach/2.714)):
                seat.box((x+side*(j*2.714-reach/2),y,z-.003),(.014,1.036,.006),s.stain)
            # The sides fall away into the grass, as in PUBLIC's east view.
            a = x+side*reach/2
            b = a+side*5.883
            banks.add([(a,y-.524,z-.011),(a,y+.524,z-.011),
                       (b,y+.524,s.ground(b,y+.524)+.015),(b,y-.524,s.ground(b,y-.524)+.014)],
                      [(0,1,2),(0,2,3)] if side<0 else [(0,2,1),(0,3,2)],grass)
    if deck-toe>.073:
        s.strip((382.686,-1197.386,toe),(382.686,-1190.926,deck),1.947,
                stairs=max(6,ceil((deck-toe)/.175)),rails=(-1,1),depth=.353)
    lower = Run((383.691,-1191.186),(385.584,-1191.186))
    s.wall(lower,92.391,deck-.081,s.stone)
    lower.box(s.trim,.087,.951,toe+.968,.126,1.477,1.953,s.dark)
    for side in (-1,1):
        lower.box(s.trim,.178,.951+side*.356,toe+.981,.078,.688,1.926,grey)
    s.put(cedar,'Split cedar screens')
    s.put(roof,'Broad roof and field soffit')
    s.put(seat,'Field terraces')
    s.put(banks,'Turf over stepped wings')
    s.put(metal,'North metal panels')
    s.eye('RugbyCentre',397.163,-1217.364,(387.377,-1189.183,deck+1.079),23.9)
    return s.finish()

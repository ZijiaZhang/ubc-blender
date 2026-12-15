"""1963 Rugby Pavilion at 2584 East Mall, north of Ken Woods Field."""
from math import ceil
from RecreationStudies_Fabric import Site, Run, Form, scan_table

MODULE = 'PavilionMall'
VIEWS = ('PavilionEast',)
SCANS = scan_table('RUGB')


def build(scene):
    s = Site(scene,'RUGB','VBL10055',186,'East Mall · Rugby Pavilion',MODULE,
             'UBC Facilities 76000, VBST10056, UBCV routes 604 and 1216, East Mall August 2024')
    navy = s.basic('Weathered navy',(.018,.036,.071),.77)
    pale = s.basic('Pale board',(.472,.487,.475),.824)
    green = s.basic('Forest green',(.016,.092,.056),.454,.241)
    bollard = s.basic('Safety yellow',(.823,.551,.061),.441,.163)
    tar = [s.basic('Roof felt '+str(i),(.109*k,.115*k,.122*k),.871)
           for i,k in enumerate((.738,.924,1.,1.066,1.213))]
    faded = [s.basic('Stained siding '+str(i),(.019*k,.038*k,.075*k),.743)
             for i,k in enumerate((.75,.83,.931,1.14,1.327))]
    top = 96.44
    plinth = 93.793
    pin = (151.868,-1187.563)
    gate = (165.160,-1189.994)
    base = s.ground(*pin)+.031
    outer = [(150.536,-1190.311),(175.057,-1190.304),(175.051,-1172.599),(150.531,-1172.606)]
    # The GIS roof is wider than the heated footprint. Keep the two recessed
    # entries and the covered perimeter passage where UBC routes meet them.
    lower = [(151.868,-1189.994),(173.081,-1189.988),(173.077,-1173.578),(151.864,-1173.584)]
    south,east,north,west = s.volume(lower,92.736,top-.149,navy)
    rim = s.volume(outer,top-.218,top-.103,navy,False)
    wood, tarpaper, plant, pipes = Form(),Form(),Form(),Form()
    s.stats.update(roof_peak_m=top,entry_m=round(base,3),battens=0,roof_vents=4)
    def boards(w,a,b,painted):
        n = ceil((b-a)/.159)
        for j in range(n):
            u = a+(b-a)*(j+.5)/n
            k = pale if painted else s.rng.choice(faded)
            w.box(wood,.022,u,(plinth+96.219)/2,.056,(b-a)/n-.005,96.219-plinth,k)
            if j%2==0:
                w.box(wood,.056,u,95.012,.035,.039,2.424,k)
            if s.rng.random()<.24:
                h = s.rng.uniform(.074,.346)
                w.box(wood,.053,u+.037,plinth+h/2,.007,.026,h,s.stone if painted else navy)
            s.stats['battens'] += 1
    for w in (south,east,north,west):
        w.box(wood,.042,w.length/2,plinth-.318,.093,w.length+.065,.633,s.dark)
        w.box(wood,.054,w.length/2,plinth,.119,w.length+.111,.048,s.stain)
        w.box(wood,.039,w.length/2,96.133,.173,w.length+.125,.162,navy)
    boards(west,.006,6.711,True)
    boards(west,6.714,west.length-.006,False)
    boards(north,.006,north.length-.006,True)
    boards(east,.006,9.811,False)
    boards(east,9.814,east.length-.006,True)
    boards(south,.006,13.972,False)
    boards(south,13.975,south.length-.006,True)
    s.door(west,pin,base,1,d=.147,metal=True)
    s.door(south,gate,s.ground(*gate)+.027,1,d=.148,metal=True)
    # Narrow high-level south opening above the dark field elevation.
    s.window(south,.373,11.348,95.741,96.064,13,d=.121,tone=s.dark,sill=False)
    for a in (12.601,13.965):
        south.box(wood,.218,a,94.637,.144,.082,2.208,green)
    for j in range(13):
        south.box(wood,.218,12.663+j*.104,94.657,.044,.032,2.148,green)
    for z in (93.618,94.59,95.746):
        south.box(wood,.251,13.298,z,.049,1.399,.057,green)
    # Long flat membrane with felt patches and raised folded trim.
    for w in rim:
        w.box(tarpaper,.041,w.length/2,top-.122,.096,w.length+.093,.149,navy)
        w.box(tarpaper,.056,w.length/2,top-.036,.139,w.length+.135,.073,pale)
        for i in range(1,ceil(w.length/3.5)):
            w.box(tarpaper,.129,i*3.5,top-.041,.014,.019,.074,s.stain)
    for j in range(16):
        y = -1190.271+(j+.5)*1.101
        pieces = (150.563,154.143+(j%3)*1.054,161.376+(j%3)*1.33,168.277+(j%3)*.984,175.012)
        for a,b in zip(pieces,pieces[1:]):
            tarpaper.box(((a+b)/2,y,top-.079),(b-a-.019,1.087,.079),s.rng.choice(tar))
        tarpaper.box((162.786,y-.548,top-.036),(24.411,.038,.019),tar[0])
    for x in (154.88,159.782,164.684,169.586):
        y = -1181.94
        plant.box((x,y,top-.017),(1.208,1.16,.106),tar[0])
        plant.box((x,y,top+.142),(.771,.722,.317),s.al)
        for j in range(3):
            plant.box((x,y,top+.107+j*.071),(.876,.84,.033),s.pearl)
        plant.box((x,y,top+.327),(.984,.933,.108),s.white)
    # Utility lines on the west siding, held clear of the footway and door.
    for z,r in ((94.044,.032),(94.248,.047),(95.742,.042)):
        s.line(west.p(.126,6.82,z),west.p(.126,12.367,z),r,s.rail)
        s.line(west.p(.126,6.82,z),west.p(.126,6.82,93.51),r,s.al)
    for y in (7.041,8.721,10.401,12.081):
        west.box(pipes,.147,y,94.147,.129,.034,.387,s.al)
    for i in range(3):
        u = 9.084+i*.507
        west.box(pipes,.187,u,94.682,.314,.381,.565,s.dark)
        west.box(pipes,.354,u,94.696,.037,.321,.478,s.rail)
        pipes.stem(west.p(.372,u,94.759),west.p(.437,u,94.759),.092,.092,s.pearl,12)
    for y in (-1181.659,-1184.894):
        x = 150.945
        z = s.ground(x,y)
        pipes.stem((x,y,z-.141),(x,y,z+.931),.089,.083,bollard,12)
        pipes.stem((x,y,z+.925),(x,y,z+.974),.086,.032,bollard,12)
        pipes.stem((x,y,z+.087),(x,y,z+.136),.094,.092,s.stain,12)
        s.solid('Yellow bollard',(x,y,z+.487),(.179,.179,.978))
    for w in (east,west):
        for u in (.173,w.length-.173):
            s.line(w.p(.166,u,93.436),w.p(.166,u,96.308),.043,navy)
            w.box(pipes,.163,u,93.604,.124,.116,.349,s.stain)
    s.put(wood,'Vertical boarding')
    s.put(tarpaper,'Membrane and flashings')
    s.put(plant,'Vent covers')
    s.put(pipes,'Meters and bollards')
    s.eye('PavilionEast',179.854,-1196.304,(164.154,-1188.993,94.879),21.1)
    return s.finish()

"""Pacific Residence east blocks on Wesbrook Mall."""
from RecreationStudies_Fabric import Site, Run
from RecreationStudies_Estate import Plan
from RecreationStudies_Saltwater import Salt, scans
from mathutils import Vector

MODULE = 'SaltwaterEastMall'
VIEWS = ('SaltwaterHerring','SaltwaterOctopus','SaltwaterOtter')
SCANS = scans('SLWT')


def ground(c,w,n,top,pins=(),blind=()):
    # Residential bays with widened, full height glazing at each entrance.
    s=c.s
    intervals=[]
    for pin in pins:
        u=(w.r.transposed() @ (Vector((*pin,0))-w.o)).y
        a,b=max(.004,u-1.531),min(w.length-.005,u+1.531)
        seg=w.interval(a,b)
        c.shop(seg,s.ground(*pin)-.113,top,((pin,1),))
        intervals.append((a,b))
    for j in range(n):
        a,b=w.length*j/n,w.length*(j+1)/n
        if j in blind or any(a<y and b>x for x,y in intervals):
            continue
        z=s.ground(*w.p(.24,(a+b)/2,0).xy)
        s.window(w,a+.358,b-.382,z+.529,top-.176,2,(),.091,c.powder)
        w.box(c.lining,.096,(a+b)/2,z+.406,.228,b-a-.641,.082,c.paint)
        w.box(c.lining,.125,a+.593,z+.954,.068,.472,.049,c.powder)


def herring(c):
    s=c.s
    pts=[(481.971,-6.975),(502.945,45.824),(488.419,51.46),(467.411,-1.351)]
    edges=c.block(pts,True,95.761,6,112.073,114.805,(7.847,32.331,5.364,12.371))
    p=c.p
    c.elevation(edges[0],16,6)
    c.elevation(edges[2],16,6,(2,12))
    c.end(edges[3],'triple')
    c.end(edges[1],'offset')
    # Deep corner on Student Union Boulevard below the pale brick.
    base=p.rectangle(s,6.427,56.746,.11,15.494,90.421,95.453,c.chalk)
    c.shop(base[0].interval(0.,7.364),91.673,95.411)
    ground(c,base[0].interval(7.364,base[0].length),12,95.402)
    ground(c,base[2],14,95.412,((473.298,13.897),(483.511,39.984)))
    c.shop(base[3],91.565,95.447,(((477.32,2.043),2),))
    ground(c,base[1],4,95.419,blind=(0,3))
    c.soffit(p,.036,6.439,.07,15.612,95.451)
    for y in (1.909,13.001):
        c.column(1.481,y,95.476)
    for y in (9.546,12.417):
        p.box(c.deck,4.981,y,93.588,2.967,.311,3.818,s.tread)
        s.solid('Court blade',p.p(4.981,y,93.61),(.32,2.973,3.818),p.w.r)
    w=base[3]
    w.box(c.lining,.127,6.537,94.718,.155,1.449,.364,s.dark)
    s.sign(w,6.537,94.729,.218,1.126,'1945')
    s.eye('SaltwaterHerring',468.635,-12.479,(481.987,1.731,98.158),20.65)


def otter(c):
    s=c.s
    edges=c.block([(506.569,56.487),(525.064,103.08),(510.538,108.954),(492.282,62.202)],
                  False,95.481,6,112.131,114.85,(9.117,28.63,6.494,13.72))
    c.elevation(edges[0],14,6)
    c.elevation(edges[2],14,6,(2,10))
    # The proposed multistorey link was omitted on site. The narrow north
    # wall continues its windows above the open cross-campus footway.
    c.end(edges[1],'triple')
    c.end(edges[3],'offset')
    p=c.p
    base=p.rectangle(s,.111,49.958,.079,15.413,90.27,95.198,c.coal)
    ground(c,base[0],14,95.158)
    ground(c,base[1],4,95.158,blind=(1,2,3))
    ground(c,base[3],4,95.158,blind=(1,2))
    pins=((498.115,76.866),(506.054,96.976))
    ground(c,base[2],14,95.158,pins)
    for pin in pins:
        w=base[2]
        u=(w.r.transposed() @ (Vector((*pin,0))-w.o)).y
        w.box(c.deck,.938,u,95.12,1.906,3.982,.123,s.al)
        w.box(c.deck,.946,u,95.031,1.867,3.802,.063,s.pearl)
        w.box(c.lining,.132,u+.951,94.668,.137,.955,.253,s.dark)
        s.sign(w,u+.951,94.669,.21,.757,'1885')
    # Blue call station beside the inter-building walk.
    x,y=493.258,57.829
    z=s.ground(x,y)
    c.deck.box((x,y,z+1.259),(.312,.337,2.556),s.blue)
    c.deck.box((x,y,z+2.681),(.339,.342,.318),c.opal)
    c.deck.box((x,y,z+2.849),(.361,.372,.057),s.blue)
    c.deck.box((x-.16,y,z+1.176),(.073,.223,.412),s.al)
    s.solid('Call station',(x,y,z+1.397),(.344,.351,2.828))
    s.eye('SaltwaterOtter',488.968,83.363,(501.375,83.773,97.264),20.23)


def octopus(c):
    s=c.s
    edges=c.block([(485.741,119.416),(532.414,119.521),(532.52,135.079),(485.741,135.079)],
                  True,97.649,5,111.932,114.66,(18.367,40.051,3.399,10.531))
    p=c.p
    c.elevation(edges[0],13,5,(2,10))
    c.elevation(edges[2],13,5)
    c.end(edges[3],'triple')
    c.end(edges[1],'offset')
    # B5 has one fewer floor above the recessed corners. Retain the W parkade
    # apron and the full E pedestrian connection on survey route 7393.
    base=p.rectangle(s,9.783,37.93,1.029,15.608,88.867,97.367,c.chalk)
    ground(c,base[0],8,94.684)
    ground(c,base[2],8,94.684,blind=(0,1,6,7))
    for w in (base[0],base[2]):
        for i in range(8):
            a,b=i*w.length/8,(i+1)*w.length/8
            s.window(w,a+.523,b-.474,95.032,97.059,2,(),.119,c.powder)
    c.shop(base[1],90.013,97.343)
    for i in range(6):
        base[1].box(c.lining,.144,1.127+i*2.176,94.051,.091,.092,6.474,c.powder)
    porch=p.rectangle(s,37.921,43.511,2.424,12.41,88.886,94.836,s.stain)
    c.shop(porch[0],90.476,94.75,(((526.461,121.982),2),))
    c.shop(porch[1],90.343,94.75)
    c.shop(porch[2],90.361,94.75)
    c.soffit(p,37.971,46.631,.048,15.536,97.34)
    c.soffit(p,.029,9.791,.049,15.587,97.341)
    for x,y in ((45.431,1.716),(45.452,13.923),(.523,14.693),(.519,2.008)):
        c.column(x,y,97.379)
    # Two slim forebays by the parkade keep the surveyed door centres.
    west=p.rectangle(s,8.278,9.819,.973,15.658,89.525,94.749,c.chalk)
    for j,pin in ((0,(494.888,120.365)),(2,(494.783,135.079))):
        s.door(west[j],pin,s.ground(*pin)+.031,1)
    # The parking ramp terminates at a dark screened opening. No below-grade mesh.
    ramp=p.edge((8.277,8.457),(.633,8.457))
    s.wall(ramp,89.985,95.998,s.black)
    for i in range(39):
        ramp.box(c.deck,.035,(i+.5)*ramp.length/39,93.092,.112,.052,3.804,s.rail)
    ramp.box(c.deck,.081,3.839,95.274,.323,7.641,.664,s.stone)
    ramp.box(c.deck,.223,3.745,95.214,.091,2.181,.431,s.blue)
    s.sign(ramp,3.747,95.214,.283,1.544,'PARKING')
    w=porch[0]
    w.box(c.lining,.11,4.451,94.101,.153,1.439,.316,s.black)
    s.sign(w,4.454,94.102,.201,1.108,'1875')
    s.eye('SaltwaterOctopus',497.832,109.639,(500.304,120.106,96.553),20.9)


def build(scene):
    s=Site(scene,'SLWT','VBL10383',285,'Saltwater · Wesbrook residences',MODULE,
           'UBC SLWT SQMK TMES. Built photographs, 2023 structure elevations and DP19001 B3-B5')
    s.stats.update(roof_peak_m=114.805,octopus_uid='VBL10382',octopus_top_m=114.66,
                   otter_uid='VBL10384',otter_top_m=114.85)
    c=Salt(s)
    herring(c)
    octopus(c)
    otter(c)
    c.finish()
    return s.finish()


"""CGPH · Timber joinery and lantern glass beneath the terrace and porch roofs."""
from math import ceil
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import scan_table
from RecreationStudies_Estate import Plan
from RecreationStudies_Lamps import Lamps


MODULE='CedarArrivalMall'
VIEWS=('CecilPergola','CecilEntryGarden')
SCANS=scan_table('Cecil arrival')


def terrace(s,f,oak,dark,iron):
    # Deep tapered rafters under the existing reflective planes. The upper
    # flashings sit above the panes and the shadow fillet falls below.
    total=0
    for a,b,y0,y1 in ((1.715,9.355,20.488,25.478),(9.355,17.822,21.637,25.478),
                      (17.822,22.111,17.023,25.478)):
        n=ceil((b-a)/.81)
        for j in range(n+1):
            if j==n and b<22.1:
                continue
            x=a+j*(b-a)/n
            for k,z,h,width in ((oak,-.162,.24,.119),(dark,-.273,.043,.136),
                                (iron,.014,.038,.077)):
                s.beam(f.p(x,y0,66.995+z),f.p(x,y1,66.366+z),width,h,k)
            total+=1
        for side,v in enumerate((.033,.47,.972)):
            y=y0+v*(y1-y0)
            h=66.995-.629*v
            f.box(s.trim,(a+b)*.5,y,h-.033,b-a,.064,.09,iron)
            if side!=1:
                f.box(s.trim,(a+b)*.5,y,h-.157,b-a,.122,.222,dark)
        f.box(s.trim,(a+b)*.5,y1+.108,66.302,b-a,.069,.194,dark)
        f.box(s.trim,(a+b)*.5,y1+.145,66.223,b-a,.047,.053,iron)
        f.box(s.trim,(a+b)*.5,y1+.136,66.391,b-a,.147,.039,iron)
    for x in (1.863,3.391,9.333,13.249,17.729,21.992):
        for z,d,h,k in ((63.996,.256,.117,dark),(64.073,.236,.038,oak),
                        (65.838,.237,.046,dark),(65.914,.299,.123,oak),(65.987,.333,.038,dark)):
            f.box(s.trim,x,25.447,z,d,d,h,k)
        for side in (-1,1):
            s.trim.stem(f.p(x+.081*side,25.283,65.914),f.p(x+.081*side,25.607,65.914),
                        .017,.017,iron,8)
    # Cap joints on the long masonry runs. The open stair interrupts this line.
    for a,b in ((1.694,3.535),(9.196,15.223),(15.223,22.163)):
        n=round((b-a)/1.078)
        for i in range(1,n):
            f.box(s.trim,a+i*(b-a)/n,25.517,63.962,.014,.637,.099,s.stain)
    s.stats.update(terrace_rafters=total)


def lighting(s,f,lamp,iron):
    # Faceted shaded wall lanterns either side of the arched garden window.
    for x in (11.522,15.549):
        y=22.116
        f.box(s.trim,x,21.782,65.618,.166,.128,.406,iron)
        f.box(s.trim,x,21.946,65.825,.057,.417,.051,iron)
        s.line(f.p(x,21.853,65.54),f.p(x,22.068,65.817),.016,iron)
        f.box(s.lights,x,y,65.517,.243,.224,.419,lamp.lens)
        for dx in (-.121,.121):
            for dy in (-.111,.111):
                f.box(s.trim,x+dx,y+dy,65.517,.024,.026,.447,iron)
        for z in (65.296,65.581,65.739):
            f.box(s.trim,x,y,z,.274,.256,.026,iron)
        s.trim.stem(f.p(x,y,65.735),f.p(x,y,65.818),.189,.045,iron,8)
        s.trim.stem(f.p(x,y,65.247),f.p(x,y,65.294),.043,.138,iron,8)
        s.stats['additional_lenses']+=1
    # Existing front pendant lamps and garden standards keep their positions.
    def glass(x,y,h,w,high):
        for k in (-1,1):
            f.box(s.lights,x+w*.5*k,y,h,.009,w-.034,high,lamp.lens)
            f.box(s.lights,x,y+w*.5*k,h,w-.034,.009,high,lamp.lens)
            f.box(s.trim,x,y,h+k*high*.265,w+.026,w+.026,.019,iron)
        s.stats['additional_lenses']+=1
    for x in (1.782,5.073,8.136):
        glass(x,1.76,66.399,.294,.343)
        for a in (-.148,.148):
            for b in (-.148,.148):
                f.box(s.trim,x+a,1.76+b,66.401,.026,.026,.362,iron)
        f.box(s.trim,x,1.76,66.574,.336,.336,.039,iron)
    g=s.ground(*f.xy(5.148,-1.739))+.034
    for x,y,h in ((3.034,-1.465,g+1.423),(7.281,-1.465,g+1.423),
                  (3.396,27.918,63.58),(9.281,27.918,63.58)):
        glass(x,y,h+1.113,.262,.32)
        for z,d in ((.038,.237),(.096,.182),(.908,.169)):
            f.box(s.trim,x,y,h+z,d,d,.059,iron)


def porch(s,f,oak,dark):
    # Front return at local x=9.059. Separate timber reveals and recessed
    # beads sit outside the original single leaf and its two fixed sidelights.
    w=f.edge((9.059,3.731),(9.059,.072))
    for z,width,k in ((65.812,2.596,dark),(65.885,2.677,oak),(65.937,2.724,dark)):
        w.box(s.trim,.261,1.661,z,.154,width,.069,k)
    for t in (-1,1):
        w.box(s.trim,.274,1.663+t*.581,64.573,.135,.086,2.387,oak)
        w.box(s.trim,.341,1.663+t*.581,64.573,.036,.045,2.387,dark)
    # Tightly joined underside planks span the porch between stone piers.
    for j in range(26):
        f.box(s.trim,4.474,.103+j*.141,67.079,9.009,.137,.092,s.rng.choice((oak,oak,s.joinery)))
    for x in (.391,1.391,6.724,8.617):
        f.box(s.trim,x,1.879,66.886,.187,3.69,.224,dark)
        for z,d in ((66.718,.546),(66.767,.608)):
            f.box(s.trim,x,.394,z,d,d+.113,.06,s.tread)


def build(scene):
    s=Addition(scene,'Cecil arrival','VBL10342',555,'Cecil Green · Terrace joinery',MODULE,
               'CGPH Garden porch axes, UBC terrace photograph, hardscape 731',
               (-45.096,542.215,63.379))
    f=Plan((-59.167,530.439),(-58.217,529.925))
    lamp=Lamps(s)
    oak=s.basic('Stained oak',(.117,.073,.049),.717)
    s.joinery=s.basic('Sawn return',(.139,.091,.062),.723)
    dark=s.basic('Dark beam',(.057,.035,.026),.619)
    iron=s.basic('Bronzed bead',(.048,.045,.03),.448,.518)
    terrace(s,f,oak,dark,iron)
    lighting(s,f,lamp,iron)
    porch(s,f,oak,dark)
    s.eye('CecilPergola',*f.xy(18.779,23.894),f.p(10.329,23.408,65.091),24.131,z=63.128)
    s.eye('CecilEntryGarden',*f.xy(1.713,-6.946),f.p(6.403,.832,65.365),22.693)
    return s.finish()


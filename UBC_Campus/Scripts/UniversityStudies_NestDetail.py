"""Student Nest · additional portal hardware, soffit lighting and podium edges."""
from math import sin,cos,pi
from UniversityStudies_Detail import Detail,SCANS
from UniversityStudies_Nest import DOORS


def build(scene):
    s=Detail(scene,'Nest court','518 | Commons · Nest transoms and canopies',
             'NestDetailMall','VBL10407','UBC NEST, UCOM08, DIALOG, E11, arrival court and east entrance')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    for row,a,n in ((19,pi,4),(20,-pi/2,6),(117,pi/2,4),(273,-pi/2,2),
                    (700,-pi/2,4),(1454,0.,4)):
        x,y=DOORS[row]
        _,P,B,R=s.edge((x,y),(x+cos(a),y+sin(a)))
        z=86.678 if row==700 else s.grade(x,y)+.035
        width=n*1.013
        B(s.trim,0,.293,z+.02,width+.143,.122,.031,s.al)
        for i in range(n):
            u=(i+.5-n*.5)*1.013
            B(s.accents,u,.286,z+.124,.897,.017,.139,s.zinc)
            B(s.accents,u,.301,z+1.079,.88,.035,.041,s.al)
            for j in (-1.,1.):s.bolt(P,u+j*.393,.3,z+.12,.009)
        # Light paired frame over existing recessed entries. Leave the
        # rear curtain visible, and the four banks of eastern louvres free.
        cap=90.975 if row==117 else 92.515
        h=cap-z-2.746
        if h>.22:
            for i in range(n+1):
                B(s.trim,(i-.5*n)*1.013,.206,cap-h*.5,.059,.142,h,s.enamel)
            for k in range(1,3):
                B(s.trim,0,.192,cap-h*(1-k*.5),width+.071,.136,.044,s.enamel)
        if row==700:s.channel(P,B,-2.33,2.33,.873,z)
    # Two individually glazed shop doors on the south reveal of the
    # east entry court. Their exact tenant/infill pattern is provisional.
    x=229.307
    y=-216.883
    L,P,B,R=s.edge((x,y),(218.352,y))
    for u in (L*1.5/6,L*3.5/6):
        z=s.grade(*P(u,.185,0).xy)+.034
        B(s.trim,u,.181,z+1.328,1.124,.096,2.631,s.black)
        B(s.glass,u,.234,z+1.322,.969,.052,2.534,s.day[1])
        for sign in (-1.,1.):
            B(s.trim,u+.522*sign,.272,z+1.327,.072,.092,2.643,s.enamel)
        for k,h in ((.127,.16),(1.05,.096),(2.591,.124)):
            B(s.trim,u,.272,z+k,1.069,.092,h,s.enamel)
        for t in (.836,1.297):
            s.accents.stem(P(u-.371,.251,z+t),P(u-.371,.412,z+t),.018,.018,s.al)
        s.accents.stem(P(u-.371,.412,z+.721),P(u-.371,.412,z+1.424),.022,.022,s.zinc)
        s.stats['shop_doors']+=1
    # Pivoted cedar caps on the two curved benches use the original
    # seat rotations. Fixings follow the slat ends, not the tangent.
    for y in (-200.785,-212.079):
        z=s.grade(223.32,y)+.476
        for j in range(19):
            t=(j-9)*.086
            x=223.32+2.358*(1-cos(t))
            v=y+2.358*sin(t)
            for sign in (-1.,1.):
                a=x+sign*.256*cos(t)
                b=v-sign*.256*sin(t)
                s.accents.stem((a,b,z-.005),(a,b,z+.006),.014,.014,s.zinc,10)
    # The beam strips, ellipse walls and opal hoops exist in NestMall.
    # Small active patches follow their underside for night illumination.
    for x,y,rx,ry in ((214.113,-260.142,4.664,3.449),(223.474,-265.683,4.831,3.392),
                      (223.072,-256.195,3.914,3.173)):
        for theta in (0.,pi*.5,pi,pi*1.5):
            a=x+rx*cos(theta)
            b=y+ry*sin(theta)
            s.lenses.stem((a,b,91.959),(a,b,91.995),.077,.077,s.globe,12)
            s.stats['downlights']+=1
    # Light at the midpoint of every second recessed run in the long
    # north soffit, with the central rank at all three eastern strips.
    for x,y,w,d in ((179.315,-169.625,6.107,17.361),(187.051,-157.319,23.191,6.537),
                    (205.119,-157.388,12.919,6.611),(220.449,-157.372,16.614,6.519),
                    (223.819,-206.039,11.041,26.751)):
        n=round(w/1.03)
        for i in range(1,n,3):
            u=x-w*.5+(i+.5)*w/n
            for j in (range(3) if d>15 else (1,)):
                v=y+(j-1)*d/3.
                s.lantern.box((u,v,92.574),(.114,.403,.013),s.sconce)
                s.stats['sconces']+=1
                for k in (-1.,1.):
                    s.trim.box((u,v+k*(d/8.1+.029),92.584),(.151,.058,.032),s.zinc)
    # Paved approach under the south wing. Thin dark reveal on the
    # west soffit and recessed lights inside the turning curtain band.
    _,P,B,R=s.edge((0.,0.),(1.,0.))
    for x in (203.726,206.27,210.481,214.735):
        s.down(P,x,250.683,92.636,.092)
    for x,y in ((211.162,-268.889),(216.833,-270.492),(224.918,-270.491),(229.526,-261.05)):
        s.trim.box((x,y,92.613),(.135,2.385,.041),s.zinc)
        s.trim.box((x,y,92.583),(.105,2.324,.033),s.opal)
        s.lantern.box((x,y,92.561),(.102,.563,.017),s.sconce)
        s.stats['sconces']+=1
    # Shallow gravel pockets either side of the V. The broad daylight
    # base and all prior collision remain. Keep vegetation inside kerbs.
    for sign in (-1.,1.):
        x,y=220.162+sign*2.252,-273.497
        s.wall.box((x,y,86.37),(.808,2.413,.129),umber)
        for i in range(35):
            a=x+s.rng.uniform(-.293,.293)
            b=y+s.rng.uniform(-1.115,1.115)
            for j in range(4):
                t=pi*(j*.5+s.rng.uniform(-.24,.24))
                s.plants.stem((a,b,86.409),(a+.109*cos(t),b+.109*sin(t),s.rng.uniform(86.518,86.746)),
                              .019,.002,s.rng.choice(s.leaf),4)
        for v in (-274.394,-272.634):
            s.trim.stem((x,v,86.381),(x,v,86.453),.14,.14,s.carbon,16)
            s.lantern.stem((x,v,86.452),(x,v,86.469),.111,.111,s.sconce,16)
            s.stats['sconces']+=1
    s.view('NestDetailEntry',227.373,-205.618,(218.532,-206.092,89.741),24)
    s.view('NestDetailCourt',210.672,-272.232,(218.169,-255.573,90.593),22)
    return s.complete()

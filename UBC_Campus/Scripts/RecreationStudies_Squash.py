"""Cecil Green Park squash court and the separate estate coach house.

These structures use independent rotated survey frames on either side of
the house. Green College's own coach house is farther east.
"""
from math import sin, cos, pi
from RecreationStudies_Fabric import Site, Form, Run, scan_table
from RecreationStudies_Estate import Estate, Plan

MODULE = 'SquashMall'
VIEWS = ('SquashGate','CoachGate')
SCANS = scan_table('CGSQ')


def coach(c):
    s = c.s
    f = Plan((-126.752,521.92),(-111.966,514.901))
    front = f.w
    z = s.ground(-124.525,526.118)+.053
    eave,peak = 67.714,72.62
    s.stats.update(coach_uid='VBL10341',coach_top_m=peak,coach_entry_m=round(z,3))
    points = [(0,0),(16.368,0),(16.368,10.484),(13.289,10.478),
              (13.171,11.665),(9.066,11.669),(9.025,10.024),
              (7.525,10.084),(7.525,10.298),(2.561,10.298),
              (2.531,9.514),(.132,9.655),(.155,7.39),(.155,3.424),(0.,3.423)]
    walls = f.mass(s,points,62.616,eave-.028,c.cream)
    for j,w in enumerate(walls):
        if w.length>.317:
            c.ashlar(w,63.693,65.059)
            c.timber(w,65.121,eave-.133,max(1,round(w.length/1.382)))
        else:
            w.box(c.paints,.038,w.length/2,66.313,.127,w.length+.041,2.637,c.frame)
    west = walls[12]
    pin = (-124.525,526.118)
    s.door(west,pin,z,1,.194)
    u = 7.39-4.747
    west.box(c.paints,.241,u,z+1.091,.061,.989,2.171,c.frame)
    c.window(west,u,z+1.062,.714,.917,2,False,c.soap,.287)
    for t in (-.179,.179):
        west.box(c.paints,.302,u+t,z+.511,.091,.314,.696,c.trim)
    west.box(c.paints,.333,u,z+2.391,.916,1.701,.108,c.iron)
    west.box(c.paints,.359,u,z+2.301,.914,1.676,.121,c.frame)
    for side in (-1,1):
        s.beam(west.p(.097,u+.683*side,z+1.882),west.p(.685,u+.683*side,z+2.254),
               .079,.095,c.trim,c.paints)
    for i,x in enumerate((2.34,5.897,10.391,14.16)):
        c.window(front,x,65.347,1.846 if i in (1,2) else 1.368,1.426,3 if i in (1,2) else 2,
                 True,c.soap,.164)
    for i,y in enumerate((2.547,6.782)):
        c.window(walls[1],y,65.201,1.716,1.511,3,True,c.soap,.171)
    for i in (2,4,8,10,13):
        w = walls[i]
        # Keep the short GIS jogs solid between the broad window bays.
        if w.length < 1.18:continue
        c.window(w,w.length/2,65.27,min(1.937,w.length-.388),1.526,2,True,c.soap,.162)
    for w in (walls[1],front,walls[4],walls[8]):
        c.downpipe(w,.137,64.055,eave-.197)
    # The main ridge lies parallel to the roadside eave. A shorter roof
    # intersects it above the projecting north bay.
    c.hip(f,-.268,16.665,-.374,10.527,eave,peak)
    c.hip(f,8.733,13.545,7.953,11.967,eave-.049,69.236)
    c.dormer(front,5.746,-.947,68.251,2.348,1.738,3,True)
    c.dormer(front,10.573,-.947,68.251,2.348,1.738,3,True)
    c.dormer(walls[1],5.273,-1.064,68.27,3.117,1.745,4,True)
    c.dormer(west,2.086,-1.198,68.211,3.026,1.824,4)
    c.dormer(f.edge((16.368,10.19),(0.,10.19)),9.882,-1.462,68.679,3.158,1.719,4)
    p = west.p(.045,u,z)
    q = west.p(1.281,u,z)
    s.strip((q.x,q.y,s.ground(q.x,q.y)+.029),p,1.72,seams=3)
    s.eye('CoachGate',-131.353,520.991,(-120.651,523.971,67.204),21.616)


def court(c):
    s = c.s
    f = Plan((-11.209,511.196),(-4.857,507.579))
    taupe = s.basic('Grey timber',(.188,.168,.129),.812)
    pale = s.basic('Court panels',(.682,.649,.581),.872)
    green = s.basic('Green sash',(.034,.089,.058),.576)
    canvas = s.basic('Cover',(.667,.671,.637),.81)
    faded = s.basic('Weathered paint',(.461,.449,.403),.883)
    base = s.ground(-10.017,510.518)+.037
    s.stats.update(roof_peak_m=68.1,entry_m=round(base,3))
    roof, door, shed = Form(),Form(),Form()
    walls = f.rectangle(s,0,7.311,0,14.74,60.132,67.851,pale)
    for i,w in enumerate(walls):
        n = 6 if i%2==0 else 12
        w.box(c.paints,.041,w.length/2,61.133,.131,w.length+.042,1.315,s.stone)
        for j in range(n+1):
            u = j*w.length/n
            w.box(c.paints,.056,u,64.781,.133,.139,6.184,taupe)
            for z in (62.437,64.537,67.314):
                w.box(c.paints,.126,u,z,.016,.022,.021,s.stain)
        for z in (61.846,64.636,67.615):
            w.box(c.paints,.061,w.length/2,z,.146,w.length+.122,.188,taupe)
        w.box(roof,.008,w.length/2,67.948,.224,w.length+.142,.228,taupe)
        w.box(roof,.028,w.length/2,68.062,.317,w.length+.277,.076,c.soap)
        if i%2:
            c.downpipe(w,.131,s.ground(*w.p(.156,.131,0).xy),67.786)
    front = walls[0]
    pin = (-10.017,510.518)
    u = 1.371
    s.door(front,pin,base,1,d=.199)
    front.box(door,.261,u,base+1.117,.062,.997,2.223,c.soap)
    for k in (-1,1):
        front.box(door,.302,u+k*.191,base+.507,.026,.324,.752,faded)
        front.box(door,.303,u+k*.563,base+1.146,.112,.147,2.361,c.soap)
    front.box(door,.303,u,base+2.358,.117,1.325,.156,c.soap)
    c.window(front,u,base+1.032,.814,1.017,3,False,c.soap,.346)
    for z in (base+1.371,base+1.71):
        front.box(door,.375,u,z,.059,.834,.024,c.soap)
    for i in range(24):
        x = u+s.rng.uniform(-.426,.426)
        front.box(door,.318,x,base+s.rng.uniform(.044,.182),.013,.036,
                  s.rng.uniform(.031,.145),s.rng.choice((taupe,faded)))
    for z in (base+.841,base+1.079):
        s.line(front.p(.304,u+.414,z),front.p(.425,u+.414,z),.021,c.iron)
    s.line(front.p(.425,u+.414,base+.841),front.p(.425,u+.414,base+1.079),.022,c.iron)
    c.window(front,5.468,base+1.225,.904,.868,2,True,green,.174)
    f.box(roof,3.651,7.37,67.868,7.239,14.634,.084,c.felt)
    # Removable weighted cover seen in the current 3D imagery. Preserve the
    # low parapet and brown perimeter instead of interpreting it as a hip.
    def cloth(i,j):
        a,b = i/18,j/27
        height = 67.962+.027*sin(i*1.84+j*.373)*sin(b*pi)+.012*cos(i+j*1.307)
        return f.p(.729+5.802*a+.074*sin(13*b),2.726+8.989*b+.054*sin(9*a),height)
    for i in range(18):
        for j in range(27):
            roof.add([cloth(i,j),cloth(i+1,j),cloth(i+1,j+1),cloth(i,j+1)],[(0,1,2),(0,2,3)],canvas)
    for j in (1,7,13,20,26):
        for i in (1,17):
            roof.box(cloth(i,j),(.338,.379,.109),s.dark,f.w.r)
    p,q = front.p(.044,u,base),front.p(1.047,u,0)
    s.strip((q.x,q.y,s.ground(q.x,q.y)+.031),p,1.316,seams=2)
    # Separate small service house west of the court, located on UBC
    # hardscape 3526. It has no independent building record in this survey.
    g = Plan((-17.982,514.932),(-14.177,512.975))
    z = s.ground(*g.xy(2.107,.21))
    for i,w in enumerate(g.rectangle(s,.109,4.158,.115,4.337,z-.727,z+2.344,pale)):
        for k in range(4):
            w.box(shed,.06,w.length*k/3,z+1.119,.132,.137,2.529,taupe)
        for h in (.108,2.271):
            w.box(shed,.071,w.length/2,z+h,.137,w.length+.122,.174,taupe)
    c.hip(g,-.212,4.511,-.204,4.696,z+2.333,z+3.681)
    blue = s.basic('Slate post',(.061,.108,.178),.446,.366)
    for x in (.321,3.742):
        a,b = g.xy(x,-.628)
        h = s.ground(a,b)
        shed.stem((a,b,h-.113),(a,b,h+.779),.089,.088,blue,12)
        shed.stem((a,b,h+.779),(a,b,h+.817),.092,.063,blue,12)
        s.solid('Drive post',(a,b,h+.399),(.174,.174,.824))
    s.put(roof,'Court roof and weighted cover')
    s.put(door,'Entrance joinery')
    s.put(shed,'West service house')
    s.eye('SquashGate',-13.317,504.517,(-7.47,510.261,64.439),21.14)


def build(scene):
    s = Site(scene,'CGSQ','VBL10418',205,'Cecil Green Park · Court and coach house',MODULE,
             'VBL10418 & VBL10341, VBST10521 & VBST10426, UBC hardscape 3526, Cecil Green history')
    c = Estate(s)
    court(c)
    coach(c)
    c.finish()
    return s.finish()

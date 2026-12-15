"""Tourmaline West Baseball Stadium, addition to the Rose training centre study.

The surveyed foul territory, bases and mound use their own UBCV polygons.
Seating faces the field from the northeast. Units are Garden metres.
"""
from math import ceil, floor, hypot, sin, pi
import bpy
from mathutils import Vector
import Garden_Materials as gm
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Form, Run, scan_table
from RecreationStudies_Estate import Plan
from RecreationStudies_Lamps import Lamps


MODULE='BaseballParkMall'
VIEWS=('BaseballPark','BaseballDiamond')
SCANS=scan_table('Tourmaline')
for i,tint in enumerate(((.127,.372,.079),(.186,.477,.089),(.158,.417,.084),(.844,.182,.072))):
    SCANS['Tourmaline | Infill '+str(i)]=('Ground/leafy_grass_Diffuse.jpg',list(tint))


# Simplified surveyed rings. 972 and 970 include interior islands.
EDGE=((274.,-1591.17),(264.89,-1653.79),(251.58,-1657.77),(245.43,-1658.89),
      (237.66,-1659.55),(231.04,-1659.44),(223.98,-1658.58),(214.85,-1656.77),
      (206.31,-1654.16),(198.11,-1650.14),(190.43,-1645.63),(183.26,-1639.66),
      (177.21,-1633.45),(172.32,-1627.61),(168.08,-1621.21),(164.65,-1614.49),
      (162.18,-1608.27),(159.73,-1599.64),(158.06,-1590.77),(157.63,-1583.79),
      (157.82,-1577.28),(159.09,-1567.45),(161.44,-1558.25),(163.92,-1552.62),
      (225.98,-1543.67),(268.77,-1543.67),(274.02,-1548.74))
TURF=((165.,-1561.27),(163.01,-1569.41),(162.09,-1579.),(162.22,-1589.92),
      (163.94,-1599.04),(165.77,-1606.14),(168.8,-1613.47),(171.95,-1619.35),
      (176.95,-1626.69),(181.8,-1632.51),(188.54,-1638.59),(193.57,-1642.53),
      (201.07,-1646.89),(210.44,-1650.97),(216.49,-1652.98),(226.09,-1654.96),
      (235.67,-1655.43),(242.58,-1655.03),(250.62,-1653.81),(256.67,-1652.09),
      (260.48,-1650.53),(269.88,-1585.73),(269.9,-1550.59),(266.7,-1547.68),
      (230.35,-1547.71),(166.58,-1557.38))
DIRT=((259.44,-1596.66),(252.28,-1598.8),(247.31,-1599.18),(242.34,-1598.7),
      (235.23,-1596.43),(230.91,-1593.93),(227.09,-1590.74),(223.87,-1586.93),
      (221.35,-1582.64),(219.03,-1575.55),(218.53,-1570.59),(218.89,-1565.63),
      (220.09,-1560.79),(222.1,-1556.23),(256.59,-1556.21),(257.59,-1554.38),
      (259.37,-1553.3),(261.45,-1553.25),(263.28,-1554.24),(264.37,-1556.02),
      (264.42,-1558.1),(263.42,-1559.93),(261.64,-1561.01),(261.67,-1595.54))
INSIDE=((236.11,-1560.04),(234.05,-1561.03),(234.04,-1580.26),(236.1,-1581.64),
        (237.27,-1583.61),(256.51,-1583.61),(257.93,-1581.34),(259.78,-1580.32),
        (259.77,-1561.17),(257.25,-1559.91),(256.65,-1558.12),(236.91,-1558.12))
MOUND=((250.46,-1569.41),(250.15,-1571.21),(248.44,-1572.48),(247.37,-1572.52),
       (246.12,-1571.96),(245.23,-1570.54),(245.14,-1569.72),(245.66,-1568.28),
       (247.2,-1567.26),(249.31,-1567.63))
HOME=(260.59,-1557.17)
FALL=.5**.5


def paint(s):
    # Use the same packed grass scan as the Thunderbird field. Two alternating
    # bands in the outfield, a muted infield and a red aggregate surface.
    image=next((im for im in bpy.data.images if 'leafy_grass' in (im.name+im.filepath)
                and 'diffuse' in (im.name+im.filepath).lower()),None)
    swatches=[]
    for i,rgb in enumerate(((.028,.12,.027),(.052,.183,.039),(.039,.162,.03),(.39,.061,.014))):
        key=s.key('Infill '+str(i))
        m,bs=gm.basic(key,rgb,.881,0.,key)
        if image:
            tex=m.node_tree.nodes.new('ShaderNodeTexImage')
            tex.image=image
            mix=m.node_tree.nodes.new('ShaderNodeMixRGB')
            mix.blend_type='MULTIPLY'
            mix.inputs[0].default_value=1.
            mix.inputs[2].default_value=(*SCANS[key][1],1.)
            m.node_tree.links.new(tex.outputs['Color'],mix.inputs[1])
            m.node_tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
        gm.meters[key]=1.074
        swatches.append(key)
    return swatches


def diamond(s):
    turf,mark=Form(),Form()
    grass=paint(s)
    chalk=s.basic('Warm chalk',(.836,.808,.734),.874)

    def pt(x,y,z=.049):
        return (x,y,s.ground(x,y)+z)

    def paving(rings,keys):
        # Sweep in the rotated mowing direction. Partition at each ring vertex
        # and at stripe edges so the long concave outlines remain continuous.
        lines=[]
        levels=set()
        for ring in rings:
            uv=[(((x-HOME[0])+(y-HOME[1]))*FALL,((y-HOME[1])-(x-HOME[0]))*FALL)
                for x,y in ring]
            levels.update(v for u,v in uv)
            lines.extend(zip(uv,uv[1:]+uv[:1]))
        levels.update(j*1.696 for j in range(ceil(min(levels)/1.696),ceil(max(levels)/1.696)))
        levels=sorted(levels)
        def point(u,v):
            return pt(HOME[0]+(u-v)*FALL,HOME[1]+(u+v)*FALL)
        for a,b in zip(levels,levels[1:]):
            if b-a<.0001:
                continue
            mid=(a+b)/2
            active=[]
            for (x,y),(u,v) in lines:
                if min(y,v)<mid<max(y,v):
                    m=(u-x)/(v-y)
                    active.append((x+(mid-y)*m,x+(a-y)*m,x+(b-y)*m))
            active.sort()
            shade=keys[floor(mid/5.088)%len(keys)]
            for left,right in zip(active[::2],active[1::2]):
                t=max(1,ceil(max(right[1]-left[1],right[2]-left[2])/1.669))
                for i in range(t):
                    coords=[point(left[k]+(right[k]-left[k])*j/t,h)
                            for k,h,j in ((1,a,i),(1,a,i+1),(2,b,i+1),(2,b,i))]
                    faces=[]
                    if right[1]-left[1]>.0001:
                        faces.append((0,1,2))
                    if right[2]-left[2]>.0001:
                        faces.append((0,2,3))
                    if faces:
                        turf.add(coords,faces,shade)
    paving((EDGE,TURF),[grass[3]])
    paving((TURF,DIRT),grass[:2])
    paving((DIRT,INSIDE),[grass[3]])
    paving((INSIDE,MOUND),grass[:2])
    paving((MOUND,),[grass[3]])

    def line(a,b,width=.073,k=chalk):
        w=Run(a,b)
        n=ceil(w.length/1.107)
        for i in range(n+1):
            pair=[pt(*w.p(d,i*w.length/n,0).xy,.078) for d in (width*.5,-width*.5)]
            if i:
                mark.add((prev[0],pair[0],pair[1],prev[1]),[(0,1,2),(2,3,0)],k)
            prev=pair
    x,y=HOME
    line((x-1.668,y),(162.411,y))
    line((x,y-1.668),(x,-1655.074))
    f=Plan(HOME,(x-1.,y+1.))
    for side in (-1,1):
        a=side*.318
        b=side*1.535
        for u in (a,b):
            line(f.xy(u,-.913),f.xy(u,.913),.056)
        for v in (-.913,.913):
            line(f.xy(a,v),f.xy(b,v),.056)
        for u in (side*4.864,side*5.173):
            line(f.xy(u,-4.178),f.xy(u,-2.444),.049)
    mark.add([pt(*f.xy(u,v),.089) for u,v in ((-.218,-.038),(0.,-.257),(.218,-.038),
                                                 (.218,.184),(-.218,.184))],[(0,1,2,3,4)],chalk)
    for u,v in ((x-27.432,y-.184),(x-.184,y-27.432),(x-27.432,y-27.432)):
        mark.box(pt(u,v,.101),(.383,.383,.096),s.white)
    mark.box(pt(247.811,-1569.936,.086),(.173,.612,.024),s.white,f.w.r)
    # Terrain-fitted two-line wordmark. The bird artwork is intentionally absent.
    front=f.edge((-4.229,-7.23),(4.229,-7.23))
    for v,width,label,k in ((.846,4.046,'UBC',chalk),(-.393,5.968,'THUNDERBIRDS',s.gold)):
        start=len(s.letters.v)
        s.sign(front,4.229,v,0.,width,label,k)
        for j in range(start,len(s.letters.v)):
            p=front.r.transposed()@(s.letters.v[j]-front.o)
            q=front.p(-p.z,p.y,0.)
            s.letters.v[j]=Vector(pt(q.x,q.y,.083+.162*p.x))
    s.put(turf,'Diamond and warning track')
    s.put(mark,'Chalk and bases')
    s.stats.update(field_triangles=len(turf.f))


def dugout(s,a,b,width):
    # The longitudinal axes come from VBST10713. The front faces the field.
    w=Run(a,b)
    n=round(w.length/2.529)
    h=max(s.ground(*w.p(-width/2,u,0).xy) for u in (0,w.length/2,w.length))+.054
    mid=w.length/2
    for d,z,thick,height,k in ((-width/2,h-.082,width,.164,s.stone),
                               (-width+.066,h+1.096,.131,2.267,s.blue),
                               (-width/2,h+2.319,width+.269,.152,s.slate),
                               (-width/2,h+2.196,width+.113,.093,s.dark)):
        w.box(s.shell,d,mid,z,thick,w.length,height,k)
    for i in range(n+1):
        u=.046+(w.length-.092)*i/n
        w.box(s.trim,-.05,u,h+1.138,.098,.086,2.317,s.dark)
        w.box(s.trim,-width/2,u,h+2.134,width,.095,.111,s.rail)
        if i in (0,n):
            w.box(s.trim,-width/2,u,h+1.131,width,.083,2.267,s.blue)
            s.solid('Dugout end',w.p(-width/2,u,h+1.131),(width,.094,2.331),w.r)
    for i in range(1,ceil(w.length/.488)):
        w.box(s.trim,-width/2,.488*i,h+2.398,width+.217,.024,.027,s.rail)
    for z in (.407,.891):
        for t in (-.119,.119):
            w.box(s.site,-width+.489+t,mid,h+z,.224,w.length-.651,.073,s.al)
    for u in (.071,mid,w.length-.071):
        w.box(s.site,-width+.49,u,h+.282,.432,.066,.601,s.rail)
    s.solid('Dugout bench',w.p(-width+.332,mid,h+.437),(.793,w.length,1.04),w.r)


def chair(s,f,u,v,z,seats):
    # Bent seat pan and high rounded back in the central bank.
    k=s.rng.choice(s.seat_colours)
    def p(x,y,h):
        return f.p(u+x,v+y,z+h)
    seats.box(p(0,0,.188),(.183,.083,.396),s.rail,f.w.r)
    seats.box(p(0,0,.371),(.309,.393,.046),s.rail,f.w.r)
    rows=[]
    for h,a,d in ((.409,.209,-.208),(.419,.215,.138),(.477,.215,.196),
                  (.731,.214,.228),(.803,.162,.241)):
        rows.extend((p(-a,d,h+.018),p(0,d+.014,h),p(a,d,h+.018)))
    for i in range(4):
        a=3*i
        for j in (a,a+1):
            t=[rows[r] for r in (j,j+1,j+4,j+3)]
            seats.add(t,[(0,1,2,3),(3,2,1,0)],k)
    seats.box(p(0,-.196,.404),(.041,.402,.044),k,f.w.r)
    seats.box(p(0,.243,.807),(.031,.311,.034),k,f.w.r)


def press(s,f,width,z,v):
    c=width*.5
    # Four panes under a shallow cream cap, on the back edge of the cross aisle.
    front=v+1.274
    back=front+2.679
    box=f.rectangle(s,c-3.748,c+3.748,front,back,z-.084,z+2.511,s.pearl,False)
    w=box[0]
    s.window(w,.252,w.length-.252,z+.875,z+1.992,4,d=.095,tone=s.rail)
    for j in range(4):
        u=.252+(w.length-.504)*(j+.5)/4
        w.box(s.trim,.066,u,z+2.225,.129,.931,.209,s.dark)
        for i in range(4):
            w.box(s.trim,.138,u,z+2.161+i*.044,.024,.907,.022,s.rail)
    for w in box:
        w.box(s.trim,.041,w.length/2,z+2.516,.153,w.length+.151,.209,s.white)
        w.box(s.trim,.043,w.length/2,z+.033,.118,w.length+.112,.165,s.rail)
    for w in box[1:]:
        for i in range(1,ceil(w.length/.407)):
            w.box(s.trim,.008,i*.407,z+1.232,.024,.031,2.241,s.al)
    f.box(s.shell,c,front+1.331,z+2.625,7.749,2.929,.078,s.roof)
    f.box(s.site,c,front+1.355,z-.131,7.673,2.746,.221,s.dark)
    s.solid('Elevated press box',f.p(c,front+1.349,z+1.15),(2.796,7.578,2.719),f.w.r)
    for j in range(4):
        x=c-3.572+j*2.377
        for y in (front+.146,back-.146):
            g=s.ground(*f.xy(x,y))
            f.box(s.trim,x,y,(g+z)/2,.129,.123,z-g+.083,s.rail)
            f.box(s.site,x,y,g+.053,.312,.325,.215,s.stone)
            s.solid('Back support',f.p(x,y,(g+z)/2),(.132,.142,z-g+.107),f.w.r)
        for a,b in ((.151,2.512),(2.512,.151)):
            s.beam(f.p(x,front+a,g+.153),f.p(x,front+b,z-.172),.053,.053,s.al)
    s.stats.update(press_box_m=round(z+2.664,3))


def bank(s,a,b,central=False):
    f=Plan(a,b)
    width=f.w.length
    count=10 if central else 6
    rise,pitch=(.353,.917) if central else (.328,.926)
    aisle=1.093 if central else 1.171
    clear=width-2*aisle
    length=pitch*count
    c=width/2
    g=max(s.ground(*f.xy(x,y)) for x in (.0,c,width) for y in (.0,length))+.058
    top=g+count*rise
    steps,seats,frame=Form(),Form(),Form()
    name='Home' if central else 'North' if a[0]<260 else 'East'
    for j in range(count):
        v=(j+.5)*pitch
        z=g+(j+1)*rise
        f.box(steps,c,v,z-.065,width-2*aisle,pitch,.128,s.al)
        f.box(steps,c,v-pitch*.5+.032,z-rise*.5,clear,.066,rise,s.blue if central else s.rail)
        for t in (-.29,-.243,.239,.288):
            f.box(steps,c,v+t,z+.004,clear,.014,.009,s.pearl)
        if central:
            for i in range(16):
                if j<3 and 6<=i<10:
                    continue
                chair(s,f,aisle+(i+.5)*clear/16,v+.127,z,seats)
                s.stats['molded_seats']+=1
            if j<3:
                for sign in (-1,1):
                    f.box(frame,c+sign*.943,v,z+.221,.073,.078,.444,s.rail)
        else:
            # End spots at the top row stay clear of the returning guard.
            span=clear-(.969 if j==count-1 else .0)
            s.stats['bench_spaces']+=26 if j==count-1 else 28
            for side in (-1,1):
                f.box(seats,c,v+.119+side*.093,z+.399,span,.178,.072,s.pearl)
            n=ceil(span/1.594)
            for i in range(n+1):
                u=c+span*(i/n-.5)*.984
                f.box(seats,u,v+.127,z+.188,.066,.219,.393,s.rail)
        # Keep the sides walkable, with continuous contacts under each stair.
        s.solid('Seat row',f.p(c,v+.071,z+.117),(pitch-.085,clear,.697),f.w.r)
    f.box(steps,c,length+.636,top-.069,width,1.271,.142,s.al)
    s.solid('Top walkway',f.p(c,length+.636,top-.069),(1.275,width,.142),f.w.r)
    for edge in (0.,width):
        x=aisle*.5 if edge==0 else width-aisle*.5
        s.strip(f.p(x,0.,g),f.p(x,length,top),aisle,2*count,depth=.129)
        s.guard(f.p(edge,.076,g+.083),f.p(edge,length,top),1.038)
        s.guard(f.p(edge,length,top),f.p(edge,length+1.269,top),1.038)
        for i in range(1,48):
            v=length*i/48
            z=g+rise*v/pitch
            f.box(frame,edge,v,z+.588,.021,.023,.897,s.al)
    if central:
        press(s,f,width,top,length)
        for a0,b0 in ((0.,c-3.73),(c+3.73,width)):
            s.guard(f.p(a0,length+1.244,top),f.p(b0,length+1.244,top))
    else:
        s.guard(f.p(0.,length+1.244,top),f.p(width,length+1.244,top))
    # Open structural framing is especially visible from the east walk.
    n=ceil(width/2.442)
    for i in range(n+1):
        x=.102+(width-.204)*i/n
        s.beam(f.p(x,.1,g+.006),f.p(x,length,top-.118),.136,.148,s.rail,frame)
        for v,z in ((length/2,g+(top-g)*.5),(length+1.157,top)):
            h=s.ground(*f.xy(x,v))
            f.box(frame,x,v,(h+z)*.5,.111,.106,z-h+.067,s.rail)
            f.box(frame,x,v,h+.064,.281,.282,.199,s.stone)
            if v>length:
                s.beam(f.p(x,v,h+.138),f.p(x,length*.451,g+.43*(top-g)),.056,.061,s.dark,frame)
        if i:
            a0=x-(width-.204)/n
            b0=x
            v=length+1.157
            s.beam(f.p(a0,v,g+.07),f.p(b0,v,top-.146),.051,.047,s.rail,frame)
            s.beam(f.p(b0,v,g+.07),f.p(a0,v,top-.146),.051,.047,s.rail,frame)
    s.solid('Bleacher frame',f.p(c,length*.684,g+(top-g)*.324),
            (length*.838,width-.211,(top-g)*.732),f.w.r)
    s.put(steps,name+' bank risers')
    s.put(seats,name+' seating')
    s.put(frame,name+' framing')
    return f,top,length


def fence(s):
    supports=Form()
    for i in range(1,23):
        a,b=EDGE[i],EDGE[i+1]
        w=Run(a,b)
        n=ceil(w.length/1.326)
        for j in range(n):
            u=(j+.5)*w.length/n
            g=s.ground(*w.p(0,u,0).xy)
            w.box(supports,0.,u,g+1.07,.136,w.length/n+.004,2.268,s.blue)
            w.box(supports,0.,u,g+2.176,.172,w.length/n+.005,.072,s.gold)
            w.box(supports,-.091,u-w.length/n/2,g+1.047,.057,.031,2.229,s.dark)
        s.solid('Padded wall',w.p(.0,w.length/2,g+1.011),(.173,w.length+.086,2.472),w.r)
    for x,y in ((162.239,-1557.17),(260.59,-1655.18)):
        h=s.ground(x,y)
        supports.stem((x,y,h-.216),(x,y,h+8.162),.086,.056,s.gold,10)
    # Openings opposite each shelter connect the player benches to the track.
    for a,b in ((EDGE[0],EDGE[1]),(EDGE[23],EDGE[24]),
                (EDGE[24],(229.575,-1543.67)),((249.104,-1543.67),EDGE[25]),
                (EDGE[25],EDGE[26]),(EDGE[26],(274.012,-1567.19))):
        w=Run(a,b)
        n=ceil(w.length/2.466)
        for j in range(n+1):
            u=w.length*j/n
            g=s.ground(*w.p(0,u,0).xy)
            w.box(supports,0,u,g+1.104,.069,.067,2.349,s.dark)
            if j==0:
                continue
            t=u-w.length/n/2
            if 248<a[0]<275 and a[1]>-1550:
                w.box(supports,0,t,g+.541,.119,w.length/n,1.191,s.blue)
            for z in (.143,1.182,2.217):
                w.box(supports,0,t,g+z,.035,w.length/n,.039,s.dark)
            for k in range(1,12):
                w.box(supports,.005,u-k*w.length/n/12,g+1.119,.009,.009,2.191,s.dark)
        s.solid('Foul fence',w.p(0,w.length/2,g+1.076),(.109,w.length,2.343),w.r)
    s.put(supports,'Padded perimeter and foul lines')


def lights(s,lamp):
    # Silver tapered poles with rectangular light boxes. Only their front
    # lenses emit, preserving the existing scene illumination settings.
    for x,y in ((156.785,-1575.384),(164.563,-1619.253),(200.884,-1652.911),
                (245.491,-1660.62),(282.955,-1606.824),(216.274,-1540.584),
                (287.982,-1549.39),(258.462,-1529.992)):
        h=s.ground(x,y)
        top=h+23.267
        s.lights.stem((x,y,h-.127),(x,y,h+.694),.417,.386,s.stone,12)
        s.lights.stem((x,y,h+.491),(x,y,top+.422),.234,.123,s.al,12)
        s.solid('Lighting pole',(x,y,h+1.912),(.57,.57,4.13))
        u,v=225.548-x,-1589.914-y
        t=hypot(u,v)
        q=Run((x+2*v/t,y-2*u/t),(x-2*v/t,y+2*u/t))
        for i in range(3):
            z=top-.938+i*.693
            q.box(s.lights,.12,2.,z,.124,3.614,.126,s.rail)
            for j in range(5):
                a=.594+j*.703
                s.lights.stem(q.p(.147,a,z),q.p(.438,a,z),.154,.301,s.al,10)
                s.lights.stem(q.p(.428,a,z),q.p(.453,a,z),.266,.257,lamp.lens,10)
                s.stats['additional_lenses']+=1


def approaches(s):
    # 473 continues from the Rose training centre junction at x304.1 to
    # behind the seating, then south along the eastern bank to the dugout.
    # Stop at the walkway edges to keep the central path and lawns intact.
    for x0,x1,y0,y1,n,m in ((285.944,302.847,-1538.768,-1534.414,9,3),
                              (280.503,284.701,-1569.316,-1548.081,3,11),
                              (277.801,302.818,-1595.082,-1593.182,13,1),
                              (248.377,267.749,-1535.469,-1530.867,11,3),
                              (231.057,248.377,-1539.754,-1537.077,9,2)):
        for i in range(n):
            for j in range(m):
                points=[]
                for a,b in ((.005,.005),(.995,.005),(.995,.995),(.005,.995)):
                    x=x0+(x1-x0)*(i+a)/n
                    y=y0+(y1-y0)*(j+b)/m
                    points.append((x,y,s.ground(x,y)+.031))
                s.site.add(points,[(0,1,2),(2,3,0)],s.rng.choice((s.stone,s.tread,s.tread)))
    # High black backstop supports and the sagged top cable. Use fine,
    # sparse threads in front of seating to limit occlusion from the walk.
    poly=((227.534,-1543.61),(249.834,-1543.61),(268.754,-1543.61),
          (273.97,-1548.768),(273.97,-1568.209),(273.97,-1591.149))
    net=Form()
    for i,(x,y) in enumerate(poly):
        h=s.ground(x,y)
        top=h+(11.911 if i in (0,5) else 14.776)
        if i not in (2,3):
            net.stem((x,y,h-.186),(x,y,top+.053),.112,.089,s.dark,10)
        if i:
            a,b,z=prev
            n=ceil(hypot(a-x,b-y)/.455)
            m=ceil((top-h-2.171)/.449)
            for j in range(n+1):
                t=j/n
                def at(k):
                    return (a+(x-a)*t,b+(y-b)*t,h+2.171+(z+(top-z)*t-h-2.171-.133*sin(pi*t))*k/m)
                if j:
                    net.stem(last,at(m),.014,.014,s.dark,6)
                last=at(m)
                p,q=at(0),at(m)
                net.add([p,q,(q[0]+.005,q[1]+.005,q[2]),(p[0]+.005,p[1]+.005,p[2])],
                        [(0,1,2,3),(3,2,1,0)],s.dark)
            for j in range(1,m):
                hh=h+2.171
                p=(a,b,hh+(z-hh)*j/m)
                q=(x,y,hh+(top-hh)*j/m)
                net.add([p,q,(x,y,q[2]+.004),(a,b,p[2]+.004)],[(0,1,2,3),(3,2,1,0)],s.dark)
        prev=(x,y,top)
    s.put(net,'Backstop cables and fine infill')


def build(scene):
    s=Addition(scene,'Tourmaline','VBL10237',575,'Thunderbird · Tourmaline West Baseball Stadium',MODULE,
               'UBCV hardscape 970, 972, 974 and 3546. Fields 3658, 3668. UBC sports and 2018 opening views',
               (258.248,-1561.583,90.544))
    s.gold=s.basic('Yellow cap',(.753,.426,.019),.554,.103)
    s.slate=s.basic('Dugout flashing',(.042,.128,.286),.422,.337)
    s.seat_colours=[s.basic('Seat blue '+str(i),(.013*t,.087*t,.394*t),.457,.058)
                    for i,t in enumerate((.857,1.,1.103))]
    s.stats.update(molded_seats=0,bench_spaces=0,dugouts=2,light_banks=8)
    lamp=Lamps(s)
    diamond(s)
    fence(s)
    approaches(s)
    dugout(s,(230.728,-1541.985),(248.267,-1541.856),1.938)
    dugout(s,(275.617,-1569.384),(275.756,-1591.159),1.976)
    bank(s,(252.584,-1542.617),(267.769,-1542.772))
    bank(s,(274.848,-1549.373),(274.597,-1565.498))
    f,h,v=bank(s,(267.824,-1542.034),(274.423,-1548.606),True)
    lights(s,lamp)
    s.eye('BaseballPark',239.637,-1578.274,(272.189,-1543.626,92.667),29.413)
    s.eye('BaseballDiamond',*f.xy(f.w.length/2,v+.531),(224.072,-1596.502,86.477),19.628,z=h)
    return s.finish()


"""Kenny. Grade-following brick approach, rail returns and lower ramp links."""
from math import ceil
from mathutils import Vector
import bpy
import Garden_Materials as gm
from WestStudies_Farm import Edge, SCANS, span, letters
from WestStudies_Horticulture import paved_curve
from WestStudies_GeographyWalk import guide, drain, opal


VIEWS = ('KennyGate','KennyDeck')


def ramprail(k,a,b,red):
    w = span(a,b)
    n = ceil(w.span/1.444)
    up = Vector((0,0,1))
    for i in range(n+1):
        q = k.point(w.p(0,i*w.span/n,0).xy)
        k.solid.stem(q-up*.087,q+up*.919,.032,.032,red,9)
        k.fittings.stem(q,q+up*.041,.077,.077,k.lib[9],9)
        k.stats['posts'] += 1
        if i:
            for h in (.517,.921):
                k.fittings.stem(prev+up*h,q+up*h,.029,.029,red,9)
        if i==0 or i==n:
            tip = q+up*.921-(1 if i else -1)*Vector((*w.axis,0))*.187
            k.fittings.stem(tip,q+up*.921,.029,.029,red,9)
            k.fittings.stem(tip,tip-up*.209,.029,.029,red,9)
        prev = q


def north_link(k,red):
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.lib
    # The south edge of Spruce House is a two-level seam. The bare
    # survey terrain samples across it, while DP25042 and survey 8613LD
    # show a 90.82 m upper landing and a lower court around 86.5 m.
    y0,y1 = -347.247,-346.681
    x0,x1 = -235.426,-225.848
    upper = 90.8525
    # The existing Kenny gallery ends at y=-347.242. Tie its upper
    # surface to the level pavement without a duplicate deck below it.
    verts = [(x,y,h+dz) for dz in (-.274,0) for x,y,h in
             [(x0,y0,upper),(x1,y0,upper),(x1,y1,90.809),(x0,y1,90.809)]]
    k.solid.add(verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],cast)
    k.strip.box((-230.638,-347.181,90.858),(9.528,.067,.014),al)
    # Cast abutment, located immediately south of the two-grade join.
    k.solid.box((-230.618,-346.924,88.361),(9.635,.189,4.324),cast)
    for i in range(10):
        x = -235.379+i*1.057
        k.strip.box((x,-347.022,88.519),(.028,.021,3.994),grey)
        for j in range(4):
            k.fittings.stem((x+.071,-347.029,86.931+j*.916),
                            (x+.071,-347.041,86.931+j*.916),.022,.022,mullion,7)
    # Keep the underside of the upper connection tied to the actual
    # concrete grades on both sides. The existing deck retains its rails.
    for x in (-235.269,-226.021):
        for y in (-347.654,-351.031):
            z = k.z((x,y))
            k.solid.box((x,y,(z+90.511)/2),(.283,.759,max(.059,90.715-z)),cast)
            k.strip.box((x,y,z+.089),(.365,.931,.207),pale[1])
    for x in (-235.226,-226.078):
        k.strip.box((x,-349.801,90.443),(.289,5.499,.206),cast)
    # A200 shows an enclosed projection east of the sheltered ground
    # approach. Use the inset edge of GIS hardscape 692 for the contact.
    k.solid.box((-229.088,-359.763,87.733),(6.539,11.899,5.579),cast)
    west = span((-232.358,-353.814),(-232.359,-365.713))
    north = span((-225.818,-353.814),(-232.358,-353.814))
    for w,lo,hi,n in ((west,.287,8.119,6),(north,.251,6.284,5)):
        for j in range(n):
            a,b = lo+(hi-lo)*j/n,lo+(hi-lo)*(j+1)/n
            w.box(k.strip,.039,(a+b)/2,88.297,.067,b-a-.013,2.164,grey)
            w.sheet(k.glass,.077,a+.057,b-.057,87.314,89.293,blue[(j+3)%6])
            w.box(k.fittings,.092,a,88.303,.087,.068,2.163,al)
            w.box(k.fittings,.114,(a+b)/2,89.007,.123,b-a,.058,al)
            w.box(k.fittings,.098,(a+b)/2,87.213,.213,b-a-.011,.117,pale[1])
            w.box(k.strip,.043,a,90.021,.084,.028,1.017,grey)
    # The upper vestibule is reached from the bridge. The original lower
    # threshold stays behind the return. Give its west side a new entrance.
    upperwall = span((-225.827,-365.782),(-235.459,-365.774))
    for w,u,z,n in [(upperwall,4.933,upper,2),(west,10.073,k.z((-232.961,-363.889))+.036,1)]:
        W = .982*n
        w.box(k.fittings,.118,u,z+1.362,.219,W+.219,2.736,mullion)
        for j in range(n):
            v = u+(j-(n-1)*.5)*.982
            w.box(k.strip,.256,v,z+1.171,.093,.951,2.341,red)
            w.sheet(k.glass,.307,v-.378,v+.378,z+.32,z+2.187,blue[5])
            w.box(k.fittings,.373,v+(.364 if not j else -.364),z+1.021,.146,.065,.391,al)
        w.sheet(k.glass,.232,u-W/2,u+W/2,z+2.394,z+2.626,blue[3])
        w.box(k.fittings,.28,u,z+.013,.562,W+.147,.041,al)
        w.box(k.strip,.324,u,z+2.839,.742,W+.498,.123,cast)
        w.box(k.glass,.561,u,z+2.767,.144,W-.162,.042,opal())
    upperwall.box(k.strip,.138,4.933,94.023,.204,2.794,.414,navy)
    letters(k.fittings,k.col,upperwall,'Douglas T. Kenny',.249,4.933,94.026,2.427,letter)
    # Upper finish remains independent of the terrain sampler below.
    for j in range(17):
        y = -365.664+(j+.5)*18.422/17
        for i in range(4):
            x = -230.761+(i-1.5)*.767
            k.base.box((x,y,upper+.007),(.754,1.069,.019),pave if i in (1,2) else pale[1])
            k.stats['paving'] += 1
    k.tile((-233.296,-364.261),(-233.296,-353.695),1.554,11,2)
    k.tile((-237.778,-361.118),(-234.086,-361.116),1.674,3,2)
    k.tile((-234.842,-353.649),(-234.842,-347.161),1.677,7,2)
    k.tile((-230.196,-353.661),(-230.196,-347.161),7.577,7,8)
    for y in (-362.718,-359.893,-355.736,-352.622,-348.466):
        k.fittings.box((-233.518,y,90.479),(1.171,.188,.067),al)
        k.glass.box((-233.518,y,90.437),(1.086,.149,.023),opal())
    # DP25042 A100 frames 4, 5, 6 show the western sheltered lobby.
    # Keep the v041 1271 threshold and the turn into the lower passage.
    wc = span((-235.457,-354.637),(-235.457,-359.914))
    centre = 2.316
    z0 = k.z((-235.926,-356.953))
    # Close the former HRDEM gap below the retained threshold. Keep
    # the pedestrian contact on the rebuilt lower court throughout.
    wc.box(k.strip,.149,centre,z0+.119,.326,1.131,.403,cast)
    wc.box(k.fittings,.184,centre,z0+.216,.031,.943,.363,red)
    wc.box(k.fittings,.206,centre,z0+.097,.036,.902,.133,al)
    k.solid.box((-234.954,-355.096,88.451),(.989,.929,4.101),mullion)
    k.solid.box((-234.954,-359.256,88.451),(.989,1.309,4.101),mullion)
    # Each side of door 1271 has two or three full-height lights in
    # dark red-brown frames. Offset the sill, kickplate and transom.
    for a,b,count in [(.024,centre-.558,2),(centre+.558,5.249,3)]:
        for j in range(count):
            u,v = a+(b-a)*j/count,a+(b-a)*(j+1)/count
            wc.box(k.strip,.037,(u+v)/2,88.317,.087,v-u-.011,3.651,mullion)
            wc.sheet(k.glass,.093,u+.027,v-.027,z0+.186,89.539,blue[(j+3)%6])
            wc.sheet(k.glass,.094,u+.027,v-.027,89.606,90.042,blue[4])
            for t in (u,v):
                wc.box(k.strip,.123,t,88.292,.087,.042,3.553,red)
            for z in (z0+.151,89.573,90.067):
                wc.box(k.fittings,.128,(u+v)/2,z,.105,v-u-.009,.049,red)
    wc.sheet(k.glass,.138,centre-.534,centre+.534,89.687,90.052,blue[5])
    for a in (centre-.538,centre+.538):
        wc.box(k.strip,.145,a,89.791,.089,.058,.589,red)
    # Round exposed cast pier at the northwest corner of the lower
    # vestibule, entirely outside the east-west door axis.
    x,y = -235.481,-354.444
    g = k.z((x,y))
    k.solid.stem((x,y,g-.091),(x,y,90.391),.244,.244,cast,22)
    for h in (g+.086,87.424,88.638,89.874):
        k.fittings.stem((x,y,h),(x,y,h+.011),.248,.248,gravel,22)
    k.strip.box((-235.354,-355.389,90.294),(.291,16.682,.411),cast)
    for j in range(6):
        y = -347.176-j*3.296
        k.fittings.box((-235.505,y,90.287),(.018,.027,.389),gravel)
    k.strip.box((-235.538,-351.873,90.372),(.083,1.23,.392),navy)
    namewall = span((-235.578,-351.253),(-235.578,-352.493))
    letters(k.fittings,k.col,namewall,'Kenny',.017,.618,90.377,.929,letter)
    # Recessed circular apertures at the open western corner.
    for x,y in [(-234.743,-353.945),(-234.655,-349.827),(-234.969,-361.579)]:
        k.fittings.stem((x,y,90.466),(x,y,90.529),.136,.141,mullion,16)
        k.glass.stem((x,y,90.455),(x,y,90.468),.103,.103,opal(),16)
    drain(k,(-234.037,-362.93),(-232.549,-362.93))
    drain(k,(-234.351,-347.422),(-226.692,-347.422))
    k.stats['north_link'] = dict(upper_landing=upper,lower_door=[-232.358,-363.887],
                                 upper_door=[-230.76,-365.778],route=6722)


def build(scene):
    k = Edge(scene,'KennyPortals','Kenny links',
             'UBC VBL10131, 6729, 6730, 6731, 6732. Ramps 1125, 1126 and 1132. Existing conditions.',
             ['VBL10131'])
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.lib
    red,pink = 'Kenny | Red enamel','Kenny | Brick strip'
    for key,c in [(red,(.269,.059,.059)),(pink,(.353,.211,.157))]:
        if not bpy.data.materials.get(key):
            gm.basic(key,c,.469,.096,key)
        gm.materials[key],gm.meters[key] = bpy.data.materials[key],1.
    # 6729 intersects the northern projection of the GIS shell by 0.61 m.
    # Keep its west alignment and fan to the open, northern side of door 110.
    paved_curve(k,[(-257.203,-362.996),(-249.814,-362.955),
                   (-246.371,-361.136),(-237.795,-361.073)],1.731,2,False)
    k.tile((-237.804,-360.184),(-237.804,-357.842),1.749,3,2)
    k.tile((-244.698,-356.965),(-235.931,-356.951),1.747,8,2)
    # Banded landing at the west end of the raised northern gallery.
    for j in range(12):
        x = -244.807+j*.558
        for i in range(11):
            y = -359.788+i*.159
            z = k.z((x,y))
            k.strip.box((x,y,z+.007),(.549,.149,.061),pink)
    for a,b in [((-256.734,-362.023),(-250.045,-362.006)),
                ((-256.728,-363.962),(-249.696,-363.936)),
                ((-249.672,-363.926),(-246.071,-362.039)),
                ((-246.311,-360.218),(-239.968,-360.179))]:
        ramprail(k,a,b,red)
    drain(k,(-249.08,-363.607),(-249.906,-362.131))
    drain(k,(-239.116,-357.735),(-239.113,-356.186))
    # Southern ramps at opposite ends of two separate planted islands.
    paved_curve(k,[(-219.931,-438.49),(-212.261,-423.741),(-210.314,-421.356),
                   (-207.874,-419.269),(-206.178,-418.531),(-203.587,-417.562),
                   (-200.969,-417.384),(-197.676,-417.719),(-195.03,-418.916)],1.717)
    paved_curve(k,[(-233.081,-438.75),(-236.229,-432.631),(-237.761,-430.612),
                   (-239.642,-429.556),(-241.916,-429.131),(-244.089,-429.466),
                   (-245.94,-430.52),(-248.761,-434.249),(-253.401,-446.062),
                   (-254.912,-452.633),(-255.047,-457.731),(-257.74,-464.579)],1.694)
    for x,X,y,Y,n in [(-241.784,-231.215,-428.072,-427.152,43),
                      (-222.795,-217.741,-425.621,-416.16,71),
                      (-217.653,-211.322,-420.632,-416.156,59),
                      (-250.441,-246.227,-366.771,-364.826,33)]:
        for j in range(n):
            k.tuft((k.r.uniform(x,X),k.r.uniform(y,Y)),k.r.uniform(.223,.433),
                   k.r.uniform(.299,.629))
    for q in [(-235.414,-431.755),(-246.67,-429.489),(-208.038,-417.872),(-245.142,-357.975)]:
        guide(k,q,.872)
    north_link(k,red)
    k.col['terrain_note'] = 'Route 6722 elevated. DP25042 A100 and 8613LD topo sheet 1. Two levels.'
    return k.publish([(VIEWS[0],-252.197,-362.989,(-244.652,-361.689,87.785),22.717),
                      (VIEWS[1],-230.761,-345.781,(-230.769,-365.572,92.436),25.861)])

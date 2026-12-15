"""CIRS east planted edge and paired exit landings. Keep the west arcade."""
from math import pi, sin, cos, ceil
from WestStudies_Farm import Edge, span, SCANS


VIEWS = ('CIRSGarden','CIRSStorefront')


def build(scene):
    k = Edge(scene,'CIRSGardenMall','CIRS east garden',
             'VBL10162. East doors 132 and 250. Landscape units 1872, 1888, 1916, 1928, 1948.',
             ['VBL10162'])
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.lib
    # The east door axes meet separate aprons at opposite ends of the
    # green roof. Keep the ground open toward Sustainability Street.
    for y,width in ((-529.633,1.902),(-546.538,2.043)):
        k.tile((-221.696,y),(-216.686,y),width,5,2)
        for s in (-1,1):
            p = None
            for j in range(5):
                x = -220.837+j*.969
                a = k.point((x,y+s*(width/2+.092)))
                b = a.copy()
                b.z += .842
                k.fittings.stem(a,b,.021,.021,al,7)
                if p is not None:
                    k.fittings.stem(p,b,.029,.029,mullion,8)
                p = b
        for j in range(16):
            v = y+(j-7.5)*.101
            x = -217.391
            z = k.z((x,v))
            k.fittings.box((x,v,z+.037),(.171,.079,.021),mullion)
        t = k.z((-221.941,y))
        k.strip.box((-221.558,y,t+2.852),(1.511,width+.423,.146),wood)
        k.fittings.box((-220.774,y,t+2.874),(.069,width+.427,.209),al)
        k.glass.box((-221.145,y,t+2.748),(.079,width-.217,.044),letter)
    # Softscape 1916 follows the bow of the east auditorium. Leave a
    # narrow strip of river gravel against the wall and two smaller
    # planting pockets on either side of the doors.
    for j in range(89):
        v = j/88
        y = -545.158+v*14.279
        x = -220.74+.415*sin(pi*v)
        for i in range(3):
            X,Y = x+.184*i+k.r.uniform(-.073,.073),y+k.r.uniform(-.053,.053)
            z = k.z((X,Y))
            k.base.stem((X,Y,z-.031),(X,Y,z+.052),.091,k.r.uniform(.048,.082),
                        k.r.choice((gravel,grey,pale[1],cast)),6)
    for x,X,y,Y,n in [(-219.559,-217.213,-544.842,-531.216,158),
                       (-220.673,-217.153,-551.431,-547.893,44),
                       (-220.623,-217.088,-528.197,-524.691,52),
                       (-251.743,-243.138,-517.285,-514.621,52),
                       (-226.884,-221.318,-561.493,-558.956,46)]:
        for i in range(n):
            q = k.r.uniform(x,X),k.r.uniform(y,Y)
            k.tuft(q,k.r.uniform(.189,.407),k.r.uniform(.211,.554))
    # Low concrete border and timber lip on the north garden.
    k.bench((-245.571,-513.968),(-243.461,-513.999))
    for y in (-544.45,-538.008,-531.631):
        z = k.z((-217.226,y))
        k.fittings.stem((-217.226,y,z-.099),(-217.226,y,z+.557),.049,.048,mullion,9)
        k.glass.stem((-217.226,y,z+.556),(-217.226,y,z+.613),.078,.078,letter,9)
        k.fittings.stem((-217.226,y,z+.61),(-217.226,y,z+.663),.085,.084,mullion,9)
    return k.publish([(VIEWS[0],-213.861,-536.017,(-220.872,-536.451,89.788),21.428),
                      (VIEWS[1],-217.015,-546.527,(-222.227,-546.585,87.711),19.773)])

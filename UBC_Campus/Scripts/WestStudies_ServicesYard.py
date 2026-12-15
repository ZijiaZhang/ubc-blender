"""USB West Mall approaches, low lights and Building Operations shed yard."""
from math import pi, sin, cos
from WestStudies_Farm import Edge, span, SCANS
from WestStudies_Services import USB, BOSS


VIEWS = ('ServicesYard','ServicesLane')


def build(scene):
    k = Edge(scene,'ServicesYardMall','Services yard',
             'VBL10150 and VBL10207. West Mall 2018. North and south entries, route 7577.',
             ['VBL10150','VBL10207'])
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.lib
    for a,b,n,width in [((-307.874,-547.302),(-292.599,-547.282),12,2.496),
                        ((-307.916,-621.508),(-299.46,-621.615),7,2.358),
                        ((-299.339,-621.617),(-291.764,-621.494),6,2.358),
                        ((-315.424,-669.287),(-337.046,-669.248),16,1.886)]:
        k.tile(a,b,width,n,2)
    # Basement lights under the brick sill, continuous metal guard and a
    # return at each end of the paved recess. Follow the West Mall grade.
    for i,n in ((1,5),(17,6),(21,10)):
        w = span(USB[i],USB[i+1])
        for j in range(n):
            a,b = (j+.169)*w.span/n,(j+.834)*w.span/n
            z = k.z(w.p(.544,.5*(a+b),0).xy)
            h = min(z+.712,83.636)
            if h-z<.231:
                continue
            w.box(k.strip,.226,(a+b)*.5,.5*(z+h),.169,b-a+.151,h-z+.112,grey)
            for t in range(3):
                u,v = a+t*(b-a)/3,a+(t+1)*(b-a)/3
                w.sheet(k.glass,.318,u+.041,v-.041,z+.049,h-.022,blue[5])
                w.box(k.fittings,.341,u,(h+z)*.5,.079,.043,h-z,al)
            w.box(k.strip,.318,(a+b)/2,h+.036,.379,b-a+.295,.124,cast)
        m = round(w.span/1.85)
        previous = None
        for j in range(m+1):
            u = .277+j*(w.span-.554)/m
            z = k.z(w.p(1.033,u,0).xy)
            x = w.p(1.033,u,z)
            k.solid.stem(w.p(1.033,u,z-.111),w.p(1.033,u,z+1.058),.031,.031,mullion,8)
            k.stats['posts'] += 1
            if previous is not None:
                for dz in (.183,.577,1.057):
                    k.fittings.stem(w.p(1.033,previous[0],previous[1]+dz),w.p(1.033,u,z+dz),
                                    .022,.022,mullion,7)
                for v in (.19,.38,.57,.76):
                    p = x.lerp(w.p(1.033,*previous),v)
                    k.fittings.stem(p+(w.p(0,0,.176)-w.p(0,0,0)),
                                    p+(w.p(0,0,1.058)-w.p(0,0,0)),.011,.011,al,6)
            else:
                k.fittings.stem(w.p(.425,u,z+1.057),w.p(1.033,u,z+1.057),.022,.022,mullion,7)
            previous = u,z
        k.fittings.stem(w.p(.425,u,z+1.057),w.p(1.033,u,z+1.057),.022,.022,mullion,7)
    # Keep both principal door axes open and leave the long central grass.
    for a,b,n in [((-296.225,-625.451),(-294.888,-665.491),117),
                  ((-299.709,-625.495),(-308.022,-626.181),34),
                  ((-300.326,-551.335),(-298.204,-550.171),16),
                  ((-342.428,-666.633),(-323.372,-667.016),61)]:
        w = span(a,b)
        for j in range(n):
            k.tuft(w.p(k.r.uniform(-.456,.49),k.r.uniform(0,w.span),0).xy,
                   k.r.uniform(.211,.414),k.r.uniform(.236,.579))
    # Shed door 334 and the four large loading doors. Exterior kick blocks,
    # wheel stops, steel reveals and the cast apron are separate from v045.
    w = span(BOSS[10],BOSS[11])
    for j in range(5):
        u = .091+j*(w.span-.182)/4
        t = k.z(w.p(.297,u,0).xy)
        w.box(k.strip,.222,u,(t+87.021)*.5,.373,.274,87.021-t,pale[1])
        w.box(k.fittings,.443,u,t+.239,.071,.316,.557,grey)
    for j in range(4):
        u = 2.614+j*5.213
        t = k.z(w.p(2.184,u,0).xy)
        w.box(k.solid,2.184,u,t+.035,.184,1.97,.144,cast)
        for d in (-.732,.732):
            w.box(k.fittings,2.184,u+d,t+.112,.184,.152,.013,frit[1])
    k.tile((-335.789,-485.14),(-344.531,-492.524),1.824,8,2)
    return k.publish([(VIEWS[0],-288.63,-536.898,(-298.492,-531.284,84.601),24.032),
                      (VIEWS[1],-318.042,-491.467,(-308.855,-481.574,84.115),21.638)])

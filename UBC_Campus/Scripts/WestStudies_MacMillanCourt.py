"""Additional public links west and southeast of MacMillan Walk."""
from math import ceil, cos, sin, pi
from WestStudies_Farm import Edge, SCANS, span


VIEWS = ('MacMillanSouthCourt','MacMillanGarden')


def build(scene):
    k = Edge(scene,'MacMillanCourtMall','MacMillan Walk gardens',
             'UBC routes 237, 241, 245, 1398, 2063, 2701 and beds 1504, 1516, 1519',
             ['VBL10060'])
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.lib
    # Gap from the end of the long south apron to the angled fork.
    k.tile((-167.743,-761.986),(-171.429,-761.776),2.412,4,2)
    k.tile((-171.459,-761.721),(-187.342,-745.819),2.673,18,3)
    k.tile((-171.393,-761.823),(-165.652,-767.226),2.244,6,2)
    k.tile((-113.212,-762.242),(-108.651,-762.196),2.457,4,2)
    k.tile((-108.461,-762.127),(-105.059,-759.831),2.199,4,2)
    k.tile((-104.949,-759.777),(-104.889,-747.704),2.628,10,2)
    # Follow each half of the planting triangle. Keep the existing glass
    # doors and stairs entirely in the earlier studies.
    for a,b,n in [((-183.679,-747.913),(-171.652,-759.514),91),
                  ((-186.013,-748.947),(-169.196,-765.127),109),
                  ((-168.994,-759.921),(-168.928,-749.644),54),
                  ((-183.266,-746.312),(-172.063,-746.416),62),
                  ((-167.817,-759.598),(-163.305,-759.638),19)]:
        w = span(a,b)
        v = 1 if n!=109 else -1
        steps = ceil(w.span/1.507)
        for j in range(steps):
            x = (j+.5)*w.span/steps
            t = k.z(w.p(.221*v,x,0).xy)
            w.box(k.strip,.261*v,x,t-.029,.132,w.span/steps-.012,.243,cast)
            w.box(k.fittings,.261*v,x,t+.099,.166,w.span/steps-.015,.039,pale[2])
        for j in range(n):
            q = w.p(-v*k.r.uniform(.172,1.186),k.r.uniform(.134,w.span-.134),0).xy
            k.tuft(q,k.r.uniform(.168,.371),k.r.uniform(.193,.572))
    k.bench((-176.876,-753.392),(-175.368,-754.893),True)
    # Flush linear gullies at the bends outside the older paving extents.
    for a,b in [((-109.863,-760.91),(-109.883,-763.344)),
                ((-167.971,-760.96),(-168.057,-762.996)),
                ((-105.989,-749.921),(-103.807,-749.905))]:
        w = span(a,b)
        for j in range(27):
            u = (j+.5)*w.span/27
            t = k.z(w.p(0,u,0).xy)
            w.box(k.fittings,0,u,t+.032,.163,w.span/27-.015,.017,mullion)
            for d in (-.082,.082):
                w.box(k.fittings,d,u,t+.038,.015,w.span/27,.018,al)
    return k.publish([(VIEWS[0],-109.667,-762.197,(-118.63,-758.388,97.361),21.571),
                      (VIEWS[1],-180.744,-752.406,(-174.233,-745.91,96.262),21.428)])

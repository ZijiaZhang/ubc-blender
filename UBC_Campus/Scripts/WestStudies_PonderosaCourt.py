"""Ponderosa Annex B/C. Surveyed switchback and north walk, exterior only."""
from math import ceil
from mathutils import Vector
from WestStudies_Farm import Edge, span, SCANS


VIEWS = ('PonderosaStairs','PonderosaLane')


def guard(k,a,b,offset=0,top=.883,step=1.336,base=True,solid=False,fill=False):
    w = span(a,b)
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.lib
    n = max(1,ceil(w.span/step))
    up = Vector((0,0,1))
    prev = None
    for i in range(n+1):
        p = k.point(w.p(offset,i*w.span/n,0).xy)
        f = k.solid if solid else k.fittings
        f.stem(p-up*.077,p+up*top,.031,.031,al,9)
        k.fittings.stem(p,p+up*.035,.075,.075,mullion,8)
        k.stats['posts'] += 1
        if prev is not None:
            for t in (top,top*.61):
                k.fittings.stem(prev+up*t,p+up*t,.025,.025,al,9)
            if base:
                u = (i-.5)*w.span/n
                w.box(k.strip,offset,u,(p.z+prev.z)/2+.027,.137,w.span/n-.018,.197,cast)
            if fill:
                for j in range(1,11):
                    x = prev.lerp(p,j/11)
                    k.fittings.stem(x+up*.113,x+up*top,.012,.012,al,6)
        prev = p


def build(scene):
    k = Edge(scene,'PonderosaCourtMall','Ponderosa switchback',
             'UBC Annexes B and C. Route 417, approaches 6823 and 6824. UBC Studios August 2021.',
             ['VBL10343','VBL10344'])
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.lib
    # Survey centreline of the folded ramp. The returns stay open to
    # approach 6823, with a short unrailed connection to the existing deck.
    for a,b,n,width in [((-294.96,-133.62),(-294.99,-137.092),4,1.571),
                        ((-294.23,-137.891),(-304.578,-137.927),8,1.677),
                        ((-305.412,-137.082),(-305.486,-141.175),3,1.651),
                        ((-304.639,-140.429),(-293.074,-140.556),9,1.313),
                        ((-292.22,-133.651),(-292.24,-141.142),7,1.549)]:
        k.tile(a,b,width,n,2)
    for a,b in [((-295.844,-136.967),(-305.97,-137.056)),
                ((-306.298,-137.116),(-306.309,-141.072)),
                ((-304.445,-139.013),(-294.138,-139.085)),
                ((-295.826,-133.835),(-295.848,-136.913))]:
        guard(k,a,b,solid=True)
    # A short flight parallel to the ramp. Its treads follow the existing
    # terrain slope independently of either building's first-floor datum.
    x,y = -292.23,-135.014
    h0,h1 = k.z((x,y)),k.z((x,y-4.076))
    if abs(h1-h0)>.193:
        n = max(3,round(abs(h0-h1)/.149))
        for j in range(n):
            v = y-4.076*(j+.5)/n
            t = max(k.z((x,v))+.031,h0+(h1-h0)*(j+.5)/n+.067)
            k.strip.box((x,v,t-.141),(1.642,4.076/n-.008,.287),cast)
            k.fittings.box((x,v-2.038/n+.029,t+.004),(1.577,.055,.016),grey)
    for side in (-1,1):
        guard(k,(x+side*.807,y+.519),(x+side*.807,y-4.279),fill=True)
    # West Mall hanging board and louvre in the otherwise blank outer
    # B service bay. Do not duplicate its east doors or the C upper stair.
    w = span((-285.942,-144.429),(-285.971,-186.855))
    w.box(k.strip,.202,4.211,87.923,.147,1.263,.994,mullion)
    for i in range(8):
        w.box(k.fittings,.321,4.211,87.511+i*.11,.121,1.197,.049,al)
    for i in (7.655,11.17):
        w.box(k.strip,.202,i,86.617,.142,.321,.329,grey)
        w.box(k.glass,.291,i,86.623,.062,.189,.137,letter)
    for i in range(57):
        q = k.r.uniform(-306.701,-302.739),k.r.uniform(-170.718,-168.569)
        k.tuft(q,k.r.uniform(.181,.314),k.r.uniform(.204,.37))
    return k.publish([(VIEWS[0],-289.139,-134.36,(-293.968,-138.882,82.746),21.337),
                      (VIEWS[1],-289.717,-150.88,(-285.964,-149.214,85.688),20.119)])

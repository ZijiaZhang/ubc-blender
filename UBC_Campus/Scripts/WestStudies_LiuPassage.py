"""International House and the Liu Institute. External pedestrian passage."""
from math import ceil
from mathutils import Vector
from WestStudies_Farm import Edge, SCANS, span
from WestStudies_GeographyWalk import drain, edging, guide, opal


VIEWS = ('LiuPassage','InternationalWalk')


def build(scene):
    k = Edge(scene,'LiuPassageMall','Liu passage',
             'VBL10177, VBL10371. UBC routes 2439, 776, 517 and 900. May 2023 jORKwXExeXqjiO_elAZYjg.',
             ['VBL10177','VBL10371'])
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.lib
    liu = span((-332.826,198.94),(-332.796,235.547))
    intl = span((-328.945,235.752),(-328.959,217.061))
    # The survey measures the upper eaves. Between the inset stucco face
    # and the glazed office wall the actual clear gap is about 3.85 metres.
    k.tile((-332.155,214.982),(-302.851,215.126),2.197,27,3)
    k.tile((-330.875,216.131),(-330.854,235.882),2.741,21,3)
    k.tile((-302.834,216.237),(-302.851,228.941),1.726,12,2)
    k.tile((-303.673,230.311),(-293.926,230.355),2.697,9,3)
    drain(k,(-331.832,212.214),(-331.829,215.964))
    drain(k,(-332.169,227.06),(-329.577,227.055))
    drain(k,(-303.679,228.518),(-301.984,228.521))
    # Gaps at the numbered secondary portals. Retain all original glazing.
    for w,intervals in [(liu,[(18.181,27.349),(30.361,36.277)]),
                        (intl,[(.284,2.182),(3.851,9.269),(15.433,18.447)])]:
        for a,b in intervals:
            n = ceil((b-a)/.813)
            for j in range(n):
                u = a+(j+.5)*(b-a)/n
                t = k.z(w.p(.389,u,0).xy)
                w.box(k.strip,.433,u,t-.039,.233,(b-a)/n-.008,.121,gravel)
                w.box(k.fittings,.549,u,t+.017,.026,(b-a)/n-.011,.052,al)
                if j%3!=2:
                    k.tuft(w.p(.41,u,0).xy,.118,.233)
    # Trim the existing International House horizontal window strip into
    # groups and put a caged service light above the southern door pair.
    for z0,z1 in ((78.724,80.504),(82.418,84.279)):
        for i in (0,3,6,9,10):
            u = 1.781+i*(intl.span*.718-1.781)/10
            intl.box(k.fittings,.174,u,(z0+z1)/2,.107,.099,z1-z0+.072,pale[1])
        intl.box(k.strip,.198,7.603,z1+.103,.511,11.857,.124,pale[0])
        intl.box(k.fittings,.429,7.603,z1+.037,.049,11.857,.069,al)
    v = 14.141
    z = k.z(intl.p(.376,v,0).xy)+2.693
    intl.box(k.fittings,.149,v,z,.287,.429,.267,grey)
    intl.box(k.glass,.317,v,z-.02,.097,.357,.172,opal())
    for s in (-.161,-.084,0,.084,.161):
        intl.box(k.fittings,.373,v+s,z-.016,.032,.013,.205,mullion)
    intl.box(k.fittings,.193,v,z+.154,.419,.493,.051,al)
    # Collect water at the western return of the eaves and at the turn
    # into the main campus path. Locations are inferred from the slab ends.
    for u in (.581,17.916):
        h = k.z(intl.p(.221,u,0).xy)
        a = intl.p(.235,u,h+.263)
        b = intl.p(.235,u,84.411)
        k.strip.stem(a,b,.064,.069,al,10)
        k.strip.stem(b,intl.p(.486,u,84.709),.072,.153,al,10)
        k.fittings.stem(a,intl.p(.483,u,h+.081),.064,.074,mullion,9)
        for H in (.691,2.719,4.753,6.21):
            intl.box(k.fittings,.159,u,h+H,.311,.161,.038,grey)
    # Woodland edge on the south side of the walk. Keep the turning
    # pocket outside Liu's bamboo screen and the east portico clear.
    edging(k,(-327.981,212.346),(-304.033,213.361),.077,.137,1.25)
    for j in range(113):
        t = k.r.uniform(0.,1.)
        q = -327.836+t*23.541,212.334+t*1.015-k.r.uniform(.351,1.527)
        k.tuft(q,k.r.uniform(.178,.421),k.r.uniform(.236,.683))
    for q in ((-326.722,212.948),(-315.605,213.273),(-305.757,213.706),(-300.746,228.184)):
        guide(k,q,.816)
    return k.publish([(VIEWS[0],-330.804,230.217,(-329.473,221.85,79.599),20.826),
                      (VIEWS[1],-307.525,215.128,(-331.295,215.106,79.158),28.134)])

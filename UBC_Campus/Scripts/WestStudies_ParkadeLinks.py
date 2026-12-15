"""West Parkade. Pedestrian links behind and beside the glazed stairs."""
from math import ceil
from mathutils import Vector
from WestStudies_Farm import Edge, SCANS, span, letters
from WestStudies_GeographyWalk import edging, drain, guide, opal


VIEWS = ('ParkadeWestLink','ParkadeNorthLink')


def barrier(k,a,b):
    navy,al = k.lib[13],k.lib[9]
    w = span(a,b)
    n = ceil(w.span/1.837)
    up = Vector((0,0,1))
    for j in range(n+1):
        u = w.span*j/n
        q = k.point(w.p(0,u,0).xy)
        w.box(k.solid,0,u,q.z+.457,.081,.076,1.067,navy)
        w.box(k.fittings,0,u,q.z+.023,.176,.162,.044,al)
        k.stats['posts'] += 1
        if j:
            for h in (.366,.658,.964):
                k.fittings.stem(prev+up*h,q+up*h,.027,.027,navy,8)
        prev = q


def build(scene):
    k = Edge(scene,'WestParkadeLinks','West Parkade walks',
             'UBC VBL10284. Routes 5755, 1845, 6078, 6079. Preserve 2505, 5754 and 5753.',
             ['VBL10284'])
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.lib
    # Stay beyond the entrance paving of v023. The eastern links continue
    # towards West Mall. Keep the Lower Mall road and truss untouched.
    for a,b,n,width in [((-337.794,-371.202),(-329.143,-371.554),8,1.584),
                        ((-329.128,-371.554),(-297.551,-371.591),26,1.538),
                        ((-297.548,-371.592),(-294.453,-372.409),3,1.538),
                        ((-294.452,-372.408),(-287.851,-372.399),6,1.538),
                        ((-294.554,-378.434),(-287.841,-378.434),6,1.903),
                        ((-299.891,-459.663),(-269.377,-460.198),26,2.041)]:
        k.tile(a,b,width,n,2)
    # The northern path grazes a planting bed, so pull the shrubs inwards
    # and preserve the bend towards the public stair tower.
    for a,b in [((-326.401,-372.573),(-306.934,-372.596)),
                ((-305.136,-375.646),(-288.812,-375.447)),
                ((-304.838,-381.598),(-288.474,-381.532))]:
        edging(k,a,b,.133,.147)
    for x,X,y,Y,n in [(-322.012,-305.672,-373.297,-372.841,38),
                      (-304.849,-288.723,-375.029,-373.833,63),
                      (-304.318,-288.614,-384.261,-381.881,89),
                      (-305.518,-273.663,-464.147,-463.271,104)]:
        for j in range(n):
            q = k.r.uniform(x,X),k.r.uniform(y,Y)
            k.tuft(q,k.r.uniform(.223,.479),k.r.uniform(.324,.616))
    barrier(k,(-323.519,-372.448),(-316.912,-372.429))
    barrier(k,(-314.217,-372.433),(-307.802,-372.479))
    barrier(k,(-293.561,-461.332),(-283.803,-461.517))
    # Flush trench covers across the flat pavement which already carries
    # the lower doors. The visible grating stops short of both side rails.
    for x,y in [(-368.487,-377.626),(-368.103,-459.052),
                (-293.958,-378.446),(-295.849,-459.762)]:
        drain(k,(x,y-.863),(x,y+.863))
    for q in [(-292.603,-379.792),(-310.595,-370.421),(-279.019,-461.644),
              (-369.845,-460.792),(-367.309,-379.197)]:
        guide(k,q,.949)
    # Small pedestrian-facing identification panels. Designed type widths,
    # no live parking information or invented tariff or availability data.
    for x,y in [(-367.995,-376.276),(-367.821,-460.631)]:
        w = span((x,y+.663),(x,y-.663))
        z = k.z((x,y))
        for u in (.111,1.214):
            w.box(k.solid,0,u,z+.783,.092,.083,1.715,navy)
        w.box(k.solid,0,.663,z+1.324,.117,1.343,.648,navy)
        w.box(k.fittings,.068,.663,z+1.639,.093,1.389,.067,al)
        w.box(k.glass,.088,.663,z+1.596,.031,1.248,.027,opal())
        letters(k.fittings,k.col,w,'West Parkade',.071,.663,z+1.359,1.137,letter)
        letters(k.fittings,k.col,w,'UBC',.071,.213,z+1.143,.239,letter)
    return k.publish([(VIEWS[0],-372.784,-377.82,(-366.652,-376.791,82.688),22.726),
                      (VIEWS[1],-321.018,-371.479,(-334.217,-373.668,84.911),23.714)])

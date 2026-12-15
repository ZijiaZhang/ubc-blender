"""West Mall. The path between Auditorium Annex A and B, WMAX verge."""
from math import pi, sin, cos
from WestStudies_Farm import Edge, SCANS, span


VIEWS = ('WestLaneSteps','WestLaneGardens')


def build(scene):
    k = Edge(scene,'WestLaneMall','Annex lanes',
             'VBL10228 and VBL10283. UBC 1631, 2189, 2198, 2237, 2262, 10668 and 10672.',
             ['VBL10228','VBL10283'])
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.lib
    # The east gallery of B and west gallery of A are separated by a
    # narrow strip of paving. Retain the raised stairs at either end.
    for a,b,n,width in [((-234.154,-.876),(-234.114,4.694),5,1.831),
                        ((-234.114,4.706),(-234.104,18.047),12,1.252),
                        ((-234.104,18.066),(-234.106,27.917),9,1.248),
                        ((-234.127,28.667),(-242.318,28.588),7,1.481),
                        ((-242.344,28.586),(-258.855,28.547),13,1.827),
                        ((-242.821,51.974),(-242.836,61.028),8,1.557),
                        ((-270.969,12.431),(-272.041,12.438),1,2.163)]:
        k.tile(a,b,width,n,2)
    # Shallow channel against the office steps. Gap at each landing
    # and an end cap returning toward the lane.
    for x,lo,hi in ((-233.314,5.133,7.128),(-233.307,7.867,12.838),
                    (-233.31,13.177,24.749),(-235.194,20.662,26.537)):
        n = max(2,round((hi-lo)/.711))
        for j in range(n):
            y = lo+(hi-lo)*(j+.5)/n
            z = k.z((x,y))
            k.strip.box((x,y,z+.004),(.174,(hi-lo)/n-.011,.082),grey)
            for i in range(9):
                k.fittings.box((x,y+(i-4)*(hi-lo)/(n*9),z+.053),(.157,.019,.029),al)
    # Standing lamps just outside the gallery exits and clear of the walk.
    for x,y in ((-235.209,3.511),(-234.256,29.993),(-243.966,54.319)):
        z = k.z((x,y))
        k.solid.stem((x,y,z-.094),(x,y,z+3.612),.058,.036,mullion,9)
        k.fittings.stem((x,y,z),(x,y,z+.311),.136,.084,grey,10)
        k.glass.stem((x,y,z+3.611),(x,y,z+3.81),.176,.248,letter,14)
        k.fittings.stem((x,y,z+3.814),(x,y,z+3.865),.281,.288,mullion,14)
    # Grass against the long WMAX walkway. Leave the existing landing
    # and ramp open. The small planting area occupies only part of the verge.
    for j in range(52):
        q = k.r.uniform(-274.266,-273.779),k.r.uniform(19.307,22.891)
        k.tuft(q,k.r.uniform(.113,.223),k.r.uniform(.214,.441))
    for a,b in ((-18.921,9.403),(14.846,19.062),(23.089,50.936)):
        n = round((b-a)/1.421)
        for j in range(n):
            y = a+(b-a)*(j+.5)/n
            x = -274.214
            z = k.z((x,y))
            k.strip.box((x,y,z+.018),(.171,(b-a)/n-.018,.093),pave)
            k.fittings.box((x+.089,y,z+.064),(.026,(b-a)/n-.021,.041),al)
    return k.publish([(VIEWS[0],-234.122,22.751,(-231.069,17.238,85.477),20.176),
                      (VIEWS[1],-269.934,23.019,(-274.488,20.634,82.591),19.721)])

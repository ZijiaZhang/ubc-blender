"""Life Sciences Centre. Ramp 5363, east garden walk and Agronomy returns."""
from math import cos,sin,tau,pi
from mathutils import Vector
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_BeatyGarden import Planting,LEAF,IRIS,UP
from ScienceStudies_DentalWalk import chain
from ScienceStudies_StormGarden import strip,cover

UID='VBL10111'
MODULE='LifeGardenMall'
VIEWS=('LifeGarden','LifeSteps')
TREES=((363.88,-802.),(364.21,-791.24),(364.3,-785.44),(363.97,-777.33),
       (363.45,-769.86),(363.58,-764.53),(363.38,-758.43),(362.53,-738.05),(361.72,-730.28))


def build(scene):
    e=Exterior(scene,'LSC',UID,'539 | Life Sciences · east garden',MODULE)
    e.code='LSCG'
    e.col['sources']='UBCV 1978 2042 2085, ramp 5363, walks 697 701 5321 6285 119 and UBC Studios July 2022'
    pale=e.use('Science | Pale aggregate',1.79)
    cast=e.use('Science | Patched concrete',1.97)
    walk=e.use('Garden | Coping',2.643)
    wood=e.use('Garden | Cedar',1.467)
    soil=e.use('Garden | Earth',1.497)
    silver=e.use('Garden | Aluminium')
    steel=e.use('Garden | Pewter')
    iron=e.use('Street | Graphite')
    gap=e.use('IBLC | Shadow')
    gold=e.paint('Locust leaf',(.266,.242,.043),.791,.019)
    g=e.ground
    r=e.rng
    east,ramp,south,edge=Form(),Form(),Form(),Form()
    tones=(walk,walk,cast,pale)
    # Preserve the existing station and 697 apron through the centre of
    # the east forecourt. The longer walk is offset beyond the return leg.
    chain(e,east,((367.129,-807.921),(367.311,-750.443)),2.086,tones)
    e.paving(east,367.446,368.349,-750.41,-744.298,1,5,tones)
    chain(e,east,((367.338,-744.24),(367.413,-722.097)),1.862,tones)
    chain(e,ramp,((358.968,-744.21),(359.078,-725.43),(365.497,-725.617),
                  (365.463,-743.403),(365.872,-744.229)),1.626,(pale,walk,walk),1.096)
    # Two clear runs behind a low poured edge. The return around 2085
    # follows the curb. Leave both sides clear of the surveyed trees.
    for x,y0,y1 in ((360.027,-743.292,-726.411),(364.429,-743.298,-726.558)):
        last=None
        for j in range(11):
            y=y0+(y1-y0)*j/10
            p=Vector((x,y,g(x,y)))
            edge.stem(p-UP*.063,p+UP*.986,.024,.024,silver,9)
            edge.stem(p,p+UP*.054,.061,.061,steel,10)
            if last is not None:
                for h in (.524,.982):edge.stem(last+UP*h,p+UP*h,.025,.025,silver,10)
                mid=(p+last)*.5
                e.collider('Garden guard',mid+UP*.489,(.093,(p-last).xy.length,.971))
            last=p
        chain(e,ramp,((x,y0),(x,y1)),.169,(cast,walk),1.161,.103)
    for a,b in ((280.639,310.311),(327.866,365.984)):
        strip(e,south,(a,-809.578),(b,-809.578),(b,-806.91),(a,-806.91),
              round((b-a)/1.223),2,tones)
    for x,y in ((367.972,-795.1),(367.972,-769.212),(363.213,-809.176)):
        cover(e,edge,x,y,steel,iron,gap)
    e.asset('Locust avenue · joints',east)
    e.asset('Hairpin ramp and curb',ramp)
    e.asset('Agronomy Road · lab wall returns',south)
    e.asset('Tube rails and channel gratings',edge)
    # Freestanding navy marker faces the walk through the locust bed.
    # The building name on the entrance canopy stays in LifeSciencesMall.
    marker=Form()
    navy=e.paint('Navy directory',(.008,.033,.11),.361,.167)
    chalk=e.use('IBLC | Porcelain')
    x,y=364.72,-756.218
    z=g(x,y)
    for d in (-.832,.832):
        marker.box((x,y+d,z+.849),(.099,.089,1.853),steel)
    marker.box((x,y,z+1.269),(.111,1.634,.861),navy)
    e.text('Life Sciences',x+.063,y,z+1.476,1.377,chalk,0.)
    e.text('Centre',x+.063,y-.313,z+1.258,.747,chalk,0.)
    e.text('2350 Health Sciences Mall',x+.063,y,z+1.,1.393,chalk,0.)
    e.collider('Directory',(x,y,z+.864),(.131,1.751,1.811))
    e.asset('East directory',marker)

    leaves=Planting(e)
    branches,fallen=Form(),Form()
    for a,b,c,d,n in ((361.631,365.581,-806.414,-800.314,45),
                      (362.134,365.749,-797.813,-755.418,214),
                      (361.608,364.15,-742.776,-726.734,87)):
        for i in range(n):
            x,y=r.uniform(a,b),r.uniform(c,d)
            h=r.uniform(.424,.871)+.109*sin(y*1.31)
            leaves.bush(branches,x,y,g(x,y),h,wood)
            for j in range(3):
                u,v=x+r.uniform(-.329,.312),y+r.uniform(-.451,.493)
                leaves.tuft(u,v,g(u,v),h*.477,LEAF,7)
    for x,y in TREES:
        for i in range(54):
            a=r.uniform(0,tau)
            d=r.uniform(.247,2.519)
            u,v=x+cos(a)*d,y+sin(a)*d
            p=Vector((u,v,g(u,v)+.034))
            xx=Vector((cos(a),sin(a),.031))*.16
            yy=Vector((-sin(a),cos(a),.041))*.049
            for j in range(4):
                q=p+xx*j*.217
                for k in (-1,1):
                    fallen.add([q,q+xx*.082+yy*k,q+xx*.241+yy*k*.664,q+xx*.169],
                               [(0,1,2),(0,2,3)],gold if i%4 else soil)
            if i%4==0 and d<1.282:leaves.tuft(u,v,g(u,v),r.uniform(.128,.254),IRIS,7)
    count=leaves.finish('Summer shrubs beneath locusts','1978 2042 2085')
    e.asset('Honey locust beds · twigwork',branches)
    e.asset('Feathered fallen leaves',fallen)
    return e.finish([('LifeGarden',367.221,-787.087,(362.431,-769.925,96.19),24.6),
                     ('LifeSteps',367.207,-739.371,(360.263,-746.527,96.404),21.5)],
                    plant_triangles=count,tree_points=len(TREES))

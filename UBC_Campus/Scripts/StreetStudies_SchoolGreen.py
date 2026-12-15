"""East Mall at Walter Gage Road after completion of Brock Commons."""
from math import pi
from mathutils import Matrix, Vector
import Garden_Materials as gm
from Maquette import Form
from Campus_Access import group
from StreetStudies_LibraryWalkway import Avenue, luminaire, SCANS
from StreetStudies_MainMall import bicycle

MODULE = 'SchoolGreenWalk'
VIEWS = ['SchoolGreenRoad','SchoolGreenCrossing']


def build(scene):
    col = group(scene,'557 | East Mall · Walter Gage Road',MODULE)
    col['reference'] = 'UBC 1648, 6318, 6360, 6375–76, 6487, road 769, drive 843. Updated dock study August 2026.'
    site = Avenue(scene,col,(132.,148.,86.),'Gage corner | ',6318)
    site.orient(0.,0.,0.)
    # Preserve the surveyed road and service-drive outlines. The newer view
    # controls colours, large slab joints and the position of the cycle dock.
    for x,X,a,b in ((125.32,133.48,144.254,151.372),(133.48,162.23,144.254,151.372)):
        for j in range(3):
            y = a+(b-a)*j/3
            for u,v in site.spans(((x,y),(X,y)),2.482):
                site.strip(site.paving,u,v,(b-a)/3-.006,.006,
                           site.rng.choice((site.cast,site.cast,site.patch)),.012,gap=.012)
    site.kerb(((127.178,151.618),(163.771,151.596)))
    site.kerb(((163.71,144.099),(127.32,144.061)))
    site.kerb(((115.047,152.017),(114.996,177.213)))
    site.kerb(((122.395,177.04),(122.361,155.364),(123.01,153.32)))
    for x,y,X,Y in ((115.16,148.618,122.242,148.584),(115.116,151.19,122.306,151.242),
                    (115.214,141.492,122.369,141.621),(115.196,139.141,122.413,139.096),
                    (124.206,144.292,124.201,151.458),(126.421,144.298,126.488,151.432)):
        site.strip(site.paint,(x,y),(X,Y),.109,-.109,site.white,.02)
    site.stop(114.563,153.389,pi)
    site.stop(127.965,152.056,pi/2)
    for x,y,X,Y in ((115.364,153.206,118.796,153.219),(127.579,147.932,127.591,151.339)):
        site.strip(site.paint,(x,y),(X,Y),.221,-.222,site.white,.021)
    for i in (-1,1):
        site.tactile(122.904,140.339+i*.754,pi/2)
    for x,y in ((112.136,150.821),(126.569,155.847)):
        site.globe(site.metalwork,site.glass,x,y)
    for x,y,a in ((143.266,143.423,pi/2),(166.322,153.17,-pi/2),(123.317,170.113,pi)):
        luminaire(site,x,y,a)
    for x,y in ((127.436,144.732),(137.33,149.924),(154.639,150.277),(155.041,150.833)):
        site.lid(x,y,.274)

    f = site.metalwork
    # The dock follows the road with the bicycles extending into the apron.
    # Each fork cradle straddles a front wheel and leaves a gap for its tyre.
    lime = 'SchoolGreen | Dock lime'
    gm.basic(lime,(.456,.632,.013),.401,.094,lime)
    bikes = Form()
    for i in range(11):
        x = 151.886+.869*i
        q = site.xyz(x,152.521)
        f.box(q+Vector((0,0,.029)),(.848,.359,.079),site.dark)
        for s in (-1,1):
            d = Vector((s*.119,0,0))
            f.box(q+d+Vector((0,0,.284)),(.093,.259,.515),site.dark)
            f.box(q+d+Vector((0,.032,.623)),(.106,.168,.199),lime)
            f.box(q+d+Vector((0,.105,.698)),(.078,.05,.037),site.iron)
        site.block('Bicycle dock',q+Vector((0,0,.353)),(.371,.277,.71))
        if i in (0,1,3,7,8,10):
            bicycle(site,bikes,x,153.034,-pi*.5,lime)
    site.put('Shared bicycles',bikes)
    # Stainless inverted U stands across Walter Gage from the Arts centre.
    for j in range(5):
        y = 134.41+j*.98
        x = 123.779
        z = site.z(x,y)
        for s in (-1,1):
            u = x+s*.397
            f.stem((u,y,z-.108),(u,y,z+.559),.029,.029,site.metal,10)
            f.stem((u,y,z+.553),(u-s*.131,y,z+.761),.029,.029,site.metal,10)
        f.stem((x-.277,y,z+.758),(x+.277,y,z+.758),.029,.029,site.metal,10)
        site.block('Cycle hoop',(x,y,z+.37),(.823,.065,.778))
    bins = site.xyz(125.035,135.226)
    for j,k in enumerate((site.navy,site.dark,site.iron)):
        q = bins+Vector((0,(j-1)*.503,0))
        f.box(q+Vector((0,0,.418)),(.584,.483,.865),site.dark)
        f.box(q+Vector((0,0,.871)),(.619,.499,.064),k)
        f.box(q+Vector((-.074,0,.904)),(.174,.293,.011),site.tar)
        f.box(q+Vector((-.295,0,.698)),(.009,.328,.108),site.white)
    site.block('Sorting bins',bins+Vector((0,0,.452)),(.618,1.501,.902))
    no_entry(site,122.994,138.668,pi)
    site.finish_work()
    return site.finish([('SchoolGreenRoad',(128.482,143.393),(120.454,147.277),1.306,24.349),
                        ('SchoolGreenCrossing',(149.045,155.072),(155.195,152.709),1.031,22.71)])


def no_entry(site,x,y,a):
    f = site.metalwork
    p = site.xyz(x,y,2.133)
    R = Matrix.Rotation(a,3,'Z')
    f.stem(site.xyz(x,y,-.078),site.xyz(x,y,2.356),.028,.025,site.metal,10)
    for d,r,k in ((-.027,.311,site.metal),(-.035,.307,site.white),(-.041,.293,site.red)):
        f.stem(p+R@Vector((0,d,0)),p+R@Vector((0,d-.005,0)),r,r,k,32)
    f.box(p+R@Vector((0,-.05,0)),(.486,.009,.114),site.white,R)
    site.block('No entry post',site.xyz(x,y,1.174),(.07,.07,2.36))

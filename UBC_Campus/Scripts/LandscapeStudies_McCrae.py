"""Remaining recirculation channels and McCrae Lane pond crossing.

VWF10046 includes three northern cuts already in WesbrookGardens.
Keep those untouched. Pending user testing.
"""
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,park_bench
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import EDGE,SLAB
from LandscapeStudies_Lower import trail
from LandscapeStudies_Nest import radial
from LandscapeStudies_Pathways import stream
from LandscapeStudies_Smith import boardwalk,pond
from LandscapeStudies_Wordsworth import water_assets,pad


MODULE="McCraeGardens"
VIEWS=("McCraePath","McCraePond")
# Pairs are ordered left then right as seen along the direction of flow
# represented by each segment. Rills are split at paths and culverts.
WEST=(((363.39,-2164.37),(367.86,-2162.69)),((368.90,-2179.10),(371.63,-2177.81)),
      ((372.14,-2184.39),(374.72,-2182.52)),((375.74,-2193.51),(378.76,-2192.92)))
EXETER=(((376.09,-2195.85),(379.14,-2195.30)),((378.28,-2210.11),(381.26,-2210.28)),
        ((377.62,-2219.09),(380.74,-2219.42)),((373.46,-2233.99),(376.12,-2234.95)),
        ((371.77,-2237.38),(376.03,-2238.54)))
IVY=(((691.31,-1987.),(693.14,-1987.71)),((703.27,-1958.94),(705.63,-1959.65)),
     ((711.37,-1949.33),(712.73,-1951.64)),((717.06,-1936.7),(720.92,-1938.17)))
HEAD=(((718.11,-1933.98),(721.91,-1935.56)),((720.37,-1928.84),(724.23,-1930.50)))
BCR=(
    (((622.01,-2182.19),(623.56,-2182.71)),((623.52,-2176.81),(625.76,-2176.76)),
     ((623.60,-2173.35),(626.57,-2174.22))),
    (((610.82,-2219.92),(613.16,-2220.63)),((614.15,-2209.33),(616.45,-2210.24)),
     ((616.57,-2200.),(619.13,-2201.50)),((621.55,-2183.79),(623.18,-2184.37))),
    (((615.50,-2339.12),(616.66,-2337.95)),((607.19,-2328.48),(608.20,-2327.41)),
     ((603.69,-2322.27),(605.32,-2321.91))),
    (((628.54,-2356.35),(629.53,-2357.37)),((628.36,-2353.79),(629.79,-2352.55)),
     ((616.72,-2340.97),(618.10,-2339.79))),
    (((612.39,-2404.50),(615.71,-2405.79)),((614.36,-2401.66),(615.06,-2402.30)),
     ((626.78,-2362.17),(627.83,-2362.64))))
LAGOON=(
    ((603.48,-2288.27),(600.82,-2273.78),(598.24,-2274.83),(600.85,-2289.08),
     (597.84,-2291.75),(596.10,-2295.38),(605.85,-2298.53),(607.41,-2296.96),
     (609.89,-2296.79),(611.64,-2298.14),(612.16,-2300.30),(614.87,-2301.16),
     (615.12,-2296.06),(612.82,-2291.50),(608.58,-2288.66)),
    ((609.74,-2308.14),(614.02,-2303.13),(611.02,-2302.17),(609.60,-2304.59),
     (607.22,-2305.10),(605.34,-2303.26),(605.79,-2300.83),(601.84,-2299.65),
     (597.93,-2312.23),(594.08,-2311.09),(593.61,-2314.01),(598.76,-2320.87),
     (601.92,-2321.84),(604.65,-2321.38),(606.95,-2319.82),(608.39,-2317.46),
     (608.64,-2310.66)))
CROSS=((595.071,-2296.123),(600.91,-2297.86),(617.25,-2302.72))


def build(scene):
    site=Garden(scene,"438 | McCrae · Connected waters",MODULE,"McCrae ponds",
                "VWF10046, VWF10032 and VWF10079. Route 6600, 6602, 6695, hardscape 309.")
    water_assets()
    for i,segment in enumerate(BCR+(IVY,HEAD,tuple(reversed(WEST)),tuple(reversed(EXETER)))):
        stream(site,"Rill "+str(i+1),segment,50461+i)
    for i,(x,y,h) in enumerate(((606.32,-2292.746,73.843),(602.172,-2314.19,73.431))):
        f,rim,g=pond(site,LAGOON[i],h,10046+i)
        centre=Vector((x,y,h+.013))
        for j in range(32):
            q=centre+radial(j*2.399)*(.121+j*.053)
            pad(g,q,j*1.173,.103,j%7==0)
        site.put("Pool "+str(i+1),f)
        site.put("Stone margin "+str(i+1),rim)
        site.planting("Water lilies "+str(i+1),g)
    site.put("Plank crossing",boardwalk(site,CROSS,1.856))
    site.put("Overlook link",trail(site,[(600.91,-2297.86),(597.08,-2310.77),(587.55,-2307.96)],1.733,SLAB,EDGE))
    site.put("North bench",park_bench(site.pt,594.932,-2291.833,1.23),True)
    site.view(VIEWS[0],(617.841,-2302.678),(607.009,-2298.376,.57),25.22)
    site.view(VIEWS[1],(597.872,-2307.943),(603.784,-2313.043,.349),21.77)
    return dict(cameras=list(VIEWS),water=["VWF10046","VWF10079","VWF10032"],existing_passages_kept=3)

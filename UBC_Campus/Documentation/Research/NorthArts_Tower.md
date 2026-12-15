# Buchanan Tower · BUTO

[Blender module](../../Scripts/NorthArts_Tower.py) `BuchananTower` replaces the original VBL10324 shell and 572 inferred panes in `BUTO | Distant bay study`. The original study is part of the v011 Backdrop export. Remove both from active display and disable the old mass collision when the replacement is shown.

## Registration

The [UBC polygon](../../References/Buildings/ubcv_buildings.geojson) has 20 vertices, with its inventory anchor 23.2415 m east and 192.0871 m north of the campus EPSG 32610 origin. Garden coordinates use [Geo.py](../../Scripts/Geo.py). The central shaft spans X 55.195 to 95.495 m. Its two long walls are straightened by under 0.06 m. The central deck retains the campus height basis of 84.431 + 47.52692 = 131.95792 m before perimeter coping.

The [NRCan one-metre DSM](../../References/Terrain/2_3-mosaic-1m-dsm-crop.tif) resolves two lower terraces. Integer Garden XY samples, transformed through UTM to EPSG 3979 with half-open intervals, give the following median elevations. Returns may include equipment and edge interpolation.

| Section | X | Y | Samples | Median DSM | Model deck |
|---|---|---|---:|---:|---:|
| South offices | 60 to 91 | 104 to 108 | 124 | 126.062 | 126.07 |
| North offices | 60 to 91 | 122 to 126 | 124 | 126.150 | 126.15 |
| Mechanical spine | 57 to 95 | 112 to 119 | 266 | 131.093 | 131.958 |

The central office doors follow the [entrance file](../../References/Buildings/ubcv_building_entraces.geojson), indexed from zero. Entry 733 at (95.4955, 113.7762) and accessible entry 533 at (55.1953, 114.8405) are within 1 mm of their layout planes. Rays 1.549 m above local grade met the modeled door frames 0.055 and 0.054 m behind the respective records. Entry 241 at (84.2756, 125.9469) was fitted to Y 126.172. Its glass is 0.223 m beyond the recorded point. Entrance 91 lies nearly 6 m inside the south outline. It requires further evidence before any new opening.

## References and remaining checks

- [UBC Archives](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/buchanantower/) identifies the concrete frame and slabs. The [UBC Arts comparison](https://www.arts.ubc.ca/news/a-historical-tour-of-iconic-arts-buildings/) shows the [1973 archival elevation](https://www.arts.ubc.ca/wp-content/uploads/sites/24/2019/07/BuchTower-2-1-1024x691.jpg) and [2019 repeat angle](https://www.arts.ubc.ca/wp-content/uploads/sites/24/2019/07/BuchTower-3-1024x768.jpg). The long side shows eleven openings per row and the narrower end shows three.
- A [lower-angle view](https://4.bp.blogspot.com/-Gev8SM7BTks/T1W4bW5-4MI/AAAAAAAAAOA/aV1i00X7TR4/s1600/buchanan%2Btower.JPG) informed the splayed sill, ground screens and slim roof masts. [UBC planning's 2019 context plan G010](https://planning.ubc.ca/sites/default/files/2019-12/DP%2019030%20Arts%20Student%20Centre%20Drawings.pdf#page=2) places the tower and Arts Student Centre along East Mall.
- The [August 2024 Street View record R12](https://www.google.com/maps/@?api=1&map_action=pano&pano=VzJn45Nx_qDEgy7aZHcxOg&heading=300.29&pitch=12.94&fov=84) in [Campus Observations](../Campus_Observations.csv) documents dark entrance glazing, perforated screening and alternating paving. It intersects the survey at 29.98 m from (107.988, 80.559). The new camera is a closer pedestrian view. Live Google imagery was unavailable to the research tool. The opposing faces apply the same observed bay spacing by symmetry. Current screen details, precise opening counts on those elevations and weathering remain estimates.
- Plaza paving follows [hardscape 692](../../References/GIS/ubcv_landscape_hard.geojson) and [beds 11905, 11907, 11908](../../References/GIS/ubcv_landscape_soft.geojson). A gap in 11905 keeps access to door 241. No new tree trunks were inferred for the round beds.

## Checks

Blender 4.5.10 loaded the v014 survey objects into a blank session. All ten mesh datablocks passed mesh validation and the in-memory Godot conversion yielded 86,486 triangles, fifteen box shapes and two cylinders. All 308 aperture probes hit the window assembly first, at depths between 0.463 and 0.496 m. The central `TowerFront` ray hit the concrete reveal at 15.18 m. Three horizontal test lines sampled at 101 positions each clear new shape bounds by at least 0.855 m. These are geometric tests. Pedestrian controller and full render checks are part of integration. Exterior approval remains open.

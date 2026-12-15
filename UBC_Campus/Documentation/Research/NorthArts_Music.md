# School of Music and Roy Barnett Recital Hall

**Production handoff · pending user testing**

The [MusicMall study](../../Scripts/NorthArts_Music.py) replaces the MUSC building mass and earlier 230-bay backdrop with the entrance, a screened podium, a stepped roof silhouette and Memorial Road approach. The inspection view is `MusicFront`. Photographs show the principal facade and paired main doors. The remaining faces need additional views.

## Sources and interpretation

- The [UBC School of Music](https://music.ubc.ca/about/facilities/) locates the recital hall at 6361 Memorial Road. The [University Archives](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/musicbuilding/) identifies the 1966–68 building by Gardiner Thornton Davidson Garrett Masson & Associates and mentions four storeys, brown brick and limited glazing. The grade drops toward the west and north, exposing the lower floor.
- [Built Rain City](https://www.builtraincity.com/buildings/2018/7/27/ubc-music-building) supplies a long-lens south elevation including the centre fins, two rows of slit windows, inset doors, fluted walls, three pots, signs and westward handrail. The upper panels read as exposed aggregate in the [southeast oblique](https://modtraveler.net/wp-content/uploads/2015/06/Roy-Barnett-Hall-and-Frederic-Lasserre-Building.jpg). The model uses a warm gravel finish on those panels. The archive reference to brown brick remains unresolved. The inset screen has 55 uprights. Some are behind the photographed tree or deep in shadow. The two levels of slits, aluminium caps and sign lettering use visual proportions.
- The oblique photograph also shows a covered way, Lasserre, a hedge and three additional benches. Seat positions, roof pitch, rail length and column spacing are estimates. Roof surfaces outside the main block between Music and Lasserre are hard to distinguish from vegetation in the elevation raster. Only the narrow cover along the path is modeled.
- [Project facade routes](../Facade_Routes.csv) provide [north](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26784659,-123.25719092&heading=142.27&pitch=14.33&fov=84), [east](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26730446,-123.25598938&heading=285.34&pitch=5.32&fov=84), [south](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26689539,-123.25673857&heading=1.56&pitch=10.47&fov=84) and [west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26742341,-123.25776253&heading=82.89&pitch=10.12&fov=84) review stations. The south Google Maps viewer and [oblique satellite](https://www.google.com/maps/@49.26744031,-123.25677777,76a,35y,28h,50t/data=!3m1!1e3) could not be loaded in the research tool. None of the stations is a measured camera calibration. The secondary slit positions remain inferred and no Google correction was applied.

### Additional panorama evidence

The campus calibration pass later reached the [September 2018 north view](https://www.google.com/maps/@?api=1&map_action=pano&pano=T39Pqxqvsh0K9zJeuRnRoA&heading=142.28&pitch=14.33&fov=84), showing a dark door and vertical louvres. UBC Studios July 2019 coverage shows [paired upper openings on the west](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDandHO9QE&heading=82.89&pitch=10.12&fov=84), [silver handrails beside broad steps on the south](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDanbnTEw&heading=1.56&pitch=10.47&fov=84) and [warm panels near the southeast corner](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3eHyVw&heading=285.34&pitch=5.32&fov=84). The western upper tier appears to continue only every second pair. The current model carries both tiers along the west. The north louvres and exact upper intervals are pending refinements.

## Metric fit

Transform the [UBC outline](../../References/Buildings/ubcv_buildings.geojson) from WGS 84 to EPSG 32610, subtract (481536, 5457152) and apply the inverse Garden transform in [Geo.py](../../Scripts/Geo.py). Project anchor (−216.6024, 66.2637) maps to a nearly orthogonal rectangle. Modelled extents run from −210.271 to −180.619 along Garden X and 92.459 to 139.653 along Garden Y. Corner displacements are under 0.10 m. The old inventory extrusion has grade 84.2256 m and a uniform top 106.9609 m. Its height is 2.826 m above the median raised roof sample.

Nearest [NRCan 1 m surface pixels](../../References/Terrain/2_3-mosaic-1m-dsm-crop.tif) were sampled after converting integer Garden points to EPSG 3979. These are returned surfaces including roof features. The separate main membrane, caps and raised section use the two dominant plateaux. Upper limits in this table are exclusive.

| Area | X interval | Y interval | Samples | Median Z | 5th–95th percentile |
|---|---|---|---:|---:|---:|
| East roof | −191 to −183 | 95 to 136 | 328 | 99.338 | 99.289–99.420 |
| North roof | −209 to −183 | 125 to 139 | 364 | 99.374 | 99.285–99.695 |
| Upper roof | −207 to −194 | 100 to 121 | 273 | 104.135 | 102.536–104.329 |

Door probes originate two metres outside each [UBC entrance](../../References/Buildings/ubcv_building_entraces.geojson) along its side normal, 1.25 m above local grade. Positive signed differences mean the ray travels farther than two metres to hit the visible assembly. Door 707 has one leaf in the data but the photographs show a pair. Secondary doors use the catalogued positions along their walls. The north exits in particular may involve unrecorded recesses, steps or landings.

| Feature index | Garden X, Y | Side | Wall-normal error |
|---|---|---|---:|
| 707 | −188.709, 92.506 | South | +0.508 m |
| 1314 | −182.415, 141.053 | North | +1.247 m |
| 1315 | −184.805, 138.660 | North | −1.160 m |
| 1316 | −195.264, 141.288 | North | +1.482 m |
| 1317 | −200.800, 139.603 | North | −0.217 m |
| 1318 | −210.201, 101.475 | West | −0.237 m |
| 1319 | −180.526, 99.479 | East | −0.074 m |

## Ground and testing

[Hardscape 692](../../References/GIS/ubcv_landscape_hard.geojson) and [UBC pedestrian routes](../../References/GIS/ubcv_routes.geojson) establish the approach to door 707, the covered way and the westward stairs. The three plane-tree beds follow [landscape polygons 2762, 2768, 2774](../../References/GIS/ubcv_landscape_soft.geojson). The source route through the middle bed conflicts with existing London plane 1436. The tested stair line stops before the rim. Maintain the existing survey trees and detour around the bed when continuing west. The 24 treads are estimated along a continuous sloping terrain collider. A 2,520-point comparison at the nominal 16 mm paving offset found 3–133 mm of relief from the underlying slope. Individual risers still require on-site measurements.

Blender 4.5.10 with linked v014 survey tiles validated 11 meshes. The in-memory Godot stream has 84,753 triangles, 32 box colliders and 6,557,100 bytes. All 88 slit probes reach glass or blinds first, 194–211 mm inside the face. The camera centre reaches the glazed stair at 18.065 m. The four route centrelines clear new box bounds by 0.911, 1.748, 1.228 and 0.777 m respectively over 101 samples each. Renderer and walk checks belong to the integrated v020 run. Full exterior review remains open.

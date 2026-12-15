# Robert H. Lee Alumni Centre · 6163 University Boulevard

ALUM / VBL10256, SEC_006_012. Build [UniversityStudies_Alumni](../../Scripts/UniversityStudies_Alumni.py)
as `AlumniMall` and retire only `BLD_ALUM_RobertHLeeAlumniCentre_Blockout`
and `ALUM | Campus envelope`. The three occupied exterior levels include
the corner stair volume. The basement and the internal link of route 1695
are outside this study.

## Site geometry

The [UBC building inventory](../../References/Buildings/ubcv_buildings.geojson)
gives an area of 1,179.732 m² and a 155.642 m perimeter. All nine outer
corners were retained. The rounded plan check has a 0.605 mm maximum error
and the v017 mesh match is within 0.573 mm, relative to the file coordinates.
The data's absolute survey tolerance is unknown. The Garden frame is rotated
28° at CLCK in EPSG 32610 at origin E 481536 N 5457152. The closest point of
the adjoining Nest is 8.788 m away.

The [three entrance points](../../References/Buildings/ubcv_building_entraces.geojson)
all lie inside the overhanging upper perimeter. The depth of recess below
is the shortest distance from the GIS point to that perimeter. Door datums
fit the source coordinates within 0.6 mm in plan. Frame faces project forward.

| Row | Garden x, y | Recess in m | Exterior access |
|---|---|---:|---|
| 263 | 144.570, −272.205 | 2.905 | Corner terrace, steps to west and south |
| 313 | 164.394, −255.796 | 1.664 | North doors on route 1675 |
| 525 | 164.307, −275.686 | 1.755 | Main entry and stairs on routes 1688 and 1692 |

The four-leaf south entrance is one mapped group. The number of leaves
on the secondary doors is estimated. An additional east door pair comes
from photography. The [arrival path 1690](../../References/GIS/ubcv_routes.geojson)
slopes 1.49% towards the east, fitted to the existing terrain at the low end.
The stair and slope share a landing at 86.641 m. The three main risers and
outer rails follow the south survey. The west stair counts and run are
estimated from the photographs and local terrain. Low retaining concrete
follows [planting rows 4064 and 4177](../../References/GIS/ubcv_landscape_soft.geojson).
Existing bollards and tree points remain linked.

## Height checks

The GIS height of 16.30 m above the project grade of 86.5608 m yields a
parapet at 102.8608 m. The [UBC 2021 LiDAR structure service](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0)
gives VBST10319 the same height with a different base of 85.99 m. Its
derived top is 102.29 m, 0.571 m below the modeled parapet and close
to the median roof surface. The [2012 DP10033 elevations](https://planning.ubc.ca/sites/default/files/2020-02/alumni%20elevations_0.pdf)
give general levels at 86.50, 91.50, 97.50 and 101.50 m and a 106 m
mechanical limit. The [permit record](https://planning.ubc.ca/alumni-centre)
and [UBC Facilities](https://facilities.ubc.ca/projects/projects-on-campus/completed-projects/robert-h-lee-alumni-centre/)
document the design and the 2015 opening. The as-built roofline uses the
GIS height and [2 m DSM](../../References/Terrain/terrain_info.json).

| Surface | Raster cells | Median m |
|---|---:|---:|
| Main roof | 50 | 102.199 |
| West screen | 4 | 103.387 |
| Eastern plant | 10 | 103.838 |
| Central unit | 3 | 104.015 |
| Stair roof | 7 | 102.883 |

Exact screen offsets, the apparent upper setback at the west edge and
the junction between the mechanical roof and the glass perimeter remain
uncertain. The outer west glass currently continues to the full parapet.

## Photographs and materials

The [UBC Properties Trust daylight view](https://ubcproperties.com/wp-content/uploads/2023/08/IMG_3336_3opt-1024x674.jpg)
shows the west return with a deep soffit and narrow glass joints.
The [south view at dusk](https://ubcproperties.com/wp-content/uploads/2023/08/IMG_4447_2opt-1536x768.jpg)
locates the knee in the upper glazing, horizontal spandrels and the long
arrival path. [HCMA's corner view](https://hcma.ca/wp-content/uploads/2023/08/Case-Study-Trio-Large-2-1024x575.jpg)
and [east end at night](https://hcma.ca/wp-content/uploads/2023/08/Case-Study-Full-Width-2-1024x681.jpg)
show the glazed turns and changes in panel height.
[The architects' description](https://www.archdaily.com/785192/robert-h-lee-alumni-centre-kpmb-architects-plus-hughes-condon-marler-architects)
identifies the pale concrete masonry on the service block.
[Canadian Architect](https://canadianarchitect.com/robert-h-lee-alumni-centre-at-the-university-of-british-columbia-opens/)
describes the variable white frit and the western red cedar soffit. The
model uses narrow physical stripes over glass with different spacing
between the public and service faces. The texture density and unit grid
are visual estimates. No reference imagery is bundled.

The team's [UBC Studios north station E12](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3c6YWg&heading=133.24&pitch=14.18&fov=84)
from July 2019 resolved at (148.475, −238.083), 1.065 m from the requested
position. It locates a long slit in the masonry, bicycle racks, dark
doors, banded paving, low walls and trees. The [south view](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3cLWdA&heading=329.26&pitch=8.42&fov=84)
from July 2019 snapped 30.534 m to (167.957, −282.618), much closer to the
stairs. The white raised letters, dark timber fascia, door group and ramp
are visible here. [The November 2019 eastern view](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICMsJXZigE&heading=257.37&pitch=7.47&fov=84)
resolved at (209.478, −294.428), 8.235 m from the requested station.
The narrow vertical slit and grey service doors were fitted visually.
The east call box, blue sign in the south planting, exact loading door
widths and definitive rack count are outstanding checks.

## Validation

Run `.venv/Scripts/python.exe -B UBC_Campus/Scripts/UniversityStudies_Alumni.py`
for the reproducible GIS, DSM and camera offsets. The Blender 4.5.10
unsaved test on v017 passed mesh validation and project stream checks.
It produced 45 objects, 67,711 triangles, 31 collision shapes and a
5,165,204-byte stream. Geometry includes 505 glazing and spandrel units,
3,843 ceramic bands, 8,132 block faces, 10 treads, 622 paving tiles and
17 cycle hoops. Inspect `AlumniSouth` from (151.108, −314.403) and
`AlumniSquare` from (127.834, −234.305). Test the west and south stairs,
north entry and eastern slope in both directions in the integrated run.

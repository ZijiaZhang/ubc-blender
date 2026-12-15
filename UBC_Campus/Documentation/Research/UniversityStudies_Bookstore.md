# UBC Bookstore and NCE · 6200 University Boulevard

BOOK / VBL10065. Use [UniversityStudies_Bookstore](../../Scripts/UniversityStudies_Bookstore.py)
to build `BookstoreMall`. Retire `BLD_BOOK_UBCBookstoreNCE_Blockout` and
`BOOK | Campus envelope`. Retain the original terrain, tree points, BIOL
and MSL. The north and east pedestrian faces have the strongest references.

## Site and adjoining buildings

The [UBC building plan](../../References/Buildings/ubcv_buildings.geojson)
projects to 2,830.865 m² in the Garden frame. The origin is EPSG 32610
E 481536 N 5457152 with a 28° rotation about CLCK. The GIS perimeter has
26 points. Blender retained 25, omitting one intermediate point on MSL.
The rounded ring differs from the source by at most 0.551 mm, and the
retained corner match in v017 is within 0.949 mm. These measure file
alignment. The accuracy of the underlying survey is unknown.

Biological Sciences shares 14.710 m of wall on the west side, from
(46.443, −310.315) to (46.446, −325.025). The ground-level link follows
[route 2855](../../References/GIS/ubcv_routes.geojson) between the party
line and a recessed wall at x 48.347. Michael Smith Laboratories touches
44.348 m along the south side and returns 9.093 m up the east side. The
NCE landing ends at y −356.55, 0.16 m clear of that return. The NCE and
Community Safety occupancy polygons do not define separate roof heights.

The [entrance points](../../References/Buildings/ubcv_building_entraces.geojson)
support recessed doors. Offsets below are in plan, measured to the model
door datum. Hardware and metal trim project beyond it.

| Source row | Distance from outer footprint in m | Offset from door datum in m | Treatment |
|---|---:|---:|---|
| 526 | 1.624 | 0 | East Mall, route 702, one mapped group with paired glazed leaves |
| 258 | 0.336 | 0.206 | Upper north patio |
| 73 | 0 | 0 | Return below the running bond wall |
| 75 | 7.336 | 0.170 | Ramp and double leaf, shifted north to clear MSL |
| 76 | 2.527 | 0 | Stair to the shared landing |
| 291 | 0.532 | 0.419 | West return |
| 290 | 0.845 | unresolved | Point falls inside the adjoining BIOL footprint |

The east ramp and four steps follow routes 531 and 536. Their fit to
the terrain gives a 5.04% running slope and a landing elevation of
88.825 m. The stair count here and the depth of the covered passage
are estimates. Continuous inclined collision supports the individual
treads. The three north risers are visible in photography.

## Heights and architecture

The [UBC development permit](https://planning.ubc.ca/ubc-bookstore)
includes [floor plans and elevations A101, A102 and A201](https://planning.ubc.ca/sites/default/files/2020-02/Floor%20Plans%2C%20Elevations%20%2B%20Sections.pdf#page=3).
These give the extension datums of 86.800, 90.400, 91.850 and 93.850 m.
The outer north glazing spans 25.775 m with a 15.05 m east return.
The plan's 40 m frontage exceeds the GIS edge by 0.481 m. The masonry
absorbs that difference while the northeast corner stays pinned to GIS.
Door sills follow the local terrain, with no adjustment to the site datum.
[UBC Facilities](https://facilities.ubc.ca/projects/projects-on-campus/completed-projects/bookstore-expansion-and-renovation/)
dates completion to August 2014.

The [NRCan terrain package](../../References/Terrain/terrain_info.json)
supports the roof segmentation below. The previous mass at 109.755 m
would conceal the lower extension. The 2 m DSM cell medians include
edge contamination, mechanical equipment and parapets.

| Sample | Cells | Median elevation m |
|---|---:|---:|
| North extension | 20 | 93.908 |
| Café | 17 | 92.555 |
| West block | 23 | 101.053 |
| Centre plant | 68 | 104.212 |
| Southwest wing | 31 | 93.912 |
| Southern link | 19 | 100.933 |

[Ema Peter's exterior survey for UBC Properties Trust](https://ubcproperties.com/project/ubc-bookstore/)
shows the [recessed storefront](https://ubcproperties.com/wp-content/uploads/2023/08/UBC-Bookstore-1-Photo-Credit-Ema-Peter.jpg),
[long north façade](https://ubcproperties.com/wp-content/uploads/2023/08/UBC-Bookstore-8-Photo-Credit-Ema-Peter-1536x878.jpg)
and [frit detail](https://ubcproperties.com/wp-content/uploads/2023/08/UBC-Bookstore-2-Photo-Credit-Ema-Peter-1536x878.jpg).
[Fast + Epp](https://www.fastepp.com/portfolio/university-of-british-columbia-bookstore-renovation-and-expansion/)
describe the roof panels. Individual fir boards and light strips form the
soffit. Short ceramic strokes approximate the printed words at street distance.
Glazing is exterior reflection material. The fascia lettering is mesh type.
The white paint, mortar, joints and aging use project materials.

## Street View calibration

The team's July 2019 UBC Studios [northeast panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_cz5Fg&heading=153.39&pitch=5.46&fov=75)
at 49.2653596, −123.2504815 projects to (99.008, −304.227). It confirms
the open corner beneath the projecting glass, lime patio furniture,
dark bollards and a hydrant. The [westward view](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_cz5Fg&heading=224.53&pitch=5&fov=75)
shows the short terrace stair and a paired door. The [East Mall view](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_Yj3jwE&heading=243&pitch=5&fov=84)
at 49.2651664, −123.2502945 projects to (100.853, −329.584), just
0.232 m from F15. It places 12 bike hoops beside painted brick,
a dark address plate and raised white store lettering.

The [south request](https://www.google.com/maps/@?api=1&map_action=pano&pano=bp9KYMpesSgCWuP0f2te2g&heading=336)
resolved 23.598 m away on Biological Sciences Road in August 2024.
The [west request](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDq8_3HoQE&heading=63)
resolved 39.760 m away in the Main Mall median in August 2016. These
were poor views of the service façades. The occluded west passage,
loading bay walls, rear fenestration and roof services still need direct
photographic checks. Furniture positions, frame spacing and letter sizes
are visual estimates. No photographic or map textures were imported.

## Reproduction

Run `.venv/Scripts/python.exe -B UBC_Campus/Scripts/UniversityStudies_Bookstore.py`
for the GIS, DSM and station checks. The unsaved Blender 4.5.10 test
on v017 passed mesh, collider and project export checks with 95 objects,
63,590 triangles, 79 colliders and a 4,841,864-byte geometry stream.
The build counts 122 panes, 6,013 brick faces, 7,681 frit marks, 425
paving panels, 11 patio sets and 12 bike hoops. Inspect `BookstoreNorth`
from (75.224, −289.778) and `BookstoreEast` from (103.307, −323.261).
Check the north and east storefronts, both NCE approaches and the BIOL
link during the integrated walk tests.

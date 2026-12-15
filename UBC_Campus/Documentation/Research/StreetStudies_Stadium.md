# Stadium Road and the south Greenway gateway

[StadiumDriveway](../../Scripts/StreetStudies_Stadium.py) connects West Mall to the bend below the athletic fields and the western approach to East Mall. StadiumGate looks north toward the pergola. StadiumDrive faces east along the retained sidewalk. Both use a 1.64 m pedestrian eye. **Production status** — geometry and cameras authored. Testing and rendered review pending.

## Evidence

[UBC geospatial data](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) supplies hardscape 197 (road), 358 (sidewalk), 458 (Greenway) and 43 (driveway). The [routes](../../References/GIS/ubcv_routes.geojson) snapshot provides longitudinal alignments 5065 and 4756, sidewalk 2886 and 2954, Greenway 5422 and crossing 5423/1384. Soft landscape 14240 and 8679 fix the north face of the apron. Bed 10523 defines the curved wall at the opposite corner. Routes, buildings and bollards use zero-based file positions, hardscape and planting use OBJECTID.

These Google Street View captures date to August 2024. Positions are returned camera geotags transformed to Garden metres. They carry unknown registration error. Road and planting boundaries control placements where the imagery is ambiguous.

| View | Garden position | Visible features |
| --- | --- | --- |
| [Greenway from the driveway](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25576236%2C-123.24532066&heading=335&pitch=-3&fov=90) | −80.758, −1427.026 | Two stone piers, projecting timbers, masonry planting walls, low foliage, bollards and blue directory |
| [Across the driveway](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25576236%2C-123.24532066&heading=62&pitch=-3&fov=90) | Same capture | Zebra bars, stop line, pale tactile pads and curb inlet |
| [Back toward the crossing](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25584524%2C-123.2450611&heading=246&pitch=-5&fov=84) | −54.981, −1422.399 | Navy parking signs, globe lamps, jointed sidewalk and tapering yellow paint |
| [East along the bend](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2559905%2C-123.2442789&heading=59&pitch=-8&fov=85) | 4.797, −1435.450 | Dark retained edge, narrow sidewalk, faded centre stripe, transverse bitumen repairs |
| [West from the eastern approach](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25651805%2C-123.24319526&heading=247&pitch=-6&fov=88) | 96.061, −1422.679 | Maximum 30 sign, pitched grass verge, hydrant and grate |
| [West Mall end](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25525251%2C-123.24677418&heading=63&pitch=-8&fov=91) | −194.652, −1422.042 | Continuous yellow stripe through the unpainted junction and curb beside the walk |

## Interpretation

The southern gate echoes the [Jim Taylor Park gate](StreetStudies_Thunderbird.md). Its opening follows the roughly 5 m neck in hardscape 458. Timber spacing, block sizes, vine growth, luminaires and curb heights are estimates. The bollard record at position 155 describes four posts. The scene retains the surveyed post when present and supplies the outlying three. The directory uses locally simplified UBC buildings 17, 122, 234, 304, 305, 325 and 334. The title is a geographic label. Small print and crest artwork remain unresolved.

Curb returns leave the zebra and driveway open. The low retaining walls, lamp standards, pier cores, signs and side posts carry box proxies. Surface markings and tactile studs use existing ground for contact. This study stops before the full East Mall intersection.

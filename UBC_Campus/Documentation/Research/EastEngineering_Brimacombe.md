# Brimacombe Building and Engineering Lane

[BrimacombeMall](../../Scripts/EastEngineering_Brimacombe.py) · VBL10066 · 2355 East Mall

## Survey

The [UBC building inventory](../../References/Buildings/ubcv_buildings.geojson) combines [AMPEL and QMI](../../References/Buildings/ubcv_subbuildings.geojson) as one parent feature. AMPEL is VSBL10083 and QMI is VSBL10093. Their shared internal survey boundary enters at Garden (94.619, −708.625) and exits at (94.802, −729.184). Use the parent ring for the street perimeter. The QMI subbuilding extends about 0.23 m less far east at the southern tip. The 33 parent vertices reprojection check in Blender compares to the v014 block and reports a maximum plan discrepancy of 0.63 mm. This measures registration of the source ring. Actual cladding, awnings, setbacks and roof details have lower accuracy.

I used the Garden frame, UTM 10N origin (481536, 5457152) and absolute elevations. The 1 m [HRDEM DSM](../../References/Terrain/2_3-mosaic-1m.json) was sampled in EPSG 3979 by reprojecting points from EPSG 32610. The tallest survey block vertex is 121.832 m. That height is reserved for the upper plant above AMPEL where the raster reaches 120.98 m near (62, −716). The centre of the arched roof is about 119 m and the west wing steps down first to 108 m then to 101 m. The east laboratory roof and equipment appear around 113–118 m. The new exterior uses separate volumes for these heights. The eave and crest profiles are fitted estimates.

The [entrance layer](../../References/Buildings/ubcv_building_entraces.geojson) uses zero-based rows here. The points are projected independently of the older volume.

| Door group | GIS row | Distance from model door centre in plan |
|---|---|---|
| East Mall main | 371 | <1 mm, 0.589 m inside the upper wall |
| South QMI | 220 | 0.468 m |
| South AMPEL | 1135, 1136, 1137 | 0.590, 0.511, 0.474 m |
| Court wall | 1138, 1139, 1140 | 0.460, 0.471, 0.562 m |
| Engineering Road west | 1141, 1142, 1143 | 0.117, 0.074, 0.091 m |

Row 1134 falls behind the re-entrant corner of the court. Its width, access level and exterior status are unresolved. No door was added there. Service doors on the court and main south elevations follow the wall plane where the surveyed centre falls behind the wall. Field verification is still needed.

## Visual references

- [UBC University Archives](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/ampel/) describes the original 1995 Hemingway Nelson building, the light sandblasted frame, sunshades and curved roofs. The west wall was checked against July 2019 [F06](https://www.google.com/maps/@?api=1&map_action=pano&pano=-biSScnfGnxpy4RITR_OGg&heading=88.95&pitch=20.89&fov=84) and a [2022 reverse angle](https://www.google.com/maps/@?api=1&map_action=pano&pano=1cmQkviSZ3E4bhjXdvBmVg&heading=130.33&pitch=15&fov=84). Six full bays, a short return, narrow opening lights, pale green spandrels, brushed rail and braced exhaust frames are visible. The F06 coordinate projects to (22.880, −714.987) and supplies the west camera station. Its orientation was adjusted slightly to inspect the top of the single-storey band.
- The [north facade](https://www.google.com/maps/@?api=1&map_action=pano&pano=2S_p44MEgpaWY6iEdQ539g&heading=146.97&pitch=14.56&fov=84) shows a four-storey glazed grid including the ground floor, low opening lights, double beams paired at the columns and narrow tension supports. The [engineering walkway](https://www.google.com/maps/@?api=1&map_action=pano&pano=cr7xOcGOO2rh5b3gHpLoBA&heading=316.39&pitch=15&fov=84) is visible from below and from [East Mall in 2024](https://www.google.com/maps/@?api=1&map_action=pano&pano=f_PRXTSMxUrbyA-hXCIY8Q&heading=236.26&pitch=30.53&fov=84). The GIS block has a notch at x 51.92–55.17 m. The DSM shows a matching elevated deck near 104 m crossing the lane, turning west at y −686.6 m to meet CEME. Beam depths, supports in the verges and pipe spacing are approximate. The Google positions are camera guides only. No survey correction was inferred from stitching or perspective.
- [DP14001](https://planning.ubc.ca/quantum-matter-institute), including [A4.01–05](https://planning.ubc.ca/sites/default/files/2019-12/DP14001-Elev.pdf), [A1.02](https://planning.ubc.ca/sites/default/files/2019-12/DP14001-Plans.pdf) and the [landscape plan](https://planning.ubc.ca/sites/default/files/2019-12/DP14001-Landscape.pdf), informed the addition's 6.4 m grid, interrupted western return and upper plant enclosure. The built condition in [UBC Properties Trust](https://ubcproperties.com/project/stewart-blusson-quantum-matter-institute-qmi-ampel-brimacombe-expansion/) and [PUBLIC Architecture](https://www.publicarchitecture.ca/projects/ubc-stewart-blusson-quantum-matter-institute) governs the black entrance canopy, paired ground windows, projecting white brick headers, west court seam cladding and divided north returns. The [annual report, page 36](https://qmi.ubc.ca/wp-content/uploads/2024/08/2023-QMI-Annual-Report-.pdf#page=36) also shows the main door lettering.
- Paving and hedge limits are fitted to UBC pedestrian polygon 814 and planting beds 11974, 11975 and 1840. Seven bicycle hoops, two yellow-topped bollards and a domed lamp follow the photograph. Their positions are estimates. The original campus trees remain in place. Individual cladding courses, stains, equipment positions, southern service openings and the canopy fasteners are approximations. The AMPEL south end still needs a current clear view. The walkway is an exterior volume only.

## Checks

The isolated Blender 4.5.10 build with v014 terrain and materials produced 17 meshes, 160,370 triangles and 15 collision objects. All evaluated triangle areas were positive. An in-memory export exercise returned 26 materials and 12,670,552 bytes. With temporary stand-ins for the texture images, the window coordinate pass mapped 490 vertical panes. Camera centre rays intersected the model at 21.39 m (BrimacombeFront), 9.61 m (BrimacombeWest) and 8.96 m (EngineeringBridge).

The seven planned walking lines were sampled at 125 stations each and four heights above the terrain. The minimum distance to new collision geometry was 0.517 m beside the narrow west rail, 0.715 m near the main door. The check excludes adjacent modules. Integrated controller runs and actual preview inspection are separate checks.

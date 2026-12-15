# Brock Hall

**Production handoff · pending user testing**

The [BrockHall module](../../Scripts/NorthArts_Brock.py) concerns VBL10331 at 1874 East Mall. `BrockFront` faces the original hall across East Mall. The 1939–40 western building, later stages and the 1991–93 Student Services addition are described in [University Archives](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/brock/). Brock Commons and the former Annex are separate from this footprint.

## Western elevation

The [UBC Centennial photograph of 2 August 1949](https://100.ubc.ca/wp-content/uploads/2015/08/Brock-Hall-showing-totem-pole-and-garden-NO-NAME-OF-PHTOGRAPHER-Date-Created-August-2-1949-813x650.jpg) shows seven high windows, a stone base, two end stairs and a pitched roof. [Bob's 14 March 2007 view](https://www.flickr.com/photos/bobkh/422429274) shows stained timber frames, vertical posts supporting a suspended timber screen, rough masonry and a chimney. A [frontal image from 8 June 2025](https://www.flickr.com/photos/cmhpictures/54837858415) resolves the corner bays, globe lamps and large conifers in front. The pole and its carved artwork remain unmodeled. No source photograph is embedded.

[UBC landscape polygons](../../References/GIS/ubcv_landscape_soft.geojson) 2929 and 12076 establish the planting strips. The model leaves existing tree positions intact, including cedar records 4529 and 4530 and vine maples 4650, 4531 and 4532. Court rocks, furniture, coping, paving joints and window-bar thicknesses are estimates. The west, north, east and south [review stations](../Facade_Routes.csv) are planned viewpoints. Direct attempts to open [Street View](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26838401,-123.25292111&heading=63.70&pitch=5.48&fov=84) and [satellite oblique](https://www.google.com/maps/@49.2686388,-123.25206211,76a,35y,28h,50t/data=!3m1!1e3) returned no usable view. North, south and east window treatments remain provisional.

### South approach

The campus calibration pass subsequently located two July 2019 UBC Studios panoramas showing [East Wing signage, three yellow bollards and a raised planter](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDanbSv3wE&heading=356.91&pitch=14.10&fov=84) and [benches on both sides, loops for bicycles and two pale round posts](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_enrrAE&heading=356.91&pitch=14.10&fov=84). The glazed entrance is recessed beneath a pale header. The current south opening is a plan-based placeholder. A separate approach pass is needed to incorporate these observations. The east panorama landed at a stairwell and provided no reliable exterior elevation.

## Placement and heights

Recover all 101 exterior corners from the existing [UBC building survey](../../References/Buildings/ubcv_buildings.geojson) and transform to Garden metres through the inverse clock tower frame in Blender. The project UTM origin remains (481536, 5457152), EPSG 32610. The shell area must agree within 0.15 m² of 3602.91 m². The [UBC subbuilding boundaries](../../References/Buildings/ubcv_subbuildings.geojson) VSBL10174 and VSBL10173 put the west–east division between Garden X 165.417 and 165.513. The roof split uses X 165.46. The lower collision surface retains the actual plan and extends below the falling ground on the northeast.

Current [entrance features](../../References/Buildings/ubcv_building_entraces.geojson) 710 and 365 are (176.770, 52.508) and (176.631, 98.847). The south pair sits at the surveyed rounded bay, 1.81 m farther out than point 710 before the frame projection. The north opening is within 0.06 m of the plan point before projection. Entrance recess and opening details need confirmation. The two historic western openings are visual estimates.

Sample the [one metre DSM](../../References/Terrain/2_3-mosaic-1m-dsm-crop.tif) at integer Garden coordinates in the listed intervals, excluding upper bounds. Convert to EPSG 3979 and take nearest-pixel heights. Returns include trees and the historic roof edges. The 100.867 m inventory top is closest to the chimney stacks. The model uses a 97.097 m ridge and an eave at 91.538 m fitted to the rise across the hall.

| Area | X interval | Y interval | Pixels | Median Z | 5th–95th percentile |
|---|---|---|---:|---:|---:|
| South pavilion | 139 to 145 | 48 to 58 | 60 | 92.607 | 92.465–98.259 |
| North pavilion | 139 to 155 | 94 to 101 | 112 | 92.473 | 92.421–92.762 |
| Ridge | 147 to 149 | 61 to 91 | 60 | 96.721 | 96.260–97.128 |
| Connecting roof | 158 to 166 | 64 to 90 | 208 | 89.730 | 88.762–91.585 |
| Raised eastern roof | 173 to 181 | 68 to 84 | 128 | 98.134 | 97.425–98.313 |
| Main eastern roof | 184 to 197 | 38 to 94 | 728 | 93.923 | 93.844–94.001 |
| Eastern bow | 199 to 203 | 65 to 83 | 72 | 94.023 | 93.929–94.096 |

## Checks

Blender 4.5.10 loaded the v014 survey and evaluated the module. Eleven meshes validated cleanly with one 400-triangle survey collider and two lamp boxes. The in-memory Godot export contains 102,964 triangles and 7,865,968 bytes. The camera ray reaches the timber window assembly at 23.334 m and clears the ten sampled survey trees. Four centre lines at 101 positions each clear the nearest new solid by at least 1.162 m. These tests cover the East Mall and courtyard paths, the south entrance and the north approach. The west end stairs are visual relief and need separate landing and collision measurements. Full exterior approval remains open.

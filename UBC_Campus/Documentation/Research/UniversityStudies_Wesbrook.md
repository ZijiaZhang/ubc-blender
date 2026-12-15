# Wesbrook Building · 6174 University Boulevard

**Production stage, pending testing.** WESB / VBL10266 in SEC_006_012.
[UniversityStudies_Wesbrook](../../Scripts/UniversityStudies_Wesbrook.py)
provides `WesbrookMall` and the exterior views `WesbrookFront`,
`WesbrookMallView` and `WesbrookRamp`. The two blocks share a single
inventory entry. Only its original blockout and campus envelope are
superseded.

## Plan and levels

The [UBC plan](../../References/Buildings/ubcv_buildings.geojson)
gives two distinct perimeters totaling 2,883.17 m². The script uses
millimetre-rounded Garden vertices with the 28° orientation at CLCK and
the project origin E 481536 N 5457152 in EPSG 32610. The main V has
33 corners, including two rounded returns approximated by their survey
chords. The detached annex has 12. A uniform 19.34 m above the existing
grade would put both roofs at 107.927 m.

The [UBC historical structure layer](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0)
gives separate base and height pairs. VBST10340 rises 19.34 m from
87.022 m and VBST10339 rises 7.295 m from 86.505 m. The modeled main
plant reaches 106.362 m, while the low annex parapet reaches 93.800 m.
The [surface model](../../References/Terrain/terrain_info.json)
places the main roof near 103.1 m. Vent heads, plant locations and
parapet thicknesses are estimates. Both blocks retain their published
footprint. The main entrance is recessed within its upper perimeter.

## Building evidence

[UBC Archives](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/wesbrook/)
identifies the 1949–51 building's concrete frame and granite veneer.
The [1950s East Mall photograph](https://nursing.ubc.ca/sites/default/files/inline-images/bldg-wesbrook-building-1950s-1.0020890.jpg)
shows 13 window bays between tall glazed stair towers, a low strip of
basement windows, a stone-faced diagonal entrance with horizontal
canopies, and a stair approach from the side. The age of the photograph
limits confidence in the current frame divisions and hardware.
[UBC Facilities](https://facilities.ubc.ca/resources-categories/green-zone/)
lists the 1983 annex separately. The [capital plan](https://bog3.sites.olt.ubc.ca/files/2024/06/6.1_2024.06_UBC-Five-Year-Capital-Plan-2025-2026-to-2029-2030.pdf#page=18)
discusses future redevelopment. The modeled condition retains the
existing buildings visible in the campus imagery.

The team's [southern oblique](https://www.google.com/maps/@49.2642855,-123.2490536,103a,35y,39.47t/data=!3m1!1e3)
and [second oblique](https://www.google.com/maps/@49.264391,-123.248919,111a,35y,39.47t/data=!3m1!1e3)
show a blind pale annex with a membrane roof, a raised mechanical room
with three light vents, a square chimney and an orange panel. The
rear eastern wing has about eight bays of three lights each. The
[August 2024 Boulevard panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=7y21eGtewskf-BRRpvttCw&heading=190&pitch=12)
shows the tall glazed end cap. The rear ramp is screened by hedges.
The [July 2019 north view](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_fyZwwE&heading=151&pitch=4)
shows a bank with a timber seat beside the boulevard. Its modeled
length of roughly 18 m follows the northern boundary of planting area
4012. Seat joints, height and end positions are approximate.

## Entries

[Door records](../../References/Buildings/ubcv_building_entraces.geojson)
208, 314, 367–370, 384 and 548 locate the eight entrance groups.
The [August 2024 East Mall view](https://www.google.com/maps/@?api=1&map_action=pano&pano=sPT2HP-Hfg0g5yHUkEBFUw&heading=61&pitch=-2&fov=32)
suggests a glazed timber pair on three shallow steps at 367, differing
from the single leaf recorded by GIS. Point 366 lies 20.84 m beyond the
Wesbrook footprint at the Cunningham link. It has been left out here.

The [route layer](../../References/GIS/ubcv_routes.geojson) marks
6787 and 6788 as stairs, linking 6789 and 6790 on the raised approach.
The approximate 90.04 m surface across the approach agrees with the
archive photograph. A stair at each end of the terrace serves a level
central approach to the four leaves at 384. Route 7392 provides the
rear ramp alignment to accessible door 548. Stair widths and counts,
the 89.954 m rear threshold, rail details, granite coursing, signs and
equipment remain estimates. Side and rear window arrangements have
lower confidence than the East Mall facade. Imagery was used only
for visual research.

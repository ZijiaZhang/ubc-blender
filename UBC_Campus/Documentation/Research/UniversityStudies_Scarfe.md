# Neville Scarfe Building · 2125 Main Mall

VBL10095 / SCRF, Education Library VSBL10284, SEC_005_011. Exterior study in
[UniversityStudies_Scarfe.py](../../Scripts/UniversityStudies_Scarfe.py).
The central and southern roofs differ by up to 16.49 m from the old 114.593 m
single extrusion. Retain that source and the inferred SCRF envelope in the
hidden survey collection when installing `ScarfeMall`. No interior work.

## Geometry and position

The pinned [UBC outlines](../../References/Buildings/ubcv_buildings.geojson)
and [library section](../../References/Buildings/ubcv_subbuildings.geojson)
measure 5,311.634 m² and 1,212.270 m² in EPSG 32610. Both agree within 0.63 mm
with the stored millimetre plan. The module resnaps the ring to the 58 actual
Blender survey corners, maximum change 1.09 mm. The basis is the existing
Garden frame rotated 28° about CLCK, project origin E 481536 N 5457152.
One scene unit equals one metre. These are file alignment checks. The
geospatial accuracy of the reference itself is unknown.

Reproduce the plan, doors, path fit and height samples from the repository root
with `.venv/Scripts/python.exe -B UBC_Campus/Scripts/UniversityStudies_ScarfeGIS.py`.
All elevations below are in CGVD2013 metres, sampled from the project's
[NRCan surface grid](../../References/Terrain/terrain_info.json). The table
uses interior roof samples on the existing 2 m grid. The projected wall lines
and roof subdivisions are estimates supported by the surface model.

| Wing | Cells | P10 | Median | P90 |
|---|---:|---:|---:|---:|
| University Boulevard classrooms | 149 | 105.232 | 105.433 | 105.968 |
| Northern plant room | 27 | 108.658 | 109.646 | 109.725 |
| Teaching block | 72 | 105.171 | 105.188 | 105.246 |
| Central plant room | 23 | 106.851 | 108.726 | 108.858 |
| Main Mall theatre | 31 | 98.056 | 98.100 | 98.422 |
| South lounge | 22 | 98.801 | 99.053 | 100.368 |
| Offices | 33 | 113.118 | 113.151 | 113.670 |
| Office plant room | 6 | 117.054 | 117.283 | 117.461 |
| Library south slope | 16 | 101.973 | 102.460 | 102.839 |
| Library north ridge | 9 | 105.491 | 105.804 | 105.960 |

## Elevation references

The [UBC Scarfe life cycle study, sections 1.1–1.5](https://sustain.ubc.ca/sites/sustain.ubc.ca/files/seedslibrary/LCA%20of%20Scarfe%20Cover.pdf#page=5)
describes the low theatre, the overhanging upper storeys, enamel and concrete,
and rooftop plant room from the original drawings.
[Education department wayfinding](https://edcp.educ.ubc.ca/contact-us/) and
[the ECPS site plan](https://ecps.educ.ubc.ca/files/2013/10/Neville-Scarfe-Building-MAP.pdf)
locate the office wing to the south. The
[1995 addition](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/nevillescarfelibr/)
has a glazed end and folded overhang visible from
[Biological Sciences Road, Xicotencatl, 2013](https://commons.wikimedia.org/wiki/File:Biological_Science_Road_UBC.jpg).

The white running bond, railing profiles, terrace and three relief positions
come from the [UBC entrance photograph](https://blogs.ubc.ca/soproject/files/2017/03/Neville_Scarfe-1024x768.jpg).
The relief uses three original geometric placeholders. The
[ECPS autumn view](https://www.flickr.com/photos/ecps-ubc/10564511085)
and [summer view](https://bookcentre.ca/cdn/shop/files/vancouver.jpg?v=1722357904)
show the classroom sign wall, mosaic courses and vines. The
[planning office photos, sections 6 and 7](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/main-mall)
show grass, trees and cycle parking along the Mall. The study uses local
materials. No Google or third-party photo textures were imported.

The project calibration review resolved the following Street View positions.
Offsets measure the change of camera location from the corresponding
[planned station](../Facade_Routes.csv), independent of the façade fit.
Angles are clockwise from geographic north. Keep all shell positions on the
UBC grid, especially at the southern camera where the panorama snapped farther
down the road.

| View | Garden XY in m | Heading | Offset | Observations |
|---|---|---:|---:|---|
| [North · June 2022](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh8e3Rw&heading=148.74) | −165.894, −286.230 | 148.74° | 1.715 m | Three levels, silver infill, white windows, western X frame |
| [East · July 2019](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_dLIuAE&heading=232.1) | −77.189, −348.156 | 232.1° | 2.233 m | Paired runs of silver U racks and a hedge. Shift from stored F14 was 0.493 m |
| [East detail · July 2019](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavcTNEw&heading=232.1) | −101.741, −346.020 | 232.1° | Additional | Raised lettering board, dark canopy and green glazing |
| [South · July 2019](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_eLBZA&heading=352.15) | −143.714, −423.004 | 352.15° | 11.803 m | Ground plus five office levels, X bracing at both ends |
| [West · October 2020](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDqvfiojgE&heading=103.85) | −199.209, −289.462 | 103.85° | 1.535 m | Classroom return, blind ivy wall and bracing. Service canopy and bollards pending |

## Doors and pedestrian approach

Row numbers are zero-based in the project's [entrances](../../References/Buildings/ubcv_building_entraces.geojson)
and [routes](../../References/GIS/ubcv_routes.geojson). The [hardscape](../../References/GIS/ubcv_landscape_hard.geojson)
has OBJECTID 692. Planting bed IDs 2307, 2339 and 11425 constrain the returns.

| Entrance row | Doors | Distance to outer edge | Distance to modeled axis |
|---|---:|---:|---:|
| 524 main | 4 | 2.063 m | <0.001 m |
| 80 | 1 | 0.122 m | 0.228 m |
| 124 | 1 | 0.126 m | 0.232 m |
| 165 | 1 | 1.069 m | 1.174 m |
| 202 library exit | 1 | 4.143 m | 4.250 m |
| 398 | 1 | 1.105 m | 1.211 m |
| 540 | 1 | 0.036 m | 0.070 m |
| 586 | 1 | 1.294 m | 1.401 m |
| 865 | 1 | 1.647 m | 1.753 m |

The landing at 94.096 m serves four leaves centered at (−121.468, −339.768).
The entrance sits under the GIS overhang. Verify the deeper library recesses,
especially row 202. Row 4177 locates the ramp and rows 6886 and 5825 locate
the main and north flights. The 15 risers, railing returns, paving joints and
10.93% model ramp grade are fitted to photographs and the loaded terrain.
The model grade cannot establish real-world accessibility.

## Module check

An unsaved Blender 4.5.10 background build on v017 passed mesh validation,
nonzero triangle tests for mesh colliders, box transform checks and in-memory
encoding through the project's Godot geometry stream. It produced 89 objects,
177,247 triangles and 67 collision shapes. Review cameras are `ScarfeFront`
and `ScarfeMallView`. Integration, Cycles and Godot checks belong to the
assembled release. Pane count, folded roof margins, relief forms, rear service
openings, secondary door setbacks and furniture still require field checks.

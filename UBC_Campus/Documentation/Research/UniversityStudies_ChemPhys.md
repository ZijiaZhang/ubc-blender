# Chemistry Physics Building A · 6221 University Boulevard

CHPH / VBL10327, SEC_005_012. This study covers the concrete building beside
East Mall. The older stone Chemistry façade on Main Mall belongs to a
different record, VBL10328. Build [UniversityStudies_ChemPhys](../../Scripts/UniversityStudies_ChemPhys.py)
into a fresh Blender increment as `ChemPhysMall`. Archive the previous CHPH
mass and its inferred CentralSkin envelope. The study is exterior only.

## Plan and elevations

The [UBC GIS footprint](../../References/Buildings/ubcv_buildings.geojson)
projects to 1,674.543 m². The original project frame uses EPSG 32610, origin
E 481536 N 5457152 and a 28° local rotation around CLCK. The campus
importer retained 48 of 49 points. Removing one intermediate point on the
shared west wall changes the rounded boundary by at most 1.18 mm. The
nearest-corner match to Blender is within 1.004 mm. These are file checks.
Building survey accuracy remains unknown. The adjacent CHEM touches about
18.36 m of the west wall within a 10 mm buffer.

[Entrance row 482](../../References/Buildings/ubcv_building_entraces.geojson)
falls 1.321 m behind the outer step at Garden (68.651, −240.476). The door
center follows that location within 1 mm in plan. Build metadata reports the
northing difference from the west corner of the slightly angled bay, 1.328 m.
The 88.258 m threshold follows terrain. The metal group has a single
registered entrance with paired glazed panels. Verify leaf operation in
the field. [Route 6851](../../References/GIS/ubcv_routes.geojson) runs from
(68.635, −253.621) to (68.651, −240.430). The area rail follows planting
bed 3569 along the sunken lab frontage, with east planters on bed 3521.
Existing tree points and the original terrain are retained.

The NRCan DSM in [the local terrain package](../../References/Terrain/terrain_info.json)
indicates at least three roof levels. The sampled values below are CGVD2013
metres. Four narrow terrace samples are strongly affected by edge interpolation.
The modeled silver wings use a roughly level top near 99.8 m, guided by
the two clearest samples and the continuity of the spandrels in photographs.

| Sample | Cells | Median m |
|---|---:|---:|
| West ridge | 43 | 108.585 |
| South eave | 31 | 105.315 |
| North eave | 30 | 105.596 |
| East services | 14 | 104.452 |
| Silver steps, west to east | 3, 3, 3, 4 | 99.881, 98.267, 99.600, 97.166 |

Run `.venv/Scripts/python.exe -B UBC_Campus/Scripts/UniversityStudies_ChemPhys.py`
for plan checks, sampled cells, quantiles and panorama offsets.

## Visual evidence

* [University Boulevard in May 2009, Leoboudv](https://commons.wikimedia.org/wiki/File:Chemistry_Physics_Bldg_%28UBC-2009%29.jpg)
  shows the deep concrete grid, inclined crest, four stepped silver bays,
  vertical louvre and two groups of metal roof stacks.
* [South-east corner in June 2015, Daderot](https://commons.wikimedia.org/wiki/File:Chemistry_Physics_Building_-_University_of_British_Columbia_Vancouver_-_DSC07653.jpg)
  locates the main path, lawn and stepped planting edge. Earlier parking and
  festival objects were omitted.
* [Weixi Zeng, entrance](https://commons.wikimedia.org/wiki/File:Chemistry-Physics_building,_UBC_-_panoramio_%281%29.jpg)
  and [East Mall return](https://commons.wikimedia.org/wiki/File:Chemistry-Physics_building,_UBC_-_panoramio.jpg)
  inform the two-course metal panels, soffit fixtures, glazed entry group,
  projecting roof services and the ivy beside the vertical recess.
* [UBC Campus Planning, University Commons](https://planning.ubc.ca/sites/default/files/2024-06/UCOM04.jpg)
  gives the opposite angle across the court with the ivy and exhaust shafts.
  No photos or Google imagery were imported into the project.

The project Street View review resolved the [south camera, August 2011](https://www.google.com/maps/@?api=1&map_action=pano&pano=ix-piRi_YGiR5TEB4bkFEA&heading=353.7)
2.243 m from the requested station. Trees obscure the areaway and neighbouring
Chemistry B also appears. A [second south view in June 2022](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh_ejKg&heading=325&pitch=8&fov=84)
resolved at 49.2653232, −123.2510729, 2.244 m from the requested position.
It confirms the warm concrete piers and the light metal bands above the shrubs.
The [west request](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh8-i5AE&heading=89.28)
snapped 49.465 m from the planned point. The June 2022
[UBC Studios view from the Ladha side](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh6eoeA&heading=204.59)
is 14.204 m from the planned east reference. It confirms ivy and the
concrete northeast return. Preserve the GIS survey independently of those
offsets. Rear glazing, plant room offsets, stack diameter and the sunken
planting profile are estimates. The hidden connection to Chemistry B still
needs an updated roof photograph or section.

## Validation

In Blender 4.5.10 on v017, an unsaved build with the project geometry
stream passed mesh validation, nonzero mesh-collider triangles and finite
geometry checks. The test produced 22 objects including 2 cameras, 62,266
triangles, 8 collision shapes and a 4,832,376-byte stream. Review
`ChemPhysFront` from Garden (75.272, −259.951) and `ChemPhysEast` from
(103.745, −238.080). Controller legs run along the door approach and
East Mall. Final render and walk evidence belongs to the integrated batch.

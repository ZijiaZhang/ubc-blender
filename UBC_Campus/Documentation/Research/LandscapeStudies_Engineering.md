# Engineering Road and Stores Road · planting

[EngineeringBeds](../../Scripts/LandscapeStudies_Engineering.py) covers five portions of mapped beds around the Engineering Student Centre and Frank Forward Building. The two inspection cameras are StudentGarden and ForwardGarden. Both eyes are set 1.64 m above the class 17 pedestrian surface. No building, route or tree anchor moves.

## Evidence and limits

- [UBC landscape survey](../../References/GIS/ubcv_landscape_soft.geojson) identifies beds 1878, 1909 and 1924 at the student centre and beds 1761 and 1846 outside Forward. The nearby island 11361 remains lawn. Each new root and four offset probes must land on classified planting, surface 6. The evaluated ground fixes height. The plots are cropped before the two previous shrub rows and before the existing entrance clumps. Small gaps allow for the sign, lamp and surveyed tree positions.
- [UBC Campus Planning courtyard views](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/engineering-student-centre-esc-courtyard), especially [the wood deck](https://planning.ubc.ca/sites/default/files/2024-06/ESCC03.jpg) and [the lawn border](https://planning.ubc.ca/sites/default/files/2024-06/ESCC05.jpg), inform the low planting and continuous hardscape in front of the door.
- At Forward, [UBC Materials Engineering](https://mtrl.ubc.ca/department/contact/) and [Chris Miller’s 2017 photographs](https://www.builtraincity.com/buildings/2017/10/16/frank-a-forward-building) show woody shrubs and climbing foliage around the approach. Compare the original [2019 F19 sightline](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu9MagRA&heading=150.5&pitch=12.88&fov=84) and [observation notes](../Survey_Engineering.csv). Shrub spacing, broadleaf and sedge forms, heights and colours are estimates. The images represent different seasons.
- The two added cameras are model inspection angles. Neither claims registration to a panorama. Existing v017 flight, paving, bicycle rails, ivy and sign remain external to this module.

## Grass and ground checks

The [v017 Blender view](../Previews/v017/StudentFront.png) shows grass reaching into the student centre paving. The [matching street view in Godot](../Previews/v017/GodotAfter/StudentFront.png) has clear paving. Blender scatters on class 0 ground, which survives under some new slabs. The southern Godot grass exporter uses only classes 5 and 7. No existing SouthTurf root fell in the v017 entrance pavement rectangles tested at either building.

The module copies collection 18 membership and two emitter objects into the incremental scene, retaining their original source meshes and names. The geometry nodes apply local selections at instance generation. The student centre mask removes under-paving grass from the courtyard, flight and timber platform. The bed mask prevents duplicate procedural understory beneath the new stems. The original linked v014 library is unchanged.

The ESC mask uses the same long axis and anchor as [Mall_Student](../../Scripts/Mall_Student.py). Blender geometry nodes classified all 5,046 synthetic test positions consistently with the geometric test, including 2,376 excluded positions. This checks the transform and selector, independent of camera and wind.

The [v018 Engineering Design Centre](../../Scripts/EastEngineering_Design.py) east bench apron and south atrium receive separate masks in Garden space. An in-memory count identified 10 and 14 grass emitter points and one shrub emitter point under each area, respectively. SouthTurf had zero roots in these limits. Testing both rectangles against a grid of 9,052 positions produced 788 matches and no disagreements with the geometric test. Only emitter roots are selected. Leaves extending from neighbouring ground still need a visual check.

## Build checks

A temporary Blender 4.5 build on v017 exported 5 meshes, 201,842 triangles, no colliders and 2 cameras. All geometry was finite and all faces had positive area. The materials reuse the existing two-sided Wells summer foliage shader and Patina vertex colours.

| UBC bed | Location | Shrubs | Sedge groups |
| --- | --- | ---: | ---: |
| 1761 | Forward sign and raised lawn | 102 | 274 |
| 1846 | Forward bicycle rack side | 104 | 301 |
| 1878 | Student centre deck side | 39 | 80 |
| 1909 | Student centre east service side | 11 | 30 |
| 1924 | Student centre west path | 51 | 139 |

These are generated clump counts. The actual plants have not been individually surveyed. Recheck appearance and any remaining blade penetration against the integrated renders.

# Abdul Ladha Science Student Centre

2055 East Mall · ALSC · VBL10163 · SEC_005_012 · exterior study

The [Blender module](../../Scripts/ScienceStudies_Ladha.py) replaces the extruded building and the inferred central envelope. Both old objects must remain in the hidden survey archive. Use `LadhaMall` for the Godot collection and `LadhaFront` for the East Mall view. No interior geometry or imagery was imported.

## Geographic controls

The [UBC footprint](../../References/Buildings/ubcv_buildings.geojson) at snapshot 885732d has 18 distinct corners and an area of 343.59 m². WGS84 coordinates project into EPSG 32610 with the project origin of 481536 m east and 5457152 m north removed. Garden coordinates remove the local tower offset (10.44009164, 55.54872128) and rotate the result by −28°. Heights remain in CGVD2013 metres. The maximum difference between the rounded control ring and the v017 Blender survey mesh was 0.00081 m. That checks coordinate conversion only. Physical building accuracy remains limited by the survey, DSM resolution and visual estimates.

|Control|Garden X, Y in metres|Interpretation|
|---|---|---|
|[Main door 762](../../References/Buildings/ubcv_building_entraces.geojson)|86.8082, −209.3152|The single entrance leaf sits 0.183 m inside the cedar projection. Grade 86.403 m and threshold 86.427 m.|
|Tertiary door 139|92.6502, −201.4037|The measured entrance is 1.51 m inside the roof edge. Grade 86.193 m and threshold 86.217 m.|
|[Path 387](../../References/GIS/ubcv_routes.geojson)|81.6993, −212.3372 to 87.3318, −212.3350|UBC identifies stairs. Two short flights with an intermediate landing are visible. Eight risers at 0.149 m are estimated to bridge the local TIN.|
|[Planting beds](../../References/GIS/ubcv_landscape_soft.geojson)|94.144–97.608, −208.039 to −197.381|Three soil beds follow objects 11940 and 3520. The two registered Styrax japonicus trees 22193 and 22194 stay in place.|

The GIS reports 11.51 m on a 87.2747 m building grade. UBC's [mass timber profile, pp. 1–2](https://livinglabs.ubc.ca/sites/default/files/2022-08/UBC%20Mass%20Timber%20Building%20Profiles%20A%20to%20C.pdf) gives a 9 m height and shows a broad overhang with exposed beam ends. The [project DSM](../../References/Terrain/dsm.tif) samples near 97.50 m over the east roof, with two high spots around 98.2–98.3 m farther west. The modeled standing seams top out at 97.501 m. The taller upstand retains the GIS maximum of 98.7847 m, about half a metre above the corresponding smoothed DSM sample. Exact roof slopes, upstand form and the timber vestibule height remain uncertain.

## Visual evidence

- The UBC mass timber profile and [Johnston Davidson Architecture](https://jdarch.ca/project/abdul-ladha-science-student-centre/) informed the cedar courses, narrow vertical openings, projecting glulam ends, metal roof, silver curtain wall and concrete stair enclosure. The later blue entrance canopy and long fascia sign reflect the 2022 views. [The Ubyssey close-up](https://www.ubyssey.ca/news/sus-comp-sci-rep-resigns/) shows the two-line raised lettering, divider and dark green lower glazing.
- The [C13 observation](../Survey_Central.csv) gives a starting heading of 283°. The calibration review found the 2022 UBC Studios [East Mall view](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2662533%2C-123.2509368&heading=230&pitch=0&fov=80) approximately 0.62 m from that recorded point. The modeled sign centre projects at 233.97° from the resolved panorama, 24.15 m away. The original heading points closer to Hebb. No geographic offset was applied to the building.
- The [2022 entrance view](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2661349%2C-123.2510841&heading=204.59&pitch=16.25&fov=75) shows a silver door, narrow sidelight, address plaque, blue canopy, two stair flights and three silver arches. The [2018 Hebb view](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2664505%2C-123.2511266&heading=197&pitch=4&fov=75) provides a partial view of the glazed north corner. [University Commons](https://planning.ubc.ca/sites/default/files/2024-06/UCOM04.jpg) provides wider pedestrian context.
- The western view snapped more than 30 m east. The west elevation, most of the narrow north lane, timber joints, exact pane divisions, remaining roof details and movable site furniture still need on-site checks. The grey and green pane materials approximate reflected surroundings with an opaque backing.

## Integration checks

In-memory evaluation in Blender 4.5.10 over v017 produced 27 meshes, 23 colliders, 164 glass panels and 335 pavement units. The regular export stream held 63,746 triangles with zero triangles below 10⁻¹⁰ m². Ray checks in the two lanes below gave maximum support height changes of 0.0181 m and 0.0199 m per 0.05 m sample across the stair and approaches. This checks support geometry only. Camera rays reached the entrance and blue sign after ignoring the archived survey objects.

The [v018 Cycles preview](../Previews/v018/LadhaFront.png) and [Godot frame](../Previews/v018/GodotAfter/LadhaFront.png) show the full projecting roof, curtain wall, address plaque, entry canopy, stairs and plaza fittings. The older CHPH placeholder to the left still needs replacement. The east wall and cedar are darker than the sunny architectural photograph. The exposed slope by the staircase has less planting in Godot.

The [v018 Godot controller run](../Previews/v018/Walks.json) covered eight Ladha legs totaling 87.36 m at 60 Hz. All eight ended grounded with zero air ticks. Maximum step per tick was 0.01433 m. These figures apply to the four Ladha routes only. Full exterior verification remains open.

To repeat in Garden metres, take East Mall from (102.25, −215) to (102.25, −194) and the tertiary approach from (100, −201.4) to (93.32, −201.4). For the raised approach and flights, travel from (88, −211.83) to (80, −211.83) along the north lane. A second line at −212.84 tests the south lane. The central rail occupies −212.336. Check both directions.

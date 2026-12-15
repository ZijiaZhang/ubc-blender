# Gardenia and Azalea · Larkin Drive and Hawthorn Lane

[ThunderbirdHomes_Larkin.py](../../Scripts/ThunderbirdHomes_Larkin.py) builds the two exteriors in `LarkinMall`. Both anchors lie in SEC_006_009. Archive the original GARD and AZAL masses and both campus envelope objects. The new models include the exterior recesses and closed doors. No interior floor layouts are included.

## Photographic evidence

[UBC Properties Trust](https://ubcproperties.com/project/gardenia-house/) identifies Gardenia as a four-storey Integra Architects building at 6309 Larkin Drive. The [garden oblique](https://ubcproperties.com/wp-content/uploads/2023/08/Gardenia-House-1-1024x768.jpg) shows the right-angle ridge, smaller gables, vents, paired upper bays, sage cladding, brick base, projective balcony edges and a planted rise around the paved sitting area. The [street corner](https://www.villagegatehomes.com/wp-content/uploads/2012/01/001-3.jpg) shows the brick entry arch, double-height glazing, two address piers, cream gable and red-leaved trees. The [owner's plan](https://www.villagegatehomes.com/wp-content/themes/villagegatehomes2022/images/buildingplans/gardenia-house-1.png) confirms the corner lobby and both wings.

[UBC Properties Trust](https://ubcproperties.com/project/azalea-house/) and [Village Gate Homes](https://www.villagegatehomes.com/properties/azalea-house/) identify eleven brick townhomes by Ramsay Worden Architects at 6388 Hawthorn Lane. The [townhouse plan](https://www.villagegatehomes.com/wp-content/themes/villagegatehomes2022/images/buildingplans/azalea-house-1.png) puts two corner homes at each end and seven centre doors along Hawthorn Lane. The [Bruce Todd Lane corner](https://ubcproperties.com/wp-content/uploads/2023/08/Azalea-House-1-1024x768.jpg), [West Mall corner](https://www.villagegatehomes.com/wp-content/uploads/2012/01/001.jpg), [street frontage](https://www.villagegatehomes.com/wp-content/uploads/2012/01/002.jpg), [south side](https://www.villagegatehomes.com/wp-content/uploads/2012/01/003.jpg) and [bay close-up](https://www.villagegatehomes.com/wp-content/uploads/2012/01/004.jpg) support the steep stepped roof, capped chimneys, projecting two-level window bays, shallow arches, blue-gray shingles, clipped hedges, rear dormers and timber patio fences.

[D11 in the project's Hawthorn survey](../Survey_Hawthorn.csv) describes dark brick, pale joinery, shallow arches, narrow lawns and clipped hedges at Azalea in August 2024. The [recorded Street View](https://www.google.com/maps/@?api=1&map_action=pano&pano=fuYvmXRa70Y1B6wRaRSpuw&heading=144.55&pitch=6.13&fov=84) and [3D view near Larkin Drive](https://www.google.com/maps/@49.25892176,-123.248868,237a,35y,28h,45t/data=!3m1!1e3) were inaccessible through web search during this pass. The model takes no measurements from Google imagery.

## Calibration

The [UBC footprint](../../References/Buildings/ubcv_buildings.geojson), [entrance point](../../References/Buildings/ubcv_building_entraces.geojson), [pedestrian routes](../../References/GIS/ubcv_routes.geojson) and [hardscape](../../References/GIS/ubcv_landscape_hard.geojson) govern placement. Garden coordinates use the campus 28° frame within EPSG 32610. The differences measure consistency between the Phase 1 cleaned survey and the v014 mesh vertices after the Blender transform. They do not measure absolute geographic accuracy.

| Site | UID | Corners | Entrance XY, m | Threshold Z, m | Recess from footprint, m | Largest vertex difference, m |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Gardenia | VBL10224 | 68 | −135.60263, −990.49561 | 90.0797 | 2.91324 | 0.000126 |
| Azalea | VBL10133 | 8 | −254.65312, −1064.98031 | 81.7686 | 0.79306 | 0.000046 |

- Gardenia's 2 m [HRDEM surface](../Terrain.md) peaks near 106 m along both wings. The model uses 106.327 m for the ridge and 101.478 m for the eaves. This puts the ridge **3.2872 m below the Phase 1 top of 109.6142 m**. There was no evidence of a fifth exposed residential storey or a tower reaching the higher value. The original control is retained in the archive and build record. The north driveway ends at polygon 211. The paved garden inset follows 439, and 450 defines the Larkin Drive corner.
- Azalea's DSM rises to the east. The estimated four ridge sections reach 91.306, 91.882, 92.608 and 93.402 m. The highest chimney uses the original 94.939 m value. There are two visible window rows below the steep roof. Hardscape 798 fixes the seven central door paths. Driveway 57 and the south view constrain the patio side.
- [Planting polygons 1151 and 14206](../../References/GIS/ubcv_landscape_soft.geojson) govern the Gardenia beds. Scatter is restricted to the existing planting triangles, leaving the pedestrian surface clear. The tree inventory has no nearby stems at either property. Seventeen tree positions, the two garden seats, the exact panel sizes and hedge boundaries are estimates. The south patio partitions, precise dormer and balcony widths, the exposed base by the west drive and the Gardenia roof heights all need field or drawing confirmation.

## Checks

From `UBC_Campus`, run Blender 4.5 with `-b --factory-startup --python-exit-code 1 -P Scripts/ThunderbirdHomes_LarkinCheck.py`. The [non-saving test](../../Scripts/ThunderbirdHomes_LarkinCheck.py) links the original two terrain tiles and survey blocks in memory. It evaluated 943,918 triangles, tested 5,082 clearances against 32 colliders and checked 7,476 ground contacts at intervals no longer than 100 mm. The largest adjacent support change was 29.66 mm on Hawthorn Lane. The first layout put the Azalea address marker in the diagonal path. The revised marker sits on the planted side, clear of the walk. All fourteen legs are recorded for independent Godot tests.

| View | Centre hit, m | Principal subject |
| --- | ---: | --- |
| GardeniaEntry | 24.203 | Brickwork above the arched entrance |
| GardeniaLawn | 43.245 | Garden façade |
| AzaleaCorner | 16.076 | West Mall corner masonry |
| AzaleaLane | 20.652 | Projected bay on Hawthorn Lane |

Three rounds of isolated 560 px CPU Cycles previews with six samples exposed a roof corner crossing the lobby gable and the bare rear planting bed. The second pass trims both hips on the measured diagonal. The final pass uses the planting material for the sloping shrub bed and moves a tree away from the garden view. A 242° sky rotation lit the two street elevations well. The 84° rotation gave better light at the garden and West Mall corner. These views omit the other campus modules. The pitched roofs, balcony repetitions, seasonal plant colours and door positions outside the surveyed entrances remain visual studies.

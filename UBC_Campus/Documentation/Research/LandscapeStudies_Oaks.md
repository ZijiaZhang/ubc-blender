# Southern Main Mall · oak ground study

The 32 registered red and pin oaks between Stores and Agronomy already have modelled root flares. The new `SouthernRoots` collection adds an irregular, shallow soil transition, small bark and mineral chips, curled windfall and low clusters of moss and lichen. It retains every crown and the existing Godot trunk capsules. No new obstacles are inserted.

## Placement and reference

- [UBC campus tree survey](../../References/GIS/ubcv_campus_trees.geojson) supplies OBJECTID, taxa and nominal diameter. [Dataset notes](../../References/Source_Licenses/UBC_landscape.md) describe GPS and forestry class measurements. The internal [inventory](../Tree_Inventory.csv) uses OBJECTID as its source identifier. TREEID is a separate field.
- The [Main Mall Tree Inventory](https://sustain.ubc.ca/sites/default/files/seedslibrary/UFOR_401_MainMallTreeInventory_FinalReport.pdf) illustrates exposed soil, moss and disturbed root zones in figures 4, 5 and 10. [UBC Planning photographs](https://planning.ubc.ca/sites/default/files/2024-08/File_SitePictures_MAIN.pdf) and [UBC Studios F02 and F09](../Survey_Engineering.csv) inform the canopy, shaded grass strip and exposed earth. [F09](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICusciGtgE&heading=53.9&pitch=7.52&fov=84) was recorded in July 2019.
- The `RootGarden` inspection camera looks down at OBJECTID 954 from local Garden coordinates (−65.98, −683.47). Its horizontal offset from the F09 projection is approximately 1.86 m. The different pitch and framing are intentional. It is a modelling check, not a measurement of image registration accuracy.
- Class 5 terrain fixes the ground height. An irregular patch scales loosely with trunk diameter and terminates before non-lawn surfaces. The scatter, species appearance, amount of erosion and diameter of exposed soil are illustrative. Existing [broadleaf proxies](../Trees.md) remain. Some grass can show through the weathered margins. The colour and shape of individual lichens are estimates.

## Reproduction and checks

With the v017 scene open in Blender 4.5, the module entry is `LandscapeStudies_SouthernRoots.build(scene)`. The original and simplified Godot trunks are ray-tested independently to keep small relief close to both. The in-memory build and temporary module export produced 16 meshes and 62,974 triangles, including 503 leaves, 2,663 ground fragments and 1,822 bark details. All soil faces pointed upwards. No zero-area faces were found. The module has one camera and no colliders. Its nominal export size was 4,451,536 bytes. The weathering uses the existing packed mulch scan with vertex-coloured details. Only small fragments and lichens use the 30 m windfall distance. Visit the integrated preview set for render assessment.

The 32 trees matched the project register in XY within 0.031 mm and terrain grade within 0.054 mm. The largest element difference between the Blender transform converted to Godot coordinates and the v014 runtime transform was under 0.000001. Accepted bark anchor pairs differed by at most 3 mm. These are numerical consistency checks. Absolute GPS, imagery and ground survey uncertainties are much larger.

Run `python UBC_Campus/Scripts/LandscapeStudies_Audit.py` with the project's GIS environment. This read-only test independently projects tree coordinates in EPSG 32610 relative to (481536, 5457152), checks every packed tree and every turf cell, and projects every sixteenth root within each cell onto the exported terrain.

| Ground package | Tree records | Unique locations | GPS records | Turf cells | Tufts | Tuft samples | Maximum sampled height error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| South v014 | 2,222 | 2,220 | 2,216 | 2,432 | 1,460,514 | 92,450 | 0.022 mm |
| Thunderbird v016 | 1,072 | 1,072 | 1,071 | 1,846 | 827,127 | 52,568 | 0.027 mm |

Seven woodland estimates have no direct GPS record. Maximum numerical differences were 0.029 mm from GPS projection to register and 0.041 mm from register to packed tree position. [Campus grade](../../Scripts/Campus_Grade.py) raises paving by 15 mm. On those faces 219 South and 109 Thunderbird tree origins are slightly below the new surface. The register's coincident pairs 7452/7453 and 11221/11222 remain in v014. These are outside this study and need on-site confirmation before thinning.

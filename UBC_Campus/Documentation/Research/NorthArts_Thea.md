# Thea Koerner House and Graduate Centre pool

**v042 production · pending user testing**

[KoernerHouse](../../Scripts/NorthArts_Thea.py) replaces the THEA VBL10249 mass and distant panels. [Survey geometry](../../References/Buildings/ubcv_buildings.geojson), [entrance records](../../References/Buildings/ubcv_building_entraces.geojson), the [surface raster](../../References/Terrain/2_3-mosaic-1m-dsm-crop.tif) and [grade raster](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif) supply metre control. The original north block occupies Garden X −218.06 to −185.45 and Y 256.43 to 272.64. The principal roof reaches 97 m. The southern addition steps from a roof at 86 m up to approximately 90 m.

## Architectural sources

- [UBC heritage statement, current entrance photograph](https://planning.ubc.ca/sites/default/files/2019-12/HERITAGE_UBC_TheaKoernerHouseSOS.pdf#page=2) gives the glazing, broad overhang, triple handrail flight and brick grid viewed toward the entrance. The main portal follows pin 486 at −201.83, 256.43, grade 85.54.
- [Archival plaza photograph](https://planning.ubc.ca/sites/default/files/2019-12/HERITAGE_UBC_TheaKoernerHouseSOS.pdf#page=4) and [character-defining elements](https://planning.ubc.ca/sites/default/files/2019-12/HERITAGE_UBC_TheaKoernerHouseSOS.pdf#page=5) establish the 1961 block on square piers, screened south, east and west faces, open north glazing, inset top storey and lower 1971 addition. Louver depth, spacing, stair width and undersides are estimates.
- The team's [Google roof oblique](https://www.google.com/maps/@49.267715,-123.257792,108a,35y,39.47t/data=!3m1!1e3) supports the red roof strip, flat connector and light joints in the terracotta plaza. Google camera positions serve only as visual references.
- [UBC hardscape 754 and 668](../../References/GIS/ubcv_landscape_hard.geojson), [planting 2912 and 2922](../../References/GIS/ubcv_landscape_soft.geojson) and [active ornamental water record VWF10020](../../References/GIS/ubcv_municipal_waterfeatures.geojson) set out the courtyard and the 88.1 m² L-shaped pool. The still water is a reflective material over a shallow solid and coping. Water elevation at 84.72 m is an estimate.

The 23 door records include several closely spaced east leaves and several points beyond the wall line. The module groups adjacent leaves into portal sets and infers return positions using the two grade levels around 82 and 85.5 m. Secondary access below the upper terrace, garden walls and the western driveway remain approximate. TheaFront faces the main screen across the court. TheaCourt looks toward the connector. The [shared architectural helpers](../../Scripts/NorthArts_Architecture.py) publish the enclosed faces, staircase and pool walls as collision meshes.

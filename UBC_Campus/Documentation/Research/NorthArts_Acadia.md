# Acadia, Place Vanier and Botanical Garden

**Production handoff · v029 · pending user testing**

The east strip reaches Acadia Park and the housing south of Thunderbird. Separate sectors cover the remaining survey buildings at Place Vanier, the botanical garden and the academic buildings north of Iona.

The [production script](../../Scripts/NorthArts_Acadia.py) draws on the v023 Blender survey. The 11 sectors cover 72.0896 hectares including ground outside the legal campus boundary, using EPSG 32610 with origin (481536, 5457152). Godot Z is negative to the north.

| Sector | Terrain triangles | Trees | 8 m cells | Tufts |
|---|---:|---:|---:|---:|
| SEC_003_011 | 25,714 | 319 | 413 | 270,365 |
| SEC_005_007 | 17,686 | 53 | 197 | 145,122 |
| SEC_005_015 | 24,931 | 0 | 193 | 79,444 |
| SEC_006_007 | 35,887 | 10 | 291 | 179,737 |
| SEC_006_015 | 29,716 | 30 | 86 | 28,313 |
| SEC_009_009 | 28,553 | 265 | 398 | 228,256 |
| SEC_009_010 | 30,615 | 228 | 694 | 601,683 |
| SEC_009_011 | 40,024 | 143 | 422 | 219,944 |
| SEC_010_009 | 42,767 | 69 | 303 | 77,656 |
| SEC_010_010 | 36,725 | 131 | 289 | 140,821 |
| SEC_010_011 | 17,477 | 47 | 83 | 34,101 |
| Total | 330,095 | 1,295 | 3,369 | 2,005,442 |

The [manifest](../../Exports/Central/v029/Ground/index.json) records 330,095 terrain triangles plus 16,134 for 60 context solids with 58 corresponding campus envelope records. LMP5 and CRYC1 lack matching panels in the v012 envelope library. The eastern extension introduces class 4 garden, while shoreline sectors reuse sand and water shading. AcadiaTurf.bin occupies 96,328,612 bytes. Tile counts of zero indicate no placements in that layer. Forest and coastal areas can have an estimated canopy and no mapped lawn.

Ground data combines the [elevation raster](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif), [pedestrian and road layers](../../References/GIS/ubcv_landscape_hard.geojson), [planting](../../References/GIS/ubcv_landscape_soft.geojson), [trees](../../References/GIS/ubcv_campus_trees.geojson), woodland estimates and [building footprints](../../References/Buildings/ubcv_buildings.geojson). The [terrain binding](../../Godot/Scripts/NorthTerrain.gd) supplies shared materials. The [local grass loader](../../Godot/Scripts/CentralGrass.gd) reads these cells from the corresponding turf file.

Production commands from UBC_Campus require the preceding ground manifests and fresh output destinations.

```powershell
blender -b Blender/UBC_Phase2_v023.blend --python-exit-code 1 -P Scripts/NorthArts_Acadia.py -- --export
godot --headless --path Godot --script res://Scripts/Pack_Acadia_Ground.gd
```

Terrain seams, canopy density, grass contact, surface appearance, walking and performance remain pending user testing.

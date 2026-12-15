# Wesbrook Village and the farm edge

**Production handoff · v030 · pending user testing**

The southeastern extension covers the residential centre, the fields beside University Hill Secondary School and parts of the UBC Farm. New surface classes 3 and 8 represent cultivated ground and artificial turf.

The [production script](../../Scripts/NorthArts_Wesbrook.py) draws on the v023 Blender survey. The 9 sectors cover 58.9824 hectares including ground outside the legal campus boundary, using EPSG 32610 with origin (481536, 5457152). Godot Z is negative to the north.

| Sector | Terrain triangles | Trees | 8 m cells | Tufts |
|---|---:|---:|---:|---:|
| SEC_008_007 | 27,073 | 98 | 550 | 313,910 |
| SEC_009_006 | 32,719 | 13 | 598 | 400,032 |
| SEC_009_007 | 32,621 | 48 | 418 | 203,580 |
| SEC_010_006 | 46,028 | 0 | 450 | 136,184 |
| SEC_010_007 | 46,757 | 2 | 345 | 104,637 |
| SEC_010_008 | 27,898 | 36 | 369 | 196,206 |
| SEC_011_006 | 24,456 | 17 | 376 | 191,514 |
| SEC_011_007 | 42,519 | 28 | 375 | 143,508 |
| SEC_011_008 | 24,329 | 70 | 262 | 119,943 |
| Total | 304,400 | 312 | 3,743 | 1,809,514 |

The [manifest](../../Exports/Central/v030/Ground/index.json) records 304,400 terrain triangles plus 11,992 for 69 context solids with 64 corresponding campus envelope records. EXH1, EXH2, BCR7A, BCR7B and BCR7C lack matching panels in the v012 envelope library. The more distant inventory shells are provisional geometry. WesbrookTurf.bin occupies 86,931,548 bytes. Tile counts of zero indicate no placements in that layer. Forest and coastal areas can have an estimated canopy and no mapped lawn.

Ground data combines the [elevation raster](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif), [pedestrian and road layers](../../References/GIS/ubcv_landscape_hard.geojson), [planting](../../References/GIS/ubcv_landscape_soft.geojson), [trees](../../References/GIS/ubcv_campus_trees.geojson), woodland estimates and [building footprints](../../References/Buildings/ubcv_buildings.geojson). The [terrain binding](../../Godot/Scripts/NorthTerrain.gd) supplies shared materials. The [local grass loader](../../Godot/Scripts/CentralGrass.gd) reads these cells from the corresponding turf file.

Production commands from UBC_Campus require the preceding ground manifests and fresh output destinations.

```powershell
blender -b Blender/UBC_Phase2_v023.blend --python-exit-code 1 -P Scripts/NorthArts_Wesbrook.py -- --export
godot --headless --path Godot --script res://Scripts/Pack_Wesbrook_Ground.gd
```

Terrain seams, canopy density, grass contact, surface appearance, walking and performance remain pending user testing.

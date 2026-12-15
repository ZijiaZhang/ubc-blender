# South campus research and the Acadia edge

**Production handoff · v031 · pending user testing**

These sectors bring the farm, research precinct, TRIUMF, the southern environmental facilities and northern Acadia approaches into the walking area.

The [production script](../../Scripts/NorthArts_Research.py) draws on the v023 Blender survey. The 13 sectors cover 85.1968 hectares including ground outside the legal campus boundary, using EPSG 32610 with origin (481536, 5457152). Godot Z is negative to the north.

| Sector | Terrain triangles | Trees | 8 m cells | Tufts |
|---|---:|---:|---:|---:|
| SEC_008_006 | 12,282 | 73 | 174 | 122,901 |
| SEC_008_012 | 27,203 | 0 | 20 | 10,190 |
| SEC_009_005 | 16,228 | 9 | 504 | 322,758 |
| SEC_009_012 | 31,493 | 6 | 173 | 72,342 |
| SEC_010_004 | 17,129 | 46 | 213 | 145,819 |
| SEC_010_005 | 24,296 | 14 | 527 | 349,889 |
| SEC_010_012 | 15,264 | 34 | 0 | 0 |
| SEC_011_003 | 17,013 | 18 | 310 | 259,102 |
| SEC_011_004 | 25,877 | 10 | 326 | 169,951 |
| SEC_011_005 | 17,018 | 37 | 394 | 304,416 |
| SEC_012_002 | 14,773 | 83 | 84 | 45,243 |
| SEC_012_003 | 14,444 | 67 | 89 | 83,515 |
| SEC_012_004 | 13,727 | 88 | 0 | 0 |
| Total | 246,747 | 485 | 2,814 | 1,886,126 |

The [manifest](../../Exports/Central/v031/Ground/index.json) records 246,747 terrain triangles plus 2,648 for 46 context solids with 43 corresponding campus envelope records. YURT, ENV3 and RESP lack matching panels in the v012 envelope library. These context masses locate the facilities for future exterior work. ResearchTurf.bin occupies 90,590,344 bytes. Tile counts of zero indicate no placements in that layer. Forest and coastal areas can have an estimated canopy and no mapped lawn.

Ground data combines the [elevation raster](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif), [pedestrian and road layers](../../References/GIS/ubcv_landscape_hard.geojson), [planting](../../References/GIS/ubcv_landscape_soft.geojson), [trees](../../References/GIS/ubcv_campus_trees.geojson), woodland estimates and [building footprints](../../References/Buildings/ubcv_buildings.geojson). The [terrain binding](../../Godot/Scripts/NorthTerrain.gd) supplies shared materials. The [local grass loader](../../Godot/Scripts/CentralGrass.gd) reads these cells from the corresponding turf file.

Production commands from UBC_Campus require the preceding ground manifests and fresh output destinations.

```powershell
blender -b Blender/UBC_Phase2_v023.blend --python-exit-code 1 -P Scripts/NorthArts_Research.py -- --export
godot --headless --path Godot --script res://Scripts/Pack_Research_Ground.gd
```

Terrain seams, canopy density, grass contact, surface appearance, walking and performance remain pending user testing.

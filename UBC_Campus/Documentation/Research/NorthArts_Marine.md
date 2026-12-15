# Southwest Marine and the Fraser shore

**Production handoff · v033 · pending user testing**

This strip follows the southern boundary between the botanical garden, UBC Farm, the outer edges of Wesbrook and the research precinct. It also covers the two remaining portions of the [UBC legal boundary](../../References/GIS/ubcv_legal_boundary.geojson) south of Pacific Spirit Regional Park.

The [production script](../../Scripts/NorthArts_Marine.py) draws on the v023 Blender survey. The 20 sectors cover 131.0720 hectares including ground outside the legal campus boundary, using EPSG 32610 with origin (481536, 5457152). Godot Z is negative to the north.

| Sector | Terrain triangles | Trees | 8 m cells | Tufts |
|---|---:|---:|---:|---:|
| SEC_005_005 | 9,051 | 0 | 0 | 0 |
| SEC_005_006 | 12,647 | 55 | 0 | 0 |
| SEC_006_004 | 8,496 | 0 | 0 | 0 |
| SEC_006_005 | 13,245 | 54 | 0 | 0 |
| SEC_006_006 | 20,445 | 72 | 86 | 42,688 |
| SEC_007_004 | 10,234 | 13 | 0 | 0 |
| SEC_007_005 | 11,655 | 90 | 74 | 41,791 |
| SEC_007_006 | 17,717 | 53 | 323 | 187,413 |
| SEC_008_003 | 8,623 | 0 | 0 | 0 |
| SEC_008_004 | 12,617 | 58 | 39 | 24,215 |
| SEC_008_005 | 13,503 | 42 | 362 | 264,894 |
| SEC_009_003 | 10,831 | 27 | 0 | 0 |
| SEC_009_004 | 13,176 | 52 | 283 | 202,299 |
| SEC_010_002 | 10,277 | 17 | 0 | 0 |
| SEC_010_003 | 16,632 | 48 | 157 | 53,058 |
| SEC_011_001 | 8,888 | 5 | 0 | 0 |
| SEC_011_002 | 13,133 | 62 | 86 | 50,621 |
| SEC_012_001 | 10,758 | 30 | 36 | 15,513 |
| SEC_012_005 | 13,426 | 89 | 6 | 2,132 |
| SEC_012_006 | 12,185 | 103 | 0 | 0 |
| Total | 247,539 | 870 | 1,452 | 884,624 |

The [manifest](../../Exports/Central/v033/Ground/index.json) records 247,539 terrain triangles with no new context solids or campus envelopes. The [beach inventory](../../References/GIS/ubcv_beach.geojson) and [coastline](../../References/GIS/ubcv_coastline.geojson) inform the edge. An empty context GLB is omitted because the building records have already been included. MarineTurf.bin occupies 42,491,008 bytes. Tile counts of zero indicate no placements in that layer. Forest and coastal areas can have an estimated canopy and no mapped lawn.

Ground data combines the [elevation raster](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif), [pedestrian and road layers](../../References/GIS/ubcv_landscape_hard.geojson), [planting](../../References/GIS/ubcv_landscape_soft.geojson), [trees](../../References/GIS/ubcv_campus_trees.geojson), woodland estimates and [building footprints](../../References/Buildings/ubcv_buildings.geojson). The [terrain binding](../../Godot/Scripts/NorthTerrain.gd) supplies shared materials. The [local grass loader](../../Godot/Scripts/CentralGrass.gd) reads these cells from the corresponding turf file.

Production commands from UBC_Campus require the preceding ground manifests and fresh output destinations.

```powershell
blender -b Blender/UBC_Phase2_v023.blend --python-exit-code 1 -P Scripts/NorthArts_Marine.py -- --export
godot --headless --path Godot --script res://Scripts/Pack_Marine_Ground.gd
```

Terrain seams, canopy density, grass contact, surface appearance, walking and performance remain pending user testing.

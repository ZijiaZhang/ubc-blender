# Point Grey and north shore

**Production handoff · v032 · pending user testing**

The west and north strip follows the Point Grey shoreline and the downslope trails outside the campus core. SEC_011_009 completes a separate portion of the eastern [UBC legal boundary](../../References/GIS/ubcv_legal_boundary.geojson). The two flat water sectors bridge adjacent parts of the coast.

The [production script](../../Scripts/NorthArts_Point.py) draws on the v023 Blender survey. The 22 sectors cover 144.1792 hectares including ground outside the legal campus boundary, using EPSG 32610 with origin (481536, 5457152). Godot Z is negative to the north.

| Sector | Terrain triangles | Trees | 8 m cells | Tufts |
|---|---:|---:|---:|---:|
| SEC_001_011 | 8,450 | 0 | 0 | 0 |
| SEC_001_012 | 8,858 | 0 | 0 | 0 |
| SEC_001_013 | 8,466 | 0 | 0 | 0 |
| SEC_002_009 | 8,989 | 0 | 0 | 0 |
| SEC_002_010 | 9,232 | 2 | 0 | 0 |
| SEC_002_011 | 11,066 | 40 | 0 | 0 |
| SEC_002_012 | 10,200 | 76 | 0 | 0 |
| SEC_002_013 | 14,298 | 46 | 150 | 121,173 |
| SEC_002_014 | 11,005 | 21 | 1 | 15 |
| SEC_002_015 | 8,470 | 0 | 0 | 0 |
| SEC_003_008 | 512 | 0 | 0 | 0 |
| SEC_003_009 | 9,956 | 10 | 0 | 0 |
| SEC_003_010 | 14,370 | 92 | 126 | 92,347 |
| SEC_003_015 | 11,257 | 11 | 0 | 0 |
| SEC_003_016 | 512 | 0 | 0 | 0 |
| SEC_004_007 | 9,233 | 0 | 0 | 0 |
| SEC_004_008 | 11,719 | 52 | 14 | 10,943 |
| SEC_004_015 | 14,020 | 49 | 0 | 0 |
| SEC_004_016 | 10,200 | 25 | 0 | 0 |
| SEC_005_016 | 14,280 | 29 | 0 | 0 |
| SEC_006_016 | 10,037 | 0 | 0 | 0 |
| SEC_011_009 | 14,582 | 81 | 5 | 596 |
| Total | 219,712 | 534 | 296 | 225,074 |

The [manifest](../../Exports/Central/v032/Ground/index.json) records 219,712 terrain triangles with no new context solids or campus envelopes. The [beach inventory](../../References/GIS/ubcv_beach.geojson) and [coastline](../../References/GIS/ubcv_coastline.geojson) inform the selection. With no new building IDs, the file index omits the empty context GLB. PointTurf.bin occupies 10,809,488 bytes. Tile counts of zero indicate no placements in that layer. Forest and coastal areas can have an estimated canopy and no mapped lawn.

Ground data combines the [elevation raster](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif), [pedestrian and road layers](../../References/GIS/ubcv_landscape_hard.geojson), [planting](../../References/GIS/ubcv_landscape_soft.geojson), [trees](../../References/GIS/ubcv_campus_trees.geojson), woodland estimates and [building footprints](../../References/Buildings/ubcv_buildings.geojson). The [terrain binding](../../Godot/Scripts/NorthTerrain.gd) supplies shared materials. The [local grass loader](../../Godot/Scripts/CentralGrass.gd) reads these cells from the corresponding turf file.

Production commands from UBC_Campus require the preceding ground manifests and fresh output destinations.

```powershell
blender -b Blender/UBC_Phase2_v023.blend --python-exit-code 1 -P Scripts/NorthArts_Point.py -- --export
godot --headless --path Godot --script res://Scripts/Pack_Point_Ground.gd
```

Terrain seams, canopy density, grass contact, surface appearance, walking and performance remain pending user testing.

# Totem and south athletics terrain

**Production handoff · v025 · pending user testing**

The [Shore production script](../../Scripts/NorthArts_Shore.py) draws on the v022 Blender source and adds seven 256 m terrain sectors beyond the 24 earlier sectors. This covers 45.8752 hectares including coastal and off-campus ground. Sector origins use the existing EPSG 32610 frame at (481536, 5457152). Godot Z is opposite UTM north.

| Sector | Terrain triangles | Trees | 8 m cells | Tufts |
|---|---:|---:|---:|---:|
| SEC_004_009 | 14,895 | 324 | 82 | 72,623 |
| SEC_005_008 | 18,970 | 75 | 686 | 586,783 |
| SEC_006_008 | 34,339 | 15 | 494 | 375,573 |
| SEC_007_007 | 23,367 | 22 | 413 | 316,477 |
| SEC_007_008 | 24,061 | 33 | 354 | 239,742 |
| SEC_008_008 | 21,928 | 78 | 548 | 361,352 |
| SEC_009_008 | 26,798 | 163 | 767 | 565,070 |

The [ground index](../../Exports/Central/v025/Ground/index.json) records 164,358 terrain triangles and 3,808 triangles across 16 additional inventory solids. Fourteen solids have a matching v012 envelope. BOT8 and STAD lack matching panels. Any completed exterior suppresses the corresponding coarse volume and any matching envelope at runtime. Ground materials come from the [one-metre terrain model](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif) with [hardscape](../../References/GIS/ubcv_landscape_hard.geojson) and [softscape](../../References/GIS/ubcv_landscape_soft.geojson) masks. The source surface predates some residences. In particular, contact around the TPR7 pavilion remains uncertain.

The [surface binding](../../Godot/Scripts/NorthTerrain.gd) retains shared ground materials and the class 7 athletic surface. [ShoreSurface](../../Godot/World/Street/ShoreSurface.gdshader) adds class 9 sand and class 19 water. The ripples affect shading only. [Tree placements](../../Documentation/Tree_Inventory.csv) include 710 instances with four small firs. ShoreTurf.bin carries 2,517,620 tufts in 3,344 cells, totalling 120,912,656 bytes. [CentralGrass](../../Godot/Scripts/CentralGrass.gd) loads this extension after South, Rise, North and East. [CentralMap](../../Godot/Scripts/CentralMap.gd) follows loaded sector labels so the lone stadium tile stays within bounds independently of the shorter strip to the east.

The production commands from UBC_Campus require fresh output destinations.

```powershell
blender -b Blender/UBC_Phase2_v022.blend --python-exit-code 1 -P Scripts/NorthArts_Shore.py -- --export
godot --headless --path Godot --script res://Scripts/Pack_Shore_Ground.gd
```

Seams, shoreline appearance, elevation transitions, collision and runtime performance are pending user testing.

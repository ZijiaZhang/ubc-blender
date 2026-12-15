# Northern Crescent terrain

**Production handoff · v026 · pending user testing**

[NorthArts_Crescent.py](../../Scripts/NorthArts_Crescent.py) adds four 256 m sectors to the 31 earlier ones. The northern strip covers 26.2144 hectares including off-campus ground. Its project bounds run from −512 to +512 m east and 256 to 512 m north, with negative Godot Z north of the origin. The same EPSG 32610 origin (481536, 5457152) applies. These sectors complete the terrain around the Museum of Anthropology, Chan Centre, Allard Hall, Arts Student Centre and Iona approaches.

| Sector | Terrain triangles | Trees | 8 m cells | Tufts |
|---|---:|---:|---:|---:|
| SEC_003_014 | 25,505 | 14 | 457 | 369,820 |
| SEC_004_014 | 42,224 | 200 | 360 | 223,880 |
| SEC_005_014 | 51,184 | 263 | 374 | 162,049 |
| SEC_006_014 | 37,786 | 389 | 337 | 148,564 |

The [ground manifest](../../Exports/Central/v026/Ground/index.json) records 156,699 terrain triangles plus 6,020 across 46 coarse context solids. All have v012 envelope records. More detailed architecture replaces corresponding inventory representations as those modules load. The terrain includes the [campus ground model](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif), [paving](../../References/GIS/ubcv_landscape_hard.geojson), [planting](../../References/GIS/ubcv_landscape_soft.geojson), [trees](../../References/GIS/ubcv_campus_trees.geojson) and [buildings](../../References/Buildings/ubcv_buildings.geojson). The [surface script](../../Godot/Scripts/NorthTerrain.gd) shares existing materials and applies the class 9 shoreline shader to the western beach.

CrescentTurf.bin has 904,313 grass transforms grouped into 1,528 cells, occupying 43,437,600 bytes. The terrain carries 866 tree transforms, including 95 smaller firs. The understorey west of the Museum remains sparsely sampled. Seams, ground contact, foliage and cost remain pending user testing.

Production from UBC_Campus with fresh outputs uses the unchanged v023 survey and prior terrain releases through v025.

```powershell
blender -b Blender/UBC_Phase2_v023.blend --python-exit-code 1 -P Scripts/NorthArts_Crescent.py -- --export
godot --headless --path Godot --script res://Scripts/Pack_Crescent_Ground.gd
```

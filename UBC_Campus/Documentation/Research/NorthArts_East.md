# East terrain

**Production handoff · pending user testing**

The [v022 source](../../Scripts/NorthArts_East.py) takes six evaluated 256 m sectors from `UBC_Phase2_v021.blend`. The previous 18 sectors remain separate. In project metres, the new university strip occupies X 512 through 768 and Godot Z −256 through 512. The athletic strip occupies X 768 through 1024 and Z 256 through 1024. Together they add 39.3216 hectares of terrain. The origin is still UTM zone 10N (481536, 5457152), with Godot Z opposite north. Bounds include off-campus ground.

| Sector | Terrain triangles | Trees | 8 m cells | Tufts |
|---|---:|---:|---:|---:|
| SEC_007_011 | 30,738 | 292 | 238 | 84,820 |
| SEC_007_012 | 30,042 | 121 | 169 | 74,466 |
| SEC_007_013 | 13,351 | 0 | 2 | 377 |
| SEC_008_009 | 17,108 | 148 | 893 | 880,487 |
| SEC_008_010 | 38,893 | 361 | 448 | 149,802 |
| SEC_008_011 | 26,043 | 105 | 225 | 83,844 |

The [manifest](../../Exports/Central/v022/Ground/index.json) records 156,175 terrain triangles and 6,744 triangles in 20 surrounding solids. Additional facades use the existing campus envelope library. Source placements include [UBC buildings](../../References/Buildings/ubcv_buildings.geojson), [trees](../../References/GIS/ubcv_campus_trees.geojson), estimated woodland positions, [hardscape](../../References/GIS/ubcv_landscape_hard.geojson), [softscape](../../References/GIS/ubcv_landscape_soft.geojson) and the [terrain raster](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif). Shell selection ignores UIDs that already have coverage in earlier terrain batches. None of these solids constitutes a completed exterior.

`EastTurf.bin` contains 1,273,796 summer grass transforms. The 1,027 trees use seven prototype groups, including 55 smaller firs whose close and distant representations can fall back to the available sapling variant. The athletic fields use the existing Thunderbird class 7 shader. The [surface binding](../../Godot/Scripts/NorthTerrain.gd) shares the other materials with Ground and SouthTerrain. [CentralMap](../../Godot/Scripts/CentralMap.gd) derives the boundary from the loaded sectors. The walking controller and map selection use the same half-metre outside-edge inset.

From UBC_Campus, publish to a fresh destination with these production commands.

```powershell
blender -b Blender/UBC_Phase2_v021.blend --python-exit-code 1 -P Scripts/NorthArts_East.py -- --export
godot --headless --path Godot --script res://Scripts/Pack_East_Ground.gd
```

The source preserves the original v019 export defaults. The v022 production path omits contact probes, scene reloads and controller or render passes. Seams, absent foliage on the northeast edge, material appearance, terrain contact and performance remain pending user testing.

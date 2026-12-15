# Northern terrain and surrounding buildings

The v019 Street extension adds three existing Blender sectors, or 19.6608 ha, to the previous fifteen. The two western sectors cover the back of Frederic Wood Theatre, West Mall and part of Place Vanier. The eastern sector includes the rest of the ground around Recreation Centre North. Across the northern two rows, project east and north now span [−512, 512] and [−256, 256] m. The campus continues beyond these limits.

## Registration

The [exporter](../../Scripts/NorthArts_Terrain.py) reads the evaluated triangular surfaces in `UBC_Phase2_v018.blend` at one metre per unit. EPSG 32610 origin (481536, 5457152) stays fixed. For Godot, convert local east, north and height to east, height and negative north. The ground inputs include the [one metre DTM](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif), [UBC hardscape](../../References/GIS/ubcv_landscape_hard.geojson) and [softscape](../../References/GIS/ubcv_landscape_soft.geojson). No offset from online imagery is applied.

| Tile | Terrain triangles | Trees | 8 m turf cells | Tufts |
|---|---:|---:|---:|---:|
| SEC_003_012 | 40,600 | 397 | 275 | 149,451 |
| SEC_003_013 | 34,268 | 260 | 84 | 39,812 |
| SEC_006_013 | 28,323 | 165 | 75 | 27,305 |

The exported GLBs share 177, 194, 190, 170 and 151 positions respectively across 003_012–004_012, 003_012–003_013, 003_013–004_013, 005_013–006_013 and 006_012–006_013. All 882 positions match exactly, including the previously exported neighboring GLBs. None of the three new sectors has a collapsed triangle. These numbers check consistency between files. Absolute field and survey accuracy remain uncertain, especially at kerbs, grades and steps.

### Context

[UBC building footprints](../../References/Buildings/ubcv_buildings.geojson) determine the existing shell inventory. The exporter excludes every UID in v006, v014 and v016 before adding intersecting shells. In particular, VBL10441 remains in v006 for retirement by the replacement Recreation Centre module. The new context contributes 26 solids and 2,052 triangles. Twenty-four matching facade groups come from CampusSkin. GATN and NITO have no matching facade there. This is proxy geometry and carries no exterior approval.

### Vegetation

The [survey inventory](../Tree_Inventory.csv) retains 824 rows. Of the 822 positions sent to Street, 403 have UBC heights, 296 use surface-model height estimates, 75 use generic estimates and 48 use woodland estimates. Species, crowns and trunks remain approximate. Two pairs in the [campus tree file](../../References/GIS/ubcv_campus_trees.geojson) have identical physical tags and coordinates. At (−384.0719, 58.6585) both Douglas fir rows share tag 6868. Use object 6446 once. At (−353.2666, −75.7546), tag 8942 is assigned to two different dogwoods. Prefer measured object 8005 over unmeasured 8017. Blender and the source inventory keep all four records.

The existing summer scatter uses seed 3495712, classes 5 and 7, slope and wear masks and a 247 mm verge taper. All 434 occupied cells are disjoint from Central, South and Thunderbird cells. One downward ray per cell from a sampled root returns a maximum absolute difference of 0.000008 m from the evaluated Blender mesh. The binary contains 216,568 tufts. Local groundcover, planters, drain grates and stair contacts still need visual inspection as the nearby buildings are developed.

## Reproduction and checks

Run from UBC_Campus. Use `--export` on an empty destination only. For a fresh Godot pack, omit `-- --verify` on the final command.

```powershell
blender -b Blender/UBC_Phase2_v018.blend --python-exit-code 1 -P Scripts/NorthArts_Terrain.py -- --verify
godot --headless --path Godot --script res://Scripts/Pack_North_Ground.gd -- --verify
```

The Blender 4.5.10 rerun reproduced the [manifest](../../Exports/Central/v019/Ground/index.json), all four GLB hashes and every byte of NorthTurf.bin. The [Godot 4.8 packer](../../Godot/Scripts/Pack_North_Ground.gd) checked the scene in memory and again after saving. Both standalone and in the presence of Ground and SouthTerrain, all 29 concave shapes matched the 105,243 rendered triangles. The [runtime binding](../../Godot/Scripts/NorthTerrain.gd) shares the same 16 shader material instances and their texture resources with the adjacent sectors when they are loaded. Standalone entry acquires them from the two existing scenes. The separate compressed scene weighs 3,587,915 bytes. Controller and camera checks are tracked separately by the integrated v019 run.

A headless projection check exercised the 4, 15 and 18 tile footprints at 1920 × 1080, 901 × 1705 and 2560 × 1440. All 486 v019 sample clicks stayed within 0.61 m of their target before floor lookup, including points 10 cm from the perimeter. The half-metre inset accounts for the edge offsets. The same session sampled one transform from every extension cell and confirmed that each root lies in its declared 8 m square. The ultra profile batches 850 outer groups with the new cells, up from 783. Loading the previous 15 sectors still works without NorthTurf.bin.

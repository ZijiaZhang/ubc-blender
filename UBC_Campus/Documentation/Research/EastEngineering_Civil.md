# Civil and Mechanical Engineering

[CivilMall](../../Scripts/EastEngineering_Civil.py) · CEME · VBL10329 · 6250 Applied Science Lane

## Registration and roof checks

The 28 exterior corners come from [UBCV buildings](../../References/Buildings/ubcv_buildings.geojson). Reprojecting this Garden-frame ring against the v014 Blender block in EPSG 32610 gave a maximum plan error of 0.53 mm. It measures the registration of the source data only. Columns, joints and cladding are offset from this line. The primary frontage is two storeys with a low workshop wing and roof plant. The original 17.4 m block height applies to the highest point only. Applying that height to the whole footprint had hidden the actual stepped silhouette in views from the Engineering Student Centre and East Mall.

Local [1 m HRDEM](../../References/Terrain/2_3-mosaic-1m.json) samples in EPSG 3979 after transformation from the project's EPSG 32610 frame show a main roof near elevation 103 m. The east extension is about 100 m and the eastern courtyard return about 99 m. The principal plant enclosures rise to about 107 m over the north entry and 108 m on the southern leg. The position of a remote upper flue preserving the original block maximum of 111.371 m is an estimate. The high return near x 82 m, y −650 m is next to tree cover and has no independent evidence for a corresponding tall wing.

A continuous band of samples around 103 m runs near x 35.7 m, from y −608 to y −586, linking CEME to the [Civil and Mechanical Engineering Laboratories](https://facilities.ubc.ca/resources/civil-and-mechanical-engineering-laboratories/). The scene preserves a clear underpass and a closed exterior with a glazed steel truss. The separate Engineering Lane bridge already reaches the south end from [Brimacombe](EastEngineering_Brimacombe.md).

## Door checks

All [entrance rows](../../References/Buildings/ubcv_building_entraces.geojson) use zero-based indices. The distances below are plan offsets from the opening centre, before pull handles and trim.

| Side | Entrance rows | Model distance in metres |
|---|---|---|
| Main and adjacent north doors | 430, 1194, 1195 | <0.001, 0.038, 0.036 |
| North extension | 1196 | 0.660 |
| East Mall | 563, 947 | 0.061, 0.589 |
| Workshop south | 1150 | 1.710 |
| South return | 372, 1152 | 0.046, 0.070 |
| ESC side | 373 | 0.021 |

The main pair is recessed 1.36 m from the upper exterior wall. The service entrance at row 1150 has the largest discrepancy. Its setback and the second workshop event at 1151 remain unresolved. Rows 172 and 1193 need confirmation, particularly at the party wall with Kaiser. The model omits these three uncertain matches.

## Exterior evidence

- The October 2018 [north entrance](https://www.google.com/maps/@?api=1&map_action=pano&pano=8sk0Mp8t16OWnm81CEH6Ww&heading=152&pitch=12&fov=84) shows warm grey precast, narrow horizontal upper lights, a dark framed pair, blue plaque, address number, two shallow steps and low rail. The blue bins occupy the gap between entrances. A [second view west of the crossing](https://www.google.com/maps/@?api=1&map_action=pano&pano=hEfa6ZM9rPas-BHLDGnNbw&heading=62&pitch=8&fov=84) shows the glazed connector and alternating diagonals. The north wall has sparse low windows and grilles.
- The August 2024 [East Mall view](https://www.google.com/maps/@?api=1&map_action=pano&pano=82zUjPPhfOmygMyZdAoU_Q&heading=240&pitch=8&fov=84) shows recessed red doors, short handrails and a much lower workshop with a plain wall and vents. The July 2019 [south end](https://www.google.com/maps/@?api=1&map_action=pano&pano=rwYlGd1V_aWDcds4wShokQ&heading=333&pitch=9&fov=84) shows four nearly blank panels beside the glazed upper gallery on projecting concrete piers. The [EDC context drawing A301](https://planning.ubc.ca/sites/default/files/2020-02/%20EDC%20Elevations.pdf#page=1) gives a second height reference for this wing.
- The [ESC context elevations A201 and A202](https://planning.ubc.ca/sites/default/files/2020-02/eng%20xElevations%20%2B%20Sections.pdf) and [Urban Arts Architecture photographs](https://www.urban-arts.ca/engineering-student-centre-1) MKPhoto-3053, 3211 and 3618 show the older west court wall in the background. Its deep lower setback, ribbon windows and heavy bands leave a narrow clear route beside the ESC. The roof screen spacing, exact panel breaks, room blinds, vents, sign typography, fasteners and staining are estimates. The rear maintenance court needs an unobstructed current photograph.

The CivilFront and CivilEast cameras use the transformed Google positions (34.796, −594.146) and (120.722, −624.392). The views are aimed at the model for inspection. The Google positions did not move the survey geometry. The CivilCourt station is an independent view along the ESC service path.

## Isolated build

Blender 4.5.10 linked the v014 terrain, materials and old block. The test evaluated 17 meshes, 74,302 triangles, 25 materials, 14 collision objects and 215 slab panels. Temporary in-memory texture stand-ins exercised the 574 window UV assignments. The export stream produced 5,787,432 bytes. All evaluated triangles had positive area. The centre rays hit the north sign at 13.82 m, court precast at 15.07 m and workshop at 19.44 m. Seven 125-station lines screened the module colliders before integrated controller tests. The 2018 entrance furniture, handrail placement and subtle change in level over the pre-existing TIN are approximations.

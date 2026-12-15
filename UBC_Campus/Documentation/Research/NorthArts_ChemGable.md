# Chemistry D · Upper Main Mall elevation

v070 · [ChemGable](../../Scripts/NorthArts_ChemGable.py) · 622 · Pending user testing

## Survey registration

The [UBC subbuilding outline](../../References/Buildings/ubcv_subbuildings.geojson) places VSBL10041 at 2036 Main Mall, within CHEM VBL10328. The main Garden coordinates used here are in metres.

| West envelope | North corner | South corner |
|---|---|---|
| North wing | −41.032, −129.934 | −41.006, −154.393 |
| Central pavilion | −41.848, −154.396 | −41.804, −168.320 |
| Portal projection | −41.942, −158.006 | −41.927, −164.830 |
| South wing | −40.880, −168.318 | −40.781, −192.815 |

The slightly offset Main Mall entrance axis stays at Garden Y −161.479. [Mall_Chem](../../Scripts/Mall_Chem.py) establishes the backing, five alternating five-light and three-light bays on each wing, and portal height. [Chemistry Lane](../../Scripts/ScienceStudies_ChemistryLane.py) supplies the D mass, north and service end returns and mixed copper and stack mesh.

## Roof elevation

The [inventory](../Building_Inventory.csv) lists the entire Chemistry complex at height 24.85 m above 88.9178 m, giving the historic wing a roof at 113.7678 m. I sampled the [NRCan 1 m surface mosaic](../../References/Terrain/2_3-mosaic-1m-dsm-crop.tif) independently on the integer Garden lattice. I used the [Garden transform](../../Scripts/Geo.py), EPSG 32610 to EPSG 3979 and the nearest raster cell. The front strip runs from X −41 through −39, the rear strip from −37 through −31. These are absolute elevations in metres.

| Inclusive Garden Y | Front median | Rear median | Rear 15th to 85th percentile |
|---|---:|---:|---:|
| North −150 to −139 | 105.862 | 107.402 | 106.029 to 108.214 |
| Centre −167 to −156 | 106.059 | 107.726 | 105.629 to 109.087 |
| South −187 to −173 | 105.908 | 107.628 | 106.060 to 108.193 |

I chose **107.65 m** for the upper shell across all three sections. This lowers the common roof datum by 6.1178 m. The front strip reads roughly 1.6 to 1.8 m lower. Edge pixels may include wall, roof and foliage. The constant shell footprint remains provisional, particularly at the attic setback, eaves and small peak over the oriel. The crest projects above the shell.

The ground storey and entrance stay fixed through Z 95.46 m. Every higher affected vertex maps to the following elevation, leaving X and Y fixed.

    95.46 + (z − 95.46) × (107.65 − 95.46) / (113.7678 − 95.46)

## Photographic controls

* UBC Studios July 2019 [Main Mall frontal](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2657838%2C-123.2534269&heading=62&pitch=12&fov=33) and [upper crop](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2657838%2C-123.2534269&heading=62&pitch=21.5&fov=18) share panorama CIHM0ogKEICAgIDa3cmCjwE at 49.2657838, −123.2534269. The camera pin maps to Garden −67.582, −161.431. Adding 28.192° to the 62° true heading gives 90.192° in Garden coordinates. The ray cuts X −41.825 at Y −161.517. Its 38 mm offset from the axis describes the aim only. It does not measure panorama positioning accuracy. These views show the stacked central lights and paired side lights, the solid stone above the projecting oriel, small dark paired openings, shallow pointed crowning trim and green copper outlets.
* UBC Studios July 2019 [distant axis](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2656861%2C-123.2536947&heading=61.81&pitch=17&fov=32) CIHM0ogKEICAgIDa3Z3SFw maps to Garden −89.885, −161.799. The opening groups remain visible through trees but the upper crest is partly obscured.
* The [UBC Science exterior photograph](https://science.ubc.ca/sites/default/files/news/images/UBC_Chemistry_Building_01.jpg) shows outward hinged centre lights under segmental arches, narrow glazed sides to the projecting bays, checker courses of pale square stones and darker rough inserts, ornamental hoppers, rising spouts and small supporting blocks under the caps. The [UBC Land and Food Systems doorway photograph](https://indigenous.landfood.ubc.ca/files/2013/10/IMG_7924-scaled.jpg) gives the warm stepped trim below the oriel. The coordinated Science module owns the portal and shield.
* ChemHigh uses the central pin. ChemWall uses the southern oblique [C04 observation](../Campus_Observations.csv), UBC Studios July 2019 at 49.265554, −123.2535885, Garden −90.013, −178.393. Both are production camera positions. Photographs informed modelling only. The eight open sashes, hinges, joints, leadwork spacing, keeper patterns and precise coping profiles are estimates.

## Replacement scope

The module makes 32 private mesh copies, preserving prior source data and material assignments. The six CHEM meshes are West backing, Coursed granite, Stone mullions and trim, Leaded glazing bars, Reflected daylight and Copper leaders and hoppers. The CLAN group includes Chemistry · Historic D, D · lane stone, D · coursed return indices 6, 7, 8, 9, 15, 16, 17, 18, 19, 22, 23, 24, 26, 38, 41, 43, 44, 52 and 53, D · historic bay indices 25, 39, 40 and 42, and Chemistry roofline and copper leaders. Only the D copper patch at X below −1.9 and Y strictly between −213 and −179 moves within the shared mesh. B, C and E stacks, Storage, Hennings and the separately measured 102.418 m east return remain fixed.

The sole old collider to suppress for this study is `CLAN | Chemistry · Historic D`. Its private copy retains collision. The Science portal study independently supersedes `CHEM | Oriel and voussoirs` and maps the upper part of `CHDR | Oriel and retained window heads` once with the same pivot. The upper study leaves the entrance, signs and steps in place. The new hinged lights, narrow side panes, relief work and copper profiles use the same elevation map as their parent bays.

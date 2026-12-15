# UBC Vancouver in Blender · Sources and credits

The sources below informed the reconstructed buildings, street furniture, planting, materials and lighting. This independent project has no official affiliation with UBC. The model combines records and observations from different years. The [correction notes](Research/Corrections/) document the evidence and remaining uncertainties for individual buildings.

## Campus data and elevation

| Source | How the project used it |
| --- | --- |
| [UBC Geospatial Open Data · Vancouver snapshot](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) | The locations, landscape, transportation and planning records supplied footprints, entrances, paths, tree positions and campus boundaries. These dataset categories carry the [Open Data Commons PDDL 1.0](https://opendatacommons.org/licenses/pddl/1-0/) dedication. |
| [UBC Campus + Community Planning · building structures](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0) | The project compared base elevations and roof heights with this separate service. Records 742 and 748 also informed two Harvest outbuilding footprints. The redistribution terms for [this ArcGIS item](https://www.arcgis.com/home/item.html?id=436d244c43c645e5a035ca46d876c16f) remain unconfirmed. |
| [Natural Resources Canada · CanElevation HRDEM Mosaic](https://open.canada.ca/data/en/dataset/0fe65119-e96e-4a57-8bfe-9d9245fba06b) | Terrain elevations informed grading and walkways. Surface elevations informed roof heights and slopes. The source grid predates some recent construction. |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) | Route checks and selected structure alignments, including the [Exchange shelter](https://www.openstreetmap.org/way/684991010) and a [nursery glasshouse](https://www.openstreetmap.org/way/98830554). The Blender distribution omits the two raw PBF extracts. |

**Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada/).**

**Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)** under the [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/). For further use, consult the [attribution guidelines](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines) and the terms for distributing adapted databases and works made from them. Removing the raw extracts leaves the provenance of aligned structures unchanged.

## Models, surfaces and lighting

[Poly Haven](https://polyhaven.com/license) publishes the downloadable assets listed below under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The credits cover the project’s source library. Individual scenes use different selections. The four original Poly Haven tree `.blend` files are omitted from this edition. Their asset pages provide the original downloads for anyone revisiting the vegetation scripts.

| Where used | Assets and creators |
| --- | --- |
| Campus trees | Rico Cilliers modelled [Tree Small 02](https://polyhaven.com/a/tree_small_02), [Jacaranda Tree](https://polyhaven.com/a/jacaranda_tree), [Fir Tree 01](https://polyhaven.com/a/fir_tree_01) and [Fir Sapling Medium](https://polyhaven.com/a/fir_sapling_medium). Rob Tuytel contributed guidance on the jacaranda and photography for the firs. |
| Main Mall oaks | Project scripts generated the trunks, branches and leaf geometry. The leaves sample the Tree Small 02 texture. Charlotte Baglioni created [Jolcham Oak Bark 01](https://polyhaven.com/a/jolcham_oak_bark_01). |
| Garden and park planting | [Fern 02](https://polyhaven.com/a/fern_02) by Rob Tuytel and Rico Cilliers, [Grass Medium 02](https://polyhaven.com/a/grass_medium_02) and [Shrubs 02](https://polyhaven.com/a/shrub_02) and [03](https://polyhaven.com/a/shrub_03) by Rico Cilliers, [Periwinkle Plant](https://polyhaven.com/a/periwinkle_plant) by Amal Kumar and [Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01) by Kless Gyzen. The source collection also contains Cilliers’ [Shrubs 01](https://polyhaven.com/a/shrub_01) and [04](https://polyhaven.com/a/shrub_04). |
| Library masonry | [Stone Brick Wall 001](https://polyhaven.com/a/stone_brick_wall_001) by Dimitrios Savva and Rico Cilliers, [Granite Wall](https://polyhaven.com/a/granite_wall) by Savva and [Concrete Wall 004](https://polyhaven.com/a/concrete_wall_004) by Charlotte Baglioni and Dario Barresi. |
| Architectural finishes | [Concrete Wall 007](https://polyhaven.com/a/concrete_wall_007), [008](https://polyhaven.com/a/concrete_wall_008) and [Gravel Concrete 02](https://polyhaven.com/a/gravel_concrete_02) by Charlotte Baglioni and Dario Barresi, with tiling by Rico Cilliers on 007. [Fine Grained Wood](https://polyhaven.com/a/fine_grained_wood) by Rob Tuytel. |
| Ground surfaces | [Concrete Pavement 02](https://polyhaven.com/a/concrete_pavement_02), [Leafy Grass](https://polyhaven.com/a/leafy_grass) and [Sandy Gravel](https://polyhaven.com/a/sandy_gravel) by Charlotte Baglioni, [Concrete Pavers 02](https://polyhaven.com/a/concrete_pavers_02) by Amal Kumar and [Yellow Flower Mulch](https://polyhaven.com/a/yellow_flower_mulch) by Dimitrios Savva. |
| HDR skies | Greg Zaal’s Kloofendal [Overcast](https://polyhaven.com/a/kloofendal_overcast_puresky), [Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) with edits by Jarod Guest, and [Misty](https://polyhaven.com/a/kloofendal_28d_misty_puresky) with photography by Jenelle van Heerden. These skies provide illustrative lighting. |

## Photographs, maps and drawings

The [UBC campus maps](https://planning.ubc.ca/about-us/campus-maps), [June 2025 aerial map](https://planning.ubc.ca/sites/default/files/2025-09/V_Ortho_2025.pdf), [Library Garden plans](https://planning.ubc.ca/sites/default/files/2020-02/PROJECT-LibraryGardenPhase2_Boards.pdf), [UBC Studios’ July 2019 Street View panorama](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2674065%2C-123.2532838&heading=59.3&pitch=22&fov=63) and [Xicotencatl’s 2013 photograph of the library](https://commons.wikimedia.org/wiki/File:UBC-3.jpg) ([CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)) informed the exterior studies.

The gallery images are earlier Blender renders. Their camera angles and lighting were chosen for the project. The reference photographs and panoramas were not applied to façades or used as the render backgrounds. The window material uses 16 AI-generated room backdrops with procedural depth and blind patterns. These rooms are fictional.

Some earlier studies estimated dimensions from Street View pixels, including the Barber and Earth Sciences entrances. Other studies used viewing directions or aerial imagery to estimate object placement and sizes. The recent roof corrections address building geometry. Questions about reuse of these older measurements remain open. See [Google’s geographic imagery guidelines](https://about.google/brand-resource-center/products-and-services/geo-guidelines/#street-view) and [Maps terms](https://www.google.com/help/terms_maps/).

## Reuse and open questions

Each source licence applies to the material it covers. These credits grant no project-wide licence. Permission to redistribute editable building models, imagery-derived details, supplementary map data and derived databases has not been confirmed for every item.

Campus signage, logos and depictions of artworks may involve separate rights. Consult [UBC’s terms](https://www.ubc.ca/site/legal.html), [UBC’s visual identity guidelines](https://brand.ubc.ca/guidelines/downloads/logos-signatures-and-visual-identity-assets/) and the relevant creators or rights holders before reusing those elements. A source credit alone does not establish permission.

## 中文说明

本项目由个人独立制作，与 UBC 无官方隶属关系。校园道路、楼宇和树木定位主要依据 UBC 开放地理数据，地形和屋顶高程参考加拿大自然资源部数据。部分构筑物采用 OpenStreetMap 贡献者的数据。上表列出 Poly Haven 素材及作者。发行副本省略了两份原始地图数据库和四份树木源模型。窗后房间为生成的虚构场景。

早期研究曾用街景像素估算入口尺寸，并从影像判断部分设施位置。Harvest 两栋附楼的轮廓还参考了校方另一项 ArcGIS 服务。上述数据、建筑模型、标识和艺术品的再发布权限仍有待核实。各来源的许可仅适用于相应素材，这份署名表不授予整个项目的使用许可。

## Garden Light and modular textures

The flight uses an original [procedural music and sound generator](../CINEMATIC/Scripts/CornerFlightScore.py). The bells, wind and instruments are synthesized. The mix contains no field recordings or sampled music. The [modular texture folder](../Textures/Modular/) contains the extracted road maps and landscape masks. Existing texture credits above still apply.

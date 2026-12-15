# UBC Vancouver in Blender

An independent reconstruction of the University of British Columbia’s Point Grey campus. Explore Library Garden, follow the oaks along Main Mall or move in close to the stonework of the Irving K. Barber Learning Centre. The project focuses on building exteriors, planting and public spaces.

[Open the scene](#open-the-scene) · [Model updates](#model-updates) · [13 daytime renders](UBC_Campus/Documentation/Sunny/) · [6 evening renders](UBC_Campus/Documentation/Evening/) · [Sources and credits](UBC_Campus/Documentation/AssetSources.md) · [中文快速开始](#中文快速开始)

![Library Garden and the west entrance of the Irving K. Barber Learning Centre](UBC_Campus/Documentation/Sunny/01_Library.png)

*Library Garden in summer. The gallery images in this README and both linked albums are earlier Blender renders. They predate the latest roof and construction updates.*

## Open the scene

Use **Blender 4.5 LTS**. This edition uses ordinary Git, including all textures. Clone into a new folder if you have an older checkout. Keep any local edits in the older checkout until you have copied them across.

```sh
git clone https://github.com/ZijiaZhang/ubc-blender.git
cd ubc-blender
```

Open [Campus.blend](UBC_Campus/Blender/Modular/Campus.blend) for the latest campus. The modular edition includes 434 separately editable buildings, shared site geometry and new details on the route from the Bookstore to the bus loop and along Main Mall.

| Modular files | Use |
| --- | --- |
| [Building directory](UBC_Campus/Blender/Modular/Buildings.md) · [Architecture.blend](UBC_Campus/Blender/Modular/Architecture.blend) | Open one building or view the campus layout with simple material colours. |
| [Site.blend](UBC_Campus/Blender/Modular/Site.blend) | Inspect shared ground, trees, paving and planting meshes. |
| [Garden Light](UBC_Campus/CINEMATIC/GardenLight_Modular.blend) | Edit the 24-second camera flight from the Bookstore via Orchard Commons to Library Garden. |
| [Editing guide](UBC_Campus/Blender/Modular/README.md) · [Main Mall notes](UBC_Campus/Documentation/Research/MainMallWalk.md) | Find the owning library for a mesh, material or texture. |

The modular scenes use external [textures](UBC_Campus/Textures/) and no Phase2 files. The new road maps and garden masks are under [Textures/Modular](UBC_Campus/Textures/Modular/). The small entry files load hundreds of linked libraries. Start with the building directory to edit just one building.

## Optional terrain sources

The ready-to-open scenes already include their terrain. For GIS work, restore the two original 1 m elevation crops from their three parts each with Python 3.11 or newer. The [restore script](UBC_Campus/Scripts/Restore_Terrain.py) verifies both SHA-256 checksums offline. The terrain generator also restores these files on demand.

```sh
python UBC_Campus/Scripts/Restore_Terrain.py
```

![Earlier evening render of the Irving K. Barber Learning Centre entrance](UBC_Campus/Documentation/Evening/16_LibraryEvening.png)

## Model updates

The [building notes](UBC_Campus/Documentation/Research/Corrections/) compare the model with elevation data, building plans and photographs. Several buildings share a single map outline even though their roofs sit at different heights.

| Area | What changed |
| --- | --- |
| [Irving K. Barber Learning Centre](UBC_Campus/Documentation/Research/Corrections/Barber.md) | The roof behind the historic façade rises toward East Mall. The wings have separate lower roofs and rooflights. |
| [Buchanan](UBC_Campus/Documentation/Research/Corrections/Buchanan.md) and [the academic core](UBC_Campus/Documentation/Research/Corrections/Core.md) | The Buchanan wings have distinct heights. Hennings has a recessed lightwell, and Koerner Library has a shallow reading-room vault. |
| [Arts](UBC_Campus/Documentation/Research/Corrections/Arts.md) and [science buildings](UBC_Campus/Documentation/Research/Corrections/Science.md) | Belkin Gallery has a long vaulted roof along its west side. The Forest Sciences Centre and Biological Sciences Building have stepped rooflines and revised upper façades. |
| [Eastern campus](UBC_Campus/Documentation/Research/Corrections/East.md) | Recreation Centre North keeps its overhang above the walkway. Its roof, the War Memorial Gym roof and the Student Recreation Centre vault follow revised profiles. The upper plant enclosure at the hospital’s Koerner Pavilion steps back from the east edge. |
| [Housing](UBC_Campus/Documentation/Research/Corrections/Housing.md) and [small structures](UBC_Campus/Documentation/Research/Corrections/Ancillary.md) | Selected residential roofs follow the recesses between adjoining homes. Small structures at Thames Court and FPInnovations fill two gaps in the earlier model. |
| [Construction sites](UBC_Campus/Documentation/Research/Corrections/Construction.md) | Selected planned buildings give way to open ground or work in progress. Foundations, fencing and equipment show an approximate construction stage. |

The model combines sources from different years. Some façades, signs and planting are estimates. Window views use fictional rooms. UBC has no official affiliation with the project.

## Files and credits

This edition contains the Blender scenes, linked libraries, textures and [authoring scripts](UBC_Campus/Scripts/). The finished scenes open without rebuilding them. Earlier scripts may refer to intermediate snapshots, two raw OpenStreetMap extracts or four original tree model files omitted from this distribution. The [source credits](UBC_Campus/Documentation/AssetSources.md) identify the source assets and describe the limits on reuse.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Campus records come from [UBC Geospatial Open Data](https://github.com/UBCGeodata/ubc-geospatial-opendata). Terrain and surface data come from Natural Resources Canada. Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada/).

## 中文快速开始

使用普通 Git 克隆仓库，用 Blender 4.5 LTS 打开[新版校园](UBC_Campus/Blender/Modular/Campus.blend)。全部贴图已包含在仓库内，无需安装 Git LFS。旧版与新版的提交历史已分开，建议克隆到新目录并保留原有本地修改。

从[建筑目录](UBC_Campus/Blender/Modular/Buildings.md)可以单独编辑 434 栋建筑。[Garden Light](UBC_Campus/CINEMATIC/GardenLight_Modular.blend) 包含 24 秒相机动画和配乐。只有做地理数据分析时才需要运行上面的地形还原脚本。

画廊保留了早期渲染。使用或转发前请查阅[来源、署名及授权范围](UBC_Campus/Documentation/AssetSources.md)。

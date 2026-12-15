# Hennings、Koerner 和 Chemistry 屋顶修正

[`Core.apply(scene)`](../../../Scripts/Corrections/Core.py) 供 v071 装配流程在干净的场景中调用一次，使用 Garden 坐标及绝对高程，单位为米。脚本本身不加载场景、不保存文件，也不启动下游引擎。本记录区分源数据、照片观察和建模取舍，执行及导出状态以装配记录为准。

## 依据与精度

- 建筑外轮廓和编号来自 [UBC Geographic Open Data](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) 及本地 `References/Buildings/ubcv_buildings.geojson`、`ubcv_subbuildings.geojson`。楼栋表中的单个高度未表达分层屋面。
- 采用 [UBC Wayfinding 的 2023 年 5 月影像](https://maps.ubc.ca/About.html) 和 [Campus + Community Planning 正射图服务](https://tiles.arcgis.com/tiles/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_basemap_ortho/MapServer?f=pjson) 核对体量，照片只作视觉参考。高度参考 [NRCan CanElevation 一米地表模型](https://datacube.services.geo.ca/pgstac/api/collections/hrdem-mosaic-1m) 的本地裁片 `References/Terrain/2_3-mosaic-1m-dsm-crop.tif`。元数据镶嵌日期为 2023-08-13，各像元的拍摄日不详。
- 用已有 v071 屋顶三角形水平投影内缩 1 m，对照 Garden 整米点落入的 DSM 像元。排除边缘像元能减小墙顶、树冠及阴影混入的影响。局部值用于判断相对高差，玻璃回波、细窄支撑和斜拍透视均有限制。以下厘米级数值为复现用建模参数。现场没有进行厘米级测量。

## HENN · Hennings Building · VBL10359

旧 `BLD_HENN_HenningsBuilding_Blockout` 在 32 个边界点间共用 104.219 m 顶面。内缩后 3,393 个样本的中位数为 98.42 m。北缘约 97.50 m，西、东两个高部约 101.19、101.55 m。[UBC 物理系斜照](https://phas.ubc.ca/sites/default/files/users/theresa/dsc_4607-edit.jpg) 和 [UBC 入口照片](https://you.ubc.ca/wp-content/uploads/2017/12/UBC-Hennings2.gif) 显示主体檐线靠近二层高窗。街景补充参照为项目已有的 [东立面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOx6jOaQ&heading=239&pitch=19&fov=84) 与 [Volkoff Lane](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh6_y2gE&heading=324&pitch=10&fov=84) 记录，本次未重新打开街景。

[UBC 收录的 Hennings 研究，第 5、12–13 页](https://sustain.ubc.ca/sites/sustain.ubc.ca/files/seedslibrary/Hennings_Edgar%2CR_2.pdf#page=5) 描述了带窗的中央采光井，并确认底下是首层大讲堂的顶板，报告引用原图 652-06-067。[西半部正射](https://tiles.arcgis.com/tiles/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_basemap_ortho/MapServer/tile/19/179459/82644) 和 [东半部正射](https://tiles.arcgis.com/tiles/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_basemap_ortho/MapServer/tile/19/179458/82645) 的长凹区与高程相符。井中三个低区的中位高在 94.23–94.24 m，x 约 37、54 的两条窄横带升至 97.2–97.3 m。

保留 32 点外轮廓、入口台阶、门斗、窗和 Hebb 玻璃连桥。原壳改成 97.78 m 檐口，x 23.08–67.84、y −145.27…−135.67 处形成有底凹井，井底为 94.26 m。南北条带分别升至 98.60、99.05 m，东西部保留较高屋面。沿既有桥头设置短接顶盖。清除早期按 3.6 m 重复生成的 `HENN | Distant bay study`，后续详细立面保持原来的门窗位置，只收低上口和压边。

采光井及周边台阶关系置信度高。井壁分窗、两道窄横带的具体做法和折边厚度为估计。[校方 2025–2026 屋面更新记录](https://facilities.ubc.ca/2025/08/25/hennings-buildings-roof-renewal/) 记载更新卷材、金属泛水和拆除冗余机电。施工后未获得清晰设备近照，未按旧影像补回全部室外机组。

## KLIB · Walter C. Koerner Library · VBL10154

[UBC 图书馆建筑说明](https://koerner.library.ubc.ca/koerner-library/about-walter-c-koerner-library/) 说明了七层退台斜锌屋面及中央浅拱采光顶。[校方东侧航拍](https://circle.ubc.ca/files/2025/08/53469541027_dbb1e37d04_k.jpg)、[另一侧航拍](https://planning.ubc.ca/sites/default/files/inline-images/UBC_library_aerial.jpg) 和 [UBC 正射图](https://tiles.arcgis.com/tiles/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_basemap_ortho/MapServer/tile/19/179458/82640) 均支持拱顶贯穿主厅、翼楼低于中部的轮廓。前挑拱和侧肋有独立的[构造照片](https://www.tboake.com/images/koerner_library/walter2812.jpg)。

原 317.2 m² 中段平顶高 117.20 m，内缩后 257 点的中位高为 113.61 m。在 x −139…−125 的截带，y −16 的中位高为 114.26 m，y −8 和 −24 分别为 111.21 和 111.33 m。保留两翼及中段下方的实心壳，平顶收至 111.49 m，在其上用起拱 111.64 m、拱顶 114.38 m 的曲面延续至西端。沿用前立面中轴 y −17，原玻璃扇窗、前挑肋、玻璃罩与西端高窗同步收低。透光顶为外观材料，玻璃分缝及厚度为估计。拱形存在的置信度高，玻璃反射造成的采样偏差使拱顶绝对高度置信度中等。

## CHEM · Chemistry Building · VBL10328

[UBC Facilities 对 D 翼的登记](https://facilities.ubc.ca/resources/chemistry-building-d-block-centre-wing/) 及校方分栋轮廓将 D 归为中央历史翼。比照 [从北往南的主街斜拍](https://apsc.ubc.ca/sites/default/files/announcement-images/2024-03/UBCV-aerial-main-mall-960x640.jpg)、[反向斜拍](https://wfrt.eoas.ubc.ca/images/UBCmainmall.jpg) 和 [D、E 翼设备更新记录](https://facilities.ubc.ca/2022/02/15/heat-recovery-chiller-and-coils-successfully-commissioned/)，主楼和独立屋面设施均有实物依据。

| 分栋 | 实测线索 | 处理 |
|---|---|---|
| D · VSBL10041 | [东短翼正射](https://tiles.arcgis.com/tiles/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_basemap_ortho/MapServer/tile/19/179459/82643)。原 267.5 m² 屋面高 102.42 m，201 点中位高 92.69 m，10–90 分位为 92.45–93.51 m。斜拍主体挡住了这部分。 | 短翼高程取 93.025 m，保留原有最下层窗及 297、896 两扇门的门位和雨篷，去掉上方两排窗，调整门上亮窗。主翼 107.65 m 及历史入口不动，只将此前遗漏的高悬铜落水管接回檐口。|
| B · VSBL10196 | [西段](https://tiles.arcgis.com/tiles/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_basemap_ortho/MapServer/tile/19/179461/82644) 和 [东段](https://tiles.arcgis.com/tiles/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_basemap_ortho/MapServer/tile/19/179461/82645)。沿 y −237…−233，西端平台、空档及东部平台中位高依次为 107.49、103.86、107.48 m。 | 拆分原连续 48.2 m 箱体，在中间露出下方原屋面。|
| C · VSBL10197 | [东翼正射](https://tiles.arcgis.com/tiles/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_basemap_ortho/MapServer/tile/19/179460/82644)。x 8…17、y −203…−194 的平台高 107.43 m，西邻为 104.35 m。 | 收短东西跨度，沿南北方向延伸，西部留出平屋面。|
| E · VSBL10189 | [北翼正射](https://tiles.arcgis.com/tiles/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_basemap_ortho/MapServer/tile/19/179458/82643)。沿 x −35…−12 能看到约 104.8 m 的低长带，最高处偏东至 x −10…−9、y −113…−111。 | 采用低长格栅、短端体和集中在东端的金属立件。撤去原三翼完全相同的五管阵列。|

D 短翼大幅偏高和 B 分体的证据较强。D 窗高、机房格栅间距、台座及端部立件数量均为外观估计。CHEM A 属于独立的 CHPH，未参与本次修改。

## 装配边界

既有主壳保留对象名 `BLD_HENN_HenningsBuilding_Blockout`、`BLD_KLIB_WalterCKoernerLibrary_Blockout` 和 `CLAN | Chemistry · D east return`，供装配过程同步几何和关联碰撞。新建的高处外观件不增加地面障碍。没有改动 Hebb 连廊、街道、台阶或地形。四个附加对象分别为 `Core | Hennings court and roof returns`、`Core | Koerner shallow reading-room vault`、`Core | Chemistry D entrance transoms and cap`、`Core | Chemistry B C and E rooftop screens`。

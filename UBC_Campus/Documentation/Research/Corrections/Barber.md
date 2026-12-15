# Irving K. Barber Learning Centre · IBLC VBL10080

修正脚本为 [Barber.py](../../../Scripts/Corrections/Barber.py)。模型中的花园在西、East Mall 在东。保留 1925 年石楼、山墙、东入口及既有幕墙。改动集中在老馆后方的高顶、两翼上盖与天窗。

## 影像与平面

- [DA Architects 项目说明](https://www.da-architects.ca/projects/ubc-irving-k-barber-learning-centre/)区分历史核心和现代加建部分。[Agricultural Road 方向](https://www.da-architects.ca/wp-content/uploads/2023/06/UBC_Irving_2-scaled.jpg)与 [Memorial Road 方向](https://www.da-architects.ca/wp-content/uploads/2023/06/UBC_Irving_3-scaled.jpg)提供 East Mall 两端的玻璃体量参照。
- [UBC iSchool 2024 年报告图 V-2，第 158 页](https://www.ala.org/sites/default/files/2025-09/J_UBC-AccreditationSelfStudy-FINAL-September23-2024.pdf#page=158)标明四楼南北翼、Main Mall 与 East Mall 的对应关系。这张平面用于判断方位，无法据此确认屋顶构造。
- [UBC 图书馆航拍](https://ikblc-16mar2016.sites.olt.ubc.ca/files/2024/09/hover_collective_ikblc_aerial.jpg)、[UBC Medicine 秋季航拍](https://www.med.ubc.ca/files/2024/02/ancouver-Campus-IKB-Aerial-Fall-2023_1200x630.png)和项目斜视复核记录支持老馆与后方高顶分立、北端另有折面。Google 三维机位只供目视核对。照片与地图没有用作纹理或模型数据。
- 校方 [北翼正射图](https://tiles.arcgis.com/tiles/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_basemap_ortho/MapServer/tile/19/179455/82643)和 [东侧正射图](https://tiles.arcgis.com/tiles/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_basemap_ortho/MapServer/tile/19/179456/82644)帮助区分小型采光顶、凸窗和上盖。高处有投影偏移，天窗中心仅估至米级。

## 标高与取舍

以下为 Garden 坐标，单位为米。独立测高使用 NRCan 一米地表模型 `References/Terrain/2_3-mosaic-1m-dsm-crop.tif`，在本地 `Build/Post/RoofAudit/core/IBLC_dsm.csv` 中按整数坐标取样。斜面采用多条剖面的中位数，端部根据现有建筑外沿收口。

| 部位 | 核验 | 处理 |
| --- | --- | --- |
| 中轴 | 取 y = −21 至 −10，x = 78、84、90、97 的中位高程为 104.12、106.08、108.04、110.32。旧高盒为 110.55 等高顶，向西挤到老馆背面。 | 直接改原高盒和上盖共 16 个顶点。新盖向东升高，每米升 0.325 米，东挑檐沿同一坡面延至 x = 99.48。东西两端分别接两级浅玻璃带和东入口上方的退入式高窗。 |
| 东侧两翼 | 北侧 x = 83…90、y = 1…12 与南侧 x = 83…90、y = −44…−30 的中位高程分别约 106.31、106.29。两者与中轴高顶之间均有低谷。 | 分开布置两座浅色上盖，分别接较短的低台。两侧的面积、低台高差与围护分缝为近似。 |
| 北端 | 取 x = 66…78，y = 46、53、61 的中位高程为 103.82、105.03、106.42。 | 从现有北端平顶接向北抬升的折板，保留其下三段立面。 |
| 北翼六组采光顶 | 原件在 x = 64.8、74.4 及 y = 9、20、31 的规则网格上。 | 移动原六组及其基座、窗框，中心取 (68,38)、(75,38)、(68,29)、(78,32)、(71,22)、(78,23)。保留原周边压顶。早期没有该对象的工程才补建六组。 |
| 靠花园的四处凸起 | [Real_Barber.py](../../../Scripts/Real_Barber.py) 已有四组外挑窗及顶板，分别位于 y = 6.25…13.17、15.47…22.20、24.57…31.53、33.78…40.78。 | 在原顶板 104.30 米处加折边，避免重叠造窗。 |

两翼大面地表读数约 102 米，与现有 103.73 米的屋面有差距。下调整片楼板会牵动多组上层窗、回墙和女儿墙，现阶段保留既有接缝标高。高窗分格、玻璃带级数、金属压边和立缝均为外观估计。没有切开楼板、改动室内或新增行走碰撞。

# Stores Road 温室、附楼与木材实验室

SEC_005_010。 [WestStudies_Stores.py](../../Scripts/WestStudies_Stores.py) 生成 `StoresMall`。整合时归档 HORT、STRX、WDL 的旧楼壳与各自的 `Campus envelope`，保留树木、行走地面与原始测量记录。外墙玻璃用不透明反射材质，没有室内空间。

## 数据校准

[UBC GIS 楼壳](../../References/Buildings/ubcv_buildings.geojson) 的 8、17、4 个角点分别从场景取回。脚本核对原始 UID、屋顶标高和各点在 28° Garden 局部轴的位置。工程基点为 EPSG 32610 的 481536、5457152 米。29 个点和脚本中的毫米级索引值最大差约 0.00065 米。该差值只衡量角点匹配，无法说明实地精度。

|楼号|[UBC 门点行号](../../References/Buildings/ubcv_building_entraces.geojson)|距原轮廓 米|距模型门面中点 米|
|---|---|---|---|
|HORT，VBL10362|767、1233、186、187|2.222、0.628、0.485、0.741|0.003、0.720、0.619、0.607|
|STRX，VBL10124|768|1.449|0.217|
|WDL，VBL10285|615、142|1.943、0.554|0.012、0.435|

根据门点和照片，北入口、门廊和装卸区均向内退让。 [UBC 步行网](../../References/GIS/ubcv_routes.geojson) 585、3771、6026、1736、587 确定入口和巷道来向。 [硬质铺装](../../References/GIS/ubcv_landscape_hard.geojson) 860 给出门前岔路两侧，524 对应温室东侧低位步道，527 对应装卸区人行道。地面保留现有 TIN，故低位步道纵横坡、挡墙高度和井口位置仍需测量。六级踏步由斜面碰撞体通往平台。手栏、柱脚、灯柱和垃圾车均有独立碰撞体。

## 街景与影像

地理校准组查看下列全景，未保存或重用其像素。方向按真北记录，表中坐标为检索或拍摄位置的投影。中心线距离按本地楼壳求交。全景跳转、取景方向以及树木遮挡都有误差。

|方向|Garden XY 米|中心线首个交点距离|
|---|---|---|
|[HORT 北，Google 2018 年 9 月](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2618212%2C-123.2529791&heading=161.79&pitch=-4.85&fov=59)|−246.982，−565.089|28.253 米|
|[HORT 东南，Google 2018 年 9 月](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2612811%2C-123.2523523&heading=286.16&pitch=-11.157&fov=84)|−235.152，−639.554|6.233 米|
|[WDL 装卸区，Google 2018 年 9 月](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2612811%2C-123.2523523&heading=11.804&pitch=6.121&fov=84)|−235.152，−639.554|14.236 米|
|[STRX 北入口，Dustin Dilts 2020 年 10 月](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26201599%2C-123.25255008&heading=162.018)|−209.240，−560.749|31.790 米|

- [UBC Plant Care](https://plantcare.ubc.ca/our-locations) 和 [Facilities](https://facilities.ubc.ca/resources/horticulture-building/) 核对 Horticulture Building 的功能和地址。按白色平屋顶门厅、外凸深色字、密格窗、银色双门和温室东面重建。HRDEM 指示接待处顶低于温室脊。温室顶按 GIS 标高 91.263 米设置，七列东西向屋脊、通风扇开启角度和窗框数量均为估计。
- [UBC Arts 校史](https://www.arts.ubc.ca/news/a-historical-tour-of-iconic-arts-buildings/) 的[早期正面照片](https://www.arts.ubc.ca/wp-content/uploads/sites/24/2019/07/storesroadannexbefore1923.png)与[另一角度](https://www.arts.ubc.ca/wp-content/uploads/sites/24/2019/07/storesroadannex1921-768x617.png)用于复核附楼四坡顶、宽老虎窗、格栅门廊和外墙开间。2020 影像确定赭红基座、六级台阶、浅色墙面和深蓝路牌。按 GIS 最高点 99.680 米约束烟囱，主屋脊约 98.41 米，背面小屋面、侧窗和木饰面仍需近照。
- WDL 依据巷道影像采用横向深灰板条、方形梁柱、木双门和蓝色垃圾车。依据门点 615 退让装卸区约 2 米。东面仅有门点 142 支撑，南北两面墙缝、板材、雨管与灯具属推定。屋面收边标高约 94.59 米。

## 局部验证

Blender 4.5.10 局部载入原始楼壳、材质与四个地块，在内存移除被替换的三个视觉代理后，检查三台相机中心射线。CPU 两线程、4 采样的前期 Cycles 试图用于核对 HORT 和 STRX 入口，随后按 860 修正步道边线、灯位和白色涂层。最终局部模型为 14 个网格、64,888 个三角形和 53 个碰撞体。五段路径各 401 个取样点，沿地面、踏步斜面及平台检查碰撞盒和四向水平射线。完整校园遮挡、最终渲染与 Godot 步行结果见整合版记录。

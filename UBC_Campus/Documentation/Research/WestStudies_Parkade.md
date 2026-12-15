# West Parkade，2140 Lower Mall

**制作中，尚未测试。** [WestStudies_Parkade.py](../../Scripts/WestStudies_Parkade.py) 在 SEC_004_011 生成 `ParkadeMall`。整合替换 `BLD_PARW_*` 和 `PARW | Campus envelope`，保留 SWNG 及既有树位。预设 `ParkadeNorth`、`ParkadeWest`。未执行模块测试、渲染或步行验证。

## 形体

[UBC 建筑 VBL10284](../../References/Buildings/ubcv_buildings.geojson) 为混凝土停车楼，GIS 记载 1992 年、12 层、总楼面面积 34,775 平方米。取 27 点顺时针外轮廓，保留两端楼梯间微小凸进。坐标以 EPSG 32610 的 481536、5457152 米为原点，旋转到 28° Garden 局部轴，取至毫米。[Timeslider 校园模型](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0) 的 2023 年资料提供约 79.95 至 98.60 米的整体范围。2 米 HRDEM 显示西、东车面最高板约在 96.2、97.8 米，两翼相差约半层，南北两端局部核心顶部接近 100 至 101 米。

[UBC 对访客的出口指引](https://blogs.ubc.ca/ubcdepressionstudy/driving-directions/) 说明 4 层横向通往 Douglas Kenny Building。参考这些资料与西侧开口数量，将 12 个编号层按东西各六个标高处理，同侧平均层距约 3.19 米。外立面表达开口、板边、栏杆、柱和柱帽，后方以暗面封闭，顶部为露天停放面、划线、灯杆和楼梯间。下部未建停车楼内部。两端斜板走向、最高层退台、车位线、灯具数量均为估计。

## 外部入口

[入口点](../../References/Buildings/ubcv_building_entraces.geojson) 对应的参考面距离为各行至原始轮廓的最近平面距离，未测量新模型中门面的实际偏差。

|入口点|位置|原轮廓距离 米|
|---|---|---|
|403|北面车道，门数为零|1.868|
|514|北面步道|1.244|
|545、577|西南、西北|0.811、0.195|
|578、579|东北、东南|0.736、0.080|
|208|南侧|0.045|

[路网](../../References/GIS/ubcv_routes.geojson) 2878 和 2879 确定车道，2505、5580、5753 至 5755、6078 和 6079 指示其余入口方位。[硬质铺装](../../References/GIS/ubcv_landscape_hard.geojson) 132、326 和 543 对应道路、中间岛和人行道。[植被记录](../../References/GIS/ubcv_landscape_soft.geojson) 2591、2712、2308 和 3600 分别用于设置北入口和南侧植床。西侧绿篱依据实景补入。西北与西南入口、东北出口高程和玻璃退距缺施工图。

## 影像

- [Jasmine Foong 摄影，The Ubyssey](https://www.ubyssey.ca/humour/every-parkade-ranked/) 的[入口照片](https://storage.googleapis.com/ubyssey/media/renditions/20210125_jasmine_foong_parkade3.original.jpg) 显示带黄色细圈的停车标牌、蓝色三角桁架、收费亭、混凝土楼板、黄色岛缘及蓝栏杆。告示区可变，保持空白。照片和全景均未保存为项目贴图。
- [西侧，UBC Studios 2019 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavZWcTg&heading=62&pitch=11) 取景点约 49.26248、−123.2556422。五排开放槽口、混凝土方柱及柱帽、每跨约三段的蓝色三道横栏、顶部灯杆和低矮树篱。
- [北入口，Google 2024 年 8 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=cdtrkIRDGzr4dVMpnsaqNA&heading=100&pitch=10) 约 49.2629404、−123.2559935。三根限高杆、三角形钢桁架、双柱、岛台、格状玻璃塔。
- [南侧通道，Google 2024 年 8 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=NY7F-X_YMWHmIPs9ehkGnw&heading=332&pitch=9) 约 49.2619366、−123.2551702。屋面错层、斜玻璃雨棚、蓝色立柱和楼梯塔。[UBC 设施通告](https://facilities.ubc.ca/2025/05/21/pedestrian-pathway-south-of-west-parkade-closed-june-2-until-the-end-of-july-for-construction/) 记录了该通道 2025 年的临时施工。场景未加临时封闭。

全景位置和方向由地理组回传，用于材料、构造和节奏推断。东面受 SWNG 遮挡，西侧立面的处理延伸至少量可见东侧。与 SWNG 净距最小约 0.195 米，接缝处不设外挑栏杆。

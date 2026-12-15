# West Mall Swing Space Building，2175 West Mall

**制作中，尚未测试。** SEC_004_011 的 `SwingMall` 由 [WestStudies_Swing.py](../../Scripts/WestStudies_Swing.py) 生成。整合时归档 `BLD_SWNG_*` 和 `SWNG | Campus envelope`，相邻的 PARW 保留。预设 `SwingEntrance` 和 `SwingSouth` 两个视点。未运行本模块、试渲或控制器测试。

## 测绘依据

- [UBC GIS VBL10304](../../References/Buildings/ubcv_buildings.geojson) 给出 21 个角点。按 EPSG 32610、工程原点 481536 和 5457152 米及 Garden 28° 局部轴，从楼壳读取顺时针边界，南北体量及东北两个玻璃突出部共用此边界。SWNG 至 PARW 最近仅约 0.195 米，西侧长接缝不加外挑设备。
- [UBC Timeslider](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0) 的 2023 年资料将该楼分为南楼 387 和北楼 657，面积约 921.77、809.80 平方米，顶标高分别为 96.95、106.95 米。参考[地理组整理的体量记录](GeographicAudit_Structures.json)。原楼壳全楼顶标高 108.31 米。2 米 HRDEM 南楼屋面约 96.1 米，北楼两侧约 103 米、中部约 107 米。模型采用南楼屋面 96.069 米、外缘约 96.95 米，北部阶梯形屋面 103.03 与 107.15 米，另有局部较高的屋顶罩体。各层退距、设备罩和女儿墙高为估计。
- [门点](../../References/Buildings/ubcv_building_entraces.geojson) 434、215 位于原外缘内约 0.489、0.070 米。双门按点位退入，入口走向按[路网](../../References/GIS/ubcv_routes.geojson) 637 和 2034。参考 [UBC 场地平面第 27 至 28 页](https://theatrefilm.ubc.ca/wp-content/uploads/sites/21/2020/12/Safety-Plan-TFPB-FIPR-Dec-18-2020.pdf#page=27) 所示主门与 West Mall Parkade 的关系。 [UBC 设施资料](https://learningspaces.ubc.ca/buildings/west-mall-swing-space-building-swng/) 和 [Weiler Smith Bowers](https://wsb-eng.com/portfolio/ubc-swing/) 提供楼名、用途、地址及建设年份。
- [硬质地表 543](../../References/GIS/ubcv_landscape_hard.geojson) 及[种植区 2589、3601](../../References/GIS/ubcv_landscape_soft.geojson) 约束道路收口、铺装和绿化。既有 TIN 保留。制作前地面资料显示主要门前与南门地形和 HRDEM DTM 差约 0.02 米以内。西南靠车库 Garden −303、−451.2 米处约高 0.15 米，−300、−454.84 米处地面局部坡度约 39%，不代表实地无障碍坡度，未对该处作削坡。

## 影像依据

地理组查看的多组全景如下。全景跳转与方向有偏差，以 GIS 为定位基准。没有保留或贴用影像。

|方向|参考与主要观察|
|---|---|
|东入口|[Google 2024 年 8 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=TXLlX4YCvnzDSsaPC3Brdw&heading=242&pitch=10&fov=84) 银框玻璃外凸楼梯塔、正面五格与斜向轮廓、长凳、U 形车架、蓝牌。[同点向北](https://www.google.com/maps/@?api=1&map_action=pano&pano=TXLlX4YCvnzDSsaPC3Brdw&heading=311.07&pitch=10.68) 可见门廊薄檐。另参照 [UBC 土地与食品系统学院的入口图](https://indigenous.landfood.ubc.ca/swing/)。|
|东北与北侧|[UBC Studios 2018 年 5 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_dHS1gE&heading=152&pitch=12) 淡米色四层翼楼，每层六个方窗，北侧转角一窗，底层上方金属带。[同点另一方向](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_dHS1gE&heading=233.21&pitch=15.27) 可见第二座玻璃塔。|
|南端|[UBC Studios 2022 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu6sbRzAE&heading=275.22&pitch=6.72) 玻璃转角、近实墙的白色外梯，向东升高，银色密杆护栏和蓝色路桩。|
|南段东墙|[UBC Studios 2022 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu6p6ZOQ&heading=317.81&pitch=20.87) 深色面板、两条较宽水平带、细银条，楼梯塔侧面四格与上方百叶。|

楼梯塔用不透明玻璃反光和表层深色斜带表示可见的轮廓，无室内建模。南面外梯按照片方向与两层净高估计 30 级，具体落点、踏步数量、灯具、排水、车架数量和西面墙体仍缺近照。阶梯及平台均附独立碰撞体，接触与实际通行待测。

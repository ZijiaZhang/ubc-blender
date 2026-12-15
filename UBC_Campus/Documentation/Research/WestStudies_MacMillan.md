# H.R. MacMillan 其余外墙

2357 Main Mall，VBL10060，SEC_005_010。南翼延伸到 SEC_006_010。[生成脚本](../../Scripts/WestStudies_MacMillan.py) 使用 `MacMillanMall`。保留 v016 `WestGateMall` 的东侧楼梯、实验室外墙、主入口、花架和庭院阶梯。保留测绘楼壳，停用 `MCML | Campus envelope`。

## 测绘和现场依据

- [UBC 轮廓](../../References/Buildings/ubcv_buildings.geojson) 和[门点](../../References/Buildings/ubcv_building_entraces.geojson) 由项目 `Geo.py` 投影至 EPSG 32610，减去 481536、5457152 米，再用钟楼坐标和 28° 旋转转至 Garden 局部坐标。脚本按顶边连接次序直接读取原 Blender 楼壳的 54 个角点。原始轮廓与 Phase 1 网格 XY 最大最近点差为 0.00069 米，仅说明工程转换一致。
- [UBC 建筑图 A000 和 A100](https://planning.ubc.ca/sites/default/files/2020-02/Architectural%20Drawings.pdf) 的总图、照片和剖面表明有三层地上层和一层局部露出的下层，北面为装卸区。[DP 14038](https://planning.ubc.ca/hr-macmillan-new-rooftop-exhaust-stack) 有屋顶排风管资料。[Orchard Commons 景观图](https://planning.ubc.ca/sites/default/files/2019-12/DP13034-Landscape_0.pdf#page=2) 标出 MacMillan Walk 及行人联系。
- [UBC 路网](../../References/GIS/ubcv_routes.geojson) 采用第 5398 行的西门通路及第 237、247、1038、3852、5404 行的南侧通路。混凝土面板按[硬地](../../References/GIS/ubcv_landscape_hard.geojson) 692 和车道 113 的交界布置，种植按[绿地](../../References/GIS/ubcv_landscape_soft.geojson) 3847、1573 和 1832。新增灌木位置为估计，保留测绘树木。

|校园方向与参考|Garden 取景点 XY 米|到首段轮廓的水平距离|可辨识的细节|
|---|---|---|---|
|[北，2019 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDL0uWq0QE&heading=108&pitch=13&fov=75)|−177.804，−658.713|26.535 米|突出屋顶的砖肋、浅色压顶、单双开间、实墙基座、双门、蓝色手推桶、装卸台与短阶|
|[西，2022 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu7KiZjAE&heading=80.92&pitch=22.78&fov=84)|−186.430，−678.181|13.058 米|深色格栅、窗带、较高的实墙顶段和端部双片墙|
|[南，2022 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICujMnr8wE&heading=333&pitch=9&fov=84)|−146.797，−764.696|6.204 米|深棕色双玻璃门、拉手、亮子、排水孔及灌木。核对双门另用航向 310°|
|[东侧主街](https://planning.ubc.ca/sites/default/files/2024-07/0MAIN11_0.png)及[校方图纸现场照片](https://planning.ubc.ca/sites/default/files/2020-02/Architectural%20Drawings.pdf#page=1)|沿用 v016|沿用 v016|树冠、玻璃楼梯、花架、灰色水平带及向上延伸的砖肋|

前三个取景点由项目地理校准组在 Google Maps 内核对，另参考[倾斜卫星视图](https://www.google.com/maps/@49.2600532,-123.2487048,200a,35y,332h,52.05t/data=!3m1!1e3)。方向以校园坐标轴为准。按实际全景位置和航向向 UBC 轮廓求交。西侧建议机位和实际全景相隔约 2.42 米，南侧相隔约 26.54 米。旧观察表 A16 与本次同一全景 ID 的日期标签不同，保留原记录。未使用影像作贴图。

## 误差和范围

18 条入口点中，152 和 619 已有 v016 对应入口。新增 15 处，面向外部的门平面中心相对门点的水平差为 0.016 至 0.852 米，各门结果在构建统计的 `supplementary_doors`。南门 375 参考成对玻璃门外观，因街景位置与 GIS 硬地不一致，沿墙向东适配 0.81 米以接近实测步道。1344 与 375 的双扇取自照片，两条 GIS 门记录各记一扇。1354、1355 用于补庭院门扇。1347 在北墙外 9.166 米，位于车道一侧，未擅自补门。

保留相邻 v016 的 113.340 米整块楼壳屋面。HRDEM 地表样点显示部分屋面约为 107 至 111 米，西南小翼可能更低。建筑图的设备间与管道需要配合楼顶分层重新拟合，暂未把设备叠在已有的较高整块上。门五金、梁线、砖肋高度、窗格数量、装卸台和栏杆均按图估计，植床深处及次要门洞仍需近照核查。没有制作室内。

Blender 4.5.10 选择性载入楼壳、两块实际地形和材质后，在内存构造并检查了 207,530 个三角面，未发现面积小于等于 1e−11 的三角形。两台相机中心射线均命中本模块。已查看两张 640 × 400、4 采样的 Cycles 局部试渲。西门、南侧步道、南门及 v016 主庭院三段路径每段取 401 个点，检查本模块碰撞盒，均未发现水平阻挡。完整场景光照、树木遮挡及 Godot 实际控制器成绩另见整合版记录。

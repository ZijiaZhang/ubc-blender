# Continuing Studies Building 与 English Language Institute

**制作中，尚未测试。** 2121 West Mall，SEC_004_011。[WestStudies_Continuing.py](../../Scripts/WestStudies_Continuing.py) 创建 `ContinuingMall`，设 `ContinuingFront` 和 `ContinuingCourt` 两个视点。归档原 `BLD_CSB_*` 和 `CSB | Campus envelope`，保留既有树位。无室内。未运行模型、预览或碰撞测试。

## 几何来源

- [UBC GIS VBL10083](../../References/Buildings/ubcv_buildings.geojson) 的 30 点顺时针边界，坐标为 EPSG 32610 减 481536、5457152 米后，按 28° Garden 局部轴取至毫米。保留朝北敞开的院落、东西侧退让和街面雨棚位置。 [Facilities](https://facilities.ubc.ca/resources/continuing-studies-building/) 记录建设年份为 1997 年。[ELI 联系资料](https://eli.ubc.ca/contact/) 提供使用单位与地址。
- [GIS 入口表](../../References/Buildings/ubcv_building_entraces.geojson) 的 498 位于屋顶轮廓内约 3.294 米，与现场玻璃墙相对大挑檐的退让相符。163、246、247 离最近原始外轮廓约 0.742、0.043、0.768 米。主门沿 636 接 West Mall 人行道 1419、2756，南侧服务步道参照 [3368](../../References/GIS/ubcv_routes.geojson)。次门、设备和地面衔接以点位推定，新模型门面误差未测。
- 2 米 HRDEM 显示前场约 85.74 米，后院服务门附近约 81.77 至 82.10 米。靠街高翼屋面向东升高至约 96.45 米，后侧坡屋面向外缘抬升至约 92 米，连接楼向南抬升至约 92.3 米。低入口挑檐约 91.5 米，红色设备段上方百叶围护约 96.3 米。屋面交接与次要设备间仅按影像和高度栅格推定。
- [硬地 543](../../References/GIS/ubcv_landscape_hard.geojson) 及[植被 1969、2097、3653、3655](../../References/GIS/ubcv_landscape_soft.geojson) 用于校准入户铺装、街边花带和院内绿化。

## 立面影像

[Destination Vancouver 采访中的街面近照](https://www.destinationvancouver.com/inspirations/city/studying-english-in-diverse-and-beautiful-vancouver-a-conversation-with-the-ubc-english-language-institute) 提供入口正面参照。门扇为白框玻璃双门，四根倾斜木柱支撑薄挑檐，底部有蓝绿、绿、紫色斜向图案。左边浅灰砖墙上下窗高不同，上层有外开窗。玻璃转角后方为红色墙体与浅色设备格栅。图中可见木凳、带盖垃圾桶、自行车和红色报箱。

[ELI 项目手册第 3 页](https://yourachoice.wordpress.com/wp-content/uploads/2014/01/revosed-eli-brochure.pdf#page=3) 及 [Vancouver 留学中心另外两个方向](https://www.vc-ryugaku.com/school/lang/s32.html) 复核入口挑出尺度、窄窗、砖墙深色檐带、靠北长凳及单车位。照片年代不同，选择有红色报箱的入口时期，单车数量和路牌文字排版为推定。未保存或贴用影像。南西背面和院内窗位缺近距离照片，采用同楼已有材料和开间逻辑。

补充参照来自 [2024 年 8 月 West Mall 正面全景](https://www.google.com/maps/@?api=1&map_action=pano&pano=fvifxqKHiSxcw6mXsQGxZA&heading=265&pitch=2&fov=84)、[东南侧三维图](https://www.google.com/maps/@49.2626227,-123.255027,83a,35y,39.47t/data=!3m1!1e3) 与[北院三维图](https://www.google.com/maps/@49.2634189,-123.2541029,84a,35y,241h,38t/data=!3m1!1e3)。照片可见五组单车环架、白色镂空凳、三道深色铺装条和连链矮桩。入口上方约十至十一个采光窗开间，后侧有连续带窗，设备间周围有金属围护。固定构件与早期照片一致的部分参考两者，街具更新、屋顶设备和后院玻璃的具体年代仍有不确定性。

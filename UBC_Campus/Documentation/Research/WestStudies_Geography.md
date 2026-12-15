# Geography · 1984 West Mall

[建筑脚本](../../Scripts/WestStudies_Geography.py) 通过 `GeographyMall` 创建外观。入口、屋顶和外梯均为静态模型，未做室内、预览、测试或运行验证。保留 `GeographyRoad`、`GeographyWest`、`GeographyCourt` 三个视点。归档对象为旧的 `BLD_GEOG_*` 与 `GEOG | Campus envelope`。

## 测绘与时相

- [UBC GIS](../../References/Buildings/ubcv_buildings.geojson) VBL10411，SEC_004_012。底层保留 47 个边界点，面积 2657.66 平方米。上层收回东侧讲堂及南侧单层凸部。[历史结构 VBST10513](GeographicAudit_Structures.json) 地面 82.00 米，最高点 93.177 米。结合 HRDEM，主屋面标高取 92.456 米，带折线的女儿墙和压顶约 93.18 米，低屋面约 88.1 米。入口台阶按当前局部地形标高调整。
- [学校设施页面](https://facilities.ubc.ca/resources/geography-building/) 和 [UBC 2017 年建筑价值说明](https://planning.ubc.ca/sites/default/files/2025-02/Geography%20SoS%2022august17.pdf) 第 9 至 10 页的原始 B21 图纸及现状照片，确定 1925 年 Applied Science 楼的两翼比例、正面上层十二组双窗、翼端三联窗、落水斗和主门位置。以 [RJC 修缮照片](https://www.rjc.ca/project-details/university-of-british-columbia-geography-building-rehabilitation.html) 和近年街景为现状参照。
- [入口点](../../References/Buildings/ubcv_building_entraces.geojson) 590、748 对应西侧门廊，1117 为中段小门，381、382、1373 至 1375 对应东院，531 为东南入口。1115 和 1116、1118 和 1119、1120 和 1121 各组平面接近，按外楼梯上下出口处理，实际高程待测。[步道](../../References/GIS/ubcv_routes.geojson) 2670、2676、6828、6829、6854 供门位定位。

## 外观证据与估算

[2018 年 5 月西面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDag9iTngE&heading=69&pitch=9&fov=84) 可见九格上窗、整面下窗、红色双扇门、方灯、门楣文字及两端混凝土外梯。[2019 年 7 月东院](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavbjL2wE&heading=237&pitch=1&fov=84) 可见外梯、下层窗以及高低错落的红门。[2024 年 8 月西南角](https://www.google.com/maps/@?api=1&map_action=pano&pano=85ufTAMQCyDLjy7Itl9ZRw&heading=5&pitch=7&fov=84) 用作墙色和窗格参照。[上空视图](https://www.google.com/maps/@49.264968,-123.256611,148a,35y,39.47t/data=!3m1!1e3) 可见北侧深色屋面、褐红风管和中部两处天窗。管径、天窗尺寸、窗套深度、排水管、栏杆、门廊与侧窗分格均按比例估算。没有保存或贴用实景影像。

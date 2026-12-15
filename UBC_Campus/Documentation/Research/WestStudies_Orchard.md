# Orchard Commons 与 Vantage College

[WestStudies_Orchard.py](../../Scripts/WestStudies_Orchard.py) 生成 `OrchardWestMall` 及 `OrchardWest`、`OrchardSouth`、`OrchardNorth` 三视点。替换 ORCH 的体块和旧外皮。保留草坪、坡道和社交阶梯给 [OrchardGardens](../../Scripts/LandscapeStudies_Orchard.py)。尚未渲染或测试。

## 依据与体量

- [UBC 总图 VBL10013](../../References/Buildings/ubcv_buildings.geojson) 是由两块不相连的面组成的单栋记录，[分栋数据](../../References/Buildings/ubcv_subbuildings.geojson) 记录 Braeburn、Bartlett、Open Kitchen、Vantage College 与 Hummingbird。[历史结构](GeographicAudit_Structures.md) OBJECTID 19、690、691、692、693 区分两栋高层和脚下低座。主体采用现状轮廓，内部拆分利用历史边界，东面按新总图略内收。
- [UBC DP13034](https://planning.ubc.ca/orchard-commons-vantage-college) 的 [DP301–304 和局部剖面](https://planning.ubc.ca/sites/default/files/2019-12/DP13034-Elev_0.pdf#page=2) 说明宿舍标准层高 2.65 米、三层起点 94.50 米，北楼至 19 层、屋面 140.55 米，南楼至 20 层、屋面 143.20 米。机房高度约 4.315 米。西侧低座结合 86 米低地坪与东侧约 90 米街道。Vantage College 设计女儿墙顶 103.86 米。分区处理使高度与 HRDEM 起伏相符。历史清单中的 ORCH 统一高度 30.51 米未用于塔楼。
- [建筑说明](https://planning.ubc.ca/sites/default/files/2019-12/DP13034-Description.pdf#page=6)、[GHL 竣工照片](https://ghl.ca/projects/ubc-orchard-commons/) 和 [Ubyssey 庭院照片](https://ubyssey.ca/news/development-of-child-care-centre-at-orchard-commons/) 可见全高预制白板、上下小幅扭转、窄窗一侧活动扇、两层玻璃墙、独立透明电梯井及水平白色屏板。程序逐单元改变边缘及厚度，窗面使用既有 Street 住宅玻璃。未复制原板型。
- [鸟瞰](https://www.google.com/maps/@49.259126,-123.251411,195a,35y,39.47t/data=!3m1!1e3) 参照设备区及风机阵列。UBC Studios 2022 年 7 月 [庭院视点](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICurOOwOQ&heading=153&pitch=23&fov=84) 补充基座材料。

## 范围

入口以 [GIS](../../References/Buildings/ubcv_building_entraces.geojson) 投影为主。570 位于南侧 Vantage College 入口退台，871 和 872 位于 Braeburn 西端，1245 至 1248、868 位于庭院。建筑内部的点、装卸区高差与地下空间未复原，设备间、竖框宽度、入口檐、格栅、窗排、标牌和局部门位尚属估算。宿舍与公共用房的使用范围沿革不完全对应几何分区。独立的 ORCC 新托育中心不属于本组。无照片或室内资产。

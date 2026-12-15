# Auditorium Annex Offices · 1924 West Mall

本期用 [WestStudies_Auditorium.py](../../Scripts/WestStudies_Auditorium.py) 建立 AUDX A、B 外观，与 [WMAX](WestStudies_Annex.md) 共用木挂板、门窗及外廊构件。登记 `AuditoriumMall` 和 `AuditoriumWest`、`AuditoriumSouth`、`AuditoriumCourt` 三个视点。归档旧 `BLD_AUDX_*` 和 `AUDX | Campus envelope`。项目尚未测试，未渲染或运行。

## 分体和标高

- [UBC Learning Spaces](https://learningspaces.ubc.ca/buildings/auditorium-annex-offices-audx/) 列明地址、用途及教室。[设施资料](https://facilities.ubc.ca/resources/auditorium-annex-offices-b/) 标记 B 座建于 1969 年，面积 692 平方米。两座在 [UBC GIS](../../References/Buildings/ubcv_buildings.geojson) 以一个多多边形 VBL10228 登记，SEC_004_012。
- 分别采用[子建筑](../../References/Buildings/ubcv_subbuildings.geojson) VSBL10022、VSBL10190 边线，保留 B 西侧比总轮廓多出的约 1 米外挑。A 北翼与南翼在 y≈33.19 米处分开处理。[结构 VBST10276、VBST10275](GeographicAudit_Structures.json) 对应屋面高程 92.045 米及 90.56 米，与 HRDEM 高差相符。估计 A 座外廊 84.293、88.156 米，B 座 82.831、86.692 米。
- [UBC 入口](../../References/Buildings/ubcv_building_entraces.geojson) 519 为北面西端入口，696 为 B 东面入口。253、285、289、290、1380 至 1384、1410 至 1428 分别依外廊位置处理。立面上相近的门点分配到不同楼层，A 北翼转角 1411 至 1424 中的多处门位沿外廊平移避让。[步道](../../References/GIS/ubcv_routes.geojson) 777、778、2236、2262、2189、2237 定位前后坡道及楼间通道。

## 可见细部

[2016 年 11 月校园摄影记录](https://gourmet-travelogue.doorblog.jp/archives/46893828.html) 中，[A 座](https://livedoor.blogimg.jp/drkgw2012-gourmet_travelogue/imgs/a/8/a85724b7-s.jpg) 西面为灰白木板、上下窗间黄板、顶悬通风扇和深色横板线脚。[B 座](https://livedoor.blogimg.jp/drkgw2012-gourmet_travelogue/imgs/3/9/399686e1-s.jpg) 西面六跨，外露木柱、深色踢脚、墙脚通风口及深蓝标牌，北墙无窗。

[2019 年 7 月 A 座北面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDanbnTEw&heading=146&pitch=5&fov=84) 显示从中间向两侧上升的两道木梯、靠近地面的深色折返坡道、木栏和柱间叠板。梯顶投影约在 x=−219.3、−233.4 米，街景视点误差约 3 米。[东侧视图](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3YKQ4AE&heading=307&pitch=4&fov=84) 提供黄门和窗下板参照。[上空视图](https://www.google.com/maps/@49.265323,-123.256934,141a,35y,39.47t/data=!3m1!1e3) 显示三个低平深色屋面。侧廊、背面分跨和补充楼梯为估算。无室内或通行验证，未保存、贴用实景资料。

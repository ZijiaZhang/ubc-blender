# Ponderosa Commons West · Arbutus House 与 Maple House

**制作中，尚未测试。** [脚本](../../Scripts/WestStudies_Arbutus.py) 创建 `ArbutusMall`、`ArbutusWestMall`、`ArbutusCourt` 和 `ArbutusLower`，替换 `BLD_PCW_*` 与 `PCW | Campus envelope`。复用 [Audain 的材质和字体函数](../../Scripts/WestStudies_Audain.py)。无室内，未运行模型、预览或游戏测试。

## 边界与层高

6488 University Boulevard，SEC_004_011。[UBC GIS VBL10310](../../References/Buildings/ubcv_buildings.geojson) 的 14 点外轮廓面积约 1799 平方米。分栋[VSBL10073 和 VSBL10095](../../References/Buildings/ubcv_subbuildings.geojson) 的划界包含低层门厅。采用[历史结构表](GeographicAudit_Structures.json) 和 2 米 HRDEM 地表按上部屋顶分别建模。西侧高塔 VBST10654 檐顶 128.15 米，东西向低翼 VBST10393 檐顶 107.32 米。西端入口地面约 79.7 米，东端约 85 米，不能直接套用整体地面中位数与单一楼高。

采用[入口表](../../References/Buildings/ubcv_building_entraces.geojson) 的 280、287、510、552 沿最近玻璃面定位。部分门位与立面线相差约半米，标牌文字排版根据校方资料估计。[路线](../../References/GIS/ubcv_routes.geojson) 1957、2755 穿越高塔下方，3280 经低翼中央开口通往大学大道。采用独立下层体块和架空碰撞，保留三条通道。螺旋梯为外观构件，不作上楼通道。

## 立面与街景

- [UBC Phase 1 West 平面](https://planning.ubc.ca/sites/default/files/2019-12/DP11020-Phase1W-Plans.pdf) 和[立面](https://planning.ubc.ca/sites/default/files/2019-12/DP11020-Phase1W-Elev.pdf) 显示架空高塔、圆柱网、贯通廊道、低翼分段及沿街高差。A3.11 至 A3.14 和落成照片用于判断交替宽窄开间。实际材料配色按影像推定。
- [UBC Graduate School 的高塔底部照片](https://www.grad.ubc.ca/campus-community/housing/ubc-student-residences) 可见深浅预制条带、窄开窗、木吊顶、长条灯、粗圆柱和赭黄色螺旋梯。[CSLA 入口照片](https://www.aapc-csla.ca/awards-atlas/ponderosa-commons) 可见上部纵向肌理和通道玻璃。地址与分栋名称参照[校报实拍](https://ubyssey.ca/news/eight-ubc-students-scammed-by-fraudulent-ponderosa-sublets/)。
- [Lower Mall 2019 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3bef_gE&heading=58&pitch=18) 可见首两层退进玻璃、青绿色窄条和底部外开窗。[West Mall 2024 年 8 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=NB3ReG0DQ967HBfajDZjNg&heading=165&pitch=16) 有 Mercante 门厅和绿篱。商业门面的桌椅、品牌、入口高差和植物未完整复原。[三维视图](https://www.google.com/maps/@49.262403,-123.255668,165a,35y,39.47t/data=!3m1!1e3) 显示浅色屋面与暖通设备，白色风管和具体设备数量为近似。没有留存或贴用图像。

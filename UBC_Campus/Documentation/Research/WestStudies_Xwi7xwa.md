# X̱wi7x̱wa Library · 入口及地形衔接

v039 的 [WestStudies_Xwi7xwa.py](../../Scripts/WestStudies_Xwi7xwa.py) 补充 [v033 第一民族长屋及图书馆](WestStudies_Longhouse.md)。集合 `XwiApproach`，视点为 `XwiLanding`、`XwiStairs`、`XwiRamp`。尚未测试，未执行渲染、通行或碰撞验证。

## 地形与建筑交界

UBC [建筑 VSBL10042](../../References/Buildings/ubcv_subbuildings.geojson) 为半地下圆形建筑。HRDEM 在[图书馆入口 100](../../References/Buildings/ubcv_building_entraces.geojson) 记录约 82.35 米，与平台高度接近。[VBST10649](GeographicAudit_Structures.json) 基准 78.10 米、屋顶 82.711 米，长屋东端外廊地形约 78.0 至 78.3 米。本期将入口平台推定为 78.172 米，平台压顶 82.681 米，西侧廊道按长屋既有方向连接。

[WestStudies_Cut.py](../../Scripts/WestStudies_Cut.py) 提供 SEC_004_012 的地形裁切边界 `CUTS`，采用 Garden 平面米制坐标。三块凸多边形的交叠部分取并集。

| 范围 | 尺度与定位 | 建模处理 |
|---|---|---|
| 图书馆本体 | 圆心 (−284.361, −86.562)，半径 11.922 米内接 24 边形 | 重新建立内庭、环廊、入口上部挑板与开口 |
| 北侧连接 | 长屋局部横轴 53.322 至 71.816 米，净宽约 4 米 | 入口通道铺面、渐变坡面、石带与挡墙 |
| 东侧楼梯 | 以 (−275.834, −95.519) 至 (−281.338, −89.238) 为纵轴，裁切横向 ±1.163 米 | 入口衔接平台与低处行走面沿相同轴线延伸 |

保留原始数据。归档 `Longhouse | Solid walls`、`Longhouse | Xwi7xwa plaza`、`Longhouse | Library timbers` 和 `Longhouse | Plaza rails`，其替代对象包括完整长屋主体、带东侧开口的图书馆主体、铺面、梯段和木构。沿用 v033 外墙玻璃、长屋饰面和三个低位门扇。

## 路线证据和估算范围

- [UBC 路线](../../References/GIS/ubcv_routes.geojson) 中 6771 标记为有楼梯，6770 和 6086 均为无楼梯。东侧采用两段 13 级，从 82.483 米下降至 78.172 米，中间加平台。西侧保留过廊连接 6087。踏步数、梯宽、转折、光井和房间边界为估算。南侧 6470 坡道及 Agricultural Road 方向的另一路楼梯已由 [StreetStudies_AgriculturalWest.py](../../Scripts/StreetStudies_AgriculturalWest.py) 处理。
- [2021 年 8 月过廊](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJXdwAE&heading=40.63&pitch=9.59&fov=84) 及[转向东侧](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJXdwAE&heading=96&pitch=15&fov=84) 观察到深色栏杆、白色窗框、混凝土挡墙、圆弧玻璃与卵石。[屋面俯视](https://www.google.com/maps/@49.265859,-123.25659139,47a,35y,180h,39.47t/data=!3m1!1e3) 用来确认中庭开口和东侧楼梯相对位置。楼梯下端的实际弧度未测量，按 GIS 路线简化为直段和平台。
- [学校入馆说明](https://xwi7xwa.library.ubc.ca/about/get-directions/) 说明可从长屋和图书馆之间的通道到达。未建立室内，入口门扇不交互。此为几何估计，未验证连续通行、栏杆碰撞或无障碍标准。实景影像只作参照。

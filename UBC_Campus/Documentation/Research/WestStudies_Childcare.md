# Orchard Child Care

[WestStudies_Childcare.py](../../Scripts/WestStudies_Childcare.py) 生成 `ChildcareWestMall`、`ChildcareWest` 和 `ChildcareEast`，替换 ORCC 旧体块。**规划设计，施工中，未入住，尚未测试。** 该项目与 Orchard Commons 东南端既有 Hummingbird 不同。

- [UBC GIS VBL10458](../../References/Buildings/ubcv_buildings.geojson) 记录 2378 West Mall 斜向四角、单层、高 6 米，43 号主入口靠北。模型按现场坡向约 86.42 米地坪；设计图改版后位置与 GIS 并非精确一致，以现状 GIS 约束外缘。
- [DP24010](https://planning.ubc.ca/OrchardChildCare) 在 2024 年 9 月的 [修订建筑图](https://planning.ubc.ca/sites/default/files/2024-10/2316%20UBC%20Orchard%20Childcare_240920%20Arch%20DP%20Amendment%201%20R1%20reduced.pdf) 调整建筑位置，为院落腾出更多空间。第 8–13 页给出一层平面、屋面、四周立面、剖面、门窗类型。斜向屋脊连接西南、东北角，两侧屋顶落向对面角点；轻金属立边、逐面倾斜窗台、局部高窗、南侧玻璃和有顶露台按立面比例制作。金属灰色和板缝间距为估测。
- 轮廓沿 GIS 较长轴约 34.5 米，未额外向北平移 3 米。门位、进深、屋顶采光孔及详部按现状轮廓同比例修正。入口踏面与地形的细微差别待观察。未导入设计图纸、儿童或室内，院落的景观部分不在本组。

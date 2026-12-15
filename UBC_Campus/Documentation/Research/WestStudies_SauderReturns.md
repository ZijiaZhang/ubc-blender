# 亨利·安格斯楼和 David Lam 后场

[AngusCourtMall](../../Scripts/WestStudies_Angus.py) 设 `AngusCourt`、`AngusLane` 两视点。[LamCourtMall](../../Scripts/WestStudies_Lam.py) 设 `LamCourt`、`LamLane`。均为补充外立面，不替换已有网格。保留 [Mall_Business](../../Scripts/Mall_Business.py) 的 Main Mall 幕墙、圆厅、门廊、字牌和两栋楼的底模及碰撞。仅新增地面设施碰撞。尚未渲染或测试。

- [UBC 总图](../../References/Buildings/ubcv_buildings.geojson) VBL10067 以西南楼梯、逐级退入的教室翼和中庭投影分别定位。UBC Studios [2022 年 6 月西侧](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh5_yNg&heading=41&pitch=19&fov=84) 显示两面混凝土竖肋之间的细长玻璃槽、浅色层间带、蓝绿色玻璃、曲面金属收边和四枚白色菱形构件。参考 [Acton Ostry](https://www.actonostry.ca/work) 对旧教学楼的翻新。门口根据 [451、239、238、1257 和 1451–1454](../../References/Buildings/ubcv_building_entraces.geojson) 投影。西面规划中的 [Powerhouse](WestStudies_Sauder.md) 可能部分遮住早期实景。
- VBL10278 使用西侧 31.145 米轮廓，补北侧退台、八开间窗和门 634、978、1449、1450。UBC Studios [2019 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDanYeSvAE&heading=70&pitch=22&fov=84) 显示成组三联蓝窗、装卸门、玻璃砖、横百叶和七级低梯。踏面按现有地形高度设定。
- [历史结构图层](GeographicAudit_Structures.json) 区分 VBST10068、10598、10599、10693 四个 ANGU 块。保留原有单一 GIS 外壳标高，因此上部继续分窗，未分别降屋面。两座楼旧照片未覆盖的高区、设备、板间缝、玻璃颜色、门宽及护栏为推定。未储存照片。

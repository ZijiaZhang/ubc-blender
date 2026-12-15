# v070 · Henry Angus Building 与 Main Mall 幕墙

VBL10067，2053 Main Mall。模块 SauderCrown（624），SauderGlass 和 SauderProfile 为预设相机。按要求没有运行、测试或渲染，门厅、角部接缝、露台净空、屋顶和碰撞仍待用户检查。

## 高度和范围

[西侧旧研究](WestStudies_SauderReturns.md) 和 [地理登记表](GeographicAudit_Structures.json) 说明了原来统一屋面的局限。UBC 设施目录最高楼高 31.27 m，项目中位地面 89.56 m，若整栋外推即为 120.83 m。用 [UBC 结构分期图层](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0) 的对象 69、599、600、694 配合本地 2 m DSM 重建高度分区。UBC Garden 以 EPSG 32610 的 E481536 N5457152 为项目原点，平移到 CLCK，再旋转 28°。保留 2026 年 [UBC 设施轮廓](../../References/Buildings/ubcv_buildings.geojson) 的 23 个外顶点，旧图只用于内部分界和高度判断。旧图经纬坐标直接转换约偏西 0.7 m、偏北 1.1 m，外边线优先贴合现行 GIS。

| 分部 | 分期记录 | 影像及 DSM 依据 | 采用标高 |
|---|---|---|---|
| Main Mall 和南北翼 | VBST10068 / VBST10598 | x −114 m 处屋面大部在 106.5–107.1 m | 107.44 m，旧壳降低约 13.39 m |
| 西侧采光庭 | VBST10599 | 西侧 x −139 m、y −224..−196 m 的 DSM 约 109.4–110.7 m | 110.94 m |
| 西南塔 | VBST10693 | 档案 117.71 m，塔身 DSM 约 117.8–119.2 m | 118.89 m，按檐口拟合 |

东侧退入的设备带 x 约 −120.58 m，DSM 在 y −232..−196 m 接近 109.6 m。设备边缘、百叶和采光顶檩条属外推。中庭西侧玻璃和旧混凝土细部按独立构件复用。塔身窗带随屋面调整。南端靠近 University Boulevard 的上两层沿原轮廓 y −259.46 m，底层及其上一层北退 2.80 m，形成悬挑。保留较低的 Main Mall 立面基座、原门廊承托和门组，门廊更新由同批独立模块负责。

## 影像

- [Acton Ostry Architects 项目档案](https://www.actonostry.ca/work/education/ubc-sauder-school-of-business) 说明了彩色玻璃的设计和多期改造。[东南转角](https://www.actonostry.ca/img/containers/assets/work/SAU-Main-Mall-%26-University-Blvd-ME-1644013008.jpg/5b6ce9471a58eb229cec1212cc22894e/SAU-Main-Mall-%26-University-Blvd-ME-1644013008.jpg) 显示前部三层幕墙、后退的塔楼及南端的两层挑出。[南端正视](https://www.actonostry.ca/img/containers/assets/work/SAU-wrap-around-glazing-01.jpg/81b08791c7129b32394714597415e2c8/SAU-wrap-around-glazing-01.jpg) 中可见近 24 格竖玻璃、两扇浅色玻璃夹一块彩色背板的非等距节奏、浅色横带、下缘清玻璃和宽挑檐。
- [UBC Sauder 旧照](https://org-www.sauder.ubc.ca/sites/default/files/2019-02/About-Campus-Gallery-02.jpg) 给出门廊上方窄黄绿色构件与银白侧边，[校园规划处街景](https://planning.ubc.ca/sites/default/files/2024-06/SAUD01_0.jpg) 显示较新白色雨篷。门廊雨篷和地面标识交由同组 University 模块。旧照和现况未必完全同色。
- 同组校准员直接查看 UBC Studios [2019 年 7 月北端](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3b20fQ&heading=226.66&pitch=14&fov=76)，确认蓝绿背板、深浅交替的竖缝和顶端白色包边。[2019 年 7 月南侧斜视](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavZuFRQ&heading=191&pitch=3&fov=62) 估计南端退距 2.2–2.9 m，采用 2.8 m。方向斜，非实测。
- [2022 年 6 月中段](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh4eBDA&heading=242&pitch=6&fov=77) 实际站位 (49.2651724, −123.2532361)，Garden (−87.458, −227.895)。入口点 611 预测真方位 242.05°，距 24.78 m。原入口外立面约 x −108.70 m，投影方位 242.09°，与门点差 0.04°，即切向约 0.015 m，纵深仍压缩约 3.53 m。此数为两个模型控制面之间的差值，不是影像量测精度。北端站位 (49.265554, −123.2535885)，Garden (−90.013, −178.393)。入口 205 从 207.18° 投到 201.21°，因保留了原压缩门廊，约差 5.97°。不移动既有街道和落地门槛。

## 组装

准确退役名单在 [WestStudies_SauderCrown.py](../../Scripts/WestStudies_SauderCrown.py) 的 MASSES 和 VISUALS。归档旧 ANGU 体量、BusinessMall 旧正面及 AngusCourtMall 八件高区相关视觉网格。保留后者 Entries 和 Ground contact，DLAM 保持独立。一个新组合网格重建建筑碰撞。办公窗使用 Street | Reflected daylight，彩色背板与细竖遮阳另设材料。玻璃分格、翼片厚度和幕墙局部颜色由照片推定，未保存外部影像。

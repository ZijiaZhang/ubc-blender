# Coal and Mineral Processing Laboratory 与 Keevil 附楼

2332 West Mall，SEC_005_010。[WestStudies_Keevil.py](../../Scripts/WestStudies_Keevil.py) 生成 `KeevilMall`。整合须归档 `BLD_MINL_*` 及 `MINL | Campus envelope`。保留 v014 的原始坐标、树位及地面。门窗采用外观模型，地面层西侧留有室外服务通道。

## 校准

- [UBC 楼壳 VBL10068](../../References/Buildings/ubcv_buildings.geojson) 决定八角外轮廓，[分楼 VSBL10004](../../References/Buildings/ubcv_subbuildings.geojson) 给出西侧约 9.46 × 27.69 米新增体段。脚本在 EPSG 32610 工程基点 481536、5457152 米的 28° Garden 坐标内从原始网格取点。八点相对毫米级索引最大差 0.000574 米，实际现场精度仍取决于测绘资料。
- 2 米 HRDEM 表面栅格显示既有东楼屋顶约 100.2 至 100.7 米，中央设备区约 101.7 米。西侧附楼大部分屋面位于 98.1 至 99.3 米。模型东楼平顶 100.582 米，设备罩顶约 102.08 米，附楼顶约 98.82 米。原始整块模型最高标高 102.838 米。屋顶设备外形及各处女儿墙高度仍需实测。
- [门点](../../References/Buildings/ubcv_building_entraces.geojson) 769 位于原轮廓内 3.529 米，入口按照片退到北廊下。1234 至 1237 位于原轮廓内约 5.85 至 8.74 米，按西侧首层开口、下层平面和门点位置推定为室外通道，具体凹入范围待复核。各门水平偏差以门中心与 GIS 门点的欧氏距离计算。

|位置|行号|水平偏差 米|
|---|---|---|
|北廊|769|0.152|
|通道|1234、1235、1236、1237|0.226、0.746、0.454、0.197|
|东面|1238、1273|0.026、0.024|

- [GIS 路网](../../References/GIS/ubcv_routes.geojson) 6027 为阶梯，868 为坡道，584 和 5357 为入口路径。附楼的实景照片显示上层入口西面为两跑阶梯，东面为通长步道。两条路网交汇处下方的原有 TIN 标高约 87.35 米。考虑原有地面和高差，新增平台标高 90.348 米，西端总提升约 3.72 米，估计 7 加 15 级踏步，分别使用两个连续斜面碰撞体。北坡道至东端约 90.48 米。建筑下方不挖改地面。
- [硬质铺装](../../References/GIS/ubcv_landscape_hard.geojson) 742、809 和[种植区域](../../References/GIS/ubcv_landscape_soft.geojson) 1942、2415、3341、3342 决定前场与绿化范围。南侧弧形挡墙半径、灯位、雨水花园卵石及地被密度均为估计。

## 图像与图纸

[UBC 董事会 2010 年 6 月 9 日方案附件 2，第 6 至 7 页](https://bog3.sites.olt.ubc.ca/files/2025/11/SUB-BG-10-06-09_7.6-Norman-B.-Keevil.pdf#page=6) 描述西侧新增体量、下层通道、相邻坡地和雨水花园。以 [UBC Properties Trust 建成照片](https://ubcproperties.com/project/norman-b-keevil-institute-of-mining-engineering/) 和 [UBC Sustainability 第 1 至 2 页](https://livinglabs.ubc.ca/sites/default/files/2022-08/UBC%20Mass%20Timber%20Building%20Profiles%20C%20to%20O.pdf#page=1) 复核西立面两条带窗、五加三片垂直遮阳、银灰错缝锌板、木廊、扶手、外网、首层三个窗及车架。[建筑师 JDa](https://jdarch.ca/project/coal-mineral-processing-laboratory/) 还说明天沟、混凝土落水构件和石景。Sustainability 图册误写为 East Mall，采用 [UBC Facilities](https://facilities.ubc.ca/resources/coal-and-mineral-processing-laboratory/)、[Mining](https://mining.ubc.ca/about/facilities) 和门面实景一致的 West Mall。

下表记录校准组查看的四向全景。位置按回传点投影，距离为水平中心线首次穿过 GIS 外轮廓的长度。该数值没有消除全景拍摄点和坐标的偏差。未保存或贴用街景图像。

|方向与日期|Garden XY 米|首段距离|观察|
|---|---|---|---|
|[东，Google 2018 年 9 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=0VsYfSY4coFN_KLoaJ3ybw&heading=247&pitch=10)|−182.708，−669.404|19.842 米|两樘三列六排绿色卷门、通风百叶、深色门对、灯具和蓝牌|
|[北，UBC Studios 2022 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu7OuzpwE&heading=197&pitch=6)|−208.914，−636.312|17.417 米|横肋板与银灰遮阳的转接、绿框阶梯状窗带|
|[南，UBC Studios 2022 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu7N_tHw&heading=307&pitch=9)|−206.890，−681.329|6.351 米|逐段增高的窗带、植被边坡及矮墙|
|[西南，UBC Studios 2022 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICuqoPEswE&heading=51)|−251.388，−678.392|21.688 米|树木遮挡严重，锌板正面以校方照片为准|

## 局部验证

Blender 4.5.10 选择性载入楼壳、四块地形与材质，内存中分别生成东西两张 640 × 400、4 采样 CPU Cycles 试图，再调整西面取景上缘、浅色踏步和地址字牌。最终局部模型有 16 个网格、72,416 个三角形及 96 个碰撞体。五条路径各取 401 点，计算踏步斜面和平台的局部接触高度，检查碰撞盒及四向水平射线，未发现挡路的构件。完整校园树木遮挡、实机控制器和最终取景仍以整合版为准。

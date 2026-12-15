# CIRS，2260 West Mall

VBL10162，SEC_005_010。北端接 SEC_005_011。[WestStudies_CIRS.py](../../Scripts/WestStudies_CIRS.py) 生成 `CIRSMall`，依赖 [WestStudies_MacMillan.py](../../Scripts/WestStudies_MacMillan.py) 的定向墙面坐标。整合时同时停用旧的 `BLD_CIRS_*` 和 `CIRS | Campus envelope`。旧楼壳填满了现场的步行通廊。

## 平面和高程

- 依据 [UBC GIS 上层外缘](../../References/Buildings/ubcv_buildings.geojson)，以 EPSG 32610、481536 和 5457152 米为工程坐标基准。脚本从实际模型取 19 个保留转角，结合 28° Garden 局部轴建立两翼和连接体。Phase 1 简化了东面弯墙的 3 个近共线点，19 个保留点与相应原始顶点的最大平面误差 0.00057 米。脚本另对毫米级坐标提示值做检验。
- [Perkins + Will 的立面、剖面、天井照片与结构示意](https://livinglabs.ubc.ca/sites/default/files/2022-08/CIRS%20Overview%20Perkins%20and%20Will%20Architects.pdf) 和[建筑师底层平面，Zaleski 第 13 页](https://www.maxwellzaleski.com/wp-content/uploads/2021/09/Sustainable-Architecture-Conductor.pdf#page=13) 用于确定西南独立玻璃体、南北两翼、低庭院屋面及底层外部通道。保留地面以上四层，未建室内。
- 旧轮廓平顶标高 110.414 米。HRDEM 2 米栅格在南北两翼多为 104 至 106 米，在中央绿屋面约 94 至 96 米，东端局部约 108 米。按此估计重建北翼 104.218、南翼 104.917、连接体 105.596 和东侧塔顶约 108.216 米。低屋面曲率、顶部轮廓、窗格节距及收边待复测。模型最高点较原始整块低约 2.20 米。
- [UBC 门点](../../References/Buildings/ubcv_building_entraces.geojson) 按记录顺序计数。121、122、132、250 的门平面中心水平误差分别约 0.815、0.480、0.033、0.021 米。122 距旧楼壳边界最近点 9.335 米，依据底层平面和[通向西门的路网](../../References/GIS/ubcv_routes.geojson) 588、1021 和 1023 向檐下退让。西侧短阶依据 5779，前场按 1219 对接。楼梯数和坡度为顺应现有地面所作估计。

## 影像依据

地理校准组复核了 [Google 3D 斜视图](https://www.google.com/maps/@49.2601681,-123.2495112,197a,35y,332h,52.05t/data=!3m1!1e3) 和三个街景方向。下表为全景位置投影及其水平中心线到 UBC 上层轮廓的首个交点距离，无法由这些距离推算拍摄位置的绝对误差。

|方向与日期|Garden 取景位置 XY 米|首段距离|观察|
|---|---|---|---|
|[西，2022 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu6sWjSg&heading=70)|−282.661，−548.487|17.689 米|外挑藤架、三层玻璃和后退的入口|
|[南，2018 年 9 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=ykb86W-TC5WcqnLpymQk4w&heading=329)|−246.982，−565.089|6.705 米|覆木檐底、玻璃图案、外挑光伏遮阳、上悬窗、车架和穿楼步道|
|[北，2018 年 5 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDL0qmugwE&heading=120)|−267.886，−485.746|37.813 米|转角浅色塔体与四组成列窄窗。对应工程 W17|

[PWL 的西南街角和檐下步道现场照](https://www.pwlpartnership.com/projects/centre-interactive-research-sustainability-cirs) 用于对照转角、铺装、立柱、窗台、入口金属件和藤架的构造。[UBC 建筑介绍](https://cirs.ubc.ca/building/) 说明光伏与立体绿化。西南玻璃图案采用独立绘制的简单鱼形。保留原有树位，屋面和植床密度均为估计。东面缺近距离街景，两处服务门和弯墙饰面仍需核查。

## 检查范围

在 Blender 4.5.10 内选择性载入原始楼壳、材质与四个邻接地块，临时移除旧楼壳后检查两台相机。局部 Cycles 试渲采用 CPU 两线程、4 采样，检查西面藤架、玻璃带、通道和檐底。三段路径各按 401 个位置核查碰撞盒和四向水平射线，覆盖西面短阶、北面到主门以及南面通往 Stores Road 的檐下通廊。完整校园遮挡和 Godot 控制器仍以整合版记录为准。

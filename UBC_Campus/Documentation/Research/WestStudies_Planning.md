# Campus & Community Planning，2210 West Mall

SEC_005_011，南缘伸入 SEC_005_010。 [WestStudies_Planning.py](../../Scripts/WestStudies_Planning.py) 生成 `PlanningMall`，整合时归档 `BLD_CCP_*` 与 `CCP | Campus envelope`。北楼天井为空，廊下和两幢建筑之间为室外空间。

## 依据与偏差

[UBC 楼壳 VBL10332](../../References/Buildings/ubcv_buildings.geojson) 含两个独立多边形。[分楼登记](../../References/Buildings/ubcv_subbuildings.geojson) 与校方设施资料对应，南楼为 [VSBL10142，CCP 1，1952 年](https://facilities.ubc.ca/resources/campus-community-planning-1/)，北楼为 [VSBL10146，CCP 2，1947 年](https://facilities.ubc.ca/resources/campus-community-planning-2/)。 [University Archives](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/campusplandevelopi/) 记录南楼为木结构，1993 年曾有改动。 [UBC Facilities 文件第 12 至 13 页](https://vpfo-facilities.sites.olt.ubc.ca/files/2020/09/ID-COVID-19-COVID-19-Safety-Plan_Sept25.pdf#page=12) 亦对应 2210 West Mall 的 CCP 1。楼壳和外门位置以 GIS 为准。

- 从原始网格恢复 16 个北楼角点、6 个内环点与 8 个南楼角点。以 EPSG 32610、481536 和 5457152 米以及 28° Garden 局部轴对齐。30 点相对毫米级索引的最大误差 0.000739 米。保留 GIS 天井，屋面和碰撞体均按含内环的多边形三角化。
- 旧楼壳统一标高为 95.807 米。2 米 HRDEM 在南楼平顶约 94 米，北楼靠东约 93 米，北楼以西及院内有高树遮挡。取平屋面约 94.27 和 93.23 米，檐口和女儿墙另计。南楼西侧出口和北楼东北服务门按门点退让。北楼天井的铺装由现有 TIN 保持。
- [UBC 门点](../../References/Buildings/ubcv_building_entraces.geojson) 与对应建筑面、模型门中心的平面距离如下。661 属于分楼，按父楼 UID 筛选会漏掉这个入口。

|行号|入口|原外轮廓距离 米|模型门中心距离 米|
|---|---|---|---|
|130|CCP 1 主门|0.187|0.004|
|271|西侧服务门|1.222|0.005|
|661|CCP 2 主门|0.151|0.003|
|155|东北服务门|0.816|0.005|
|1030|北楼南面短边门|0.000|0.091|

## 实景、道路与绿化

校准组于 Google Maps 核对两处 2024 年 8 月街景，未留存或贴用影像。两点航向均约 62°。 [北翼](https://www.google.com/maps/@?api=1&map_action=pano&pano=yIpVLd2y0nMMothyTz9dNg&heading=62&pitch=5) 位于 Garden 约 −265.842、−477.420 米，至轮廓首个交点 20.786 米。可见上层五组大窗、蓝绿色窗台和浅色外墙。 [南翼](https://www.google.com/maps/@?api=1&map_action=pano&pano=F4AUUz7ioQWhlpRcku4YRQ&heading=62&pitch=5) 位于约 −265.960、−497.677 米，交点距离 20.424 米。可见连续格窗、外挑腰线、较暗的横跨雨棚、长方形铺地、树篱、蓝色立式标牌及带反光镜的细灯柱。取景点存在定位误差。东侧、小院及两楼背面缺乏近照，其他立面开间、构件色彩、雨棚宽度与标牌排版为估计。

[UBC 路网](../../References/GIS/ubcv_routes.geojson) 6339 从西侧入口通往 6338 与 6888 分岔。向北到 CCP 2，向东接 CCP 1 的 6326、6327。6888 为短阶，按地面高差约 0.63 米估计四级，碰撞体用连续斜面和平台。东侧紧邻楼壳的折返坡道按 1380 设置金属栏杆，现有地形承担步行碰撞。 [硬质铺装](../../References/GIS/ubcv_landscape_hard.geojson) 738 约束两楼之间的通道，502 为北楼天井。 [植床](../../References/GIS/ubcv_landscape_soft.geojson) 2238、2312、2366、2429 约束五段篱带。共保留 32,648 片独立叶面，原有测绘树木未动。

## 局部检查

Blender 4.5.10 内存局部载入四个地块、材质与测量楼壳，移除旧视觉体后以 2 线程 CPU、4 采样 Cycles 试渲入口和西面。依此调整雨棚取景、转角雨管及篱带表面。最终两台相机中心射线分别落在雨棚和窗带，15 个网格、120,224 个三角形、34 个碰撞体。八条路径各 401 点，含斜面顶和平台高程及水平射线。站点未发现新增几何阻挡。东侧狭窄折返、原有树位、实际控制器及完整渲染仍须与整合版对照。

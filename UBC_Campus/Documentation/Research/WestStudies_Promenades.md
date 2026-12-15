# West Mall 沿街步道与建筑门前场地

这六组仅补室外联系和近景细节。沿用 [Edge](../../Scripts/WestStudies_Farm.py) 从当前地形三角网取高。路面为独立薄面，行走高度继续取共用地形，实体栏柱、坐凳及石块按各组接触网格处理。灯罩用低强度发光材质，未烘焙照明。没有覆盖或归档先前建筑与道路。所有组均待测试，未做渲染或游戏验证。

坐标单位为米，采用 Garden 局部坐标。文中路线与门点编号分别指项目 [步道数据](../../References/GIS/ubcv_routes.geojson) 和 [门点数据](../../References/Buildings/ubcv_building_entraces.geojson) 的记录行号。地块号是 [硬地](../../References/GIS/ubcv_landscape_hard.geojson) 或 [软景](../../References/GIS/ubcv_landscape_soft.geojson) 的 OBJECTID。

## v061 GeographyWalkMall

[补充脚本](../../Scripts/WestStudies_GeographyWalk.py) 连接 [GeographyMall](WestStudies_Geography.md) 的四座已建入口阶梯，保留门廊、铭牌、桌椅及两侧防火梯。VBL10411。西侧 6828、6829 指向 590 和 748，东侧 2670、2676 指向 381 和 382。以 3143、3218、3279 为东院南北步道。11548 的狭长种植边在 1117 小门前留空，2650 和 2674 内侧加低地被。参考 [西墙](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDag9iTngE&heading=69&pitch=9&fov=84) 与 [东院](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavbjL2wE&heading=237&pitch=1&fov=84)。排水箅与灯位是估算。视点为 GeographySteps、GeographyWalk。

## v062 ChoiTerraceMall

[补充脚本](../../Scripts/WestStudies_ChoiTerrace.py) 在 [C.K. Choi Building](WestStudies_Choi.md) 东南端，VBL10338。石园位于铺地 1281 与草坪 12236 交界，沿 y≈89 至 91.4 排布。根据 [UBC 2023 年修复记录](https://sppga.ubc.ca/news/a-brush-with-history-restoring-the-artistic-landmarks-of-the-c-k-choi-building/) 中的石质、金色字迹和钟架照片，以程序生成五块不规则石体、仁義禮智信五个简化笔画与深色钟。石块次序、尺寸、题字笔划、支架和各自朝向待测，未复制原作笔法或模拟细小铭文。保留 [原入口](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDandHO9QE&heading=241&pitch=12&fov=84) 两侧石狮与自行车架。

[TCLF 场地描述](https://www.tclf.org/ck-choi-building) 记录碎石沟及莎草、灯心草等湿生植物。基于种植带 2826 的尺寸重建，实际滤沟宽深与水路未经测量。西面 1125、1126 之外补短段碎石路。视点为 ChoiTerrace、ChoiSteps。

## v063 WestParkadeLinks

[补充脚本](../../Scripts/WestStudies_ParkadeLinks.py) 以 [West Parkade](WestStudies_Parkade.md) VBL10284 北门为参照。延伸 5755、1845 和 6078、6079 的未铺区间，保留既有 2505、5754、5753 以及 Lower Mall 车道桁架。按地块 2092、10619、1975 的边界补低灌草；栏杆使用 [西侧](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavZWcTg&heading=62&pitch=11&fov=84) 的蓝色三道横杆语汇。地面扶栏、步行名牌和排水箅位置仅为推定，不提供停车费或剩余车位信息。视点为 ParkadeWestLink、ParkadeNorthLink。

## v064 HorticultureGardens

[补充脚本](../../Scripts/WestStudies_Horticulture.py) 延续 [Horticulture Building](WestStudies_Stores.md) VBL10362 门廊东北的岔路。保留 585、3771 和门点 186 外的低位白栏杆坡道，按 1025 与 1027 追加高位弯坡。HRDEM 西北端、中央、东北端约 86.37、87.58、88.38 米。1620 与 1677 之间的铺面向东拓宽约 1.6 米，使门点 187 之前不被种植占用。沿 1742、11357 补碎石边缘与叶簇。参考 [北侧入口](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2618212%2C-123.2529791&heading=161.79&pitch=-4.85&fov=59) 和 [温室东南侧](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2612811%2C-123.2523523&heading=286.16&pitch=-11.157&fov=84)。植物颜色、花序和分布为推测。视点为 HorticultureBeds、HorticultureRamp。

## v065 KennyPortals

[补充脚本](../../Scripts/WestStudies_KennyPortals.py) 衔接 [Douglas T. Kenny](WestStudies_Kenny.md) VBL10131 的现状外墙。参考 [UBC DP25042 现状照片及图纸](https://planning.ubc.ca/sites/default/files/2026-01/25.12.19%20-%20UBCKTSU%20-%20Architectural%20-%20Issued%20for%20DP%20SIGNED.pdf) 及 [西侧红扶手](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDEoZTlyQE&heading=67&pitch=17&fov=84)。北侧 6729 东端中心线进入凸出墙段约 0.6 米，模型向北偏移至 110 门前开放位置，连接 6730、6731、6732。南端另补 1125、1126 及 1132 弯坡，灌木由 2094 和 2058 两侧约束。

**北廊分层，通行待复核。** 原始 HRDEM 在北缘 y≈−347 处将 6722 中心地面混合到 88.21 米，东侧 x≈−227.3 的地面甚至达 89.11 米。依据 [UBC 2025 年现状测量图第 1 张](https://planning.ubc.ca/sites/default/files/2026-01/8613LD%2001%20TOPO%202025%2008%2011%20signed.pdf#page=1) 和 A100 的二层入口，v065 将中心轴 6722 登记在既有上层廊板上，补北端挑板接头、支座和上层门。底层改由西侧庭院进入，东部围合后接入现有桥底，原 v041 门件仍在遮蔽处。整合脚本在铺面之前按测量标高重塑局部地形。原始资料、配准偏差和实际净空待查位置见 [后续记录](WestStudies_Remaining.md)。视点为 KennyGate、KennyDeck。

## v066 LiuPassageMall

[补充脚本](../../Scripts/WestStudies_LiuPassage.py) 连接 [Liu Institute](WestStudies_Liu.md) VBL10177 及 [International House](WestStudies_International.md) VBL10371。[2023 年 5 月窄巷东南方向](https://www.google.com/maps/@?api=1&map_action=pano&pano=jORKwXExeXqjiO_elAZYjg&heading=114.12&pitch=8&fov=84) 可见白色墙体、门上暖色灯和分组条窗。[同点南向](https://www.google.com/maps/@?api=1&map_action=pano&pano=jORKwXExeXqjiO_elAZYjg&heading=174&pitch=20&fov=84) 可见玻璃另一侧已有的窗格与薄挑板。在 1164 原门上补灯罩，保留已有门窗及东侧展示板。按 INTL 原脚本内退墙线与 LIU 外墙间约 3.85 米的名义宽度布置排水和通道，连接 2439、776、517 与 900。排水管、沟盖、灯具尺寸和主路侧地被按构图估计。视点为 LiuPassage、InternationalWalk。

各组没有保存或贴用实景影像。

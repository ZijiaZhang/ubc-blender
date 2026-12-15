# 东区地形复核 · 学生中心、换乘站、医院与 East Mall

2026-12-13。[TerrainRelief.csv](TerrainRelief.csv) 的 GradeEast 共有 88 个网格，77 个主目标在校内，11 个在法定边界外。P1 有 29 个、P2 有 32 个、P3 有 27 个。本文逐项处理 P1，另沿 East Mall 与 University Boulevard 补列可能漏过阈值的短坡、架空步道和车站。只做资料分析，未启动场景、渲染或测试。

**优先处理的三个位置**是 LIFE 北侧连桥的东端、Nest 西侧低门与山丘的接缝、SRC 北廊与回转坡道。三个位置都有多层或相邻不同高度的证据。把整个红色高差区压平，会把上层和下层连在一起。另有两处面积很小但应尽早查证的坡折，在 Shrum 北路 2103 和换乘站南口 2511。

## 怎么读这些数字与街景链接

- **本轮实看**记录在下一节。另标为**既有街景**的资料来自项目早先记录的 Google 街景。校方的出入口说明、图纸和场地说明用于交叉参考。没有用航拍代替地面视角，也没有凭相机拍摄高度反推路面高程。
- 位置采用 [Garden 平面坐标](../../Scripts/Geo.py)，单位米。原坐标为 EPSG:32610，在 (481536, 5457152) 上加 CLCK 偏移 (10.44009, 55.54872)，再按 28° 局部轴换算。高度 z 保留项目高程基准。路号与门号均为本地 [路线](../../References/GIS/ubcv_routes.geojson) 与 [门点](../../References/Buildings/ubcv_building_entraces.geojson) 从零开始的记录序号。
- 本轮对 [2 米地形](../../References/Terrain/terrain_info.json) 的 dem.tif 采用像元中心双线性插值。折线约每 1 米取一点并补终点，另取门点、拐角和关键断面。高度保留两三位用于比较计算，精度仍受原始栅格、年代和插值限制。**裸地采样、Blender 三角地表、设计标高、脚本铺装顶面与行走碰撞面各有用途**。下文用“DEM”表示本轮地形采样，“脚本”表示生产源码中的构造或公式。没有从新导出的模型量取高度。
- CSV 每格 50 米。20 米及 6 米高差按样点最大水平间距筛选，按点对中点分格。门差是门点半径 6 米内地形起伏。路坡是 UBC 步行可用线路上约 8–12 米一段的最大绝对高差比。各指标可来自同格的不同位置，邻近楼名用于定位。短于 8 米的折返段、整座悬空平台、平台下的车辆通道均可能漏报。道路分类 Ramp 或 STAIRS=Y 只说明图层属性，不能给出坡度、楼梯级数或合规结论。[UBC 校园地图说明](https://maps.ubc.ca/About.html)另有 Slope 及 Accessible 路线图层，可用于核对路线选择。

## 本轮实看 · 29 个 P1 街景请求

在 Chrome 中逐一打开 [定位表](TerrainRelief.csv) 的 29 个近路街景链接。28 个请求返回了可辨认的影像，去重后是 **24 个全景机位**。其中 3 个在室内，另有 1 个请求无图。下表列出其余 25 次返回的 21 个不同机位，包含偏位、树木遮挡和施工期照片。**打开影像并不代表核实了对应入口或高程。** 最清楚的分层证据集中在 Nest、LIFE 西南、SRC 北阶、Wesbrook 正门、BRC 装卸院和 Detwiller 棋盘庭院。

链接同时保留 Maps 返回的相机经纬度、全景 ID 与视角。拍摄月取页面底栏的 Image capture，默认俯角 8°、视场 84°。位置以实际相机为准，和后面的 GIS 目标坐标分列。重复的机位仅能补充角度，不能当成多点测量。

| 请求网格与实看链接 | 拍摄年月与朝向 | 相机纬度、经度 | 可见地形与证据边界 |
|---|---|---|---|
| [TR105-098](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2662404%2C-123.250102&pano=CIHM0ogKEICAgIDa_fvqkgE&heading=345.3&pitch=-8&fov=84) | 2019-07 · 345.3° | 49.2662404, -123.250102 | Nest 西侧玻璃门和桌椅所在铺地在高处，金属竖杆护栏外另有下行楼梯。低处浅色铺地贴着草丘，数道折线形混凝土台壁中间留有草带，向圆柱方向逐级变化。应独立处理上平台、下沉庭院和北侧台地。门 273 门槛被遮，不能据此给出其标高。 |
| [TR104-100](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2670967%2C-123.2507795&pano=CIHM0ogKEICAgIDavfmJWw&heading=59.6&pitch=-8&fov=84) | 2019-07 · 59.6° | 49.2670967, -123.2507795 | LIFE 西南红叶树前有自行车架。左侧宽梯分两段上行，右侧另有两壁夹出的下行入口，尽端门低于前场，中央有扶手。支持保留下行通路，不应把整个树下区域做成连续土坡。 |
| [TR106-103](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2687331%2C-123.2491056&pano=CIABIhCKESobgALlJfyY8K8RSwMY&heading=215.4&pitch=-8&fov=84) | 2026-08 · 215.4° | 49.2687331, -123.2491056 | SRC 路边人行道与门前平台上下分明。[同机位朝 171°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2687331%2C-123.2491056&heading=171&pitch=-4&fov=74)清楚显示宽梯正对上门，画面左侧另有带金属扶手、折返穿过绿化带的缓坡。应单独建梯、坡和外侧绿地。41.61% 不代表该缓坡纵坡。页面另显示 9 月，底栏注明 8 月拍摄。 |
| [TR105-102](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2678967%2C-123.250399&pano=CIHM0ogKEICAgIDavba1WA&heading=24.8&pitch=-8&fov=84) | 2019-07 · 24.8° | 49.2678967, -123.250399 | 旧铺地、石墩和车架可见。Rec North 尚未建成，无法据此确认 LIFE 北桥东端。 |
| [TR106-102](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2683346%2C-123.2490585&pano=CIHM0ogKEICAgID4kOWQJw&heading=189&pitch=-8&fov=84) | 2018-09 · 189° | 49.2683346, -123.2490585 | 地图跳到工地围栏外，画面有临时便道和旧楼悬廊。未拍到所需的 LIFE 北台地。 |
| [TR107-102](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2683346%2C-123.2490585&pano=CIHM0ogKEICAgID4kOWQJw&heading=14.5&pitch=-8&fov=84) | 2018-09 · 14.5° | 49.2683346, -123.2490585 | 同一施工期站点，圆角玻璃墙与红砖铺地旁有低花池壁，远处楼梯上行。目标门与路线连接未完整入镜。 |
| [TR107-103](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2683346%2C-123.2490585&pano=CIHM0ogKEICAgID4kOWQJw&heading=82.1&pitch=-8&fov=84) | 2018-09 · 82.1° | 49.2683346, -123.2490585 | 同一站点，短阶与扶手在低挡墙一端，右侧沿围栏是另一条连续步道。施工期临时便道不能直接当成今日步道。 |
| [TR105-104](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2691097%2C-123.2501614&pano=7qL2Kus9D8y4TIZmW01hXw&heading=285.2&pitch=-8&fov=84) | 2024-08 · 285.2° | 49.2691097, -123.2501614 | North Parkade 树间支路在蓝色玻璃竖井处向下接楼梯，两侧有金属扶手。主街人行道连续，路口有浅色触感板和短柱，不能把两条路整体压低。 |
| [TR103-104](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.269059%2C-123.2515366&pano=CIHM0ogKEICAgIDqjbfbXg&heading=65.7&pitch=-8&fov=84) | 2020-07 · 65.7° | 49.269059, -123.2515366 | 返回点紧靠停车楼玻璃门，只见混凝土矮墙和楼层内侧，无法追踪外侧整段坡面。 |
| [TR106-097](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2655989%2C-123.2497664&pano=CIHM0ogKEICAgIDanbSvTw&heading=112.7&pitch=-8&fov=84) | 2019-07 · 112.7° | 49.2655989, -123.2497664 | Wesbrook 正面由下段楼梯升至平台，再经一段更宽的梯到高门。两侧有混凝土侧墙、扶手和石块护坡，临街人行道从底部横过。无法从此精确计数。 |
| [TR108-105](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2692551%2C-123.2482604&pano=CIHM0ogKEICAgICOx5H1Vg&heading=81.6&pitch=-8&fov=84) | 2022-06 · 81.6° | 49.2692551, -123.2482604 | Saltwater 附近白色悬挑楼角，短阶有扶手，上部人行道绕过带挡墙的三角花池。拍摄点落在候选位置以南，尚未认定为同一门。 |
| [TR109-094](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2644057%2C-123.2469969&pano=f3tlLMqRVtCZf8axZ3ohiw&heading=161.6&pitch=-8&fov=84) | 2023-05 · 161.6° | 49.2644057, -123.2469969 | BRC 与医院装卸院的泊车面在下，右侧有黄色边条包角的抬高混凝土平台，正面另有短梯及扶手接台面。该处有垂直断面，不应把整片地面抬到门高。 |
| [TR110-094](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2644057%2C-123.2469969&pano=f3tlLMqRVtCZf8axZ3ohiw&heading=154.1&pitch=-8&fov=84) | 2023-05 · 154.1° | 49.2644057, -123.2469969 | 与上一行重合，另一个方向能对照开口底边、台面、低处沥青院地。不能把门差 4.70 米套成台壁高度。 |
| [TR112-092](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2633528%2C-123.2449937&pano=CIHM0ogKEICAgICOpNSPTA&heading=320.9&pitch=-8&fov=84) | 2022-06 · 320.9° | 49.2633528, -123.2449937 | Detwiller 棋盘广场外侧小路沿草地上升。内侧深色铺地在低处，外侧有碎石带、浅砖挡墙及金属护栏。当前相机看不到门 1010 的全部梯段。 |
| [TR113-092](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2633528%2C-123.2449937&pano=CIHM0ogKEICAgICOpNSPTA&heading=9.1&pitch=-8&fov=84) | 2022-06 · 9.1° | 49.2633528, -123.2449937 | 同一机位朝北可见完整黑白棋盘铺地、长直折角浅砖挡墙、嵌墙灯和墙顶栏杆。把低庭与高位通道分别建模，保留转角。 |
| [TR112-095](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2649422%2C-123.2452698&pano=CIHM0ogKEICAgIDUuPGcXA&heading=1.4&pitch=-8&fov=84) | 2019-07 · 1.4° | 49.2649422, -123.2452698 | MacDonald 附近停车位旁的浅色铺面顺花池延伸，右侧混凝土墙顶有金属栏杆，远端转向。未见完整 3834 折返。底栏注明 7 月拍摄，另一处显示 8 月。 |
| [TR108-094](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2643546%2C-123.2479131&pano=8F89sLD0M6rOgG-5XuPuGw&heading=190.2&pitch=-8&fov=84) | 2016-05 · 190.2° | 49.2643546, -123.2479131 | Health Sciences Mall 路口的低路缘与转角铺地可辨，楼边另有挡墙。影像早于周边改建。 |
| [TR108-096](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2651812%2C-123.2474386&pano=CIHM0ogKEICAgIDa_be05gE&heading=252.4&pitch=-8&fov=84) | 2019-07 · 252.4° | 49.2651812, -123.2474386 | 返回白砖墙前的绿坡，灌木遮挡，无法确定门前梯段。 |
| [TR109-097](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2654583%2C-123.247213&pano=CIHM0ogKEICAgIDa3aXv0gE&heading=335.4&pitch=-8&fov=84) | 2019-07 · 335.4° | 49.2654583, -123.247213 | Shrum 树下人行道向楼边转弯，阴影遮挡，无法确认 2103 的具体坡折。 |
| [TR110-092](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2633476%2C-123.24691&pano=CIHM0ogKEICAgIDUuPGu9gE&heading=35.3&pitch=-8&fov=84) | 2019-07 · 35.3° | 49.2633476, -123.24691 | 返回医院临街人行横道，可见路缘过渡和触感铺面，没有正对南廊。 |
| [TR111-091](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2628759%2C-123.2458518&pano=u3B2JeaKMccVjWpcueOtYQ&heading=319.8&pitch=-8&fov=84) | 2024-08 · 319.8° | 49.2628759, -123.2458518 | Purdy 草坪后的密植灌木遮住墙脚，不能量取断面。 |
| [TR111-092](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2631437%2C-123.2452895&pano=KgL-USjsHJnGzvk1BKvZrA&heading=343.4&pitch=-8&fov=84) | 2024-08 · 343.4° | 49.2631437, -123.2452895 | 落点偏到约 72 米外的车场。可见高混凝土墙与黑色栏杆，不能用于门 1043 或原目标连廊。 |
| [TR111-096](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2656517%2C-123.2458878&pano=CIHM0ogKEICAgIDUuPGOfA&heading=65.4&pitch=-8&fov=84) | 2019-07 · 65.4° | 49.2656517, -123.2458878 | 落到有顶停车区，未见 Friedman 南平台和门 819。 |
| [TR114-092](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2639392%2C-123.2436636&pano=CIHM0ogKEICAgICu7KjuyAE&heading=166.5&pitch=-8&fov=84) | 2019-07 · 166.5° | 49.2639392, -123.2436636 | 返回 Wesbrook Mall 街道人行道，未见医院东侧门 1034。 |
| [TR116-086](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2610208%2C-123.2424882&pano=9PP_JI_eBCS48rN6uJ_DLQ&heading=149.4&pitch=-8&fov=84) | 2009-12 · 149.4° | 49.2610208, -123.2424882 | 尽端木柱门廊前有连续铺地。影像过早，没有覆盖北侧车库口，不能确定两处高差。 |

**排除的 4 个请求。** TR104-101、TR104-102 落入旧楼室内，TR113-091 落入室内办公空间，均不作室外地形证据。TR111-093 返回黑屏，无可读全景 ID 或日期。Rec North 穿堂和 LIFE 北侧连桥东端仍需近期室外补证。

## 学生中心与 University Commons

### Nest 与 Knoll

**西门 700、西侧低门 273 和西北门 20 要分开追踪。** [UBC 2018 活动无障碍说明](https://acasymposium2018.sites.olt.ubc.ca/accessibility/)明确写有西侧坡道、东侧入口无台阶。[2012 年方案总图第 2 页](https://planning.ubc.ca/sites/default/files/2020-02/sub%20Revised%20Architectural%20Plans%20-%20January%202012.pdf#page=2)有 86.500、87.500 两个首层标高，西北广场标有楼梯和推车槽。[校方场地图库](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/university-commons)列出从 Alumni 向北看山丘的位置。方案图不能给出今日低门标高。

| 既有街景与地点 | 模型对照及建议 |
|---|---|
| [2019-07 西门，朝 62°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_YiP8AE&heading=62&pitch=14)，返回 (161.52, −231.68)，三阶接露台 | [Nest 脚本](../../Scripts/UniversityStudies_Nest.py)在 y=−230.539 做三阶，86.226→86.678，升 0.452。门 700 的 DEM 为 86.60。保留这组台阶。北侧相距 8.94 米的门 273 在 (176.297, −221.595)，脚本随地形加 0.035，DEM 约 84.68。再向东北到 (179, −218.69) 约 83.98，[旧模型记录](UniversityStudies_Nest.md)为 84.19。这里具备低洼证据，缺少连续可见的门槛和挡墙证据。先从低门朝南、从门 700 朝北各对一次，不能用同一高台连平。 |
| [2015-09 西北，朝 335.57°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDqhdHJ2AE&heading=335.57&pitch=14.16)，(175.32, −180.78)，[2022-06 台地西侧](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26686105%2C-123.25077561&heading=59&pitch=-2&fov=76) | 既有记录均支持分段楼梯。[Nest](UniversityStudies_Nest.md)在 y=−161.921 为 5+5 级，86.081→86.848→87.548。[Bosque](StreetStudies_Bosque.md)北返 12 级，85.94→87.548，对应路线 6981。TR104-100 的 18.37% 来自 6981，不能直接赋给同格 LIFE 门 1444。 |
| [2019-11 东口，朝 238.45°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICcuvaz2wE&heading=238.45&pitch=9)，(224.93, −207.35)，[2019-11 南面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICMsJXZigE&heading=350.65&pitch=21.68&fov=84) | 东口 117 外路线 850 长 6.66 米，DEM 87.53→87.68，仍需接完到退入的入口。独立外梯在更南的 x=235.188，18+19 级，86.634→89.637→92.914，级数为估算。门前横向通道 5291 在 28.80 米上只变化约 0.08 米。保留地面通道从翼楼下穿过。 |

**应沿弧线检查西侧坡道。** 路线 1123 从 (140.64, −201.75) 经 (153.77, −185.11)、(165.87, −178.73)、(172.72, −178.00) 到 (176.98, −171.91)，长 49.69 米。DEM 85.77→86.55→87.17→87.44→87.47，净升 1.70 米，沿线平均约 3.43%。最后由 1672 接门 20。[广场铺地](StreetStudies_Knoll.md)以 x=166 为界，[东侧草丘](LandscapeStudies_Nest.md)保留原地形，脚本另建的北平台止于 y≈−170.43。应追踪弯道末端至门口的约 1.5 米侧向间隔和平台边，留出独立缓坡。可从 KnollWalk、KnollTerrace、NestCommons、PrideTerrace 等预设位置对照。

### LIFE、Rec North 与 SRC

1. **LIFE 北连桥和东端。** [UBC Recreation](https://recreation.ubc.ca/inclusive-rec/facility-features-maps/)列出 LIFE 南北主层入口与地下 ARC 的不同层级。[原研究](UniversityStudies_Remaining.md)保留 2014 年图纸所标旧楼主层 87.600、下层 83.638。[2026-09 Rec North 东北旧街景](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIABIhBFAYD-SElUIYOK4NCuNjun&heading=188&pitch=7&fov=84)仅能定位转角，未看到连桥东落点。路线 1541 长 79.47 米，DEM 两端 87.603 和 87.605，中间最低约 83.27。TR105-102 的 41.45% 取自跨过低区的一段。[LIFE 脚本](../../Scripts/UniversityStudies_Life.py)保留上平台 87.783、下层门 83.642。东返从 (281.072, −78.036) 到 (295.302, −78.113)，终点取现场模型地表 +0.025。这个终点的 DEM 仅约 86.45，距路线端 (300.25, −78.22) 还有 4.95 米，原始地形在这段又升约 1.16 米。优先查明是否应延长高位步道至真正的平地，避免末端先陡降再爬升。下层装卸面另留，不能填掉。
2. **Rec North 穿堂。** 路线 1643 与 1541 在 (220.82, −76.14) 相交。[已有架空通道](../../Scripts/RecreationStudies_RecNorth.py)在 x=218.38–223.42 的狭段和两端外扩段自建行走面，北主门 85.769、南门 87.690，东南平台 87.691。[旧研究](RecreationStudies_RecNorth.md)记录原地形低约 3.316 米。应先看穿堂终点和两侧门前平台能否连续，再决定是否修地形。36.22% 或 35.09% 属底下地形的报警值。东南平台和 LIFE 北台之间仍须按各自边界核对，不能用两者 9.2 厘米的标高差直接判为门槛。
3. **LIFE 西南和南广场。** [2022-06 西门](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOx6jacQ&heading=62&pitch=11)有两段上行楼梯。[2019-07 西南近红枫](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavb6ARg&heading=62&pitch=10)另见向下的楼梯。[脚本](../../Scripts/UniversityStudies_Life.py)西门 5+6 级至 87.667，西南 7+6 级至 87.739。下行楼梯未单独建出。先在 x≈186.95、y=−128.62 至 −132.89 的种植间隙找楼梯侧墙，未核实前不下挖。南侧 7623 跨越旧地下扩建 VBST10590，[现有广场](UniversityStudies_LifePlaza.md)保留通行，不应按历史体块顶 89.018 覆盖广场。
4. **SRC 北廊和坡道。** [2026-09 既有街景朝 162.81°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIABIhCIWAq3xsBTXO0V00tztG4i&heading=162.81&pitch=7.95&fov=84)可辨斜坡、上口和高廊。[UBC 官方设施说明](https://recreation.ubc.ca/inclusive-rec/facility-features-maps/)明确有坡道通北门及西门。[SRC 脚本](../../Scripts/RecreationStudies_SRC.py)在 y=−49.824 用 26 级从 x=326.686、z=86.588 到 x=335.32、z=90.944，廊道继续向东。GIS 1086 则在 y≈−46.78，向东经 x=363.50 再在 x=368–375 折返。两条线相邻，应分别保留。重点复核东端回转与上廊的连接，不能将踏步碰撞斜面当成另一条无台阶坡道。南侧 5883 有楼梯标记，旁边另有 1084 坡道。参照 SrcCourt 与 SrcTerrace。

## Alumni、换乘站和 East Mall

### Alumni 南门与东侧斜坡

[既有街景 2019-07 南门，朝 329.26°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3cLWdA&heading=329.26&pitch=8.42&fov=84)返回 (167.96, −282.62)，与请求点相差 30.53 米。可见三阶正梯、外侧栏杆和沿立面的长斜坡。[2019-07 北侧](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3c6YWg&heading=133.24&pitch=14.18&fov=84)对应另一组门。[2012 年 UBC 立面图](https://planning.ubc.ca/sites/default/files/2020-02/alumni%20elevations_0.pdf#page=1)的首层设计标高为 86.50。

[脚本](../../Scripts/UniversityStudies_Alumni.py)正梯底 86.125，三阶至 86.641，升 0.516 米。路线 1692 的 DEM 净升约 0.483 米，方向和量级一致。入口 525 在 (164.307, −275.686)。路线 1690 从东南接近，全段 25.42 米，模型实坡段 19.577 米、宽 2.808 米，[原建模记录](UniversityStudies_Alumni.md)为 1.49%，其余为接续平台。坡道东端为低端，向西北走上平台。原始 DEM 对整条 1690 只给出 0.046 米端差，不宜替代架高铺装。先保留脚本，核查东端、梯顶和转角共用平台的边缘。西角两小梯 4 级和 3 级仍是估计。视点 AlumniSouth、AlumniSquare。

### Exchange 三层关系与公交路口

- [本轮查阅的 DIALOG 竣工说明](https://dialogdesign.ca/projects/exchange-residence-and-ubc-bus-exchange/)确认 2019 年项目在公交停放区上方建住宅和绿化平台。[UBC 方案第 12 页剖面](https://planning.ubc.ca/sites/default/files/2019-12/04473V-Open%20House%20Boards-web.pdf#page=12)将泳池侧落客区、车道、候车区和停放区分开。[既有街景 2026-09 西侧，朝 79°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIABIhCIWAq3xsBTXO0V00tztG4i&heading=79&pitch=16)可见带中间平台的长梯。[2022-06 下层，朝 56°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh9-LrwE&heading=56&pitch=12)支持柱下车道。[同站朝 176°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh9-LrwE&heading=176&pitch=2)记录了候车棚与调度亭，无法确定各段路缘高度。
- **同一平面位置有多个高度。** [Exchange 脚本](../../Scripts/UniversityStudies_Residence.py)平台 96.841，植土 97.004。西梯从 (400.846, −25.710) 到 (400.846, −48.671)，南梯从 (454.645, −196.020) 到 (454.645, −174.020)。底端按模型地表加 0.034。用 DEM 代入粗估升高分别约 6.99、6.30 米。GIS 662、661 同样标为楼梯，但沿其中心线的 DEM 总升高仅 0.28、0.04 米。869 标为 Ramp，约 180.39 米，平面折线连接两梯上端，裸地约 89.52–90.54，不能给上层平台赋高。核查西梯上端与线路端在 y 方向相差的约 2.44 米是否由平台承接。保留[原有 29 株树的分层落点](UniversityStudies_Residence.md)。可从 ExchangeWest、ExchangeEast、ExchangeNorth 看台阶和柱下净空。
- **站台与上层分开。** [东站台](../../Scripts/UniversityStudies_BusReturn.py)在 x≈400，y=−96 至 −177，两端 DEM 约 89.06、89.10。[南站台](../../Scripts/UniversityStudies_BusIsland.py)及横道随地形铺设。路线 2511 从 (387.22, −243.91) 折到 (390.02, −243.90) 再接 (389.96, −229.83)，长 16.88 米，DEM 净降 1.61 米，平均约 9.56%。接入横道 7095 的下一段长 12.19 米，只降 0.12 米。应把坡折、路缘下沉、候车区和横道分别观察，不把上一段斜率延入车道。再沿 235、7126、7127、7128 查中间岛与泳池端，另一条过街线是 7097、7120。换乘站附近的新工程可能改变早期地形，具体坡折未确认。视点 IslandEast、IslandWest、BusReturnEntry、BusReturnTurn。

### East Mall 纵坡与抬高横道

- [2016-07 East Mall 端看阶梯水池](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDqhcmxQA&heading=242&pitch=-4&fov=84)可辨池缘和铺地。[先前模型记录](StreetStudies_StepPool.md)两岸从 x=−35 到 96 分别下降 4.522 与 4.411 米，平均约 3.45%、3.37%。这是沿 University Boulevard 向东的连续下坡。水面另有多级跌水，不能沿堰顶给人行路面逐级断开。
- [既有街景 2024-08，北望点朝南](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26430893%2C-123.24929368&heading=157&pitch=-8&fov=91)返回 (119.99, −448.00)，记录了浅色抬高横道、警示三角及两端触觉板。[UBC 交通规划 2005 年第 27 页](https://trek.ubc.ca/transportation-planning/files/2010/08/STP2005_14_July05_Approved.pdf#page=27)也提到 East Mall 的抬高横道，未说明这一处的高度。[EastCore](../../Scripts/StreetStudies_EastCore.py)在 2116、4278 的交叉线上 x=116.146–123.531、中心 y=−453.809、宽 3.202 铺设表面，铺装调用传入 0.019 米偏移，未定义独立坡肩剖面。沿 x=119.83 从 y=−450、−454 到 −458，DEM 依次为 90.113、90.217、90.278，连续升高，无法分辨短坡肩。应从车道两端以路缘和排水口为参照，查清抬升起止后再建两端缓坡及整块过街顶面。**0.019 米是铺装偏移量，不能作为实测抬高值。**
- [2024-08 Hospital Lane 路口](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26375395%2C-123.24883920&heading=82&pitch=-6&fov=91)、[Applied Sciences Lane](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26316725%2C-123.24835875&heading=343&pitch=-8&fov=95)、[土木楼附近](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26257205%2C-123.24790254&heading=147&pitch=-7&fov=90)、[化工楼附近](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26217195%2C-123.24755932&heading=335&pitch=-7&fov=89)分别支持路缘转折、红色触觉板、警示三角、五道斑马线。标线本身不能证明四处都抬高。[EastSpine](StreetStudies_EastSpine.md)保留不同标线。沿 x=120 从 y=−432 至 −753，DEM 从 89.57 到 95.97，321 米净升约 6.40 米，均值约 2%。[2019-07 Sopron Lane 近景](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26081987%2C-123.24646780&heading=149&pitch=-7&fov=91)记录横道两端齐平，勿套用北侧抬高处理。视点 EastCoreRoad、EastCoreCrossing、EastSpineRoad、EastSpineCrossing。

## 医院与科研楼群

[温哥华沿岸卫生局医院地图，2022-01 修订](https://www.vch.ca/sites/default/files/2023-11/UBC-Hospital-Site-map.pdf#page=1)可区分 Koerner、Purdy、Detwiller 及公共人行线。地图未给出入口标高。这里的“大落差”常出现在建筑侧壁、下沉通道与街边地面之间，必须核实最高和最低样点能否由同一条路直接走到。

| 位置与依据 | 脚本比较和建议 |
|---|---|
| Hospital Lane，BRC 与 Koerner 北侧。[2023-05 北翼外侧](https://www.google.com/maps/@?api=1&map_action=pano&pano=B-GPGOZ-SV5u-qda8l6mUw&heading=146.55&pitch=22.8&fov=80)、[2023-05 收货前场](https://www.google.com/maps/@?api=1&map_action=pano&pano=f3tlLMqRVtCZf8axZ3ohiw&heading=98&pitch=-1&fov=75) | [BRC](ScienceStudies_Biomedical.md) 的[西侧 2024-08 街景](https://www.google.com/maps/@?api=1&map_action=pano&pano=eKZpIgg4L-fPfQ-OFwfrTQ&heading=38&pitch=14&fov=80)支持约 8–9 阶，已有西入口高台。北面 1052、对面 1053 的 6 米半径地形范围分别达 4.93、4.70 米，西梯不能解释北面地形。[HospitalLaneProps](ScienceStudies_HospitalLane.md)沿旧路放置物件，需横切两侧前场、排水边及车道。 |
| Koerner 南侧至 Purdy。[2022-07 Koerner 东口](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu7I7TGA&heading=253&pitch=1&fov=78)、[2024-08 Purdy 南侧](https://www.google.com/maps/@?api=1&map_action=pano&pano=bApqiRcWZ0TB5yEoxys38g&heading=332&pitch=10) | [南廊](ScienceStudies_PavilionWay.md)及[Purdy 门前](EastEngineering_HospitalWalk.md)沿地形。1626 自 (323.70, −618.67) 向南 24.30 米仅降 0.41 米，1827 的 43 米只升 0.33 米。高差集中在西侧墙脚与南廊局部。沿 5733 复核雨棚下门前，再看 (265, −695) 的低区，勿把 5.83 米总起伏套到入口。 |
| Detwiller 西侧。[2022-06 门口](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOpNSPTA&heading=62&pitch=10)与[东侧小径](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu7LqTvwE&heading=242&pitch=10) | [脚本](../../Scripts/EastEngineering_Detwiller.py)在门 1010 设四阶与升 0.638 米的平滑碰撞斜面。另有路线 5268 在 y≈−693.2，长 7.77 米、DEM 差 1.21 米，GIS 标有楼梯。它与门 1010 相隔约 7 米，需核实门 221 外是否另有一段。路线 1434 则向北，不能用这四阶代替。 |
| Macdonald 南面门 628，路线 3834 与 6785。[2022-07 街景朝 245°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu7OuzNw&heading=245&pitch=5)偏向建筑连接处，未确认坡道转角 | [折返坡道](../../Scripts/ScienceStudies_MacDonald.py)已建三段和两个平台。端点 DEM 差约 0.49 米，西侧两折点直线距离 5.78 米却相差 2.28 米。[既有 1 米与 2 米地形对照](ScienceStudies_Remaining.md)也显示深槽。模型西段 93.949→93.337，长 5.89 米，约 10.4%，仍为估计。核实转角标高、扶手与末端接 3835 处，单独保留楼梯 6785。 |
| Shrum，北侧路线 2103，近门 18。[UBC 工程记录](https://planning.ubc.ca/school-biomedical-engineering)指明原址为旧 Copp 楼。缺少可读的新楼地面街景 | [脚本](../../Scripts/UniversityStudies_Shrum.py)把 2098 和 2103 合作一条随地形铺地，另建 140 和 646 的梯段。2103 从 (319.95, −394.32) 到 (314.11, −394.43)，仅 5.84 米，DEM 从 88.54 到 89.95，约 24.1%。此段小于 CSV 中约 8 米的取样下限。应优先核实新楼转角的挡墙、接地顺序和平台位置，原 DEM 可能仍反映旧楼地形。 |

## 29 个 P1 定位索引

首列保留 CSV 中原始建议相机和朝向。实际返回点、拍摄年月和遮挡情况见上面的实看记录。第二列坐标是目标点，楼名链接到相应的模型记录。高差及门差单位米，破折号表示该字段无记录。分格聚合会将不相连的路段、门或边坡排到同一行，具体关联需看路线平面位置。

| 原始请求 | 附近建筑与目标 (x, y) | 20 米 / 6 米高差 | 路号 · 表观坡 | 门号 · 门差 | 首先看什么 |
|---|---|---:|---:|---:|---|
| [TR103-104](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26897253%2C-123.25183723&heading=65.7&pitch=-8&fov=84) | [PARN](UniversityStudies_Parkade.md) (214.12, 95.54) | 6.02 / 4.08 | 670 · 17.76% | — | 沿 670 弯道检查上坡末段与车库北侧挡墙。2019 年南雨棚街景不覆盖此处。 |
| [TR104-100](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26709485%2C-123.25068731&heading=59.6&pitch=-8&fov=84) | [LIFE](UniversityStudies_Life.md) (190.31, -126.62) | — / 2.34 | 6981 · 18.37% | 1444 · 1.20 | 门 1444 旁低梯尚缺独立底标高。6981 属 Nest 北梯。 |
| [TR104-101](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26768559%2C-123.25048676&heading=295.8&pitch=-8&fov=84) | [RCN](RecreationStudies_RecNorth.md) (213.89, -66.58) | 3.93 / 3.64 | 1643 · 36.22% | 88 · 3.70 | 门 88 与现有架空通道南段齐平关系。 |
| [TR104-102](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26766464%2C-123.25054896&heading=0.9&pitch=-8&fov=84) | [RCN](RecreationStudies_RecNorth.md) (221.5, -65.68) | 3.59 / 3.39 | 1643 · 35.09% | — | 同一通道 1643，查狭段与加宽段相接。 |
| [TR105-098](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26624546%2C-123.25004250&heading=345.3&pitch=-8&fov=84) | [NEST](UniversityStudies_Nest.md) (176.3, -221.6) | 4.55 / 2.10 | — | 273 · 2.68 | 低门 273 与山丘南坡、门 700 室外高台关系。 |
| [TR105-102](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26781876%2C-123.25010010&heading=24.8&pitch=-8&fov=84) | [RCN](RecreationStudies_NorthArrival.md) (262.57, -68.85) | 5.07 / 4.77 | 1541 · 41.45% | 85 · 4.93 | 南侧平台、下层车道及 LIFE 连桥三者分开量。 |
| [TR105-104](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26905591%2C-123.25017859&heading=285.2&pitch=-8&fov=84) | [PARN](UniversityStudies_Parkade.md) (303.83, 55.79) | — / 1.91 | 1575 · 20.50% | — | 现有东梯只覆盖 x≈304.50–312.11。往西转到 x=299.26 的一段再降约 1.06 米，查转角有无续梯。 |
| [TR106-097](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26558081%2C-123.24975988&heading=112.7&pitch=-8&fov=84) | [WESB](UniversityStudies_Wesbrook.md) (164.47, -316.66) | — / 2.30 | 5953 · 21.60% | — | 5953 标有楼梯，DEM 端差约 2.18 米。与已建东侧 7392 坡道、正门梯分开。 |
| [TR106-102](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26809154%2C-123.24954752&heading=189.0&pitch=-8&fov=84) | [LIFE](UniversityStudies_Life.md) (295.29, -77.98) | 5.09 / 4.68 | 1541 · 20.18% | — | 北桥东坡终点至 1541 接点的最后约 5 米。 |
| [TR106-103](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26854899%2C-123.24892023&heading=215.4&pitch=-8&fov=84) | [SRC](RecreationStudies_SRC.md) (355.4, -50.93) | 4.37 / 3.52 | 1086 · 41.61% | 1405 · 4.00 | 上廊、下层出口和 1086 回折分别定位。 |
| [TR107-102](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26805032%2C-123.24900791&heading=14.5&pitch=-8&fov=84) | [SRC](RecreationStudies_SRC.md) (343.03, -82.31) | — / — | 5883 · 13.55% | 1401 · 1.89 | 南侧 5883 有楼梯标记，另查旁边的 1084。 |
| [TR107-103](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26845581%2C-123.24914485&heading=82.1&pitch=-8&fov=84) | [SRC](RecreationStudies_SrcArrival.md) (358.77, -51.01) | 4.19 / 2.54 | 1086 · 27.88% | 244 · 3.01 | 门 244 附近约 x=358 的上廊接回转路径。 |
| [TR108-094](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26435369%2C-123.24803279&heading=190.2&pitch=-8&fov=84) | [SPPH](ScienceStudies_Health.md) (195.88, -496.2) | — / 1.77 | — | 1458 · 1.83 | 1458 在偏东侧。主入口 93.041 米高台和 2346 折坡约在西面 46 米外。 |
| [TR108-096](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26515170%2C-123.24751956&heading=252.4&pitch=-8&fov=84) | [MEDC](ScienceStudies_Medical.md) (266.22, -424.19) | 3.50 / 2.18 | 648 · 15.86% | 813 · 2.53 | 813 低门接北侧，另查 648 在 y≈−408 的坡折。勿沿用门 675 的 90.819 米。 |
| [TR108-105](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26945642%2C-123.24817501&heading=81.6&pitch=-8&fov=84) | [SLWT](RecreationStudies_SaltwaterEast.md) (473.3, 13.9) | — / 2.06 | 5317 · 15.11% | 914 · 2.01 | Herring 门 914 退入处与 5317 曲折走道。 |
| [TR109-094](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26441670%2C-123.24701422&heading=161.6&pitch=-8&fov=84) | [BRC](ScienceStudies_Biomedical.md) (268.11, -537.31) | 5.41 / 3.90 | 5470 · 12.42% | 1052 · 4.92 | 1052 北侧。5470 在更西的另一条人行道，不能解释门差。 |
| [TR109-097](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26550792%2C-123.24715979&heading=335.4&pitch=-8&fov=84) | [SHRM](UniversityStudies_Shrum.md) (320.55, -391.91) | 3.29 / 1.90 | — | 18 · 2.02 | 18 附近北转角，补看 2103 极短坡。 |
| [TR110-092](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26356736%2C-123.24653686&heading=35.3&pitch=-8&fov=84) | [KPAV](ScienceStudies_Pavilion.md) (268.6, -610.06) | 4.71 / 3.30 | — | — | Koerner 西南墙脚，先确认局部下沉面范围。 |
| [TR110-094](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26443005%2C-123.24696570&heading=154.1&pitch=-8&fov=84) | [KPAV](ScienceStudies_HospitalLane.md) (274.72, -539.14) | 5.55 / 4.46 | — | 1053 · 4.70 | 1053 退入雨棚与 Hospital Lane 边。 |
| [TR111-091](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26286785%2C-123.24580540&heading=319.8&pitch=-8&fov=84) | [PPAV](EastEngineering_Purdy.md) (265.12, -695.41) | 5.83 / 3.98 | — | — | 西翼脚部至低区，和北门 5733 分开。 |
| [TR111-092](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26360132%2C-123.24598641&heading=343.4&pitch=-8&fov=84) | [KPAV](ScienceStudies_PavilionWay.md) (297.44, -618.71) | 4.25 / 3.41 | — | 1043 · 3.52 | 1043 与南廊交界，比较连廊两侧。 |
| [TR111-093](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26382127%2C-123.24571785&heading=246.7&pitch=-8&fov=84) | [KPAV](ScienceStudies_PavilionWay.md) (307.78, -617.3) | 3.76 / 3.31 | — | — | 南廊第二横断面，查局部草坡和柱脚。 |
| [TR111-096](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26536590%2C-123.24587183&heading=65.4&pitch=-8&fov=84) | [FRDM](ScienceStudies_Friedman.md) (407.2, -462.79) | 3.73 / 3.11 | — | 819 · 2.29 | 门 819 边的转角与南平台，防止把相邻墙脚当人行道。 |
| [TR112-092](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26319171%2C-123.24479349&heading=320.9&pitch=-8&fov=84) | [DPAV](EastEngineering_Detwiller.md) (347.65, -700.38) | 4.83 / 3.73 | 1434 · 14.69% | 1010 · 3.57 | 1010 前短梯、1434 纵坡及 5268 横梯分开。 |
| [TR112-095](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26491864%2C-123.24530923&heading=1.4&pitch=-8&fov=84) | [MCDN](ScienceStudies_MacDonald.md) (413.21, -515.17) | 3.53 / 2.87 | 3834 · 18.69% | 628 · 1.66 | 3834 西折返段与 628 门前平台。 |
| [TR113-091](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26317262%2C-123.24463880&heading=235.6&pitch=-8&fov=84) | [LSC](ScienceStudies_Life.md) (346.5, -720.67) | 4.36 / 3.62 | — | 1006 · 3.90 | 1006 邻下沉前场，与北侧讲堂入口 5789 梯和 1435 坡道分开。 |
| [TR113-092](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26326481%2C-123.24485903&heading=9.1&pitch=-8&fov=84) | [DPAV](EastEngineering_HospitalWalk.md) (356.67, -693.38) | 3.27 / 3.04 | — | 221 · 1.56 | 221 近 5268 高端，复核至棋盘广场的折返。 |
| [TR114-092](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26378906%2C-123.24403922&heading=166.5&pitch=-8&fov=84) | [DPAV](EastEngineering_Detwiller.md) (426.66, -690.94) | — / 2.43 | — | 1034 · 2.20 | 1034 东侧门后路与有扶手小径，核对路径转折。 |
| [TR116-086](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26099796%2C-123.24250029&heading=149.4&pitch=-8&fov=84) | [THUN](EastEngineering_Thunderbird.md) (382.27, -1017.11) | 3.16 / 2.08 | — | 599 · 1.85 | 599 近车库入口，南北地面约差 2 米。分开拟合出入口与人行道。 |

### 其他既有街景可支持到哪一步

- [North Parkade 2019-07](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDag7jf6AE&heading=299&pitch=10)可定位南入口与过街线。[Wesbrook 2019-07 北坡](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_fyZwwE&heading=151&pitch=4)有绿坡与座椅，[2024-08](https://www.google.com/maps/@?api=1&map_action=pano&pano=7y21eGtewskf-BRRpvttCw&heading=190&pitch=12)绿篱遮挡坡道，尚不能定 5953 的梯级数。
- [Herring 2022-06](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOx57BOg&heading=68&pitch=11)支持入口退进形式。[Medical 2019-07](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_fPFmwE&heading=244&pitch=1&fov=82)可见短高台与对面较长梯。均不能确定表中对应门前的纵坡。[Life Sciences 2022-07 东面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu0ubbrwE&heading=255&pitch=8)以外墙为主，北侧仍需近景。此处 LSC 与学生活动区的 LIFE 为不同建筑。
- P2 建议先回看 TR104-099 的 7035 两段梯、TR109-093 的 567 与 BRC 主门、TR111-090 的 5789 与 [LifeSteps](ScienceStudies_LifeGarden.md)、TR115-089 的 6901 与[药学院](EastEngineering_Pharmacy.md)。Exchange 平台不可仅凭 P3 等级降优先级，单层地形无法同时表达两层通行面。其余 P2、P3 保留在原 CSV 中，未逐点作街景确认。

## 后续制作顺序

先在 **Blender** 用相同的平面基准和绝对标高分别定义地面、架空步道、挡墙和楼梯平台。优先保留能由两端标高及影像共同支持的结构。逐个接合两端，保持排水沟、铺装、栏杆、种植与碰撞面同源。下层需要通行的位置保留上下两层，避免用填土顶到桥面。分清步行碰撞用斜面与实物坡道。再从这一版源几何同步到 **UE 与 Godot**，保留各自坐标与单位转换、同一组路号和门号。以上是建模建议，没有改动三个环境中的任何场景。

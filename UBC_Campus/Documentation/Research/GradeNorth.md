# 北部与西北部步行高差核查

**优先处理 Chan 西阶平台的左右分流和玫瑰园车库东阶的中间平台，再核对 Buchanan 北阶左侧的坡道。** 两处街景都能辨认平台与前后梯段的关系。没有证据支持把整片坡地磨平。

[地形筛查表](TerrainRelief.csv)中 `GradeNorth` 共 114 行，P1 有 37 行。以下抽查重点通道。TR 编号指候选区，路线百分比是地面采样高差除以水平距离，可能跨过挡墙、桥面或楼梯。6 米邻域高差也可能跨层。**这些值不能直接用作路面坡度、楼梯高度或入口误差。** 表中建议机位与下列已记录全景的拍摄点可能不同。

本次在 Google 街景直接查看 R01 和 W02，按[北区勘察表](../Survey_North.csv)和[校园观察表](../Campus_Observations.csv)的机位打开并核对全景 ID、署名和拍摄月份。其余街景描述沿用既有勘察记录。以下与校方公开资料及 Blender 脚本对照，没有打开场景。影像能说明可见梯段的走向，标高和被树遮挡的接点仍需实测。

## 玫瑰园、旗杆广场与 Chan

- **Northwest Marine Drive 到花园层，东侧平台高可信，首段级数中可信。** TR095-105 的路线 5826 和 TR096-106 的路线 7152 分别为 37.90% 和 33.04%，后者 6 米邻域高差 5.35 米。
  - [R01，UBC Studios，2019 年 7 月，146.07°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2697813%2C-123.2566045&heading=146.07&pitch=9&fov=86)（`CIHM0ogKEICAgIDa_e6NygE`）同时拍到 Chan 指示牌、外阶和车库三条驶出车道。东阶从车道旁的铺砖步行面起步。面向上坡，左边是草坡和深色扶手，右边是混凝土花池挡墙。[车库笔记](NorthArts_Rose.md)所记的车库正面在这个较低视角清楚可见。
  - [首段近看，131.13°、俯角 9.81°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2697813%2C-123.2566045&heading=131.13&pitch=-9.81&fov=22)约有 9 级。左扶手上斜后转为水平，边墙上缘随之变平。[向上看，138.2°、仰角 1.5°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2697813%2C-123.2566045&heading=138.2&pitch=1.5&fov=22)可见平台后又有台阶向树下延伸。红色临时围网遮住首段一部分，树荫和枝叶遮住上端。平台净深、总级数和最终接入哪一层仍不能确定。
  - [东阶脚本，硬地 716](../../Scripts/NorthArts_Rose.py#L81)在 Garden X −57.04、Y 325.55 至 312.83 采用连续 35 级，顶标高 82.957 米，两侧扶手无中断。建议按首段扶手折点定位平台，并将踏步、边墙和扶手一起分段。[UBC 楼梯清单第 2 页](https://hr.ubc.ca/sites/default/files/wp-content/blogs.dir/21/files/Stair-Climbing-Facts-and-Ideas1.pdf#page=2)将 Marine Drive 至旗杆广场整段记为两跑，不能据此把脚本的 35 级对半拆开。
- **Flag Pole Plaza，层次高可信，局部落点中可信。** TR096-105 在 Crescent Road 一侧，路线 1400 为 29.78%，6 米邻域高差 5.32 米。[UBC Studios 2019-07](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavcXBUA&heading=244&pitch=0&fov=75) 与 [Google 2024-08](https://www.google.com/maps/@?api=1&map_action=pano&pano=sFzdr050hncebWy_460mUw&heading=331&pitch=-2&fov=95) 记录广场边的候车棚、绿岛和步行带。[校方抵达指引](https://vancouver.housing.ubc.ca/move/move-in/move-in-day/arrive-and-check-in-at-flag-pole-plaza/)及[接驳车指引](https://students.ubc.ca/about-student-services/centre-for-accessibility/ubc-accessibility-shuttle/)说明楼梯与西北角电梯的关系。[广场脚本](../../Scripts/Flag_Plaza.py#L13)已隐藏旧车库凸出体，[候车棚](NorthArts_FlagBoard.md)沿西缘布置。保留上层开敞面，分别核对电梯口、台阶和下层车道，避免用一片连续斜坡连接车库与广场。
- **Chan Centre 西侧，平台分流高可信，尺寸和两侧上段级数待定。** TR097-105 路线 7203 为 31.44%，中心在西阶东北，不能据此计算踏步。
  - [W02，Views4Business，2019 年 6 月，109.36°、俯角 5.17°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2692972%2C-123.2557429&heading=109.36&pitch=-5.17&fov=85)（`CIHM0ogKEICAgICkmqv8Og`）同时拍到左侧票厅玻璃门和右侧宽阶。前场错缝砖铺到阶脚，沿宽阶可辨 8 道踢面。两侧有深色扶手，下段中央开敞。
  - [同点转至 152°、俯角 14°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2692972%2C-123.2557429&heading=152&pitch=-14&fov=85)可见宽阶上端接横向平台。正前方有低矮块石挡墙、地被和树篱。平台两端各有一段较窄的楼梯向外上行，左支经过演出海报立柱，右支沿树荫下的种植坡上行。平台中部没有直行的上段踏步。
  - [西阶脚本](../../Scripts/NorthArts_Chan.py#L360)在 X −31.99 沿同一轴线排布两段等宽楼梯。靠近 W02 的 8 级位于 Y 257.230–260.977，另 9 级位于 Y 254.345–256.871，两段之间仅留 0.359 米，且都设中央双扶手。建议保留前场一侧 8 级的参照，先核对平台两端与支梯的位置，恢复横向通行和正前方挡墙，再分别拟合两支高差。下段中央双扶手与街景不符。另查连续地面是否穿过踏步。[校方后场图](https://chancentre.com/wp-content/uploads/2022/05/chan-centre-production-and-event-parking-map-public.pdf#page=1)标的 Stage Door 坡道位于别处。

## Buchanan 与西北侧庭院

- **Buchanan 北、东入口，北阶高可信，东阶中可信。** TR099-105 路线 3937 为 15.49%，邻近东侧。[R02，UBC Studios 2019-07，185°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDaveuniwE&heading=184.97&pitch=15.29&fov=84) 记录北侧宽阶、两根中间扶手、左侧坡面和右侧树篱挡墙。[东侧 2022-06，231°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh6eMbA&heading=231&pitch=10&fov=80)受树遮挡。[Blender](../../Scripts/NorthArts_Buchanan.py#L105) 在 (56.49, 219.19) 和 (97.70, 207.27) 各设 9 级、7 级，设计高差 1.269 米和 0.987 米。保留两组阶梯，先查北面左侧坡带是否连续接入门前平台，再决定是否增补边墙与扶手。
- **University Centre，中可信。** TR095-104 路线 3800 为 26.50%。[南门 2019-07](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3YeabQ&heading=322&pitch=-2&fov=84)有成对扶手和入口台阶，[东侧 2021-08](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kNWoXw&heading=223&pitch=25&fov=84)见玻璃挑篷及石带。[现有建模](NorthArts_University.md)在 Y 276–280 附近区分约 86.1 米的上层露台和下部花园。先核对出入口 1214 对应楼层，不能借用南门踏步数。
- **Asian Centre，中可信。** TR092-099 的路线 2542 在 9.99 米内高差 3.34 米。[南庭街景，原笔记未记日期](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDag4yS2QE&heading=326&pitch=14&fov=84)及[入口照片与建模记录](WestStudies_Asian.md)支持上下庭院和低桥边。现有入口桥沿另一条路线 2545，南庭挡墙与水位为推定。单查 2542 和门 250 的标高，避免把入口桥压到池底。

## 海岸一侧

- **Museum of Anthropology，前场中可信，西侧坡度待核。** TR092-104 路线 5787 为 22.49%。[W01，Google 2012-05，342°](https://www.google.com/maps/@?api=1&map_action=pano&pano=4JrmC0g1iNN8V2ouGwyadA&heading=342.2&pitch=0&fov=75)仅记录前场浅色门槛、树下小径、卵石和矮柱。[博物馆访客说明](https://moa.ubc.ca/visit/)另记西侧碎石路局部不平。[前场硬地 749](NorthArts_Museum.md)与[草甸路径 2940、6364](LandscapeStudies_Museum.md)已分开处理。保留草坡，检查 5787 对应路段两端，不能用池面标高代替入口标高。
- **Cecil Green Park House，层次高可信，级数低可信。** TR094-109 的 20 米邻域高差 4.05 米。[R15，UBC Studios 2019-07，354°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_bTKugE&heading=353.62&pitch=-0.39&fov=84)有车辆和树遮挡。[场地方说明](https://cecilgreenpark.ubc.ca/facilities/)确认双层石露台及下草坪的石阶。[现有模型](../../Scripts/RecreationStudies_GreenPark.py#L213)有正面 5 级，后院露台标高 63.128、61.933 米，两段梯各 8、13 级。保留分层，待侧视资料确认草坪接点和下部弧形平台。
- **Green College，地形高可信，客房楼门口低可信。** TR096-108 路线 7479 为 24.20%，靠近 GRN9 门 337。[2019-07 街景](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDag5D_tgE&heading=14&pitch=11&fov=75)可供连廊定位，[校方住宿说明](https://greencollege.ubc.ca/residence-rooms-and-grounds)说明校舍依坡布局且楼梯多。[西区](../../Scripts/RecreationStudies_GreenCollege.py#L22)及[东区](../../Scripts/RecreationStudies_GreenEast.py#L26)已建部分外梯与连廊。先核对 337 是否落在上层，避免把连廊下方通道填实。

后续若需修改，先在 Blender 分别处理地表、踏步、平台、挡墙和可行走面，再由同一源场景重新导出 Godot 与 Unreal。

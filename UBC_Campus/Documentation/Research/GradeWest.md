# 西区与西南区地形核对

**首先修 Spruce House 南侧穿楼通道。** 模型用连续陡坡代替了有平台的两段楼梯。邻近 Kenny 上下层、Lower Mall 高差、停车楼分层出入口及 Orchard 草坪台阶都有分层依据，不能按同一个坡度阈值削平。第二批应核对 Orchard 北侧东西步道、Asian Centre 桥边、Vanier 西侧和温室东侧低路的纵断面。

本页覆盖 [TerrainRelief.csv](TerrainRelief.csv) 中 GradeWest 的 67 个校园网格，含 27 个 P1、28 个 P2、12 个 P3。下文列出全部 P1 格号和重点的次级范围。海岸断崖另列。只查资料、GIS 与建模脚本，未打开场景、验证碰撞或修改模型。

- **图像出处**　本轮直接在 Chrome 的 Google Maps 查看 Spruce House 西侧、Kenny 上庭院、Orchard 草坪北缘三个全景，另查阅 UBC 公开平面、立面、测量图及 Marine Drive 入口照片。下文标明“直接查看”的三处列出实际返回的机位。其余街景日期、画面特征和视角引用项目先前的校准记录。以经纬度定位的链接可能吸附到新机位。没有把 CSV 中自动生成的推荐镜位当作实拍证据。
- **数字含义**　坐标采用 Garden 局部轴，单位米。下文路线号与门号取 CSV 和 [GIS 路网](../../References/GIS/ubcv_routes.geojson)、[门点](../../References/Buildings/ubcv_building_entraces.geojson) 的零起算索引，部分旧研究采用从 1 开始的行号。格号省略 TR。格内最陡路段与起伏最大的门可能相隔数十米，建筑简称按附近建筑归类。坡度取短段高差绝对值除以水平距离。门周起伏反映邻域高差，不能当作门槛误差。[筛查方法](TerrainRelief.md) 使用与 2016 年测绘一致的裸地高程，采用 CGVD2013。数值不含后加的楼梯、连桥和地形局部裁切，不能直接当作当前场景行走坡度。高、中、低指对具体处理建议的把握。

## 1　West Mall 至 Kenny 庭院

**099-092，098-092，098-093，099-093 · AudainSouth，AudainWest，AudainUniversity**

**直接查看 · 2121 West Mall，Google 2024 年 8 月**　[街对面正视](https://www.google.com/maps/@?api=1&map_action=pano&pano=JATTz4zZhsvA_XWG8VHv5Q&heading=62&pitch=0&fov=75) 与[同机位放大](https://www.google.com/maps/@?api=1&map_action=pano&pano=JATTz4zZhsvA_XWG8VHv5Q&heading=64.3&pitch=-0.3&fov=25)，49.2635186，−123.2546620。画面左侧有 SPRUCE HOUSE 字样和停自行车的架空区域。前方宽阔的浅灰铺面延至梯脚。圆柱间的通道分左右两部分，面向上坡时左侧为普通步梯，中间有一道细金属扶手，右侧为更深更高的混凝土宽阶，圆柱穿过宽阶。近端每两级人行踏步大致对应一级宽阶。右侧矮墙之外仍有低位通道。**应分别建人行梯和宽阶**，保留梯脚平地、穿过宽阶的柱及右侧低路。正视图存在透视压缩，能确认楼梯和分区，中间休息平台按下列图纸定位，深度和总级数仍待核实。

**直接查看 · Kenny 上庭院，2016 年 6 月**　[向西南反看塔底](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26365730%2C-123.25423367&heading=242&pitch=-15&fov=84)，返回 CIHM0ogKEICAgIDEoZTlyQE，49.2637391，−123.2543169。红砖平台有长椅、车架、矮墙和红色护栏，接缝有窄排水槽，右侧灰色条纹铺砖平接塔下。前排圆柱遮挡梯口，只可见远端短段扶手，未能从此处确认下梯级数。

| 位置 | 证据与模型对照 | 判断 |
|---|---|---|
| Spruce House 南端，6723 | 从庭院 (−230.89, −342.06) 横穿架空层至 West Mall (−258.51, −342.37)。GIS 标为有楼梯，9.86 米短段起伏 4.776 米，约 48.4%。[2011 年 UBC DP11020 东区 A1.00 第 2 页](https://planning.ubc.ca/sites/default/files/2019-12/DP11020-Phase1-Plans.pdf#page=2) 在垃圾清运通道以南画出两段直梯，中间有平台，由 West Mall 向院内上升。[2018 年 5 月南侧](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavZCT5QE&heading=12.77&pitch=14.28) 记录能辨认上扬的塔底和暗处通道，无法数清踏步。[模型](../../Scripts/WestStudies_Audain.py#L342) 在 x −257.989 至 −230.825、y −343.444 至 −340.870 按三角地形加 31 毫米铺面。 | **高，应局部重建**。保留柱和悬挑，切出两段楼梯与休息平台的范围，连接两端平地。公共平面支持梯段布局，实际级数、平台标高需再量。禁止把 4.776 米直接作为层高。 |
| 庭院端、北入口和西入口 | 6724 从梯顶往北接 (−230.83, −334.11)，没有楼梯标记。6722 往南接 Kenny。[2022 年 6 月北立面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh4_JEw&heading=138.72&pitch=18) 与 [2024 年 8 月转角](https://www.google.com/maps/@?api=1&map_action=pano&pano=NB3ReG0DQ967HBfajDZjNg&heading=99.28&pitch=15.31) 记录北入口台阶和圆柱。另一路 5784 在 y 约 −302，9.70 米起伏 2.554 米，有楼梯标记。[原外观记录](WestStudies_Audain.md) 列出西侧街道约 85.5、内院约 90.8。 | **高，分段保留**。避免把北侧 5784 的高差或构造移至南侧。入口 659、522、287 分别检查各自平台。 |

[塔底斜板](../../Scripts/WestStudies_Audain.py#L226) 从 x −246.092 到 −232.747，标高由 89.534 升至 97.104。约 56.7% 的斜率属于上方楼板。修改下方步道时应分别核对踏步净空、视觉铺面和碰撞面。

**099-092，100-091 · KennyDeck，KennyGate**

[2025 年 UBC 现状测量图](https://planning.ubc.ca/sites/default/files/2026-01/8613LD%2001%20TOPO%202025%2008%2011%20signed.pdf#page=1) 在邻近平台、桥面读得 90.75 至 90.83，架空层排水点和地面约 86.43 至 86.56，向西的较低排水点和铺面约 85.41 至 85.47。图上另有从约 85.54 至 86.44 的短梯。该图支持三个邻接标高带，未给出 6723 每级的尺寸。[2016 年 6 月砖铺坡道](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDEoZTlyQE&heading=67&pitch=17) 的红扶手仅能证明这里有坡道。

[现有地形处理](../../Scripts/Kenny_Grade.py) 将 y −346.88 至 −346.76、x −235.43 至 −225.80 一段由约 86.5 抬至 90.80，形成上下层边界，向北至 y −342 为上平台。**高，保留挡墙和桥下层**。修 6723 时复核 x −241 至 −235.43 渐变区和既有铺面的交接，避免旧铺面悬空或埋入。6728 位于 y 约 −363 的另一条坡道，3808 是 y −426 至 −440 的独立梯道，两者都不能替代穿楼梯。[坐标配准及假设](WestStudies_Remaining.md)。

## 2　Lower Mall 与停车楼

| 网格、复核视角 | 有日期的证据与模型 | 是否改动 |
|---|---|---|
| 096-093、096-094，PCN，CedarPedestrian | [2019 年 7 月 2068 门前](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa7b6s4wE&heading=89&pitch=23) 有四级台阶、两侧扶手和柱下平台。[模型](WestStudies_Cedar.md) 西北地面约 78.7，东院约 84.5，另留穿楼通道。2479 在 y −260.6，9.65 米起伏 2.341 米，标作楼梯。 | **中，保留两层关系**。四级仅适用于 2068 入口，不足以解释整段 2479。核对 2479 平台及过廊端点，勿改成同一陡坡。 |
| 097-092，PCW，ArbutusLower、MercanteApproach | [2019 年 7 月 Lower Mall](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3bef_gE&heading=58&pitch=18) 有架空底层。[模型](WestStudies_Arbutus.md) 西端约 79.7，东端约 85，塔底与中间开口分别留通路。5786 在 y −324.1，9.16 米起伏 2.268 米，标作楼梯。[2024 年 8 月店前](https://www.google.com/maps/@?api=1&map_action=pano&pano=NB3ReG0DQ967HBfajDZjNg&heading=147&pitch=-1&fov=32) 另见扶手、触觉带和花坛边。 | **中，应核对局部收口**。5786 与 [Mercante](WestStudies_MercantePatio.md) 门前 y −301.92 的 3772 分属两处，保留店前通道和两端 5439、5892，单独补短梯与提示带。 |
| 093-097，FraserParkNorth、FraserParkWest | [2019 年 7 月北车道](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDag4yS2QE&heading=114.12&pitch=8.21) 记录抬高中岛、双车道和两道开缝。[2024 年 8 月西侧](https://www.google.com/maps/@?api=1&map_action=pano&pano=btk2zo7YWDbNeGusQ_ar6A&heading=67&pitch=10) 为网屏与上层混凝土栏板。[模型](WestStudies_Fraser.md) 用 86.711 和 87.659 两个露天停车面，598 次门邻域起伏 1.807。 | **中，暂不整坡**。停车面高差约 0.95 米，不能据此推算角部楼梯门高。核对西侧楼梯落地和人行出口，保留车道岛。 |
| 098-091、099-090，ParkadeWestLink、ParkadeNorthLink | [2024 年 8 月南侧](https://www.google.com/maps/@?api=1&map_action=pano&pano=NY7F-X_YMWHmIPs9ehkGnw&heading=332&pitch=9) 见蓝色挑檐、分层护栏。[UBC 2025 年 5 月 21 日施工通告](https://facilities.ubc.ca/2025/05/21/pedestrian-pathway-south-of-west-parkade-closed-june-2-until-the-end-of-july-for-construction/) 区别西南 1 层、南 2 层和东南 4 层通道。[模型记录](WestStudies_Parkade.md) 为两翼错层；577、578 次门周边分别起伏 2.387、2.143 米。1844 在北侧，9.77 米起伏 1.175 米。 | **高，保留分层出口**。南侧三处约 80.41、81.93、84.62 为地形估值。优先复核 (−300, −454.84) 附近短陡段及与东端相接的步道。北侧 1844 另查。2025 年后路面是否改线待确认。 |
| SwingSouth 与 West Parkade 东侧连接 | [2022 年 7 月南墙](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu6sbRzAE&heading=275.22&pitch=6.72) 记录银色扶手外梯从西向东上升至玻璃端部。[建筑](WestStudies_Swing.md) 设低翼及塔楼。 | **中，保留独立外梯**。不把这段上层出入口延伸为整幅人行坡。 |

## 3　Marine Drive、Totem 与 Orchard

**097-087，另见 096-087 · MarineApproach，MarineIntersection**　[2019 年 7 月水池边](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26188458%2C-123.25544837&heading=209&pitch=-7&fov=81) 记录花岗岩短柱与铺面。[2015 年 3 月西望](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26154941%2C-123.25637461&heading=237&pitch=-6&fov=87) 记录长椅、暗色铺砖和台阶边灯，返回位置相对请求约偏 20 米。[UBC Properties Trust 入口实拍](https://ubcproperties.com/wp-content/uploads/2023/08/MDR-Amenity-building-3-Main-Entrance-1536x878.jpg) 可直接辨认门前连续铺砖平台及画面左下带小灯的阶缘，拍摄日期未注明。[现有四级梯](StreetStudies_MarineResidence.md) 在 x 约 −479 至 −481、y −502 至 −479，北侧主路 y 约 −474。**中，保留平台旁短阶与独立主路**。西侧照片不能证明 [MAR6](RecreationStudies_MarineWest.md) 位于 (−440.50, −527.97) 的 275 号门高差。该门邻域起伏 2.584 米，另有 5269 短段起伏 1.352 米，需分别补拍，不依入口照片改此门。

**100-082、102-083、102-084 等 · Totem Park**　[2024 年 8 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=EocGpP_jgaLzjVpOaqh9IQ&heading=259.57&pitch=11.75) 记录浅色步道和绿篱，[2022 年 7 月朝西北](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu9t2sEg&heading=340.37&pitch=21.95) 为低过廊，[同月南望](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu9p_rqwE&heading=175.67&pitch=12.7) 见草坪延至砖楼。回看 [W20 至 W22 原始记录](../Campus_Observations.csv) 与 [Totem 景观](LandscapeStudies_Totem.md)，路网 1314、1987、2167 贴地定位。**低，暂不改**。TPR2、TPR3 的警示来自周围地势，现有镜位未证明建筑背面存在连续陡坡。应优先补拍坡脚、过廊另一端和宿舍平台的同框画面。

**102-086、103-085、103-086、104-085 · OrchardStairs，OrchardGreen，OrchardWest**

**直接查看 · UBC Studios 草坪北缘**　[朝 Open Kitchen 的视角](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26064479%2C-123.25200034&heading=62&pitch=-7&fov=87) 返回 CIHM0ogKEICAgICunNqr3QE，49.2605548，−123.2519422。Google 信息卡显示 2022 年 7 月，底栏“Image capture”标注 2019 年 7 月，采用后者为拍摄日期。草坪和玻璃门之间有连续平路，玻璃电梯井旁可见另一组楼梯扶手。[同站转至 337.9°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2605548%2C-123.2519422&heading=337.9&pitch=0&fov=87) 可见近、远两组上下分开的木边宽坐阶，中间由横向宽平台隔开，上组两侧各有带金属扶手的窄步梯。**高，现有景观脚本只定义一段纵深内左右并排的坐阶，需核对并补足上组坐阶与横向平台**。下面脚本所列一段 1.40 米高差仅解释局部。机位落在草坪边，不能直接量出 680、679 的纵坡。

- [2014 年 5 月 14 日 DP13034 立面第 2 页](https://planning.ubc.ca/sites/default/files/2019-12/DP13034-Elev_0.pdf#page=2) 可读出一层 86.00、南侧二层 89.75、三层 94.50。[2022 年 7 月庭院](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICurOOwOQ&heading=153&pitch=23) 与[西侧机位朝东](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu0p2bowE&heading=102.31&pitch=4.62) 支持低座、草坡与步道并存。[草坪北端](LandscapeStudies_Orchard.md) 的 [阶梯脚本](../../Scripts/LandscapeStudies_Orchard.py) 在 y −723.164 至 −717.380 以三组九级窄梯和两组坐阶跨越 86.451 至 87.851，约 1.40 米。**高，保留社交阶梯**。建筑层高差 3.75 米不适用这组梯段。
- 另沿 y −714 核对东西向 680、679，9.60 米内分别起伏 1.661、1.183 米，约 17.3%、12.3%，GIS 均未标梯。**中，优先查步道纵坡和两端平台**。1241 号门位于 (−244.94, −691.44)，邻域起伏 4.461 米，距 680 约 22 米，不能把这项起伏加到步道上。南侧 5306 在 y −767.3，9.35 米起伏 1.333 米，已有楼梯标记，需独立保留。

## 4　西北侧门廊、庭院与 Stores Road

| 网格及机位 | 证据、差异及处理 |
|---|---|
| 092-094，VanierDining、VanierFront | 5349 在约 (−478, −104) 附近，9.95 米起伏 2.44 米，约 24.5%，无楼梯标记。[2024 年 8 月北门](https://www.google.com/maps/@?api=1&map_action=pano&pano=kbx3q-shE2_WPR99HqyacA&heading=207&pitch=6) 只覆盖入口。[模型记录](NorthArts_Vanier.md) 中草坪侧楼梯仅作外观，北门位于 (−460.97, −64.55)。**中，应补查 5349 上下口**，不可直接用北门平台推断这段坡。 |
| 093-099，AsianCentreBridge、AsianCentrePond | 2542 近 (−335.91, 92.69) 的 9.99 米起伏 3.15 米，约 31.5%。[2019 年 7 月南望建筑](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDag4yS2QE&heading=326&pitch=14) 支持临路挡墙和低院。[浅桥与庭院](WestStudies_Asian.md) 南北地势约 73、78 米，原地形未为水池开挖。**中，应按桥面、池岸、池底分别核查**。2542 与入口桥不在同一路线上，不能把 31.5% 套在桥上。 |
| 095-096、095-097，X̱wi7x̱wa Library 与长屋 | [2021 年 8 月过廊](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJXdwAE&heading=40.63&pitch=9.59&fov=84) 可见平台下通道和挡墙。[现有局部开挖](WestStudies_Xwi7xwa.md) 以两段各 13 级从 82.483 降至 78.172，另保留无梯路线。**高，保留上下层**。99 号门邻域起伏 3.677 米，直接用原地形回填会损坏既有开口。级数和楼梯弧度仍是估计。 |
| 095-098，AuditoriumCourt | [2019 年 7 月北面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDanbnTEw&heading=146&pitch=5) 记录左右分开的木梯和纵向坡道。[AUDX 模型](WestStudies_Auditorium.md) 有外廊。**中，保留外梯与下方坡道分层**。北面无法确认南侧 1427 门邻域 2.193 米的高低点。 |
| 096-095，Ponderosa B、C 之间 | [2021 年 8 月朝东北](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJXNgwE&heading=74&pitch=1) 有金属栏杆及下切的混凝土梯口，[反向](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJXNgwE&heading=231&pitch=2) 见架空木平台。[建筑记录](WestStudies_PonderosaEast.md)。**中，保留梯井与架空平台**。653 门邻域起伏 1.673 米，未证实与梯井同高。 |
| 096-097、097-098，GeographySteps、GeographyWalk | [2018 年 5 月西面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDag9iTngE&heading=69&pitch=9) 与 [2019 年 7 月东院](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavbjL2wE&heading=237&pitch=1) 记录门廊、高低红门及两侧梯段。[模型](WestStudies_Geography.md) 东侧多对上下层出口平面坐标接近。6828、7375 最陡短段分别约 12.0%、18.1%，均标明楼梯。**高，按门层保留**，局部只复核门槛与平台的衔接。 |
| 097-095，JackBellGarden | 387 号门邻域起伏 2.853 米。[2026 年 4 月 17 日校方更新](https://facilities.ubc.ca/2026/04/17/check-out-the-renewed-jack-bell-building/) 及[新外观记录](WestStudies_JackBell.md) 表明此处经历改建。**低，需新照片**。旧街景、旧地形和门点均可能早于改建，暂不改北侧门前。 |
| 101-088、102-088，StoresLane | [2018 年 9 月温室东侧](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2612811%2C-123.2523523&heading=286.16&pitch=-11.157&fov=84) 记录带双侧栏杆的下沉长坡，[同站北向](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2612811%2C-123.2523523&heading=11.804&pitch=6.121&fov=84) 对着 WDL 装卸区。[模型记录](WestStudies_Stores.md) 保留原三角地形，温室低路与装卸区硬铺分别为 524、527。**中，保留下沉路，核对挡墙与坡脚**。141 号门在 x −210.24，866 在 x −170.2，二者横向相距约 40 米。866 的 21.5% 需独立补拍，避免误改装卸台。 |

其余 P2、P3 中，USB、EOS、MINL 与 RITS 一带另有 6888、1030、867、5834 等未由本轮实景确定断面的路线。门廊、地库、植床与常规步道分层后再判断。没有近景证据的格子保持待查。

## 后续制作顺序

1. 首先在 Blender 源工程核对 6723 梯顶、梯脚、平台以及相邻 Kenny 上下层，分别保留承重柱、架空净高和挡墙。以局部裁切的可见几何和匹配的行人碰撞替换连续陡坡，避免旧坡穿过新梯。
2. 确认 Blender 中两个方向的高程与衔接，再由同一版本更新 Unreal Engine 和 Godot 的几何与碰撞。对有分层的地点分别核对上下层，不在任一引擎单独削坡。
3. 对其他待查点先取得同一条路线两端朝向坡脚和坡顶的近景，保留实际全景 ID、日期和与控制点的距离。若看不到楼梯、坡道与主路相接的位置，继续标记为待查。

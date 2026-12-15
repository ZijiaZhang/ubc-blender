# 中央校区坡度与入口核查

核查日期为 2026 年 12 月 13 日。范围从 Library Garden 经 Main Mall 至工程区。下文的坐标为 Garden 米制坐标，钟楼为原点，纵轴沿校园主轴，标高沿用项目 CGVD2013。经纬度是拍摄位置或明确注明的 GIS 门点。摄影机 GPS 和画面俯仰角不能代替水准测量。

2026 年 12 月 13 日先查阅项目街景记录与 UBC 公开网页，随后通过 Chrome 在 Google Maps 街景直接复查六个实际站位。下节标明本次直接观察的范围，其他街景描述均来自已有资料。[UBC 路线](../../References/GIS/ubcv_routes.geojson) 与 [建筑门点](../../References/Buildings/ubcv_building_entraces.geojson) 的原始文件行号从零计数。没有打开建模软件或引擎场景。

**优先复查 Biology 的路线 547、6303，Frank Forward 的北入口与东侧坡道 5900，以及花园北缘的路线 5352。** 这几处在短距离内急变，或不同的模型表面给出相反坡向。Koerner 中央前院、Beaty 北门和 ESB 东廊的抽样未出现同等级冲突。

[地形高差筛查表](TerrainRelief.csv) 的 GradeCentral 区有 75 条候选。其中 33 条为 P1。本文按入口和步行路径合并讨论与本区目标相关的重点，尚未逐条确认全部外围候选。表内 `building` 是近邻提示，门归属应另看 `door_uid`。例如 TR101-091 近邻栏是 EOS，门 966 实属 ESB。邻域高差、沿线坡度和台阶爬升是不同量，表内相机链接为建议站位，不能当作已查看的全景。

## 本次直接观察的六个街景站位

以下方位与仰角为 Google Maps 画面设置。括号内是实际返回站位的 Garden 坐标，偏移是请求点到返回点的水平距离。日期来自显示的拍摄信息，卡片与页脚不同时并列记录。没有保存照片。

| 街景实际落点、拍摄信息与方向 | 现场可见构造及对模型的约束 |
|---|---|
| [Biology 北门，UBC Studios，2022 年 6 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOx-iPrwE&heading=133&pitch=0&fov=81)，49.2647488, −123.2522206，133°、0°，(−44.59, −304.30)，偏移 21.91 m | 左支柱有 6270 门牌，玻璃连桥下方中央铺面通向后院，远端可见另一栋楼。画面两侧各有上行短阶与护栏，左侧还有沿种植床斜升的长扶手。右侧是低矮混凝土花池及一排车架。对**中部敞开，两边上行**有直接证据。模型在前缘设置封闭门背板，不宜以整幅高台填平中间通道。 |
| [Biology 西面，UBC Studios，2022 年 6 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh4uPmwE&heading=62&pitch=-2&fov=75)，49.2645346, −123.2523981，62°、−2°，(−67.22, −319.19)，与请求点重合 | 朝连桥可见浅色宽路、斜接窄路、成排 U 形车架和绿化床。灌木后方露出至少两段不同方向的金属扶手与浅色挡墙。与北侧观察合看，支持在桥边单设高低平台和坡板。转角地面被树丛挡住，不能由这幅图求出 547 的实际坡度或精确级数。 |
| [Biology 南翼，UBC Studios，卡片 2022 年 7 月、页脚 2022 年 6 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICuzou8_wE&heading=32.4&pitch=-8&fov=84)，49.2636411, −123.2516603，32.4°、−8°，(−66.83, −432.10)，偏移 18.43 m | Main Mall 砖铺面与向东延伸的浅色支路在近端连续相接，混凝土建筑转角有黑色低栏杆。支路伸入两墙之间。车辆和外墙挡住深处转角，实际落点距 6303 末段仍约 35 m。**没有看清最后 2.29 m**，不能从近处平顺推断转角无台阶，也不能按模型的 45.6% 造坡。 |
| [Forward 东北侧，UBC Studios，卡片 2022 年 7 月、页脚 2019 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu9IjbfQ&heading=226.2&pitch=-8&fov=84)，49.2621188, −123.2513193，226.2°、−8°，(−124.91, −592.98)，偏移 28.55 m | 草地中两条沥青路汇合，树木后面有砖楼和近墙支路，画面左缘有栏杆。目标折返坡在更南侧，树木和建筑遮挡，未能同时看见 376 门、两块坡板与平台。此站仅供树下步道连接参考。 |
| [花园北缘请求返回 Main Mall 夜景，2016 年 5 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDq85T7EA&heading=274.7&pitch=-8&fov=84)，49.2668837, −123.2544371，274.7°、−8°，(−74.59, −18.94)，偏移 32.41 m | 画面内为宽硬铺面、长排座椅和水平护栏。落点实际在花园中部西侧上层，且拍摄早于 2017 年花园施工记录。排除该图作为门 880 和 5352 现状依据。 |
| [花园与 IRSC，Mohammad Hosseini，2021 年 8 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJX-3wE&heading=160.3&pitch=-8&fov=84)，49.2671967, −123.2538071，(−17.75, −9.92)，偏移 11.01 m | 请求 160.3°、−8° 实际画面是钟楼和 IKB，近处浅色粗面石阶与上方短梯段之间有草带和踏石。[同站转到 290°、+5°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJX-3wE&heading=290&pitch=5&fov=77) 才见 IRSC 玻璃立面、分段下折的扶手、下方浅色平台和树丛遮住的中段。可确认多层构造，不能据此量取 717 门槛或给全部梯级定高。 |

## 先分清主路、台阶和种植坡

[UBC 主轴分段说明](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/main-mall) 将 Main Mall 记作可平层通达的步道。它可随地形缓升缓降，横向分出的各建筑入口另有台阶。主路南北剖面应沿各段实测铺装走向，避开草带、喷泉和花坛。不要拿沿固定 X 的直线穿过这些物件来设计连续纵坡。

用 `Build/Unreal/Data/campus.json` 和 `campus.bin` 中当前 Godot 导出的地形三角面做平面内重心插值，逆变换回 Garden 坐标。抽样只代表地表，楼梯、平台、铺装面层、桥和碰撞体另读对应 Blender 脚本。下文与脚本的差值是模型内部比较，保留厘米级用于定位接缝，不代表真实场地达到这一精度。路线上的 `STAIRS=Y` 只说明该段含台阶。标高缺失的线路不能用于推导坡度。相机站点另见 [街景全表](../Campus_Observations.csv)。

## 图书馆轴线

### Koerner 东门及前院

- [2022 年 9 月街景，49.2668343, −123.2545854，236°](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDun_j3Kw&heading=236&pitch=1&fov=19) 和 [2018 年 3 月正面](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26686758%2C-123.25453947&heading=243&pitch=-8&fov=96) 的[既有判读](StreetStudies_MainMall.md)显示宽前院、斜列车架和连续铺面。入口两侧的斜石基与地面坡道需要区分。[UBC 图书馆说明](https://wiki.prod.apps.ctlt.ubc.ca/Library%3AHelp_for_People_with_Disabilities/Koerner) 指出中央前院通正门，侧边低路含楼梯。
- 路线 6263 从 (−79.53, −16.92) 到 (−115.13, −17.47)，地表 89.45 → 88.79 m，端点平均向西下降约 1.85%。路线 2234 再接门点 478 (−119.47, −17.50)。[门厅脚本](../../Scripts/WestStudies_KoernerEntry.py) 取实际外框附近地面加 22 mm，外框约在 x = −117.84。门点向室内约 1.63 m，不能用门点位置下方的地下层或屋面算前院落差。
- 建议保留中央缓坡。若沿面出现陡折，先隔离门厅底板与地形交线和侧翼花池高差。[校准记录](WestStudies_KoernerEntry.md) 显示单一全景方位横向残差约 4.4 m，不据此平移门或改坡。

### Library Garden 下沉花园

- [2021 年 8 月，49.2671967, −123.2538071](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJX-3wE&heading=32&pitch=5&fov=70) 的[花园记录](LibraryClose_StreetView.md)可辨弧形石阶、混凝土平台和水池踏石，航向不可靠。[UBC 2017 年 8 月施工报道](https://planning.ubc.ca/news/ubc-pioneers-eco-friendly-landscape-initiative) 和 [UBC 场地材料图](https://planning.ubc.ca/sites/default/files/2020-02/DP-PFS%20Response%20to%20DG%20markup.pdf#page=1) 确认成组阶梯与独立园路。
- [花园地形脚本](../../Scripts/Garden_GIS.py) 明确设置多级平台。在 y = −17 的东西剖面上，x = −70、−56、−44、−34 的地表分别约 89.45、84.52、80.43、80.54 m。第三点在水域。x = −66 → −62 的 4 m 内下降约 4.42 m，其中包含种植坡和独立台地构件。把整段改成缓坡将埋掉低池或破坏看台。
- 实际标作梯段的路线 6547 从 (−7.77, −12.71) 至 (−35.63, −17.13)，两端地表约 86.69 → 80.54 m。导出中可见四组独立 `Flight 01–04 | Cut stone`，应逐段检查梯脚、阶顶、转折平台及扶手外侧接地。勿将陡峭草坡当步道修整，勿沿直线跨池连接两端。
- TR098-100 的路线 5352 从 (−55.41, 16.99) 接向 (−65.29, 13.56)，未标阶梯。地形从 84.91 升至 87.85 m，10.46 m 内抬高 2.94 m，约 28%。门 880 位于 49.26718088, −123.25453544，附近需要区分绿化屋盖、低位门和真实通道。路线 3805、3804 和 5884 已标楼梯，不宜按普通坡道统一处理。TR099-100 的门 881 是 VBL10138，TR099-099 的 882 是 VSBL10175，都不是 IRSC 正门。
- [IRSC 分层依据](../IRSC.md) 与 [UBC DP16001](https://planning.ubc.ca/sites/default/files/2020-02/DP16001%20Full%20Submission_0.pdf) 约束下层 80.60 m、上层 84.50 m。北梯从 x = −31 到 −16.3 共七段各四级。TR100-100 主门 717 (−9.55, −26.35) 地面约 84.93 m，x = −11.12 同轴的平台顶为 84.50 m。1.57 m 间的 0.43 m 差值应先确认门洞收进量、墙脚覆盖与平台实长，不宜直接接斜面。

### Irving K. Barber 学习中心

- [2019 年 7 月西立面](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.267343%2C-123.2532414&heading=61&pitch=-4&fov=90) 及[同月侧视，49.2672598, −123.2531977](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_enrGA&heading=41&pitch=3&fov=31) 的[近景记录](StreetStudies_BarberApproach.md)显示九级扇形阶梯、双中扶手和交错灯位。标成 Koerner 却拍到 IKB 拱门的 2019 年错位全景不用于定位。
- [原始西阶](../../Scripts/Real_Barber.py) 从 86.40 m 起九级至 88.00 m，级高约 0.178 m，踏深 0.50 m。路线 6841 在 y ≈ −17.16 的两端地形均约 86.40 m，实际阶面由建筑网格承担。门点 696 在 (38.58, −17.16)。保留独立阶梯和平台，重点核对首级与广场薄铺面衔接。
- [2026 年 8 月东门，49.2678285, −123.2521664](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIABIhADYx_muUaIzr32SEDgf51p&heading=214&pitch=4&fov=32) 记录为三对门及金属踢板，页面另标 9 月。[UBC 图书馆](https://wiki.prod.apps.ctlt.ubc.ca/Library%3AHelp_for_People_with_Disabilities/IKBLC) 指向 East Mall 正门。东侧门点 435 (97.96, −17.30) 与西侧广场分开核查，不能把西阶 1.60 m 抬升复制到东门。
- 现版本还应对照 [BarberWrap](StreetStudies_BarberWrap.md)，替换后的双侧回折踏步延伸到 x = 34.893。东门外沿 y = −17.30，x 从 112 至 100 的铺面实取 84.58 → 84.95 m，约 3.1%。南面另有[2019 年 7 月影像，49.2668616, −123.2525104](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3dLTTQ&heading=341&pitch=2&fov=72) 可见八级楼梯和抬高平台。[南侧研究](NorthArts_BarberService.md)把门 889 的楼梯与低位门 890 分开。TR102-100 在 (86.08, −71.36) 指向门 260，邻近高差 4.525 m，应先判明 260 与 890 的层位再谈挖填。

## Main Mall 中段

### Chemistry D、Sauder 与 Piper

- [2022 年 6 月 Chemistry 正面，49.2657625, −123.253469](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh4-DmwE&heading=54&pitch=7&fov=19) 的[窗口记录](MallClose_StreetView.md)可辨实心低侧墙和浅阶，无法据此数准级数。[UBC 2026 年活动说明](https://inspired.ubc.ca/kidstakeoverubc/) 提到 D 翼入口可能给推车造成困难。路线 6847 也标有楼梯。
- 门点 523 (−41.83, −161.48) 位于楼体内侧，TR100-097 门周起伏 1.492 m。[入口脚本](../../Scripts/Mall_Chem.py) 从 (−47.00, −161.479) 地面约 90.208 m 加 11 mm 起步，五级各 156 mm，台面 90.999 m。入口台阶与门点下裸地 89.635 m 比较会夸大实际爬升。保留原台面，复核倾斜碰撞体与首级前后约 0.319 m 的平面偏移。TR101-098、TR101-099 和 TR102-097 分别是侧后门 895、254、515，不能套用 D 翼标高。[2021 年 8 月庭院](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJWezQE&heading=70&pitch=9) 和[2022 年 6 月 Volkoff Lane](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh6_y2gE&heading=324&pitch=10)显示低窗、隔栏等分层线索，尚不能定位下沉边界。
- [2019 年 7 月 Sauder 南廊，49.2651118, −123.2534386](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavZuFRQ&heading=191&pitch=3&fov=62) 记有四级浅阶和双侧扶手。[2022 年 6 月东面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh4eBDA&heading=242&pitch=6&fov=77) 另见绿篱后梯段。TR100-095 的路线 6833 在 x ≈ −134.1、y = −249.67 → −260.11，10.44 m 上升约 1.82 m，未标阶梯。先查照片中的四级是否落在同一轴上，勿把整个 1.82 m 压进四级。
- Piper 池中心 (−78.92, −280.19)。[2026 年 7 月环池全景](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIABIhAXy7XrDVCrCBu59ZEKUxdT&heading=35&pitch=-9&fov=88) 的定位落在池内，画面来自东缘。[Scarfe 南向观察](https://www.google.com/maps/@?api=1&map_action=pano&pano=9mzeCApKVU2rDIe_CNLOHA&heading=152&pitch=-4&fov=84) 见短阶、双栏杆和挡土花池，日期未确认。[模型](../../Scripts/StreetStudies_Piper.py) 在路线 4173、x = −111.08、y = −300.54 起做六级各深 0.742 m，按地形横断面取高。保留阶梯，另查双边与种植墙接缝。

### Biological Sciences

- [2022 年 6 月北面，49.2647488, −123.2522206](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOx-iPrwE&heading=133&pitch=11&fov=81) 记录通道两边有台阶和栏杆，中部开敞。[同月 17 日西面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh4uPmwE&heading=62&pitch=7&fov=75) 看到玻璃连桥。2019 年施工画面不作完成标高依据。
- [现有西、北门](../../Scripts/Mall_Biology.py) 各五级、四级，级高 0.157 m，门背板与[后建楼壳](ScienceStudies_BiologyCourt.md)均封闭。西侧梯脚 (−49.65, −319.73) 地面 92.29 m，推算平台 93.09 m。北侧梯脚约 (−36.3, −308.53) 地面 92.31 m，推算平台 92.95 m。两侧入口独立取地，落差约 0.14 m。GIS 主门 349 在 (−29.02, −319.73)，与西侧外口不重合。恢复中部穿行时先建立穿廊实体边界、两侧阶梯和连续平台。
- **优先复核坡道 547 西端回折。** 从 (−49.66, −326.43) 到 (−49.68, −328.05) 的 1.62 m，铺面 91.710 → 91.238 m，相当于 29.1%。沿 x = −49.68 再分成六段，标高依次约 91.71、91.63、91.54、91.47、91.39、91.31、91.24 m。整段持续下落，应查转折平台是否被地形吸入。路线 550 的 (−36.67, −316.53) 至 (−31.91, −316.83) 同样下降约 0.58 m，部分位于闭合体量内。两条线均为 Ramp、STAIRS=N，需核对[校方改造项目图](https://planning.ubc.ca/biological-sciences-building-ubc-undergraduate-life-sciences)再确定平台高程。
- **南翼 TR103-093**。路线 6303 沿 (−38.77, −431.77) 至 (−31.53, −431.76) 下降约 0.47 m，折向 (−31.58, −429.47) 的 2.29 m 又从 92.59 降到 91.55 m，局部约 45.6%。整条路线平均值会掩盖这处陡折。[2024 年 8 月影像](https://www.google.com/maps/@?api=1&map_action=pano&pano=U0zSaicaamGcutyeNqJcMg&heading=334&pitch=14) 支持粉色工坊有钢梯，现有工坊梯包围范围 x = 42.09–44.34，y = −407.55 至 −401.46，与 6303 不相邻。优先查这段铺装与墙脚、门 566 及旧台基的纵剖面。

### Beaty、ESB 与 Earth and Ocean Sciences

- [2022 年 6 月，49.2633819, −123.2514335，向东看 Beaty](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDL0uWqqQE&heading=62&pitch=4&fov=59) 记录草坪侧矮墙与玻璃长廊。[向西看 ESB](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDL0uWqqQE&heading=242&pitch=6&fov=64) 可辨木柱分隔的双门组。入口照片并不支持根据园区整体高差增设长梯。
- 北门 490 (−37.81, −469.79) 前，沿 x = −37.81 从 y = −461.79 到 −469.46，地形 93.06 → 93.07 m。导出 `BETY | Apron · sloping slabs` 门前约 93.085 m，[门槛基准](../../Scripts/Mall_Beaty.py) 93.106 m，差约 21 mm。保留外部薄铺面，勿把[绿屋顶](https://biodiversity.ubc.ca/about-us/greenroof-courtyard) 或内部参观坡道的高差移到玻璃入口。TR105-092 的 2.783 m 属于 (29.79, −528.68) 的南侧门 226，需另一条剖面。
- ESB 门点 491 (−110.28, −465.05)。沿 y = −465.05，从 x = −90 至 −110 每 2 m 抽样，地面在 93.66–93.80 m 间。[东廊脚本](../../Scripts/Mall_Earth.py) 将地面接触交给现有地形。[近景记录](EastEngineering_EarthEntry.md)中的按钮柱和立柱脚应随局部横坡定位。不要按西南低院拉低整廊。
- [2022 年 7 月西廊](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICuvse0ZQ&heading=55&pitch=21&fov=74) 与[南端](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu1srzcA&heading=357&pitch=15&fov=78) 提供石墙、木雨篷和门洞位置，未量出挡墙高度。TR101-091 在 (−157.57, −471.23) 地形约 89.74 m，TR102-091 在 (−154.98, −482.24) 的 6 m 窗口起伏约 3.99 m。[ESB 回廊](ScienceStudies_EarthLane.md)明确保留下沉院，[EOS](ScienceStudies_Ocean.md) 的 5657、5438 是台阶，6690、6692 是另一条通路。优先检查低院侧边挡墙、楼梯落地和转角，避免整片抬到东门 93.71 m。

## 工程区

| 地点与证据 | 与模型的对照及建议 |
|---|---|
| Frank Forward 北面 [2019 年 7 月 F19，49.2619577, −123.2520679](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu9MagRA&heading=150.5&pitch=12.88&fov=84) | 坡边有连续车架，未能数清全部梯级。路线 866 从 (−170.15, −586.05) 至 (−170.18, −607.34) 下降约 1.93 m，接标有台阶的 6894。[脚本](../../Scripts/Mall_Forward.py) 在 y = −607.35 起做八级各 155 mm，上平台 92.69 m。短接坡的北端 (−170.253, −606.456) 设计面为 91.417 m，而实际地面约 91.539 m，[铺装](../../Scripts/EastEngineering_Entries.py) 约 91.554 m。南端设计 91.45 m，地形约 91.37 m。应先调这 0.894 m 接坡与首级，避免北端埋入、南端露边。 |
| Forward 东面折返坡道 5900，TR103-088 | 表内 9.43 m 抽段起伏 2.056 m，约 21.81%。在 x = −145.58，y 从 −627.54 经 −625.50 至 −615.29，地表约 93.02 → 92.58 → 94.49 m，局部反坡。门 376 另在 (−149.81, −615.54)，[门槛](../../Scripts/Mall_Forward.py)取 94.302 m。查两条平行坡板、外端平台和挡墙是否被连续地形合并。F19 看不到完整东坡，现有证据不足以重定其真实坡比。 |
| EDC [2019 年 7 月 F08，49.2622161, −123.2480034](https://www.google.com/maps/@?api=1&map_action=pano&pano=bv3zK1bXWrOreJEFT_gucg&heading=333.71&pitch=14.64&fov=84) | 南面可见玻璃下的门组和水平木百叶。沿 y = −688.44，x 从 112 到 102，东侧门前铺面约 96.10–96.13 m。[西梯](EastEngineering_Design.md) 的高平台为 101.643 和 105.318 m，不应将该多层楼梯投到入口地形。ESC 正门 479 (9.87, −672.44) 附近地面 94.113 m，[独立外梯](../../Scripts/Mall_Student.py) 按 94.119 m 起步，23 级至 97.891 m。 |
| CEME [2018 年 10 月北面](https://www.google.com/maps/@?api=1&map_action=pano&pano=8sk0Mp8t16OWnm81CEH6Ww&heading=152&pitch=12&fov=84) 及 [2024 年 8 月 East Mall](https://www.google.com/maps/@?api=1&map_action=pano&pano=82zUjPPhfOmygMyZdAoU_Q&heading=240&pitch=8&fov=84) | [既有判读](EastEngineering_Civil.md)显示北面两级浅阶和矮栏杆，东面有下凹红门和低工坊。TR106-090 在 (32.28, −607.66)，门 1194 周边起伏 1.743 m。不可直接分成两级，应先匹配门号和低工坊一侧的标高。 |
| MacMillan [2019 年 7 月北面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDL0uWq0QE&heading=108&pitch=13&fov=75) 与 [2022 年 7 月南面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICujMnr8wE&heading=333&pitch=9&fov=84) | [记录](WestStudies_MacMillan.md)明确北侧卸货台与短阶，南侧为双门。TR104-086 门 618 位于 (−159.25, −732.51)，路线 6028 含阶梯，从 x = −128.34 至 −154.52 地表抬升约 1.86 m。保留独立庭院阶梯，勿将北侧装卸标高沿建筑整体延伸。 |

## 四处原始街景请求与仍需补看的部位

下列链接按[地形表方法](TerrainRelief.md)从邻近路径朝目标请求视角。四处实际落点和日期见上方直接观察表，均有偏移。若有更接近目标的侧面影像，可按下表复核尚未看清的部位。

| 目标与建议站位 | 需要分辨的构造 |
|---|---|
| [TR103-093，49.26372175, −123.25143906](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26372175%2C-123.25143906&heading=32.4&pitch=-8&fov=84) | Biology 先朝 32.4° 找南门，再向东找路线 6303 末端。需看清折弯处是否有独立梯段、落客台或低位门。 |
| [TR103-088，49.26186385, −123.25136644](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26186385%2C-123.25136644&heading=226.2&pitch=-8&fov=84) | Forward 先确认门 132 与侧门 376，再看 5900 两条坡道之间的挡墙与回折平台。 |
| [TR098-100，49.26717223, −123.25437358](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26717223%2C-123.25437358&heading=274.7&pitch=-8&fov=84) | 沿花园北端向西，确认 5352 末端是在上层花坛边、屋盖下还是台阶上。 |
| [TR100-100，49.26720224, −123.25365606](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26720224%2C-123.25365606&heading=160.3&pitch=-8&fov=84) | 对照 717 门、外柱脚及 84.50 m 的平台外边，区分台阶旁斜坡和真实行走面。 |

## 处理次序和边界

1. 在 Blender 先以建筑向外、沿路和横坡三个方向切剖面，分别显示裸地、实际可见踏面、台基和碰撞替代面。优先量 Biology 6303 的最后转角、547 的西端回折、Forward 的两条坡板间隔和花园 5352 的门层位。
2. 区分架空板、挡土墙、台阶和真正连续的路面。只对有证据的局部重建坡板、平台或挖方，保留雨水池边、种植台地和建筑门轴。缺完整街景的折返段先补侧视或查竣工剖面。
3. 后续变更按 **Blender → Godot → Unreal Engine** 传递。先由 Blender 生成相同边界的视觉和碰撞几何，再在 Godot 检查双向步行接缝、楼梯与遮挡，最后重新生成 UE 对应网格和地形。避免在引擎端单独抬建筑或铺一张全区坡面。

本文仅记录证据和建议。没有改场景、地形、材质或碰撞，也没有在引擎内验证通行。

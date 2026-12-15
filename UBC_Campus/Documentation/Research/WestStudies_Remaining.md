# West Mall 西侧室外遗留事项与测量依据

资料截止 2026 年 12 月 13 日。记录描述脚本采用的几何与仍需目视、步行核对的部位。未在本轮执行 Blender、Godot、预览或通行测试。新代码、施工期方案和实景照片分开记载。坐标为 Garden 米制平面，Z 为绝对标高。入口、步道数字分别是 [UBC 门点](../../References/Buildings/ubcv_building_entraces.geojson) 与 [路线](../../References/GIS/ubcv_routes.geojson) 记录行号。

## 首要位置 · Douglas T. Kenny 北廊

[原建筑 v041](WestStudies_Kenny.md) 与 [v065 补充](WestStudies_Promenades.md) 位于 SEC_004_011，建筑 VBL10131。原 GIS 北段包括连廊投影。2024 年 4 月的 [建筑记录](../../References/Buildings/ubcv_buildings.geojson) 未区分此处两个通行层，2 米 HRDEM 将上层与桥下地面混在一起。原地表在 (−230.76, −347) 约 88.21 米，(−227.30, −347) 约 89.11 米，旧廊板下缘约 90.53 米，东缘在局部仅余约 1.42 米。这是改动前的资料差异。

- [UBC DP25042 实测图，第 1 张](https://planning.ubc.ca/sites/default/files/2026-01/8613LD%2001%20TOPO%202025%2008%2011%20signed.pdf#page=1)，Aplin & Martin，现场测量日期 2025 年 7 月 17 日，PDF 签署版日期 8 月 11 日。图上垂直基准是 East Mall 的 UBC W–W 标石，标注测地高程 93.631 米。地面水平距离转平面网格距离的系数为 0.9995923。未查得可直接套用的坐标控制表、图中水平 EPSG 或与项目数字高程基准间的独立高程偏差。以下采用原图标高，不加全局偏移。
- [项目建筑图](https://planning.ubc.ca/sites/default/files/2026-01/25.12.19%20-%20UBCKTSU%20-%20Architectural%20-%20Issued%20for%20DP%20SIGNED.pdf#page=3) A100 在北廊指明二层入口。A200、A201、A300 区分下层有掩蔽的入口与上层接入。图中二层及首层标高分别为 90.80 和 86.50 米。改造后的施工门、围挡和临时动线不用于永久外观。[UBC 心理研究中心交通说明](https://kidlab.psych.ubc.ca/contact-us/transit-directions/) 另确认 West Mall 侧有低位坡道。[2016 年 6 月西面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDEoZTlyQE&heading=67&pitch=17&fov=84) 仅作砖面与红色扶手材质参考。

### 由图纸配准到 Garden

[Geo.py](../../Scripts/Geo.py) 将 WGS84 经纬度投影至 EPSG:32610，先减工程原点 (481536, 5457152)，再减钟楼中心局部向量 (10.440092, 55.548721)。若 E、N 为完整 UTM 坐标，e = E − 481546.440092，n = N − 5457207.548721，则 x = e cos28° + n sin28°，y = −e sin28° + n cos28°。

测量图是横放 44 英寸整张图纸，比例 1:150。为便于重定位，以下用整张第 1 页宽 7000 单位的平面，原点在图纸左上，u 向右、v 向下。取桥北缘两端 (2374.70, 1562.01)、(2757.84, 1356.52)。将中点、边线方向对准 KENN 临 Spruce House 的两个 GIS 角点 (−235.428, −346.814)、(−225.810, −346.823)。保留测量比例，未拉伸原图。

```
s = 44 × 25.4 × 0.150 × 0.9995923 / 7000 = 0.023938807596 m
du = u − 2566.27
dv = 1459.265 − v
x = −230.6190 + s × (0.88081085 du + 0.47346832 dv)
y = −346.8185 + s × (0.88081085 dv − 0.47346832 du)
```

此角度约 28.260°，包括图纸相对于 GIS 的旋转。测量边长约 10.408 米，GIS 边长约 9.618 米，每端横向相差约 0.395 米。下层建筑西边轮廓经配准约 x=−232.45 至 −232.48，对照 [硬地 692](../../References/GIS/ubcv_landscape_hard.geojson) x≈−232.36，相差约 0.09 至 0.12 米。西侧 [种植地 11458](../../References/GIS/ubcv_landscape_soft.geojson) 的北部矩形四角相差约 0.56 至 0.66 米。南部墙线的不同投影可相差约 1 米。表中平面位置是图上估算，标高按图面数字摘录，不能由 XY 的小数位推断测量精度。

| 图上部位 | Garden XY 约值 | 测量标高 m | 对应关系 |
|---|---|---:|---|
| 北沿西端、东端 | (−235.82, −346.81)、(−225.42, −346.82) | 90.78、90.75 | 临 Ponderosa，上层转折 |
| 上部混凝土带南边 | (−235.84, −348.37) 至 (−225.42, −348.35) | 90.82、90.82 | 北边约 y=−347.56，邻点 90.83、90.81 |
| 西侧低位排水井盖 | (−234.96, −350.89) | 86.46 | 桥下地坪参考 |
| 西侧低位地坪 | (−235.86, −353.72) | 86.43 | 接较低的庭院 |
| 东侧低位地坪、折返 | (−224.82, −354.17)、(−225.22, −354.31) | 86.52、86.53 | 伸出 GIS 桥面投影 |
| 东北排水点、低位草地排口 | (−225.72, −347.65)、(−224.41, −348.60) | 86.56、86.45 | 不与临近上层混用 |
| 东侧绿地 | (−222.82, −351.46) | 86.68 | 东侧地形衔接参考 |
| 下部横向混凝土带 | x≈−232.70 至 −225.18，y≈−351.85 至 −351.03 | 86.74 | 高出周围约 0.22 至 0.3 米，具体功能不详，未抬升整块地坪 |
| 西北短阶 | x≈−239.3 至 −236.3，y≈−352.1 至 −353.95 | 85.54 → 86.44 | 向南升，约 0.90 米 |
| 西侧中段短阶 | x≈−246.8 至 −246.17，y≈−355.48 至 −359.44 | 85.61/85.62 → 86.11/86.12 | 向东升，约 0.50 米 |
| 西侧坡道边缘 | (−254.14, −363.00) 至 (−244.68, −362.79) | 85.40 → 86.13 | 约 9.46 米，端点推算平均坡度约 7.7%，实际分段未测 |

### 本次采用的标高和观察位置

[集成脚本](../../Scripts/Kenny_Grade.py) 在 [门廊组件](../../Scripts/WestStudies_KennyPortals.py) 建模前处理地面。以 clamp 表示限制到 0 至 1。核心低位地面采用 86.43 + 0.09 × clamp((x + 235.42) / 10.2) + 0.026 × clamp((y + 353.21) / 5.66)，向东超过 −225.80 另平滑增加最多 0.134 米。西、东、南边缘分别在 x=−241、x=−218、y=−369 过渡回原始高程。北缘从 y=−346.88 至 −346.76 连接上层，上层中心 z=90.80 至 y=−342，向北过渡至 y=−336。此处 12 厘米的转折贴挡墙，不作为人行坡道。

1. `KennyDeck` 面向高位门。由 PCE 的 6723 接入 6722，主轴 x≈−230.76。新门槛面在 y≈−365.78，v041 旧板面 90.8525 米。板北端补段从 y=−347.247 到 −346.681，标高从 90.8525 过渡至 90.809。需观察接缝、旧廊板栏杆与既有 [AudainMall](WestStudies_Audain.md) 6724 斜向铺地有无露缝或覆盖。
2. `KennyGate` 从西侧沿 6729 到 6731、6732。北部台阶、坡道边墙和扶手位置仍需复核。下层主回转在 x≈−234 至 −233，东侧补围合体，旧门面在围合体内被遮挡。靠 1271 旧门廊的柱、走道和桥下三角网的交界尤其需要观察。两组西侧短阶的数量、实际落点及无障碍连贯性尚无结论。

A100 西侧照片 4、5 可见红褐色落地玻璃框、上方浅色檐底、圆形嵌灯、圆柱和混凝土墙门。图上西侧主入口在首层，轴线接近 1271 (−236.01, −356.95)，北面才是二层入口。照片 6 给出从西侧绿带向桥头看的墙体关系。v065 已按照片补侧窗、圆柱、嵌灯及桥侧标牌。v041 门槛仍按老地形制作，门点原始高程约 86.73 米，底部补踢板及混凝土封边，实际门槛与重建场地的高差待核。两条通行线及其楼层应分开观察。

## 步行界面与缺少近照的部位

| 原始记录和视点 | 实景锚点与时相 | 建议观察的差异 |
|---|---|---|
| [X̱wi7x̱wa Library](WestStudies_Xwi7xwa.md) · XwiLanding、XwiRamp | [图书馆到达说明和两张实景照片](https://xwi7xwa.library.ubc.ca/about/get-directions/)，[2021 年 8 月廊下](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJXdwAE&heading=40.63&pitch=9.59&fov=84) | 门点 100 为 (−284.31, −78.44)，2 米栅格约 82.35 米，低层估算 78.172 米。入口在廊下而非屋顶板面。优先看 6771 中平台、环廊与 6087 的接合。弧度、两段各 13 级均为推定。另见 [2026 年 5 月临时绕行图](https://xwi7xwa.library.ubc.ca/2026/05/06/wayfinding-for-x%CC%B1wi7x%CC%B1wa/)，临时路障未建。|
| [Swing Space](WestStudies_Swing.md)、[West Parkade](WestStudies_Parkade.md) · SwingSouth、ParkadeWestLink | [UBC Facilities 2025 年 5 月施工图与通道说明](https://facilities.ubc.ca/2025/05/21/pedestrian-pathway-south-of-west-parkade-closed-june-2-until-the-end-of-july-for-construction/) 明列南缘三个出入口对应不同楼层 | 按西南 545、正南 208、东南 579 分别对应一、二、四层，HRDEM 在门点约 80.41、81.93、84.62 米。重点观察 5754、5753、6079 与楼板错层。SWNG 与 PARW 局部相隔约 0.195 米。靠 (−300, −454.84) 的旧地形局部约 39% 坡度，南端外梯落点与转角高差仍不确定。|
| [CIRS](WestStudies_CIRS.md) · CIRSPassage、CIRSGarden | [建筑师剖面与实景](https://livinglabs.ubc.ca/sites/default/files/2022-08/CIRS%20Overview%20Perkins%20and%20Will%20Architects.pdf)、[景观设计照片](https://www.pwlpartnership.com/projects/centre-interactive-research-sustainability-cirs) 补足树冠遮挡。西面依据 2022 年 7 月，南北两面主要是 2018 年 | 重点看 122 檐下通道、东端 132 和 250。模型相对 121 和 122 门点平面偏差约 0.82、0.48 米。藤架季节变化、东面弯墙与屋顶层差未取得新测量。|
| [Stores Road](WestStudies_Stores.md) · HorticultureRamp、HorticultureBeds | 2018 年 9 月北侧与东侧，2020 年 STRX 正面。越过树冠的屋脊仅能以地表模型为辅助 | 186 处白色护栏终点、187 附近加宽的铺面以及 1025 和 1027 上坡转弯。三个门点 767、186、187 的原地面分别约 85.62、85.61、85.99 米。|
| [Ponderosa Annex](WestStudies_PonderosaEast.md) · PonderosaStairs、PonderosaLane | [2021 年 8 月 B、C 楼间](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJXNgwE&heading=74&pitch=1&fov=84) 和 [UBC 校友会历史照片](https://legacies.alumni.ubc.ca/the-ubc-writing-centre-1992-2015/) | 417 折返和 6823、6824 转台靠旧门廊。两组影像的灰蓝横挂板与竖向挂板并不一致。西侧坡下基础、A/E 两楼窗格可信度低于 B/C。|
| [GEOG](WestStudies_Geography.md) · GeographySteps、GeographyWalk | 2018 年西面，2019 年东面，2024 年南端。另有 [RJC 修缮照片](https://www.rjc.ca/project-details/university-of-british-columbia-geography-building-rehabilitation.html) | 门点 590、748 的地面分别约 83.35、83.54 米。留意两个主门踏步和新铺面，后院两侧外梯上下层重合点未直接测高。|
| [CHOI](WestStudies_Choi.md) · ChoiTerrace | [UBC 2023 年修缮报道](https://sppga.ubc.ca/news/a-brush-with-history-restoring-the-artistic-landmarks-of-the-c-k-choi-building/) 和 [TCLF 花园资料](https://www.tclf.org/ck-choi-building) 确认石园在东南角，含五石与钟 | 1281 铺面和 12236 草坪交界处的钟、石块按照片布置。字形、距离和顺序是估算，北面滤沟深度及种植组合待近照。|
| [INTL](WestStudies_International.md) 与 [LIU](WestStudies_Liu.md) · LiuPassage | [2022 年摄影组](https://www.builtraincity.com/buildings/2022/10/10/ubc-international-house)，[2023 年 5 月窄巷](https://www.google.com/maps/@?api=1&map_action=pano&pano=jORKwXExeXqjiO_elAZYjg&heading=114.12&pitch=8&fov=84) | 两面墙名义宽度约 3.85 米，门点 454、1164 分别约 77.19、77.29 米。留意 2439 转入巷道后的排水箅、灯具、竹丛和门前净宽。|

## 新旧工地和照片冲突

- [Lower Mall](WestStudies_LowerFour.md) 的 [UBC 住宿处进度表](https://vancouver.housing.ubc.ca/residences-rooms/projects/lower-mall-precinct/) 将 4 至 6 号楼列为 2028 年开放，1 至 3 号楼为下一阶段。2025 年夏季[方案图片](https://shcs.ubc.ca/september-updates-new-renderings-lmp/) 是早期设计。[LMP2](WestStudies_LowerTower.md) 仍有旧路 1926 穿越新楼的资料冲突。原路中心在 (−399.77, −374.31) 至 (−384.71, −382.18) 之间，不能据此开穿模型。塔楼、裙房和设计道路按工程方案显示。
- [消防厅 LMPF](WestStudies_FireHall.md) 的搬迁已获独立日期确认。[UBC News 2026 年 11 月 9 日](https://news.ubc.ca/2026/11/one-hundred-years-old-and-still-turning-heads/) 及 [Alpha Lam 的现场照片](https://news.ubc.ca/wp-content/uploads/2026/11/img_0589-1024x768.jpg) 可辨暗红粗抹灰、米白压顶、塔上斜撑、墙灯、旧门牌与临时木撑。2024 年照片记录首次临时迁移。新门点 610 为 (−484.86, −334.94)，原始地面约 79.99 米。照片摄于搬运途中，不能证明新址的外墙折门、屋顶修复和地坪已竣工。模型继续标记为规划外观。
- [SBUS](WestStudies_Sauder.md) 采用 2023 年许可图与较新的 GIS 外廓。校方 [2026 年 9 月 23 日封顶活动照片](https://www.flickr.com/photos/198149762@N03/55590311689) 只能证明该阶段，[Sauder 项目页](https://www.sauder.ubc.ca/about-ubc-sauder/our-locations/vancouver-campus/powerhouse) 仍以 2027 年启用为目标。西面门点 933、东面 931 和 932 处地面约 85.27、88.45、88.55 米。分别确认东西地面联系、与 Angus 的连桥和南翼挑檐。
- [ORCC](WestStudies_Childcare.md) 的 GIS 记录最后编辑于 2025 年 9 月 8 日，标记 UnderConstruction。[校方项目时间表](https://planning.ubc.ca/OrchardChildCare) 对开工仍有拨款条件。[2024 年修订许可](https://planning.ubc.ca/sites/default/files/2025-01/DP24010%20-%20Revised%20Issuance%20Letter_Nov%202024_v1.pdf#page=1) 为设计文件。门点 43 为 (−262.49, −721.77)，原地面 86.31 米。未见可定位至这一门点的竣工照片，不能套用 Orchard Commons 的既有托育设施写真。
- [SOWK](WestStudies_JackBell.md) 采用改建后时间片。[2026 年 4 月校方照片](https://facilities.ubc.ca/2026/04/17/check-out-the-renewed-jack-bell-building/) 与 [施工方图集](https://www.heatherbrae.com/projects/jack-bell-research-centre) 优先于早年 West Mall 街景。原入口 386、387、388、843、844 的时相未必与改造后门厅一致。

- [WMAX](WestStudies_Annex.md) 的东廊主要取自 2019 年 7 月街景。[St. John’s College 2026 年 9 月公开活动](https://stjohns.ubc.ca/sjc-welcome-back-waffles-around-the-world/) 确认 1933 West Mall 的新使用者，[学院主页](https://stjohns.ubc.ca/) 说明 Lower Mall 工程期间的搬迁安排。现阶段宜保留楼名及旧木廊构造，门牌、临时导向和栏杆色彩待近照。

所有地表抽样均用于资料定位，未替代游戏中的碰撞检查。全景链接可能重定向至邻近点。图纸、影像仅作形体和时相参考，未打包进场景。

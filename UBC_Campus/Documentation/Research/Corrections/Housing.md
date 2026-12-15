# 住宅屋檐与共墙收口

## 依据和限制

[UBC 档案馆的 Acadia Family Housing II](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/acadiafamilyhouseii/) 将 Melfa Lane 和 Yalta Place 列在同一住宅项目中，注明木构、沥青瓦坡屋顶、砖与抹灰外墙。[UBC Housing 的 Acadia Park 介绍及照片](https://vancouver.housing.ubc.ca/residence/acadia-park/)和[户型图目录](https://vancouver.housing.ubc.ca/acadia-park-sample-floor-plans/)用于核对住宅类型和分户。户型图无法确定各翼实际屋脊的接法。[Melfa 与 Fairview 交接处](https://www.google.com/maps/@?api=1&map_action=pano&pano=bctlwMFYY9KLtjYpZheucA&heading=273&pitch=8&fov=84)、[Tennis 侧院](https://www.google.com/maps/@?api=1&map_action=pano&pano=VyIBmaDi8uxIKEIJ-jeIFA&heading=154&pitch=10&fov=84)和[Yalta 西侧](https://www.google.com/maps/@?api=1&map_action=pano&pano=7kvYeBAGvbl_4fBlvb4mTQ&heading=151&pitch=8&fov=84)为已有街景记录的复核入口。门廊与小山墙的背景见 [Melfa 研究记录](../ThunderbirdHomes_Melfa.md) 和 [Tennis 研究记录](../ThunderbirdHomes_Tennis.md)。

Clement’s Green 参照[承建方的项目记录](https://bc.vanmarconstructors.com/projects/clements-green/)、[街角与公园侧相册](https://livinginubc.com/clements-green.html)和[入口照片](https://www.rew.ca/buildings/8108/clements-green-vancouver-bc)。保留四层外墙、转角凸窗上方的独立顶盖及入口雨篷。原两翼的高度依据见 [Clement’s Green 记录](../ThunderbirdHomes_Logan.md)。

以上照片、平面图和街景仅用于核对建筑类型和外观，不从图像量取尺寸。平面位置来自项目内 [UBC 建筑轮廓](../../../References/Buildings/ubcv_buildings.geojson) 派生的 Phase1 墙线。各翼檐口和最高点沿用已建模型。实际落水方向、谷线位置、封檐板厚度和挑檐宽度仍是建模估计。

## 修改了什么

原始矩形屋盖把若干退台和凹角封在同一块水平底板内。按已有 v071 的上表面投影，APR1 与 APR3 在 Fairview 附近重叠约 59.3 平方米，与 APR6 的交界重叠约 74.1 平方米。两处的登记墙线都沿共墙相接。另见斜视比对和原屋檐偏离样点。

| 街坊 | 登记号 | 修改范围 |
|---|---|---|
| APR1 Melfa | VBL10258 | 12 个屋盖及两处共墙交接 |
| APR3 Fairview | VBL10437 | 1 个屋盖、入口山墙和南侧收口 |
| APR5 Tennis | VBL10436 | 5 个屋盖，显露原先跨过的院落凹口 |
| APR6 Yalta | VBL10438 | 7 个屋盖，与 Melfa 一侧对齐 |
| CLEM Clement’s Green | VBL10143 | 将两个相交的矩形坡顶及底板合为连续转角屋盖 |

Acadia 主檐按墙线外放约 0.62 米，Clement’s Green 约 1 米。窄凹口共用檐口，较深处按墙线折返。到达共墙时先为邻翼保留位置。主屋盖坡面与底面采用同一条边界，封檐板连接两者。凸脊加窄压条，内谷保持畅通。在收回的檐口附近移除失去支撑的通气管，其余通气管重新落在坡面上。Clement’s Green 的两个主坡共用较高的原檐口和较高的原屋脊，原转角处不再叠设两块底板。

## 重算与核对

[HousingPlans.py](../../../Scripts/Corrections/HousingPlans.py) 在项目 Python 离线执行。它从 Build/Phase1/buildings.json 还原墙边，使用 Shapely、py_straight_skeleton 0.1.0 和 mapbox_earcut 构造坡面分区及底板三角形。生成的 HousingPlans.json 保存 Garden 平面米坐标和相对于檐口及屋脊的高度比例。Blender 使用 [Housing.py](../../../Scripts/Corrections/Housing.py) 的 apply(scene)，无需这些额外库。

离线校验包括坡面投影面积与外边界的比对、成对边方向、主屋面之间的平面交集，并使用修改前提取的副山墙三角形复算共墙局部投影。原位改动保留各街坊的 Pitched roofs and gables 网格碰撞及 Roof edge and siding trim 非碰撞属性。复查时宜从斜上方和檐下分别看 Fairview 门廊、Yalta 共墙、Tennis 内院及 Clement’s Green 的转角。上述几何检查无法单独证明排水结构或细部外观与竣工现状完全一致。

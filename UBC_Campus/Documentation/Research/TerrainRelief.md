# 温哥华校区高差与街景定位

在本地浏览器打开[交互地图](TerrainReview.html)。可按区域、优先级、道路或建筑搜索，点选标记后打开街景。分区笔记包括[中央](GradeCentral.md)、[西区](GradeWest.md)、[东区](GradeEast.md)、[北区](GradeNorth.md)、[南区](GradeSouth.md)及[海岸](GradeCoast.md)。

[分区定位表](TerrainRelief.csv)收录 **1,246 个 50 米网格**。以每格的主观察目标计，709 个位于 UBC 法定边界内，537 个在边界外的已加载地形上。每个网格提供一条步道或道路上的街景请求，另附一条公共道路备用请求。

**街景链接只给出建议位置和朝向。** 地图可能吸附到邻近车道、不同楼层或较早的照片。逐点核实需要记录实际全景 ID、日期、相机位置和能看到的地物。近路请求有 231 个距目标超过 40 米，主要位于陡岸和林地，树木、建筑和坡顶都可能挡住视线。空白、遮挡和远景均不能证明实景符合模型。

## 分区

| 分区 | 校内 | 边界外 | P1 | P2 | P3 | 合计 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GradeCentral | 75 | 0 | 33 | 30 | 12 | 75 |
| GradeCoast | 0 | 436 | 42 | 144 | 250 | 436 |
| GradeEast | 77 | 11 | 29 | 32 | 27 | 88 |
| GradeNorth | 110 | 4 | 37 | 47 | 30 | 114 |
| GradeSouth | 380 | 86 | 28 | 165 | 273 | 466 |
| GradeWest | 67 | 0 | 27 | 28 | 12 | 67 |
| 合计 | 709 | 537 | 196 | 446 | 604 | 1246 |

各区按主观察目标的花园坐标划分，便于并行查阅。先在边界外的点中，将满足 x < 0 或 y > 420 的点分入 GradeCoast。其余点依次按 y < −1060 或同时满足 x > 500、y < −330 归入 GradeSouth，y ≥ 100 归入 GradeNorth，x < −180 归入 GradeWest，x ≥ 135 归入 GradeEast，其余归入 GradeCentral。分区名称没有地籍含义。

## 每区的高值样例

同格可能有多个目标。表中街景指向该格的主目标，核查次要目标时需按 CSV 中的高低点或路线坐标调整朝向。临近建筑只作定位，距离较大时以坐标为准。

| 分区 | 入口周边最大高差 | 步行线最大坡度信号 | 20 米内最大高差 |
| --- | --- | --- | --- |
| GradeCentral | [TR099-099](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26678295%2C-123.25405225&heading=205.9&pitch=-8&fov=84) IRSC · 4.95 m | [TR100-100](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26720224%2C-123.25365606&heading=160.3&pitch=-8&fov=84) IRSC · 31.51% | [TR099-100](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26692332%2C-123.25416729&heading=272.7&pitch=-8&fov=84) IRSC · 9.04 m |
| GradeCoast | — | [TR099-117](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.27486406%2C-123.25431620&heading=52.7&pitch=-8&fov=84) Northwest Marine Drive · 117.33% | [TR087-103](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26874929%2C-123.26260845&heading=167.6&pitch=-8&fov=84) Northwest Marine Drive · 36.91 m |
| GradeEast | [TR105-102](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26781876%2C-123.25010010&heading=24.8&pitch=-8&fov=84) RCN · 4.93 m | [TR106-103](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26854899%2C-123.24892023&heading=215.4&pitch=-8&fov=84) SRC · 41.61% | [TR103-104](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26897253%2C-123.25183723&heading=65.7&pitch=-8&fov=84) PARN · 6.02 m |
| GradeNorth | [TR095-105](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26954715%2C-123.25691795&heading=133.6&pitch=-8&fov=84) PARR · 5.84 m | [TR095-105](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26954715%2C-123.25691795&heading=133.6&pitch=-8&fov=84) PARR · 37.90% | [TR089-106](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26970272%2C-123.26078166&heading=151.1&pitch=-8&fov=84) MOA · 20.71 m |
| GradeSouth | [TR136-053](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.24573579%2C-123.22866756&heading=53.9&pitch=-8&fov=84) MARF · 4.40 m | [TR107-069](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25305834%2C-123.24843219&heading=233.8&pitch=-8&fov=84) Southwest Marine Drive · 36.62% | [TR137-043](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.24172538%2C-123.22776279&heading=212.4&pitch=-8&fov=84) Southwest Marine Drive · 22.58 m |
| GradeWest | [TR102-086](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26086682%2C-123.25228857&heading=110.9&pitch=-8&fov=84) ORCH · 4.46 m | [TR099-092](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26342273%2C-123.25429484&heading=33.8&pitch=-8&fov=84) KENN · 48.42% | [TR096-093](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26381984%2C-123.25613922&heading=61.6&pitch=-8&fov=84) PCN · 6.46 m |

## 筛选方法

读取 v006 至 v033 的 110 个有效地形分区索引，跳过被 v006 替代的 v005。2 米 DTM 共有 1,802,240 个有效格点中心落在这些分区。UBC 法定多边形覆盖 1,004,300 个格点中心，其中 1,004,300 个已加载且有效。裁去无数据区与未加载分区，不用海平面填补缺失值。

| 标记 | 规则 | 命中网格 |
| --- | --- | ---: |
| relief20 | 每个低点查找水平距离 ≤20 米的最高有效格点，上升 ≥3 米 | 954 |
| relief6 | 同法，距离 ≤6 米，上升 ≥1.5 米 | 1130 |
| route / steps | 标有可步行的室外 UBC GIS 路线，沿单条折线约 10 米内绝对升降与路长之比 ≥12% | 213 |
| entrance | 当前入口点为圆心，6 米半径范围内最高与最低格点相差 ≥1.2 米，至少 24 个有效格点 | 164 |

地形高差以所选高低点的中点归格，每个尺度保留一对高差最大的样本。道路按每段不超过 2 米取样，双线性插值后沿同一条线滑动约 8–12 米，短于 8 米的线不单独计算坡度。步行线按该段路程中点归格。共命中 177 条步行线及 318 个入口。门前的地下坡道、台阶、挡墙、桥面或后期施工都可能导致裸地高差与实际通行面不同。步行标记不能用来判定无障碍条件。高差大于等于 8 米的 20 米样本另标 high-bank，地形信号本身无法判定挡墙材质或天然陡岸。

一格只选一个主观察目标。优先采用高差最大的入口，其次采用坡度最大的步行段，再依次采用 20 米、6 米条件下高差最大的一对格点的中点。主目标不一定与同格其余极值重合。空白数值表示没有达到该项门槛。高低点、坡度与高差均来自地面模型，局部人工台阶、廊桥、建成后的地面调整和引擎实际碰撞另需核对。

1. **P1** 用于入口周边高差 ≥1.8 米、步行线坡度 ≥18%，或 6 米内高差 ≥3 米且主目标距建筑不足 22 米、距建议观察点不足 22 米的网格。边界外仅在同时命中步行线时列为 P1。
2. **P2** 覆盖其余入口和步行线，以及距建议观察点不足 28 米且 20 米内高差 ≥4 米或 6 米内高差 ≥2 米的目标。
3. **P3** 保留其余信号，包含没有近路视角的岸坡。优先级代表查阅顺序，无法据此认定地形出错。

## 定位字段

- `id` 按东、北坐标所在的 50 米网格编号，两项分别加 100。例如 TR099-099 代表局部东、北坐标均在 [−50, 0) 米。原点为 EPSG:32610 的 481536 E、5457152 N。`east_m`、`north_m` 是相对原点的米数。UE 水平坐标 X = north_m × 100，Y = east_m × 100。花园坐标另有 28° 旋转。
- `scope` 由主目标是否落在 UBC 法定边界内决定。`scope20` 和 `scope6` 分别按高低两端判定，两端分居界线两侧时记为 boundary。`area` 取最近的有名道路，`building` 与 `building_m` 取最近建筑轮廓及水平距离。
- `lat`、`lon` 为主目标。另列步行段中心 `route_lat`、`route_lon` 和高低点经纬度。`run20_m`、`run6_m` 是高低点实际水平距离，`hits20`、`hits6` 是归入该格的低点样本数。高程采用 CGVD2013 米。数值位数用于复现，未实测厘米精度。
- `door_id`、`route_id` 是该项极值对应的 UBC GeoJSON 要素下标，从 0 起计。`door_ids`、`route_ids` 列出命中的全部下标。`steps` 只在最陡路线明确标记楼梯时出现。路线未标楼梯仍可能存在台阶。
- `street_view` 从允许步行或公共车辆的非私有、非室内、未标楼梯路线采样，优先选择 22 米内、距目标约 12 米的观察点，兼顾道路类型。无近路时用最近路线。`road_street_view` 仅使用公共车行道路。方位角由 WGS84 大地线计算，正北为 0°，顺时针增加。请求俯角 8°、水平视场 84°，未检查遮挡或影像覆盖。

## 复现与来源

仓库根目录运行 `.\.venv\Scripts\python.exe -B UBC_Campus\Scripts\TerrainRelief.py`，只重建本表和说明。需要 NumPy、SciPy、Rasterio、Shapely 2.1 以上和 pyproj。

- [NRCan 高分辨率高程镶嵌](https://open.canada.ca/data/en/dataset/0fe65119-e96e-4a57-8bfe-9d9245fba06b) 的 [dem.tif 与本地年代说明](../Terrain.md)。当地格点与 2016 年 LiDAR 一致，近期建设可能已改变地面。Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada/).
- [UBC Geodata](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) 的[道路、步道、边界](../../References/GIS/UBC_manifest.json)与[建筑、入口](../../References/Buildings/manifest.json)。项目保留 [PDDL 1.0 说明](../../References/Buildings/README.md)。

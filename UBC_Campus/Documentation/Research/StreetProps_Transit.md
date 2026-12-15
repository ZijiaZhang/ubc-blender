# 站台与电车回车道的街景参考

v071 仅收录下一轮候选细节。以下以 v070 的现有机位为起点，三个站点都没有在 v071 新增交通设施。候选细节来自 Google Maps 上的 UBC Studios 全景，未做场景测试。站牌、消防栓等在布置前应核对现有 GIS 点位，避免重复。

## 从现有机位找到街景位置

在 Godot 里按 `Ctrl+K` 搜索机位名。下表的坐标是全景拍摄点，单位为 Garden 米。距离按机位与拍摄点的平面坐标计算。机位原始朝向和全景视线各自独立，先找到路口或门厅，再按街景链接转向。链接使用实际检索时的经纬度，Google 可能跳到其他年份或附近的全景，核对日期和下表特征后再使用。

| 地段与机位 | 街景与拍摄点 | 位置关系和可补细节 |
|---|---|---|
| Exchange 北出口 · [`TransitPlaza`](../../Scripts/UniversityStudies_Exchange.py#L151) | [2022 年 6 月，朝 176°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26790116%2C-123.24735313&heading=176&pitch=2&fov=85) · (434.6, −169.0) | 距机位约 16.5 米。画面左侧是司机休息亭，右侧是蓝绿色站棚。补丁字路口的白色左右分向箭头与两侧 STOP 牌、蓝色立柱旁的折线金属栏杆，以及黑色棚柱旁红身黄盖的消防栓。 |
| Wesbrook Mall 一侧的内环道 · [`TransitBus`](../../Scripts/UniversityStudies_Exchange.py#L150) | [2019 年 7 月，朝 55°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26759499%2C-123.24769297&heading=55&pitch=1&fov=85) · (399.4, −189.6) | 距机位约 3.2 米。休息亭转角的灰杆上有红白禁入标志，左侧车道有白色停止线，右侧有黄色分隔线与白色导向箭头。[同月另一角度](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2675447%2C-123.2475871&heading=138&pitch=1&fov=85)还可见混凝土路面中带四枚圆盖的矩形检修块。 |
| University Boulevard 无轨电车站 · [`AlumniGarden`](../../Scripts/LandscapeStudies_NestPlaza.py#L13) | [2019 年 7 月，朝 118°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2656682%2C-123.24944076&heading=118&pitch=4&fov=75) · (182.9, −310.2) | 从校友中心花园机位朝东南方向约 16.6 米。优先补成对架空电线及横向悬索、灯杆短臂上的深蓝色竖旗，以及杆上上下排列的白底拖车警示牌。[2019 年 11 月另一角度](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26597595%2C-123.24916663&heading=170&pitch=1&fov=85)还可见灰色停车缴费机。 |

## 现有模型和采信范围

- [Exchange](../../Scripts/UniversityStudies_Exchange.py) 已有休息亭、路缘和一处人行横道。[BusIsland](../../Scripts/UniversityStudies_BusIsland.py) 和 [BusReturn](../../Scripts/UniversityStudies_BusReturn.py) 已有候车棚、座椅、照明和简化站牌。先补道路标线和局部设施。
- [Western Parkway 的电车线](StreetStudies_Parkway.md) 只覆盖更靠东的一段。上述站点可以确认线缆形态，无法从单张全景确定整段线路走向、悬垂量或安装高度。
- Wesbrook Mall 外侧路口返回的 2009 和 2014 年影像早于现有换乘站。内环道观察只适用于画面内可见的路段。2019 年的施工围挡、临时管线和车辆位置均不作为永久设施依据。

| 主视角 | Google 返回的位置（纬度、经度） | 全景编号 | 朝向 / 俯仰 / 水平视场角 |
|---|---|---|---|
| 北出口 | 49.2678575, −123.2472934 | `CIHM0ogKEICAgICOh9-LrwE` | 176° / +2° / 85° |
| 内环道 | 49.2675447, −123.2475871 | `CIHM0ogKEICAgIDa_YrtFg` | 55° / +1° / 85° |
| 电车站 | 49.2656689, −123.2494260 | `CIHM0ogKEICAgIDa_fyZwwE` | 118° / +4° / 75° |

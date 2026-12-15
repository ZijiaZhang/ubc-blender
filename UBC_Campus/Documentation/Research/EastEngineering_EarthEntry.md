# v070 · Earth Sciences Building，Main Mall 东入口

ESB，VBL10072。[本次模型](../../Scripts/EastEngineering_EarthEntry.py) 沿用 [EarthMall](../../Scripts/Mall_Earth.py) 东面 14 跨、北面 10 跨的轴线和地面。保留旧物件、地址字牌、北面岩石展廊及既有树木。历史门扇在新立面层内侧。沿用 2207 Main Mall 这一实地门牌。

## Google Maps Street View 对位

| 实际返回的观测点 | 相机控制与可辨细部 |
|---|---|
| [UBC Studios，49.2633589, −123.2518087](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.263358%2C-123.251806&heading=239&pitch=1&fov=36)，`CIHM0ogKEICAgICu4tKRgAE` | 真方位 239°，仰角 1°，FOV 输入 36°。东入口正面可见三根木柱、两对铝框门，每对中间有窄固定玻璃，最右门带黄色圆贴，右侧有矮按钮柱。两组均有腰横档。 |
| [UBC Studios，49.2632771, −123.2517417](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2632771%2C-123.2517417&heading=268&pitch=1&fov=24)，`CIHM0ogKEICAgICu4vya_QE` | 先以 242°、+9°、75°看全景，再朝 268°、+1°、24°核对门的右半组、楼号和上方通长横档。近处树挡住左门。前两张页面左栏均显示 2022 年 7 月，页脚标注拍摄于 2019 年 7 月。 |
| [F05 请求点，UBC Studios，2019 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2633865%2C-123.2526507&heading=146.56&pitch=14.41&fov=84)，`CIHM0ogKEICAgIDa_e2RYA` | 实际 49.2633772, −123.252677，146.56°、+14.41°、84°。与[旧表](../Campus_Observations.csv)相邻，约差 2.2 米。可读木柱纵向胶合线、檐口间断金属连接、门把及北侧玻璃下连续浅石子带。 |

另一次接近门口的请求返回室内，排除。主入口由 [UBCV 门点](../../References/Buildings/ubcv_building_entraces.geojson) 第 491 行定位，49.2631951889, −123.2519726994，四扇。正面 2248 像素宽的视窗在门楣高度约有左柱中心 710、中柱 1217，左侧双扇组中心约 940、右侧组中心约 1455。按约 6.05 米柱距换算，门组分别位于中柱向南约 3.3 米和向北约 2.84 米处，门组总宽约 2.5 米。右木柱有灯杆遮挡，误差大于左侧。模型保留 y = −465.053 米中柱，以两侧原跨中向南各偏 0.172 米近似。新立面进深沿东向约 0.66 米，可遮住原来偏向中柱的两组横把手。新接触面止于外框，临近按钮柱另设接触箱。门估算净位、开启方向、五金类型须实测。

## 木构与外廊

[UBC 木结构资料第 3–4 页](https://livinglabs.ubc.ca/sites/default/files/2022-08/UBC%20Mass%20Timber%20Building%20Profiles%20C%20to%20O.pdf#page=3) 记录 Perkins and Will 设计及交叉层压木板外挑雨棚。[UBC 林学院木构导览照片](https://woodtour.forestry.ubc.ca/files/2014/02/ESBUsesofWood4-W1200.jpg) 可看到玻璃下的碎石、金属窄边与筒形明装灯。[施工方 Bird 的东北角照片](https://cdn.bird.ca/2025/06/10161010/University-of-British-Columbia-Earth-Sciences-Building_Hero.jpg) 显示灯体低于木板、顶面平整、木柱端部有暗色脚套、檐口有间断固定件。[UBC Facilities 东南角照片](https://vpfo-facilities.sites.olt.ubc.ca/files/2025/03/ESB-South_and_east_elevation.jpg) 支持灯具等距连续设置及玻璃细竖缝处理。

48 个灯筒接在原模型的 48 个圆形灯位下，沿用肩部和底部原材质发光，未新设光源。木柱分层、螺栓、滴水边开口、灯筒规格与碎石分布均为视觉推断。碎石带限于东面非入口跨，留空柱脚和广场。两机位 `EarthTimber`、`EarthPortal` 分别从廊下北侧与门前通道观察，均从既有地形上移 1.64 米。没有使用街景或摄影图片作贴图，未运行、渲染或验证。

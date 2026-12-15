# Lower Mall Precinct · Building 1 与 Building 3

**施工中，设计阶段示意，尚未测试。** [脚本](../../Scripts/WestStudies_LowerBars.py) 产生 `LowerBarsMall`。四个视点为 `LowerUniversity`、`LowerPatio`、`LowerSouth` 和 `LowerPortal`。仅替换 `BLD_LMP1_*` 与 `BLD_LMP3_*`，均无旧 Campus envelope。集合、网格及报告均标记 `Planned construction`。未执行游戏、预览或模型测试。

[UBC GIS](../../References/Buildings/ubcv_buildings.geojson) 记录两楼均在建、未入驻，未列层数和高度。采用 [DP25013](https://planning.ubc.ca/LMP_Phase1) 的 [2025 年 4 月建筑图](https://planning.ubc.ca/sites/default/files/2025-05/UBC%20Lower%20Mall_ARCH_Issued%20for%20Development%20Permit_250429_compressed_Sealed.pdf) 作为依据。以测绘图层四角双线性插值定位建筑平面，实际图层长宽与方案尺寸略有不同。旧版 GIS 和 HRDEM 早于住宅更新，未作为立面资料。未保存设计图像。

| 楼宇 | GIS 识别码 | 地址 | 设计楼层 | 屋面标高 | 设计通道宽度 |
| --- | --- | --- | ---: | ---: | ---: |
| Building 1 | VBL10468 | 6530 University Boulevard | 13 | 120.80 米 | 7.070 米 |
| Building 3 | VBL10467 | 6555 South Street | 11 | 114.80 米 | 6.740 米 |

第 10 页 A101 确定两个贯通地面层的出入口。北侧楼在西端设置住宅门厅，东端为餐厅，骑行车架靠近 University Boulevard。南侧楼在中段的办公室前设柱廊，自行车架在通道一侧，南端与公用裙房的员工休息区衔接。通道中做木条吊顶、照明与铺装。门和立面开间依图示比例估算，局部合并。封闭主体与柱列具网格碰撞，通道上方的高层主体与底层分建。历史行道树及既有硬地可能与方案布局不符。

第 24 至 29 页 A200、A201、A202、A206、A207 和第 34 至 36 页 A300 至 A302 确定楼层退让与窗位。Building 1 首两层分别高 4 米和 3 米，其上按 3、2、2、2、2 层分窗。两端分两级内收，各约 1.555 米及 2.705 米。Building 3 首层 4 米，其上逐层分窗，朝西分两级退让。两楼标准层高 3 米，末层 4 米，顶部设备屏约 4 米，主要设备轮廓参照 A114。

第 7、8 页 A040 与 A041 提供转角、退进窗墙、主色与檐底参照。浅红色北楼与米灰色南楼共用[塔楼 2](WestStudies_LowerTower.md)、[公用裙房](WestStudies_LowerPodium.md) 的基座及金属材质。次要立面窗扇、横缝深度、机房百叶、餐厅和办公入口局部做法为推定。模型只呈现方案外观，未复原施工过程、临时改道、室内及后续变更。

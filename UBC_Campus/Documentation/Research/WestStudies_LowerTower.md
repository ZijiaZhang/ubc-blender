# Lower Mall Precinct · Building 2 设计阶段外观

**施工中，设计图示意，尚未测试。** [脚本](../../Scripts/WestStudies_LowerTower.py) 使用 `LowerTowerMall` 集合、`LowerTowerEast` 和 `LowerTowerApproach` 视点，归档 `BLD_LMP2_*`。该处没有旧的 Campus envelope。集合、生成的网格与报告均标明 `Planned construction`。尚无竣工实测资料，未进行模型、游戏或预览测试。

## 施工时相与位置

- [UBC GIS VBL10466](../../References/Buildings/ubcv_buildings.geojson) 标识为 LMP2，2145 Lower Mall，SEC_004_011，施工中、未入驻，无层数和高度字段。以约 575.41 平方米的四角轮廓为准。将 EPSG 32610 平移至校园坐标，再按 28° Garden 旋转轴取至毫米。实际图层的长、短边略有不同于 35.48 × 16.00 米的设计矩形，沿各条边独立分配开间。
- [规划项目 DP25013](https://planning.ubc.ca/LMP_Phase1) 及[项目说明](https://planning.ubc.ca/sites/default/files/2025-05/LMP1%20Written%20Description_v2.pdf) 对应六座新楼、裙房和消防楼再利用。模型代表设计阶段的外观。施工围挡、临时通道、当前施工进度、入住时间与竣工后变更均未推定。
- [历史图层对照](GeographicAudit_Structures.md) 的 2023 年快照早于新塔楼。东边[入口表](../../References/Buildings/ubcv_building_entraces.geojson)的 608 属于 VBL10116，旧有[路线 1926](../../References/GIS/ubcv_routes.geojson) 穿越新楼。两者均不作为新入口依据。旧地形约 79.7 至 80.0 米，街面小铺装按地形轻微起伏，门槛取地面以上。未改绘其他图层，历史步道与树木变动仍待后续处理。

## 设计图依据

[Ryder Architecture 与 3XN 设计图，2025 年 4 月，UBC 规划部门公开资料](https://planning.ubc.ca/sites/default/files/2025-05/UBC%20Lower%20Mall_ARCH_Issued%20for%20Development%20Permit_250429_compressed_Sealed.pdf)。未保存、贴用或分发图面。参考图纸印有初步设计声明。

- 第 10 页 A101、26 页 A202。Lower Mall 东立面从南向北为六个较窄开间、一个较宽的住宅门厅间、两个窄间，楼梯出口在最北间。按图面估算门扇宽、玻璃退让量、柱缘和底部细节。第 28 页 A206 南面设高卷帘与较小卷帘，邻侧宽卷帘位于 LMPP。
- 第 25、26、28、33 页 A201、A202、A206、A211 及第 7 页 A040。长边九开间，端墙四开间。居住层每两层交换实墙、窗户的位置。每组窗间有深色楼板盖板，窄边有可开扇分隔。纵向浅色细肋、暖灰金属窗框与首两层浅色门廊按设计效果图取色。西侧部分开间与藏在相邻建筑后的基座采用推定分格。
- 第 23 页 A114、35 至 36 页 A301、A302。首层 79.80 米，首两层分别高 4 和 3 米，第 3 至 21 层各 2.90 米，第 22 层 3.90 米，屋面 145.80 米，设备屏上沿 149.80 米。顶层设备围护沿长边退 2 米、短边退 3 米，局部突出。细分缝、设备百叶及其尺寸为估算。

本阶段仅制作建筑外部。北、西两侧的低层与 LMPP 接合，保留其独立轮廓和后续替换入口。游戏碰撞只采用主楼封闭体，细部窗框、肋条、卷帘与门窗均不可交互。

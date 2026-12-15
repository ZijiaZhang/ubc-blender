# Lower Mall Precinct · 西部庭院住宅

**均为施工中、未入住的规划外观，尚未测试。** GIS 仅有平面及门，旧版地形早于该项目。[UBC DP25013](https://planning.ubc.ca/LMP_Phase1) 的 [2025 年 4 月建筑图](https://planning.ubc.ca/sites/default/files/2025-05/UBC%20Lower%20Mall_ARCH_Issued%20for%20Development%20Permit_250429_compressed_Sealed.pdf) 第 8 页 A041、第 10 页 A101、第 24 至 30 页立面和第 38 至 40 页剖面 A304、305、306 用于确定设计标高、楼层数、退台及底层出入。

|楼及地址|[平面](../../References/Buildings/ubcv_buildings.geojson)|[门](../../References/Buildings/ubcv_building_entraces.geojson)|层数|设计首层 → 屋面|视点|
|---|---|---|---|---|---|
|4，6575 South Street|VBL10464|603|9|79.8 → 108.8 米|LowerFourWest、LowerFourCourt|
|5，6590 University Boulevard|VBL10463|606|8|79 → 105 米|LowerFive|
|6，6560 University Boulevard|VBL10465|611|11|79 → 114 米|LowerSix|

- [LowerFourMall](../../Scripts/WestStudies_LowerFour.py) 设入廊、浅红砖板、间错开窗和向东端的两次退台。A101 的低层托育区域和高层住宅各自设轮廓，底层廊下空间沿 South Street 展开，照顾西低东高的场地。
- [LowerNorthMall](../../Scripts/WestStudies_LowerNorth.py) 复用同一组窗框、檐底、基座、园椅及设备百叶。5 号沿西侧，木色竖向挂板和每层突出水平灰边。6 号沿 University Boulevard，退台朝西。
- 4、6 号楼按 58.8 米长、16 米宽和退入 1.555 及 4.26 米两级定位。5 号楼长 46.145 米。各楼四角拟合 GIS，屋顶设置高 4 米屏墙，底层根据图纸内退，不同位置的窗格宽度与阴影缝为推定。住宅玻璃用既有 Street 材质。设计入口在档案 GIS 门的轴线上，台阶标高按场地近似。现状地形、行道树与设计有差异。
- 两个集合、网格及报告沿用 [LMP2](WestStudies_LowerTower.md) 的 Planned construction 标记。只替换三个旧 BLD 体块，保留早期已建模的 LMP1、2、3 和 LMPP。没有保存方案图或复制室内。

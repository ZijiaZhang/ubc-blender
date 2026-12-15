# Ponderosa Commons North · Oak House 与 Cedar House

**制作中，尚未测试。** [脚本](../../Scripts/WestStudies_Cedar.py) 生成 `CedarMall` 集合、`CedarUniversity`、`CedarCourt` 与 `CedarPedestrian` 视点。替换 `BLD_PCN_*` 和 `PCN | Campus envelope`，引用 [Audain](../../Scripts/WestStudies_Audain.py) 与 [Arbutus](../../Scripts/WestStudies_Arbutus.py) 材质库。未执行模型、游戏或预览测试。

## 数据与建筑轮廓

[VBL10312](../../References/Buildings/ubcv_buildings.geojson) 位于 SEC_004_011。主地址为 6445 University Boulevard。采用 [VSBL10078、VSBL10096](../../References/Buildings/ubcv_subbuildings.geojson) 的分栋名称和 [UBC 结构历史资料](GeographicAudit_Structures.json) 的三个高度。南北楼之间保留开口朝东的树院，现有树位与地面均未替换。

- VBST10651，北侧塔楼约 134.25 米。2 米地表栅格在中央为 134 至 137 米，最高处含上部机房。
- VBST10395 的主体高点约 108.48 米。地表栅格和南面图显示 University Boulevard 一侧有台阶式屋面，东段和连接段分别按约 105.99 米与 101.77 米建模。西端沿 Lower Mall 约 108.48 米。
- VBST10652，西北低连接部约 88.57 米。西北角地面约 78.7 米，院内东端约 84.5 米。历史图层与新图层主体重叠良好，细部入口退让按图纸和门点估计。

[入口记录](../../References/Buildings/ubcv_building_entraces.geojson) 286 在 Lower Mall，528 为主入口，657 为 Cedar House，659 为西南次入口。[路线](../../References/GIS/ubcv_routes.geojson) 6482 从南楼下经院内 6081 通向 Cedar House。东端缩进以让开 951。主楼、独立柱和入口踏步采用网格碰撞，内部通道 6544、机械设备及门扇未交互建模。

## 公开资料

- UBC [Phase 2 项目](https://planning.ubc.ca/ponderosa-commons-phase-2) 的[平面图](https://planning.ubc.ca/sites/default/files/2020-02/pond%20Floor%20Plans.pdf) 和[立面剖面图](https://planning.ubc.ca/sites/default/files/2020-02/pond%20Elevation%20%2B%20Sections.pdf)。An-3.01 至 An-3.07 显示大学大道上低下层玻璃、交替预制墙板、下坡方向的二层通高玻璃、北面加载区、塔楼水平退让及内院侧边廊。窗扇分隔与饰面分布根据图面、实拍按组近似复原。
- [UBC Today 的入口照片](https://ubctoday.ubc.ca/stories/april-19-2022/see-snapshots-spring-blossoms-faculty-and-staff) 供入口立式蓝牌、青绿色玻璃及挑檐深度参考。[UBC Food Services](https://food.ubc.ca/places/harvest-market/) 与 [KPMB](https://www.kpmb.com/project/ubc-ponderosa-commons/) 说明首层商业与教学设施用途。
- [UBC Studios 2019 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa7b6s4wE&heading=89&pitch=23) 显示 2068 入口、四级踏步、两侧扶手、圆柱与木色顶面。[2024 年 8 月 University Boulevard 街景](https://www.google.com/maps/@?api=1&map_action=pano&pano=NB3ReG0DQ967HBfajDZjNg&heading=330&pitch=8) 供南面白色错位墙板与窗色参考。未保留影像或摄影贴图。街角雕塑、商业招牌、下沉院落和新植被没有在本次外立面制作中复原。

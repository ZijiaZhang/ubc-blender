# Ponderosa Commons East · Audain Art Centre 与 Spruce House

**制作中，尚未测试。** [脚本](../../Scripts/WestStudies_Audain.py) 替换 `BLD_PCE_*` 和 `PCE | Campus envelope`，生成 `AudainMall`、`AudainUniversity`、`AudainWest`、`AudainSouth`。无室内，未执行模型、游戏或预览测试。

## 分栋与落地依据

[VBL10311](../../References/Buildings/ubcv_buildings.geojson)，6398 University Boulevard，SEC_004_011。GIS 统一高度 48.0576 米按建筑整体地面中位高 88.842 米计算时，会连同艺术教学楼一起抬到约 136.90 米。实际由[两块分栋轮廓](../../References/Buildings/ubcv_subbuildings.geojson) 组成。采用 [UBC 结构资料](GeographicAudit_Structures.json) 的分栋标高，与 2 米 HRDEM 地表及建筑设计相结合。

| 分区 | 分栋 UID | 结构 | 檐顶标高 |
| --- | --- | --- | ---: |
| Audain Art Centre | VSBL10072 | VBST10394 | 104.23 米 |
| Spruce House | VSBL10094 | VBST10653 | 139.98 米 |

低楼地表模型集中在 103 至 105 米，塔楼中部约 140 至 142 米，最高处包括设备。西面街道约 85.5 米，内院近 90.8 米。[入口表](../../References/Buildings/ubcv_building_entraces.geojson) 中 523 北面主入口、660 西面住宅入口和 288 院内入口分别对应[路线](../../References/GIS/ubcv_routes.geojson) 638、2240 及内院硬地。塔楼南端按 6723 至 6727 的走向留出悬挑下通道，网格碰撞仅用于主体及承重柱。地面沿已有地形，未为通道另建可交互楼梯。注意既有地形在塔楼下有较大坡度，通行性待测。

## 立面资料

- [UBC Phase 1 East 平面](https://planning.ubc.ca/sites/default/files/2019-12/DP11020-Phase1-Plans.pdf) 与[立面](https://planning.ubc.ca/sites/default/files/2019-12/DP11020-Phase1E-Elev.pdf)，2011 年报批图。A3.10 至 A3.15 指示悬挑底面、向东抬高的斜切线、北向教室玻璃与西面竖向遮阳片。柱距、吊顶、院内玻璃和次要开口仍为近似。图纸部分细节与落成后影像有差异。
- [hcma 入口近照](https://hcma.ca/project/audain-art-centre-at-ubc/) 显示黑框双扇门、6398 铭牌、转角木吊顶与立体白字。[hcma 北立面照片](https://hcma.ca/project/ubc-ponderosa-commons/) 可见窄彩色条、部分开启的窗扇及塔楼两层交错的深浅条带。[KPMB 说明](https://www.kpmb.com/project/ubc-ponderosa-commons/) 记录预制保温混凝土夹芯外墙。
- [UBC Studios 2022 年 6 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh4_JEw&heading=138.72&pitch=18) 与[西侧转角 2024 年 8 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=NB3ReG0DQ967HBfajDZjNg&heading=99.28&pitch=15.31) 显示北立面四层分格、窄彩色玻璃条及挑檐。上层彩条颜色按照片近似排列。[UBC Studios 2018 年 5 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavZCT5QE&heading=12.77&pitch=14.28) 可见南面塔身与抬升底部。[三维视图](https://www.google.com/maps/@49.262854,-123.25441,148a,35y,39.47t/data=!3m1!1e3) 的塔顶有浅边、深色中区、两列共十台风机与方形风管。未保留照片或三维图像资产。

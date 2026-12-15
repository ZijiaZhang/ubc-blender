# C.K. Choi Building · 1855 West Mall

[WestStudies_Choi.py](../../Scripts/WestStudies_Choi.py) 使用 `ChoiMall`，加入 `ChoiWest`、`ChoiSouth`、`ChoiCourt`。归档旧 `BLD_CHOI_*` 和 `CHOI | Campus envelope`。仅做外观，未测试、验证或渲染。

## 证据和尺度

- [UBC Archives](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/ckchoi/) 记载旧红砖等再利用材料。[1996 年 Canadian Architect 原文转载](https://sppga.ubc.ca/news/swooping-for-air/) 提到五个带弧形金属屋面的中庭、百叶和可开启窗。模型用独立曲面构成五个高窗屋面，并在主要入口、砖柱和人眼附近添加实体交错砖面。
- [GIS VBL10338](../../References/Buildings/ubcv_buildings.geojson) 位于 SEC_003_013，保留南翼的偏转与北端折角。[历史结构 VBST10423、VBST10645](GeographicAudit_Structures.json) 的最高标高分别为 95.099 米、89.535 米，低端从 Garden y≈171.84 米处开始。HRDEM 中翼平顶约 90.3 米，沿走向的南翼两个、北翼三个峰值位于 y≈105、115、151、160、170 米附近。金属曲线按约 4.92 米半径拟合，在北侧抬升，未取得竣工曲率。
- [UBC 校园规划照片](https://planning.ubc.ca/news/8-iconic-green-buildings-ubc)、[UBC Global](https://global.ubc.ca/news/july-17-2025/institute-asian-research-ubc-shaping-canadas-knowledge-and-connections-indo)、[TCLF](https://www.tclf.org/ck-choi-building) 和 [Built Rain City](https://www.builtraincity.com/buildings/2016/8/24/ck-choi-building) 显示中庭三扇竖向连续玻璃、平窗深色立砖过梁、浅色窗下板、二层阳台和双砖柱。
- [2019 年 7 月沿街视角](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDandHO9QE&heading=241&pitch=12&fov=84) 确定朝向、窗数和自行车架。[2024 年 8 月南端](https://www.google.com/maps/@?api=1&map_action=pano&pano=dL9Okcvas3RyxyixzDOSgA&heading=334&pitch=12&fov=84) 显示大块混凝土端墙和窄高窗。[上空视角](https://www.google.com/maps/@49.266366,-123.25806,124a,35y,39.47t/data=!3m1!1e3) 用于入口上部八角天窗。[2016 年入口细节](https://livedoor.blogimg.jp/drkgw2012-gourmet_travelogue/imgs/1/a/1ae4967b-s.jpg) 指示玻璃双扇门、两盏灯、蓝色门牌和石狮底座。石狮仅做低细节轮廓。实景图未保存、贴用。

[入口 757、1122 至 1126](../../References/Buildings/ubcv_building_entraces.geojson) 投影到最近的对应外墙。[路线 2654](../../References/GIS/ubcv_routes.geojson) 在西侧街道接正门。1125 与 1126 的平面相近，按西侧突出部的两条边分别处理，西侧树冠后窗位、砖色变化、栏杆节距、排水口和背面风口为估算。未模拟室内、中庭自然通风或门扇交互。

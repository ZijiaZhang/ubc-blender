# 理工区与生物楼的分层修复

[Science.py](../../../Scripts/Corrections/Science.py) 在现有 v071 场景上执行一次。所有坐标均为 Garden 米制，Z 沿用项目高程基准。定位使用 UBC 现行建筑轮廓、[历史建筑结构图层](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0)、[UBC 校园正射图](https://planning.ubc.ca/sites/default/files/2025-09/V_Ortho_2025.pdf)及现有 1 m 表面资料。高程来自 [Natural Resources Canada CanElevation](https://open.canada.ca/data/en/dataset/0fe65119-e96e-4a57-8bfe-9d9245fba06b)。Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada/).

## FSC · VBL10119

保留 Main Mall 入口、西段木框、雨棚和门厅。将原来统一至 119.773 m 的东段改成分层体量。[UBC 木材中心的方位说明](https://cawp.ubc.ca/contact/)确认东端为面向 East Mall 的两层 U 形楼。[东端照片](https://forestry-2022.sites.olt.ubc.ca/files/2024/08/CAWP-exterior-1.jpg)、[西侧入口](https://woodtour.forestry.ubc.ca/files/2014/02/FSC3-W1600.jpg)、[木结构案例第 8 页](https://www.naturallywood.com/wp-content/uploads/wood-in-higher-education_case-study_naturallywood.pdf#page=8)和[项目南侧斜视](https://www.google.com/maps/@49.2563533,-123.2464065,295a,35y,332h,52t/data=!3m1!1e3)说明办公、实验、木材加工和采光中庭的高差。

- Garden X 60 至 96 的 1,350 个内缩样本中，原模型全部高于表面 6 m 以上，实测表面中位约 103.5 m。保留 U 形开口和弯折回边，低翼屋面设在 103.52 m，圆弧连体段设在 100.62 m。X 36 至 60 的 1,346 个样本表面通常在 105 至 107 m，横向浅拱按分段弧形屋盖处理。
- 中庭主体屋面设在 111.53 m，北部实验区上层退台至 116.41 m。保留既有屋面玻璃、格栅和压边，逐区调整原对象高度。沿原窗带间的实墙位置裁除过高楼层，保留下部窗和原贴图。新添上层横窗、圆弧段高窗及檐口。圆弧轮廓、栏板、金属缝距和上层实验室分格为近似表达。
- 退役带碰撞的 `FSC | East laboratory`，新增带碰撞的 `FSC | Tiered forestry shell`。原 `FSC | Retained east elevations` 和 `FSC | Rooftop finishes` 就地修改。局部弧顶细部仅作外观。

## BIOL · VBL10409

[UBC 更新项目](https://planning.ubc.ca/biological-sciences-building-ubc-undergraduate-life-sciences)的[东翼立面 A301](https://planning.ubc.ca/sites/default/files/2019-12/DP15038%20Biosciences%20Addition%20-%20Arch%20-%20May%209%20Resubmission_27.pdf#page=11)和[北翼立面 A302](https://planning.ubc.ca/sites/default/files/2019-12/DP15038%20Biosciences%20Addition%20-%20Arch%20-%20May%209%20Resubmission_27.pdf#page=12)将局部高屏和低翼分开。A301 首层为 89.210 m，五层为 104.374 m，局部板底 109.721 m。对照[校方实景](https://science.ubc.ca/sites/default/files/news/images/201910_BiologicalSciencesComplexPromo_courtyard02.jpg)、[HDR 庭院视角](https://s3.mortarr.com/images/project_gallery_images/hdr-university-british-columbia-undergraduate-biosciences-complex-courtyard.jpeg)、[西侧倾斜影像](https://www.google.com/maps/@49.26406,-123.252546,125a,35y,70h,39.47t/data=!3m1!1e3)与[东侧倾斜影像](https://www.google.com/maps/@49.264708,-123.249407,119a,35y,245h,39.47t/data=!3m1!1e3)。既有[2024 年 8 月南侧街景](https://www.google.com/maps/@?api=1&map_action=pano&pano=U0zSaicaamGcutyeNqJcMg&heading=334&pitch=14)支持保留南楼和工坊不同标高。

- 西翼约 387 个内缩样本的中位表面为 105.5 m。主檐调整至 105.864 m，与已经分层的南翼衔接。东翼仅中央机房屏顶达到约 110.4 m。北西立面的窗、混凝土肋、陶瓷印点、转角饰件和新旧两代外饰同步调整，教学翼保留地面层及其上三排完整窗和点阵。修复前后层高对应关系按立面比例估计，屏风密度与设备盖板位置为近似。旧表面包含改建期间的返回，未用其局部最低值切掉整个教学翼。
- 就地调整含碰撞的 `BIOC | North, west and teaching wing backing`。保持原 Zoology 翼、粉色工坊、通道、庭院种植和入口实体。楼角天桥和温室附近应在整场景中再看接缝。

### 内院温室 751 · VBST10750

[校方对象 751 原始数据](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0/query?objectIds=751&outFields=%2A&returnGeometry=true&outSR=26910&f=pjson)名称为 Biological Sciences Building - Greenhouse。原生 NAD83 UTM 10N 五角平面约 412 ㎡，与校方正射的白色低屋面吻合。内缩 1 m 的 351 个样本原先均缺少此屋面，地形中位 90.29 m，表面中位 93.97 m。

按原生坐标落位，保留东北斜切角。新增带碰撞的 `BIOC | Courtyard greenhouse shell`，细框、压条、五道浅折玻璃和东南侧稍高的罩壳单列为视觉网格。折数与半透明质感为外观估计。南侧受邻楼遮挡，东南高段的具体高度和用途仍需现场确认。未表现室内。

## BETY · VBL10086

[UBC 启用新闻](https://give.ubc.ca/news/beaty-biodiversity-centre/)和[2025 年 9 月校方建筑照片](https://science.ubc.ca/news/2025-09/ubc-opens-45m-beaty-biodiversity-centre-expansion)证实六层扩建。依据[开发图 A2.00 至 A2.01](https://planning.ubc.ca/sites/default/files/2022-11/UBC%20Beaty%20Addition%20-%20Architectural%20-%20Issued%20for%20DP%20R2%20-%20220907.pdf#page=12)和[剖面 A3.01](https://planning.ubc.ca/sites/default/files/2022-11/UBC%20Beaty%20Addition%20-%20Architectural%20-%20Issued%20for%20DP%20R2%20-%20220907.pdf#page=15)，沿既有研究楼西南端向上补齐，保留旧馆玻璃展亭、入口标识、庭院、研究楼其余翼和原机房。

原研究楼平面已经包含翼楼。仅去除扩建范围内早期假设的四排横窗及遮阳构件，保留高至 108.765 m 的原主体及碰撞。新碰撞体 `BETY | South addition levels` 接续至约 115.90 m。西侧为竖向玻璃和金属板交错，东侧为向庭院的横向连续窗，南端设窄窗和灰色实墙。顶部独立百叶屏延伸至约 119.68 m。首层取邻近的 93.096 m，六层层距 3.8 m，顶屏按图纸相对标高建模。翼楼首层绝对标高、退台深度和百叶密度未经过竣工测量核定。

本次仅交付脚本和依据。斜视和街景链接沿用项目已记录的机位。独立检查包括 Python 编译和新体量平面有效性，未打开工程或执行 Blender 场景操作。合并后的外观、碰撞导出和行走结果待统一检查。

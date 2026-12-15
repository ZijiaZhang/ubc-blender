# 北区屋面与外檐复核

[修正脚本](../../../Scripts/Corrections/Arts.py)以 v071 现有网格为基础。平面坐标按 Garden 局部轴，朝向也以这组轴说明。高程单位为米。测高采用 [NRCan HRDEM](https://open.canada.ca/data/en/dataset/957782bf-847c-4644-a757-e383c0057995) 的 1 m 原始地表网格，先将 Garden 点变换至 EPSG 32610，再转至 EPSG 3979 取样。地表网格包含树冠和屋面设备，外缘一两个像元的落差仅用于判断轮廓。现场照片和街景用于辨认构件与遮挡关系，未作贴图。

## Belkin Gallery · BART · VBL10315

[校方 DP21007 第 3 页](https://planning.ubc.ca/sites/default/files/2021-03/210322_BelkinDigitalScreen_DP21007_.pdf#page=3)把 Main Mall 正面、东北角、入口和斜俯照片放在同一页。正面高窗上端向外挑，北侧高墙与屋面清楚分开。西墙的色带、落水管和金属屋面另参照[西面街景](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3dvrjAE&heading=51&pitch=11)、[装卸角街景](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3dvrjAE&heading=325&pitch=8)和[西面照片](https://www.eforenergy.com/content/61/DSCN1311_f1200x700.JPG)。街景机位沿用[早期背立面校准记录](../NorthArts_Belkin.md)。

原模型把 98.96 的北侧高墙标高套到了约 929 m² 的整个屋面，另在入口上方排了一段短横拱。沿西侧三条纵带复核，拱脊在 x 约 −125 处连续延伸。

| Garden y 采样范围 | x = −130 | x = −125 | x = −121 | x = −106 |
| --- | ---: | ---: | ---: | ---: |
| 150 至 173 | 94.49 | 96.05 | 93.36 | 94.59 |
| 176 至 183 | 94.57 | 96.08 | 92.09 | 87.59 |
| 187 至 193 | 94.62 | 96.05 | 98.77 | 87.54 |

表内为各列中位数。西部改为随南端斜墙收口的长拱，保留共用网格内的装卸雨篷。东侧单坡每米向东抬升约 85 mm，调整高窗、分格、金属收边、墙砖与落水管。北塔独立保留原高度。入口转门、标牌及室外地面不动。拱肩曲率、咬缝间距和挑檐深度为外观近似。

## Frederic Lasserre · LASR · VBL10042

[校方楼宇资料](https://learningspaces.ubc.ca/buildings/frederic-lasserre-building-lasr/)、[现场照片](https://commons.wikimedia.org/wiki/File:Frederic_Laserre_Building.jpg)、[西面街景](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_fS_ogE&heading=70&pitch=21)和上面的斜俯照片可对照四层窗格、边梁及屋顶局部凸起。主屋面从 104.713 调整到 101.80。保留 91.18 以下的出入口和首层构造，按同一比例调整上部混凝土框、窗扇、百叶、后墙藤蔓和远景层。地表数据在 x 约 −153 和 −122 两处有独立高点，最高约 103.39。新增两个短设备围护体，尺寸取高值区外包范围，百叶细节为估计。

## Museum of Anthropology · MOA · VBL10235

[校方图纸第 12 页 A2.4](https://planning.ubc.ca/sites/default/files/2020-06/2020_06_05%20-%20Architectural.pdf#page=12)区分了防水层顶、女儿墙顶和通风构筑物顶。另见[同册现场照片 A0.4](https://planning.ubc.ca/sites/default/files/2020-06/2020_06_05%20-%20Architectural.pdf#page=5)、[馆方改造记录](https://moa.ubc.ca/exhibition/the-great-hall-renewal-project/)与[参观平面图](https://moa.ubc.ca/wp-content/uploads/2024/07/You-are-Here-Map_Website.pdf)。采用[原建模坐标系](../NorthArts_Museum.md)，相对 Garden 转 40°，原点为 (−268.7804, 366.1884)。

原入口后方两段楼体顶面为 78.831 和 78.215。按 18 英尺柱网及 K、L、M 轴重建两块较窄的高台，保留东侧 76.38 的低屋面。L 至 M 轴的屋面与压顶分别采用 82.55 和 82.91，K 至 L 轴分别采用 83.79 和 85.47，通风构筑物顶取 85.32。J 至 K 轴恢复分段采光带。平面边界与金属分格为按图估算。大厅原有六阶框架、拱形采光顶、门厅和水池均保留。

## Allard Hall 与 West Parkade

两个图层取自 [UBC 建筑清单](../../../References/Buildings/ubcv_buildings.geojson)及[校园导览轮廓](https://services2.arcgis.com/NlsizNmbMFiinWw4/arcgis/rest/services/ubcv_wayfind_poi_view/FeatureServer/2)。校核汇总中的偏差是配准后两图层的差值。

- **ALRD · VBL10104** 南侧约 12.46 m 宽的局部凸出段相差 0.73 至 0.85 m。保留现有墙脚和门窗位置。另查到[原始建模脚本](../../../Scripts/NorthArts_Allard.py)将两端盖板中心放在墙线上，导致南北端分别伸到 y = 219.546 和 286.831。在 x 为 134 至 145 的 12 个整数采样点中，y = 220 和 286 均无一处超过 97 m，y = 223 和 284 则全部超过 97 m。参照[设计方照片](https://dsai.ca/projects/peter-a-allard-school-of-law/)、[航空斜照](https://commons.wikimedia.org/wiki/File:UBC_Law_at_Allard_Hall.JPG)及[早期复核](../NorthArts_Allard.md)，仅将末端金属板收至 221.265 和 285.126，覆盖窗框外缘并保留短挑檐。收口距离为估计。
- **PARW · VBL10284** 两套轮廓面积均为 6,237.09 m²，质心差 0.1945 m，边界最远差 0.1946 m。与整块平移相符。结合[既有分层依据](../WestStudies_Parkade.md)及[校方楼层通行说明](https://blogs.ubc.ca/ubcdepressionstudy/driving-directions/)，没有充分依据挪动楼体、楼梯间或停车层。

新增碰撞只对应 Belkin 主要屋盖与 MOA 两级楼体和入口上方的窄带。旧主体保留原碰撞设置。细小压顶、咬缝、百叶和采光条不单设碰撞。未执行游戏内步行验证。

高程数据来自 Natural Resources Canada, High Resolution Digital Elevation Model, tile 2_3。Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada/)。

# v069 · AMS Student Nest 南广场入口

NEST / VBL10407，`NestEntryDetail`。依托 [v022 NestMall](UniversityStudies_Nest.md) 与 [v060 NestDetailMall](UniversityStudies_NestDetail.md)，地面主入口采用 UBC 门组 1454，花园坐标 (204.814, −248.986)，人行线 5874。入口上方楼板底标高 92.691 米。上层玻璃、遮阳及屋顶由其他模块负责。

## 直接街景观察

[UBC Studios，2019 年 7 月，Google Maps Street View](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.266189%2C-123.2496609&heading=6.88&pitch=12&fov=82) 解析到 49.266189, −123.2496609，编号 `CIHM0ogKEICAgIDa3arpXA`。同一张全景分别向三个方向观察。方向为真北顺时针，俯仰向上为正角，FOV 为链接输入值。

| 方位、俯仰、FOV | 影像依据及处理 |
|---|---|
| 6.88°、+12°、82° | 高玻璃外墙在门头上方分两层。细银色水平压条连续延伸，黑色竖缝较细。右侧商铺外沿有连续浅色弧形板带，门口另有深褐色顶棚折边。 |
| [25°、−19°、54°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.266189%2C-123.2496609&heading=25&pitch=-19&fov=54) | 两组对开门，固定窄窗分隔。长拉手和右门黄色圆贴，右侧固定玻璃上两行小字、轮廓标记及五个圆圈。方形铝合金按钮柱。白色低基座及顺弧形玻璃布置的深木色长凳。 |
| [302°、+3°、77°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.266189%2C-123.2496609&heading=302&pitch=3&fov=77) | 再向西有独立第三组银框门，距主门间隔一段固定玻璃，下有连续踢脚；西侧门上未见主门同样的外拉手。 |

另一机位 [UBC Studios 同月，向 342°、+1°、72°](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26615973%2C-123.24957415&heading=342&pitch=1&fov=72) 由协作组记录为 `CIHM0ogKEICAgIDa3YrrjwE`，49.266191, −123.2496526，支持三对门及隔窗比例。此处沿用原有门点。全景地理定位与门前实拍视线存在数米差异，Google 可能重新匹配近邻机位。主门比例依据影像和现有约 4.2 米门框宽，以约 0.93 米为单扇中心距，约 0.33 米为中间窄窗净区估计值。拉手约占门高四分之三。

## 落地处理与局限

[DIALOG 竣工建筑照片 03](https://dialogdesign.ca/wp-content/uploads/projects/ams-student-nest-the-ubc-student-union-building/student_union_building_exterior_university_of_british_columbia_03.jpg-1400x1124.jpg) 显示灰色 V 形混凝土支承、内角圆弧、低植槽、弧形照明、浅色店铺包边与大悬挑底边的暗缝。保留原有 V 柱、环形灯及庭院。增加柱间弧形过渡和模板缝、商铺转角浅色边带、深色座板和混凝土底座。座板沿现有 13.378 米半径商铺转角铺开。实际座椅起止点、分板和局部立面折线仍为估计，座凳与主门间距受原商铺模型限制。

只退役 `NestMall` 内 `Nest | Street lettering`。原合并对象含三行文字，因此保留远端 6133 和 University Blvd 原位置及宽度，在门右侧玻璃上另做两行小字。旧门组箱体仍在原位，新面层盖过旧拉手，固定窗不凿通。右侧门贴及标记按轮廓表现，无法读取的图标、说明和操作信息不补写。2019 影像中的 Porch 店名未沿用，[AMS 2024 年 9 月会议记录第 10 页](https://www.ams.ubc.ca/wp-content/uploads/2024/11/171-25-Council-Minutes-dated-September-11-2024.pdf#page=10) 记载已更换经营店铺，现有外窗标识未核实。

`NestEntryClose` 从 (202.244, −253.358) 看主门，`NestEntrySide` 从 (211.79, −254.311) 回看小字及门套。两个机位均以原地形抬高 1.64 米。未导入照片或街景作为贴图，未做运行、渲染或验证。

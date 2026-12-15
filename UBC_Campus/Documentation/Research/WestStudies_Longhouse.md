# First Nations Longhouse 和 X̱wi7x̱wa Library

1985 West Mall，SEC_004_012。[脚本](../../Scripts/WestStudies_Longhouse.py) 以 `LonghouseMall` 创建两栋建筑外观，替换 `BLD_FNLH_*` 及 `FNLH | Campus envelope`。视点为 `LonghouseArrival`、`LonghouseGable` 和 `LonghouseCourt`。新模型尚未测试，未执行渲染、碰撞或游戏验证。

## 边界和高度

[UBC 建筑 VBL10386](../../References/Buildings/ubcv_buildings.geojson) 为两个多边形。主体沿南面墙轴取局部米制坐标，起点位于 Garden 的 (−354.095, −59.507)，向东旋转 −28°。局部南厅宽 23.73 米，北翼最长边约 82.84 米。圆形图书馆 [VSBL10042](../../References/Buildings/ubcv_subbuildings.geojson) 内外环半径近似 4.49 米与 12.26 米，采用 56 个切面保留中心开口。

[历史结构](GeographicAudit_Structures.json) VBST10650 主屋顶高点 89.73 米，VBST10754 东端低翼 82.70 米，VBST10649 图书馆 82.71 米，基准 78.10 米。HRDEM 显示主体在局部 y≈19 米的高檐约 88 米，后檐约 81 米。东段坡度转向，外挑圆木向前伸出。用沿屋面连续变化的高度函数建立多道双曲板、窄天窗、接缝和圆木，并将南侧厅顶分开处理。未计与当前建筑分离的历史小体量 VBST10471。

## 外观依据

- [UBC 木构建筑资料第 7、8 页](https://livinglabs.ubc.ca/sites/default/files/2022-08/UBC%20Mass%20Timber%20Building%20Profiles%20C%20to%20O.pdf#page=7) 与[项目外景](https://livinglabs.ubc.ca/projects/embodied-carbon-pilot) 显示南厅厚横板、穿出檐口的竖杆、门斗、银色框格、长排明窗和带圆木的悬挑檐。[Built Rain City 摄影组](https://www.builtraincity.com/buildings/2016/9/13/first-nations-longhouse-university-of-bc) 用于入口玻璃、挑檐下部和木平台。[学生报照片](https://ubyssey.ca/culture/ubc-fnhl-residential-school-denialism/) 与[应用科学院活动照片](https://apsc.ubc.ca/event/2025/exploring-indigenous-knowledge-scavenger-hunt) 用于东侧金属屋面、翘起檐口和窗下灰木墙板。
- [2019 年 7 月南面](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_fqBBw&heading=359&pitch=6&fov=84)、[2024 年 8 月 West Mall](https://www.google.com/maps/@?api=1&map_action=pano&pano=85ufTAMQCyDLjy7Itl9ZRw&heading=281&pitch=-8&fov=84) 及[上空视图](https://www.google.com/maps/@49.264822,-123.257196,99a,35y,39.47t/data=!3m1!1e3) 用于南侧五道水平玻璃、场地标牌、北屋面狭长采光带与东端铜色分界。
- [学校图书馆介绍](https://xwi7xwa.library.ubc.ca/about/) 和[到访说明](https://xwi7xwa.library.ubc.ca/about/get-directions/) 说明半地下空间、屋顶木结构和进入方式。[实景照片](https://www.yesmagazine.org/social-justice/2019/03/22/decolonize-western-bias-indigenous-library-books) 展示圆弧形混凝土压边、顶栏、圆柱、玻璃和侧门。屋面木件只按可见结构轮廓估算，无雕刻图案、室内或艺术原件复制。未保存或贴用照片。

## 限制

[入口表](../../References/Buildings/ubcv_building_entraces.geojson) 456 和 1081 位于前厅，141、1107 至 1110 位于南厅，515、1078 至 1080、1111 在其他翼楼。496 位于历史翼楼交接处，隐藏在当前外壳内。采用[路线](../../References/GIS/ubcv_routes.geojson) 6827、6087、6086、6770 和 6470 辅助定位。

**图书馆低处入口仍被地形遮挡。** 图书馆入口 100 和次门 1113、1114 对应位置的现有地形约 82.35 米，比下沉通道约高 4.2 米。保留地表和下层入口位置，未挖开共享地形，新建石质环廊与露天木构可从高处看到。玻璃弧段、斜木长度和通道尺寸均为估算。未建立地下通行、门扇交互或无障碍通行保证。

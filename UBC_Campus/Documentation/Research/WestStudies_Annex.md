# West Mall Annex · 1933 West Mall

[WestStudies_Annex.py](../../Scripts/WestStudies_Annex.py) 注册为 `AuditoriumAnnexMall`，视点为 `WMAXWest`、`WMAXSouth`、`WMAXCourt`。注册名称用于避开已有 `AnnexMall`，本建筑是 WMAX。AUDX A 和 B 单独编入下一期。本期仅归档旧 `BLD_WMAX_*` 和 `WMAX | Campus envelope`。模型尚未测试，未渲染或运行。

## 测绘和照片

- [UBC Facilities](https://facilities.ubc.ca/resources/west-mall-annex/) 记载建造年份 1969 年，室内面积 1,962 平方米。[UBC GIS VBL10283](../../References/Buildings/ubcv_buildings.geojson) 位于 SEC_004_012，街面长 80.362 米、进深 15.54 米。外廊内收 2.911 米，每层室内轮廓面积约 1,015 平方米。以[旧结构 VBST10360](GeographicAudit_Structures.json) 及 HRDEM 为准，平屋顶高 89.01 米，底层外廊 81.449 米、上层 85.238 米均为估值。
- [2016 年 11 月校园摄影](https://gourmet-travelogue.doorblog.jp/archives/46893828.html) 的 School of Community & Regional Planning [正面照片](https://livedoor.blogimg.jp/drkgw2012-gourmet_travelogue/imgs/6/a/6aebd22b-s.jpg) 对应[学院使用的 WMAX 教室及研究空间](https://scarp.ubc.ca/sites/default/files/2022-10/scarp_phd_student_handbook_-_as_of_20221021.pdf#page=29)。照片显示深色支撑、叠板横带、银灰竖木墙、赭黄门窗墙板、斜开气窗、栏杆的浅色顶板和镀锌节点。[2026 年 St. John’s College 办公室位置](https://stjohns.ubc.ca/home-page/contact/) 确认仍在使用。
- [2019 年 7 月 UBC Studios 西侧街面视角](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDag4KVqQE&heading=226&pitch=3&fov=84) 用于双层外廊和向南上升的梯段，中段上端约在 Garden y=8.45 米，下端约在 11.64 米，约有 3 米投影误差。模型中梯上端 5.76 米、下端 11.58 米，以便保留 3.789 米高差及踏步进深。[2018 年 5 月南端](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDag9iTngE&heading=309&pitch=3&fov=84) 可见二层三扇、下层两扇窄窗。[上空视角](https://www.google.com/maps/@49.265323,-123.256934,141a,35y,39.47t/data=!3m1!1e3) 用于南侧屋面小框架。

## 外廊和入口

[入口表](../../References/Buildings/ubcv_building_entraces.geojson) 248、774、1063 至 1077 全在街边轮廓以内，同一立面存在近似重叠的纵向坐标。依据[通道 688、4182、6830](../../References/GIS/ubcv_routes.geojson) 与门位，按 248、774、1063 至 1068 为下层，其余为上层，统一投影到外廊内侧墙面。保留南端转角坡道、中段入口平台和上层梯口。后墙窗数、两端补充楼梯、柱距、构件尺寸与栏杆高度为外观估计，未测量门廊净宽，未复原室内或制作交互门扇。实景资料仅作视觉参照。

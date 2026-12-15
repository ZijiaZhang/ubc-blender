# MacMillan Walk 至 West Mall Annex 路线补面

这五个小组用 [WestStudies_Farm](../../Scripts/WestStudies_Farm.py) 的地形取高和材质工具。保留已有建筑正立面、楼梯、廊道、已有景观和原碰撞，不更换旧体块。补充的路面贴合当前三角网，长椅、立柱等实物另设接触网格。仅作室外表现。尚未渲染或测试。

## 路网与实景

[公共路线](../../References/GIS/ubcv_routes.geojson) 按项目内记录行号定位，[绿地](../../References/GIS/ubcv_landscape_soft.geojson) 采用原始地块号，出入口参考 [建筑门点](../../References/Buildings/ubcv_building_entraces.geojson)。路线不能确定材料和栏杆，以下细节含估算。

- [MacMillanCourtMall](../../Scripts/WestStudies_MacMillanCourt.py)，`MacMillanSouthCourt`、`MacMillanGarden`。VBL10060。保留 [MacMillanMall](WestStudies_MacMillan.md) 南面 54 米的长铺地和西门。向西接 241、245、2701 岔路，向东接 1398 和 2063。按 1504、1516、1519 三角地块与南门 [UBC Studios 2022 年 7 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICujMnr8wE&heading=333&pitch=9&fov=84) 中低密灌丛估算地被。增加路缘、排水箅和木凳，位置待查。
- [CIRSGardenMall](../../Scripts/WestStudies_CIRSGarden.py)，`CIRSGarden`、`CIRSStorefront`。VBL10162。以 [CIRSMall](WestStudies_CIRS.md) 东面 132 和 250 两个凹入门作为起点，地块 1872、1888、1916、1928、1948 约束庭院。参考 [PWL](https://www.pwlpartnership.com/projects/centre-interactive-research-sustainability-cirs) 和 [校方建筑说明](https://cirs.ubc.ca/building/)。小雨篷、栏杆、卵石、座位与灯具为本地推定，保留西侧系统。
- [ServicesYardMall](../../Scripts/WestStudies_ServicesYard.py)，`ServicesYard`、`ServicesLane`。VBL10150、VBL10207。[ServicesWestMall](WestStudies_Services.md) 两处内凹入口的 6890–6892 路线、南侧 6893 及仓库 7577。Google [2018 年 9 月 West Mall](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26113297%2C-123.25275275&heading=230&pitch=-2&fov=84) 显示外露下层条窗、混凝土窗台和金属栏杆。仓库四跨位置依据 [鸟瞰](https://www.google.com/maps/@49.261508,-123.254534,94a,35y,39.47t/data=!3m1!1e3)，门柱与挡轮器为估算。
- [PonderosaCourtMall](../../Scripts/WestStudies_PonderosaCourt.py)，`PonderosaStairs` 和 `PonderosaLane`。VBL10343、VBL10344。按 417 折返，6823 和 6824 连接 C 座平台。UBC Studios [2021 年 8 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIC6kJXNgwE&heading=74&pitch=1&fov=84) 见金属栏杆和混凝土梯。反向约 326° 可见百叶、壁盒、蓝灰色挂板。挂板横竖方向与 [B、C 正面资料](WestStudies_PonderosaEast.md) 不同，未更改已有立面。服务口朝向与护栏位置近似。
- [WestLaneMall](../../Scripts/WestStudies_WestLane.py)，`WestLaneSteps`、`WestLaneGardens`。VBL10228、VBL10283。[Auditorium Annex](WestStudies_Auditorium.md) 两翼间补 2189、2237、2198、1631、2262 号通道。保留 778 和 [WMAX](WestStudies_Annex.md) 688 坡道；仅处理 10668 草坪内侧及 10672 小种植区。巷边灯具和截水带为推定。

没有使用照片作贴图、复原室内或导入人物。

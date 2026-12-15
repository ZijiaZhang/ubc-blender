# University Services 与 Building Operations Storage Shed

[WestStudies_Services.py](../../Scripts/WestStudies_Services.py) 生成 `ServicesWestMall`，对应 `ServicesWest`、`ServicesSouth` 和 `ServicesShed`。替换 USB 与 BOSS 的体块和 Campus envelope。尚未渲染或测试。

- [UBC Archives](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/universityservicecentre/) 说明 2329 West Mall 主楼为 Howard Bingham Hill 1992 年作品。双层办公室与通高工坊共用钢结构，金属板墙，沿 West Mall 和 Agronomy Road 施砖基座。[UBC Facilities 2025 年室外照明更新](https://facilities.ubc.ca/2025/10/03/usb-lighting-renewal-exterior-work-occurring-october-6-8/) 和 [UBC 地图](https://planning.ubc.ca/sites/default/files/2019-11/UBC-ArrivalDir_map-Dec2015.pdf) 提供位置参照。
- [GIS](../../References/Buildings/ubcv_buildings.geojson) VBL10150 的 24 点轮廓与 [VBST10178](GeographicAudit_Structures.json) 顶标高 90.34 米相符。HRDEM 提供 94 至 95 米的两个高区及主屋面的南北向窄脊。以 [752、588、760 号入口](../../References/Buildings/ubcv_building_entraces.geojson) 定位门和两处凹入式檐篷。196、197 号坐标在轮廓内，投影至西侧院落。外墙砖复用 Choi 材料，窗格、钢板颜色、照明、檐篷、门牌、车间装卸口及屋顶设备细节按尺度推定。
- [USB 鸟瞰](https://www.google.com/maps/@49.259977,-123.253901,213a,35y,39.47t/data=!3m1!1e3) 能辨别纵横交叉的斜面玻璃天窗、两座圆形屋顶节点及小矩形采光孔。实景仅作形态参照，天窗分格、坡度与散布位置为估测。
- VBL10207 为 2214 Lower Mall 单层混凝土附属建筑。14 点轮廓、高程 87.225 米和南侧 334 号门来自 UBC GIS 与 VBST10237。高差超过 3 米，地面随西降地形设置。[BOSS 鸟瞰](https://www.google.com/maps/@49.261508,-123.254534,94a,35y,39.47t/data=!3m1!1e3) 支持三段式褐色屋顶、东端开放棚、中央四个开间；西部院落遮挡较多。卷帘、板缝和机具均为推定。未导入照片或室内。

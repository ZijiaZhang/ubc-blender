# v071 · Mercante 露台

Ponderosa Commons West · Maple House，VBL10310 / VSBL10095。6488 University Boulevard，见 [UBC 餐饮处](https://food.ubc.ca/places/mercante/)。[MercantePatio](../../Scripts/WestStudies_MercantePatio.py)（集合 632）沿用 [ArbutusMall](WestStudies_Arbutus.md) 门厅、木雨篷、已有立柱和 UniversityWestWalk 铺地。无旧物件退役。相机 MercanteTables 沿花坛朝东，MercanteApproach 由 West Mall 看向店面。未运行或渲染，待用户检视。

## 实景和模型选择

- 同组校准员直接查看 [Google Street View，2024 年 8 月](https://www.google.com/maps/@?api=1&map_action=pano&pano=NB3ReG0DQ967HBfajDZjNg&heading=165&pitch=-8&fov=84)，并用[同站放大图](https://www.google.com/maps/@?api=1&map_action=pano&pano=NB3ReG0DQ967HBfajDZjNg&heading=147&pitch=-1&fov=32) 辨认四张深色方桌、中央单柱的四支弯脚，以及第二、三桌之间的两叠深色椅子。玻璃入口前有亮黄绿色饰面和洋红边。右侧下行通道的三柱扶手、触觉提示带和花坛压顶仍需按地形细化。
- [UBC 校园规划处，2018 年 12 月 19 日文章](https://planning.ubc.ca/news/how-student-housing-transforming-campus-everyone) 的[封面照片](https://planning.ubc.ca/sites/default/files/styles/hero/public/2019-11/Climate-Action-Landscape-1580_0003_Ponderosa_1_0_0.jpg?itok=c5bg-6Sm) 标注 Ponderosa 2014。图中可见两顶红伞、深灰色薄靠背椅、细管椅架、浅色金属底座、玻璃门左侧绿色面板和靠橱窗的另一组桌椅。复原夏季摆放，采用四张花坛边桌和两张店边桌，24 张椅子含两叠各六张。开放红伞、杯碟和后排座位参照早期照片，不能视为 2024 年全景的逐件清单。未存储参考影像。

## 空间约束

以 [UBC 设施轮廓](../../References/Buildings/ubcv_buildings.geojson)、[步行硬铺 583](../../References/GIS/ubcv_landscape_hard.geojson)、[花坛 2231](../../References/GIS/ubcv_landscape_soft.geojson) 和悬铃木 4215 为控制。采用 EPSG 32610 的项目 Garden 米制坐标。保持第 280 门点 (−275.607, −304.978) 及 [路线](../../References/GIS/ubcv_routes.geojson) 3772 的中心线 y≈−301.92 通畅，避让 5439、5892 两端楼梯和 5660、5661 转折。路线编号从 0 开始。花坛边桌中心 y≈−299.8 至 −299.9，橱窗侧 y≈−303.8。每把椅子按四脚地形取高。仅桌子及椅组设置简单盒碰撞。

全景站位 (49.2638547, −123.2552416) 投影 Garden (−285.265, −288.073)。初读广角照时第四桌估计方向 158°，西端投影越过花坛凹口，放大后可辨该处是扶手。按放大图推测的四桌方向 133°、135°、140°、148°，取 y=−299.55 和当地真北修正 28.19° 交会，x 约为 −281.36、−281.80、−282.87、−284.50。前两桌推算间距比实际桌宽还窄。为容纳座椅并避开楼梯和树位，改为 x=−278.47、−280.36、−282.24、−284.20，向东约 0.3–2.9 m。全景方向是目读值，桌位属于空间拟合。

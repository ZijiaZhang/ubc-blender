"""Build a terrain-only screening register and Street View starting points.

Run from the repo root with .venv/Scripts/python.exe UBC_Campus/Scripts/TerrainRelief.py
No editor, network requests or image capture. Conditions in imagery require separate review.
"""
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path

import numpy as np
from pyproj import Transformer, Geod
import rasterio
from rasterio.features import rasterize
from scipy.ndimage import maximum_filter1d, map_coordinates
from scipy.spatial import cKDTree
import shapely as sh

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "References"
OUT = ROOT / "Documentation/Research/TerrainRelief"
EN = Transformer.from_crs(4326, 32610, always_xy=True)
LL = Transformer.from_crs(32610, 4326, always_xy=True)
GEOD = Geod(ellps="WGS84")
ORIGIN = np.array([481536., 5457152.])
PITCH, CELL = 2, 50
CS, SN = math.cos(math.radians(28)), math.sin(math.radians(28))
GARDEN = np.array([[CS, -SN], [SN, CS]])
LANDING = np.array([10.44009164, 55.54872128])
LAYERS = ("Ground", "South", "Thunderbird", "North", "East", "Shore",
          "Crescent", "Acadia", "Wesbrook", "Research", "Point", "Marine")
VERSIONS = (6, 14, 16, 19, 22, 25, 26, 29, 30, 31, 32, 33)


def read(path):
    return json.loads(path.read_bytes())


def features(name):
    fs = read(REF / (name + ".geojson"))["features"]
    geo = sh.from_geojson([json.dumps(f["geometry"]) for f in fs])
    return sh.transform(geo, EN.transform, interleaved=False), [f["properties"] for f in fs]


def sectors():
    layers = {}
    for v, label in zip(VERSIONS, LAYERS):
        index = read(ROOT / f"Exports/Central/v{v:03d}/Ground/index.json")
        for key in index["files"]:
            if key.startswith("SEC_"):
                i, j = map(int, key.split("_")[1:])
                if (i, j) in layers:
                    raise ValueError(f"Duplicate ground sector {key}")
                layers[i, j] = label
    return layers


def garden(xy):
    return (xy - ORIGIN - LANDING) @ GARDEN


def cell(xy):
    return tuple(map(int, np.floor((xy - ORIGIN) / CELL)))


def gps(xy):
    lon, lat = LL.transform(*xy)
    return lat, lon


class Elevation:
    def __init__(self):
        self.layers = sectors()
        self.boundary = sh.union_all(features("GIS/ubcv_legal_boundary")[0])
        with rasterio.open(REF / "Terrain/dem.tif") as data:
            if data.crs.to_epsg() != 32610 or data.res != (PITCH, PITCH):
                raise ValueError("Expected the project 2 m UTM terrain")
            z = data.read(1)
            land = rasterize([self.boundary], out_shape=data.shape, transform=data.transform).astype(bool)
            e0, n0 = data.xy(0, 0)
            sec_e = (e0 + np.arange(data.width) * PITCH - ORIGIN[0]) // 256 + 5
            sec_n = (n0 - np.arange(data.height) * PITCH - ORIGIN[1]) // 256 + 13
            active = np.isin(sec_e[None, :] * 100 + sec_n[:, None], [i * 100 + j for i, j in self.layers])
            valid = (z != data.nodata) & np.isfinite(z) & active
            self.stats = int(land.sum()), int((land & valid).sum()), int(valid.sum())
            rows, cols = np.nonzero(active)
            y0, x0 = rows.min(), cols.min()
            crop = np.s_[y0:rows.max()+1, x0:cols.max()+1]
            self.z = np.where(valid[crop], z[crop], -np.inf)
            self.first = np.asarray(data.xy(y0, x0))

    def sample(self, points):
        # Bilinear along mapped polylines. Never fill gaps from the closest cell.
        pixel = (points - self.first) / [PITCH, -PITCH]
        return map_coordinates(self.z, pixel.T[::-1], order=1, mode="constant", cval=np.nan)

    def pairs(self, radius, threshold):
        """Maximum rise from each low sample in an exact circular raster neighbourhood."""
        r = radius // PITCH
        z = self.z
        # For each offset row, compute its horizontal maximum for the disk chord.
        # This avoids allocating a height x width x 317 array.
        top = z.copy()
        for j in range(r + 1):
            half = math.isqrt(r*r - j*j)
            row = maximum_filter1d(z, 2*half+1, axis=1, mode="constant", cval=-np.inf)
            if j:
                np.maximum(top[j:], row[:-j], out=top[j:])
                np.maximum(top[:-j], row[j:], out=top[:-j])
            else:
                np.maximum(top, row, out=top)
        yy, xx = np.nonzero(np.isfinite(z) & (top >= z + threshold))
        a, b = np.mgrid[-r:r+1, -r:r+1]
        disk = a*a + b*b <= r*r
        a, b = a[disk], b[disk]
        border = np.pad(z, r, constant_values=-np.inf)
        # Recover the coordinates of the highest actual sample for each pair.
        for start in range(0, len(xx), 4096):
            y, x = yy[start:start+4096], xx[start:start+4096]
            values = border[y[:, None]+a+r, x[:, None]+b+r]
            i = values.argmax(axis=1)
            p = self.first + np.column_stack((x, -y)) * PITCH
            q = p + np.column_stack((b[i], -a[i])) * PITCH
            mid = (p+q)*.5
            dy, dx = a[i], b[i]
            keep = np.ones(len(y), bool)
            # Reject bridges over non-loaded corners or masked shoreline pixels.
            for k in range(1, r):
                keep &= np.isfinite(z[y+np.rint(dy*k/r).astype(int), x+np.rint(dx*k/r).astype(int)])
            yield p[keep], q[keep], mid[keep], z[y, x][keep], top[y, x][keep]


def collect_relief(dtm, cells):
    for radius, threshold in ((20, 3.0), (6, 1.5)):
        for low, high, mid, lo, hi in dtm.pairs(radius, threshold):
            delta = hi-lo
            key = ((mid-ORIGIN)//CELL).astype(int)
            # Sort by cell and descending relief, then keep the peak of each chunk.
            order = np.lexsort((-delta, key[:, 1], key[:, 0]))
            cuts = np.r_[0, np.where(np.any(np.diff(key[order], axis=0), axis=1))[0]+1, len(order)]
            for a, b in zip(cuts[:-1], cuts[1:]):
                i = order[a]
                c = cells[cell(mid[i])]
                c[f"hits{radius}"] = c.get(f"hits{radius}", 0) + b - a
                if radius not in c or delta[i] > c[radius][0]:
                    c[radius] = (float(delta[i]), mid[i], low[i], high[i], float(lo[i]), float(hi[i]))


def collect_doors(dtm, cells):
    doors, data = features("Buildings/ubcv_building_entraces")
    xy = sh.get_coordinates(doors)
    y, x = np.mgrid[-4:5, -4:5]
    for i, p in enumerate(xy):
        if data[i]["STATUS"] != "Current":
            continue
        col, row = np.rint((p - dtm.first)/[PITCH, -PITCH]).astype(int)
        yy, xx = row+y, col+x
        ring = ((dtm.first[0]+PITCH*xx-p[0])**2 + (dtm.first[1]-PITCH*yy-p[1])**2 <= 36)
        ring &= (yy>=0) & (xx>=0) & (yy<dtm.z.shape[0]) & (xx<dtm.z.shape[1])
        z = dtm.z[yy[ring], xx[ring]]
        z = z[np.isfinite(z)]
        if len(z) >= 24 and np.ptp(z) >= 1.2:
            c = cells[cell(p)]
            c.setdefault("doors", []).append((float(np.ptp(z)), i, p, data[i]))


def collect_routes(dtm, cells):
    routes, attrs = features("GIS/ubcv_routes")
    lengths = sh.length(routes)
    use = [i for i, p in enumerate(attrs) if lengths[i] > .01 and p["ROAD_TYPE"] != "Bldg_Inside"
           and (p["PEDESTRIAN_ACCESS"] == "Y" or p["VEHICLE_ACCESS"] == "PUBLIC")]
    sizes = np.ceil(lengths[use]/2).astype(int) + 1
    starts = np.r_[0, sizes.cumsum()]
    owner = np.repeat(use, sizes)
    steps = np.arange(len(owner)) - np.repeat(starts[:-1], sizes)
    frac = steps/np.repeat(sizes-1, sizes)
    points = sh.get_coordinates(sh.line_interpolate_point(routes[owner], frac, normalized=True))
    z = dtm.sample(points)
    for first, end in zip(starts[:-1], starts[1:]):
        i = int(owner[first])
        p = attrs[i]
        if p["PEDESTRIAN_ACCESS"] != "Y" or lengths[i] < 8:
            continue
        # Short overlapping grades along one polyline, never chords between unrelated paths.
        pitch = lengths[i]/(end-first-1)
        span = min(end-first-1, round(10/pitch))
        run = span*pitch
        heights = z[first:end]
        with np.errstate(invalid="ignore"):
            rise = np.abs(heights[span:] - heights[:-span])
        good = np.isfinite(rise) & (rise >= .12*run)
        for start in np.flatnonzero(good):
            if not np.isfinite(heights[start:start+span+1]).all():
                continue
            pos = first+start+span//2
            pt = (points[pos]+points[pos+span%2])*.5
            c = cells[cell(pt)]
            c.setdefault("routes", set()).add(i)
            foot = (float(rise[start]/run), pt, i, float(rise[start]), float(run), p)
            if "foot" not in c or foot[0] > c["foot"][0]:
                c["foot"] = foot
    public = np.asarray([a["JURISDICTION"] != "Private" and a["STAIRS"] != "Y" and
                         (a["PEDESTRIAN_ACCESS"] == "Y" or a["VEHICLE_ACCESS"] == "PUBLIC") for a in attrs])
    mask = public[owner]
    return points[mask], owner[mask], attrs

def district(gx, gy, campus):
    if not campus and (gx < 0 or gy > 420):
        return "GradeCoast"
    if gy < -1060 or gx > 500 and gy < -330:
        return "GradeSouth"
    if gy >= 100:
        return "GradeNorth"
    if gx < -180:
        return "GradeWest"
    return "GradeEast" if gx >= 135 else "GradeCentral"


def camera(target, points, ids, attrs, tree):
    indexes = np.asarray(tree.query_ball_point(target, 22.0), dtype=int)
    if len(indexes):
        d = np.linalg.norm(points[indexes]-target, axis=1)
        penalty = [0 if attrs[ids[i]]["ROAD_TYPE"] in ("Local","Primary Pathway","Sidewalk","Collector")
                   else 5 if attrs[ids[i]]["ROAD_TYPE"] == "Trail" else 2 for i in indexes]
        i = indexes[np.argmin(abs(d-12) + (d<6)*20 + penalty)]
    else:
        i = tree.query(target)[1]
    pos = points[i]
    lat, lon = gps(pos)
    heading = GEOD.inv(lon, lat, *LL.transform(*target))[0] % 360
    link = (f"https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat:.8f}%2C{lon:.8f}"
            f"&heading={heading:.1f}&pitch=-8&fov=84")
    return dict(camera_lat=round(lat,8), camera_lon=round(lon,8),
                camera_m=round(float(np.linalg.norm(pos-target)),2), heading=round(heading,1),
                camera_route_id=int(ids[i]), camera_route=attrs[ids[i]]["NAME"] or attrs[ids[i]]["ROAD_TYPE"],
                street_view=link)


def make_rows(dtm, cells, points, ids, attrs):
    routing = cKDTree(points)
    public = np.asarray([a["VEHICLE_ACCESS"] == "PUBLIC" and
                         a["ROAD_TYPE"] in ("Local", "Collector", "Arterial") for a in attrs])[ids]
    streets, street_ids = points[public], ids[public]
    driving = cKDTree(streets)
    buildings, data = features("Buildings/ubcv_buildings")
    btree = sh.STRtree(buildings)
    roads, names = features("GIS/ubcv_roads_simple")
    named = [i for i, a in enumerate(names) if a["ROADNAME"] or a["NAME"]]
    roads, names = roads[named], [names[i] for i in named]
    roadtree = sh.STRtree(roads)
    rows = []
    for (i,j), c in cells.items():
        a, b = c.get(20), c.get(6)
        door = max(c.get("doors", []), default=None, key=lambda f:f[0])
        foot = c.get("foot")
        flags = []
        if door:
            flags.append("entrance")
        if foot:
            flags.append("steps" if foot[5]["STAIRS"] == "Y" else "route")
        if a:
            flags.append("relief20")
        if b:
            flags.append("relief6")
        if a and a[0]>=8:
            flags.append("high-bank")
        case = door or foot or a or b
        p = case[2] if door else case[1]
        lat, lon = gps(p)
        gx, gy = garden(p)
        e, n = p-ORIGIN
        pt = sh.Point(*p)
        campus = bool(dtm.boundary.covers(pt))
        scope = "campus" if campus else "context"
        area = district(gx, gy, campus)
        k = btree.nearest(pt)
        dist = pt.distance(buildings[k])
        code = data[k]["BLDG_CODE"] or data[k]["BLDG_UID"]
        road = names[roadtree.nearest(pt)]
        sec = int(e//256+5), int(n//256+13)
        cam = camera(p, points, ids, attrs, routing)
        veh = camera(p, streets, street_ids, attrs, driving)
        p1 = (door and door[0]>=1.8 or foot and foot[0]>=.18 or
              (b and b[0]>=3.0 and dist<22 and cam["camera_m"]<22))
        p2 = (door or foot or (a and a[0]>=4 or b and b[0]>=2) and cam["camera_m"]<28)
        rank = "P1" if p1 and (campus or foot) else "P2" if p2 else "P3"
        row = dict(id=f"TR{i+100:03d}-{j+100:03d}",district=area,scope=scope,priority=rank,
                   lat=round(lat,8), lon=round(lon,8),garden_x=round(gx,2),garden_y=round(gy,2),
                   east_m=round(e,2), north_m=round(n,2),sector=f"SEC_{sec[0]:03d}_{sec[1]:03d}",
                   area=road["ROADNAME"] or road["NAME"],building=code,building_m=round(dist,1),
                   relief20_m=round(a[0],3) if a else "",relief6_m=round(b[0],3) if b else "",
                   route_grade_pct=round(foot[0]*100,2) if foot else "",route_id=foot[2] if foot else "",
                   door_relief_m=round(door[0],3) if door else "",door_id=door[1] if door else "",
                   flags="|".join(flags),**cam,
                   layer=dtm.layers.get(sec,""),building_name=data[k]["NAME"],
                   route_type=foot[5]["ROAD_TYPE"] if foot else "",route_run_m=round(foot[4],2) if foot else "",
                   route_rise_m=round(foot[3],3) if foot else "",
                   route_ids="|".join(map(str,sorted(c.get("routes",[])))),
                   door_ids="|".join(str(d[1]) for d in c.get("doors",[])),
                   door_type=door[3]["ENTRANCE_TYPE"] if door else "",
                   door_uid=door[3]["BLDG_UID"] if door else "")
        row.update(target_type="entrance" if door else "route" if foot else "relief20" if a else "relief6",
                   route_lat=round(gps(foot[1])[0],8) if foot else "",
                   route_lon=round(gps(foot[1])[1],8) if foot else "",
                   route_stairs=(foot[5]["STAIRS"] or "unknown") if foot else "",
                   route_jurisdiction=foot[5]["JURISDICTION"] if foot else "",
                   camera_type=attrs[row["camera_route_id"]]["ROAD_TYPE"],
                   road_route_id=veh["camera_route_id"], road_lat=veh["camera_lat"], road_lon=veh["camera_lon"],
                   road_m=veh["camera_m"], road_heading=veh["heading"], road_street_view=veh["street_view"])
        for radius, value in ((20,a),(6,b)):
            for label, coord in (("low",2),("high",3)):
                xy = gps(value[coord]) if value else ["",""]
                row[f"{label}{radius}_lat"] = round(xy[0],8) if value else ""
                row[f"{label}{radius}_lon"] = round(xy[1],8) if value else ""
                row[f"{label}{radius}_z"] = round(value[coord+2],3) if value else ""
            row[f"run{radius}_m"] = round(float(np.linalg.norm(value[3]-value[2])),2) if value else ""
            row[f"hits{radius}"] = c.get(f"hits{radius}",0)
            row[f"scope{radius}"] = ""
            if value:
                ends = sum(dtm.boundary.covers(sh.Point(*xy)) for xy in value[2:4])
                row[f"scope{radius}"] = ("context", "boundary", "campus")[ends]
        rows.append(row)
    return sorted(rows,key=lambda r:(r["priority"],r["district"],r["id"]))


def report(dtm, rows):
    n_land, n_inside, n_loaded = dtm.stats
    scope = Counter(r["scope"] for r in rows)
    targets = Counter(r["target_type"] for r in rows)
    coarse = sum(r["relief20_m"] != "" for r in rows)
    sharp = sum(r["relief6_m"] != "" for r in rows)
    foot = sum(r["route_id"] != "" for r in rows)
    n_doors = len({i for r in rows for i in r["door_ids"].split("|") if i})
    n_routes = len({i for r in rows for i in r["route_ids"].split("|") if i})
    far = sum(r["camera_m"] > 40 for r in rows)
    bands = sorted(set(r["district"] for r in rows))
    lines = [f"""# 温哥华校区高差与街景定位

在本地浏览器打开[交互地图](TerrainReview.html)。可按区域、优先级、道路或建筑搜索，点选标记后打开街景。分区笔记包括[中央](GradeCentral.md)、[西区](GradeWest.md)、[东区](GradeEast.md)、[北区](GradeNorth.md)、[南区](GradeSouth.md)及[海岸](GradeCoast.md)。

[分区定位表](TerrainRelief.csv)收录 **{len(rows):,} 个 50 米网格**。以每格的主观察目标计，{scope["campus"]} 个位于 UBC 法定边界内，{scope["context"]} 个在边界外的已加载地形上。每个网格提供一条步道或道路上的街景请求，另附一条公共道路备用请求。

**街景链接只给出建议位置和朝向。** 地图可能吸附到邻近车道、不同楼层或较早的照片。逐点核实需要记录实际全景 ID、日期、相机位置和能看到的地物。近路请求有 {far} 个距目标超过 40 米，主要位于陡岸和林地，树木、建筑和坡顶都可能挡住视线。空白、遮挡和远景均不能证明实景符合模型。

## 分区

| 分区 | 校内 | 边界外 | P1 | P2 | P3 | 合计 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |"""]
    for area in bands + ["合计"]:
        subset = [r for r in rows if r["district"] == area or area == "合计"]
        count = Counter(r[k] for r in subset for k in ("scope","priority"))
        totals = [count[k] for k in ("campus","context","P1","P2","P3")] + [len(subset)]
        lines.append("| " + area + " | " + " | ".join(map(str, totals)) + " |")
    lines.append(f"""
各区按主观察目标的花园坐标划分，便于并行查阅。先在边界外的点中，将满足 x < 0 或 y > 420 的点分入 GradeCoast。其余点依次按 y < −1060 或同时满足 x > 500、y < −330 归入 GradeSouth，y ≥ 100 归入 GradeNorth，x < −180 归入 GradeWest，x ≥ 135 归入 GradeEast，其余归入 GradeCentral。分区名称没有地籍含义。

## 每区的高值样例

同格可能有多个目标。表中街景指向该格的主目标，核查次要目标时需按 CSV 中的高低点或路线坐标调整朝向。临近建筑只作定位，距离较大时以坐标为准。

| 分区 | 入口周边最大高差 | 步行线最大坡度信号 | 20 米内最大高差 |
| --- | --- | --- | --- |""")
    for area in bands:
        fields = []
        for key, unit in (("door_relief_m"," m"), ("route_grade_pct","%"), ("relief20_m"," m")):
            r = max((r for r in rows if r["district"] == area and r[key] != ""),
                    key=lambda r: r[key], default=None)
            if r is None:
                fields.append("—")
                continue
            label = r["building"] if r["building_m"] < 60 else r["area"]
            fields.append(f'[{r["id"]}]({r["street_view"]}) {label} · {r[key]:.2f}{unit}')
        lines.append("| " + area + " | " + " | ".join(fields) + " |")
    lines.append(f"""
## 筛选方法

读取 v006 至 v033 的 {len(dtm.layers)} 个有效地形分区索引，跳过被 v006 替代的 v005。2 米 DTM 共有 {n_loaded:,} 个有效格点中心落在这些分区。UBC 法定多边形覆盖 {n_land:,} 个格点中心，其中 {n_inside:,} 个已加载且有效。裁去无数据区与未加载分区，不用海平面填补缺失值。

| 标记 | 规则 | 命中网格 |
| --- | --- | ---: |
| relief20 | 每个低点查找水平距离 ≤20 米的最高有效格点，上升 ≥3 米 | {coarse} |
| relief6 | 同法，距离 ≤6 米，上升 ≥1.5 米 | {sharp} |
| route / steps | 标有可步行的室外 UBC GIS 路线，沿单条折线约 10 米内绝对升降与路长之比 ≥12% | {foot} |
| entrance | 当前入口点为圆心，6 米半径范围内最高与最低格点相差 ≥1.2 米，至少 24 个有效格点 | {targets["entrance"]} |

地形高差以所选高低点的中点归格，每个尺度保留一对高差最大的样本。道路按每段不超过 2 米取样，双线性插值后沿同一条线滑动约 8–12 米，短于 8 米的线不单独计算坡度。步行线按该段路程中点归格。共命中 {n_routes} 条步行线及 {n_doors} 个入口。门前的地下坡道、台阶、挡墙、桥面或后期施工都可能导致裸地高差与实际通行面不同。步行标记不能用来判定无障碍条件。高差大于等于 8 米的 20 米样本另标 high-bank，地形信号本身无法判定挡墙材质或天然陡岸。

一格只选一个主观察目标。优先采用高差最大的入口，其次采用坡度最大的步行段，再依次采用 20 米、6 米条件下高差最大的一对格点的中点。主目标不一定与同格其余极值重合。空白数值表示没有达到该项门槛。高低点、坡度与高差均来自地面模型，局部人工台阶、廊桥、建成后的地面调整和引擎实际碰撞另需核对。

1. **P1** 用于入口周边高差 ≥1.8 米、步行线坡度 ≥18%，或 6 米内高差 ≥3 米且主目标距建筑不足 22 米、距建议观察点不足 22 米的网格。边界外仅在同时命中步行线时列为 P1。
2. **P2** 覆盖其余入口和步行线，以及距建议观察点不足 28 米且 20 米内高差 ≥4 米或 6 米内高差 ≥2 米的目标。
3. **P3** 保留其余信号，包含没有近路视角的岸坡。优先级代表查阅顺序，无法据此认定地形出错。

## 定位字段

- `id` 按东、北坐标所在的 50 米网格编号，两项分别加 100。例如 TR099-099 代表局部东、北坐标均在 [−50, 0) 米。原点为 EPSG:32610 的 481536 E、5457152 N。`east_m`、`north_m` 是相对原点的米数。UE 水平坐标 X = north_m × 100，Y = east_m × 100。花园坐标另有 28° 旋转。
- `scope` 由主目标是否落在 UBC 法定边界内决定。`scope20` 和 `scope6` 分别按高低两端判定，两端分居界线两侧时记为 boundary。`area` 取最近的有名道路，`building` 与 `building_m` 取最近建筑轮廓及水平距离。
- `lat`、`lon` 为主目标。另列步行段中心 `route_lat`、`route_lon` 和高低点经纬度。`run20_m`、`run6_m` 是高低点实际水平距离，`hits20`、`hits6` 是归入该格的低点样本数。高程采用 CGVD2013 米。数值位数用于复现，未实测厘米精度。
- `door_id`、`route_id` 是该项极值对应的 UBC GeoJSON 要素下标，从 0 起计。`door_ids`、`route_ids` 列出命中的全部下标。`steps` 只在最陡路线明确标记楼梯时出现。路线未标楼梯仍可能存在台阶。
- `street_view` 从允许步行或公共车辆的非私有、非室内、未标楼梯路线采样，优先选择 22 米内、距目标约 12 米的观察点，兼顾道路类型。无近路时用最近路线。`road_street_view` 仅使用公共车行道路。方位角由 WGS84 大地线计算，正北为 0°，顺时针增加。请求俯角 8°、水平视场 84°，未检查遮挡或影像覆盖。

## 复现与来源

仓库根目录运行 `.\\.venv\\Scripts\\python.exe -B UBC_Campus\\Scripts\\TerrainRelief.py`，只重建本表和说明。需要 NumPy、SciPy、Rasterio、Shapely 2.1 以上和 pyproj。

- [NRCan 高分辨率高程镶嵌](https://open.canada.ca/data/en/dataset/0fe65119-e96e-4a57-8bfe-9d9245fba06b) 的 [dem.tif 与本地年代说明](../Terrain.md)。当地格点与 2016 年 LiDAR 一致，近期建设可能已改变地面。Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada/).
- [UBC Geodata](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) 的[道路、步道、边界](../../References/GIS/UBC_manifest.json)与[建筑、入口](../../References/Buildings/manifest.json)。项目保留 [PDDL 1.0 说明](../../References/Buildings/README.md)。""")
    OUT.with_suffix(".md").write_text("\n".join(lines)+"\n", encoding="utf-8", newline="\n")


def main():
    dtm = Elevation()
    cells = defaultdict(dict)
    collect_relief(dtm,cells)
    collect_doors(dtm,cells)
    samples = collect_routes(dtm,cells)
    rows = make_rows(dtm,cells,*samples)
    with OUT.with_suffix(".csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    report(dtm,rows)
    print(dtm.stats, len(rows), Counter((r["district"],r["priority"]) for r in rows))


if __name__ == "__main__":
    main()

"""Publish the v071 prop field guide as one offline HTML file.

Read production anchors, not the coordinates Google reports for its cameras.
The diagram is a location index. It contains no downloaded photography.
"""
from pathlib import Path
import json
import shapely as shp
from Geo import read, parts

BASE = Path(__file__).resolve().parents[1]
EXPORTS = BASE / "Exports/Central"
DOC = BASE / "Documentation"
PANO = "https://www.google.com/maps/@?api=1&map_action=pano&"

# Ordered by the v071 tour, then by proposed work. All bearings in the
# links are Google geographic headings rather than Garden-frame bearings.
ROWS = [
    ("彩虹墙下的野餐桌","University Commons","CommonsPicnic","CommonsBenches","2022.06",
     "pano=CIHM0ogKEICAgICOh8-iFA&viewpoint=49.2667709%2C-123.2509568&heading=76&pitch=-16&fov=89",
     "铺地上原有三组长桌。按街景中的五组规模补两组带连凳的木桌，留出草坪和主要步行线。桌子可移动，摆位按现有场地调整。"),
    ("咖啡店东侧外摆","Central · JJ Bean","CentralPatioEast","CentralPatioSouth","2022.06",
     "pano=CIHM0ogKEICAgICOh--MowE&heading=286.96&pitch=7&fov=84",
     "保留南侧桌椅，沿东侧玻璃转角补三张白桌、六把蓝绿色座椅和一块折叠店牌。窄边留给店门与路人。"),
    ("餐厅露台","Ponderosa · Mercante","MercanteTables","MercanteApproach","2024.08",
     "pano=NB3ReG0DQ967HBfajDZjNg&heading=165&pitch=16&fov=84",
     "隔着绿篱能看见露台。补上方桌、弧形金属桌脚及两摞收起的椅子。两把红伞参考校方夏季照片，季节和具体位置会变。"),
    ("旗杆广场西缘","Flag Pole Plaza","FlagDirectory","FlagCanopy","2024.08",
     "pano=sFzdr050hncebWy_460mUw&heading=300&pitch=0&fov=24",
     "面向玫瑰园，左侧可见弧顶雨棚和蓝顶导览牌。补在广场边缘，保留旗杆正前方的视线。"),
    ("医院后勤巷","Hospital Lane","HospitalService","HospitalApron","2023.05",
     "pano=f3tlLMqRVtCZf8axZ3ohiw&heading=48&pitch=0&fov=82",
     "用装卸口边的网板、墙灯、管线和路边设施打断长墙。位置依据两侧的固定开口，可移动的装卸设备仅代表拍摄时的使用状态。"),
    ("土木楼北门","Civil & Mechanical Engineering","CivilCycles","CivilHedge","2018.10",
     "pano=8sk0Mp8t16OWnm81CEH6Ww&viewpoint=49.2627882%2C-123.249377&heading=152&pitch=-5&fov=77",
     "入口绿篱旁能看到几辆车轮和车把交错的自行车。保留原有蓝色轮桶和入口台阶，停车数量按旧街景估算。"),
    ("东街路牌与装卸口","East Mall · Applied Science Lane","EastLaneBlade","DesignLoading","2024.08",
     "pano=cMRdS0Xn59wqjTxkka-D1Q&heading=343&pitch=-6&fov=92",
     "已有红色过街面、灯杆和路桩。补车道路名牌。第二个机位在工程设计中心西侧，依据另一处街景处理装卸标识与检修盖。"),
    ("共享单车停靠点","Orchard Commons","OrchardDocks","OrchardBikesSide","2024.08",
     "pano=UZVWu3cBzU2GBVBidREAiQ&viewpoint=49.25993131%2C-123.25097945&heading=242&pitch=-7&fov=84",
     "原有 23 个停靠座。街景可辨认至少两辆红车，多数空位留空。模型布置五辆，车尾朝向 Agronomy Road。"),
    ("体育场入口车架","Thunderbird Stadium","StadiumCycles","StadiumApron","2024.08",
     "pano=SKsqKLrQbkVhwthbqlVQsQ&heading=176.65&pitch=10.21&fov=84",
     "石墙前补两排银色车架和五辆车。前排能数出十个环，后排按前排估算，共二十个。保留原有停车线、树池和入口通道。"),
    ("公交总站北出口","UBC Exchange","TransitPlaza","TransitBus","2022.06",
     "pano=CIHM0ogKEICAgICOh9-LrwE&viewpoint=49.2678575%2C-123.2472934&heading=176&pitch=2&fov=85",
     "优先看分叉的白色地面箭头、双停车牌、折线短护栏和红黄消防栓。已有站棚、长椅和通道，无需重建站台。"),
    ("无障碍停车位旁","Totem Park · South","PavilionArrival","","2024.08",
     "pano=8GvxI2i7tAG0abOy0jiA6A&heading=278.63&pitch=2&fov=76",
     "从门前转向南侧环路，核对无障碍停车牌、过街条纹和路缘开口。开口涉及地形及步行碰撞，单独处理。"),
    ("西北角小店门前","Strangway","StrangwayWest","StrangwayBoulevard","2024.08",
     "pano=yACRe_qr6zs0gkpwAxIIcQ&heading=155&pitch=4&fov=84",
     "可补白色外摆桌椅，先核对现有固定长凳与转角铺地。店铺更替频繁，招牌位置与商户需分开核实。"),
    ("球场东侧入口","Gerald McGavin Rugby Centre","RugbyCentre","","2019.07",
     "pano=exawqZiaN2M1z7TFBuX31w&heading=221.08&pitch=4.32&fov=84",
     "从木格栅绕向东头，核对红色消防栓、黄漆路缘、修剪绿篱与场门。不要占用露台台阶。"),
    ("停车楼网墙下","Fraser River Parkade","FraserParkWest","","2024.08",
     "pano=btk2zo7YWDbNeGusQ_ar6A&heading=67&pitch=10&fov=84",
     "沿停车楼铁网布置分段蕨类与深色覆盖土，露出已有栏杆、信号牌和车道口。林下品种仍需确认。"),
    ("西街转角的停车架","West Mall × Memorial","WestEdgeCrossing","","2019.07",
     "viewpoint=49.26680604%2C-123.2573275&heading=238&pitch=-7&fov=84",
     "已有八个车架、长椅和垃圾箱。可以选少数空架放自行车，按通行净宽调整。实景不能确认固定停车数。"),
]


def paths(layer, bounds):
    lines = layer == "roads_simple"
    segments = []
    for attr, shape in read(layer):
        if not shape.intersects(bounds):
            continue
        shape = shape.intersection(bounds).simplify(1.1 if lines else .85)
        for g in parts(shape,"LineString" if lines else "Polygon"):
            if not lines and g.area < 6:
                continue
            for ring in ([g] if lines else [g.exterior,*g.interiors]):
                xy = " ".join(f"{round(x)},{round(-y)}" for x,y,*_ in ring.coords)
                segments.append("M"+xy+("" if lines else "Z"))
    return "".join(segments)


def anchors():
    wanted = {r[2] for r in ROWS}
    result = {}
    for n in range(71,19,-1):
        folder = EXPORTS / f"v{n:03}"
        edition = json.loads((folder/"Edition.json").read_text(encoding="utf-8-sig"))
        for tag, source, names in edition["studies"]:
            hits = wanted.intersection(names)
            if not hits:
                continue
            data = json.loads((folder/tag/(tag+".json")).read_text(encoding="utf-8-sig"))
            for view in hits:
                x,_,z = data["cameras"][view][0]
                result[view] = [round(x),round(z),source,n]
                wanted.remove(view)
    if wanted:
        raise ValueError("No released camera for "+str(wanted))
    return result


def main():
    sites = anchors()
    cards = []
    for name, area, cam, side, date, query, info in ROWS:
        x, y, source, n = sites[cam]
        cards.append(dict(name=name,area=area,cam=cam,side=side,date=date,
                          href=PANO+query,info=info,x=x,y=y,added=n==71,
                          source="Research/"+source+".md" if (DOC/"Research"/(source+".md")).is_file()
                          else "../Scripts/"+source+".py"))
    # North is up. Map units are metres in the local UTM frame.
    xs,ys = [v[0] for v in sites.values()],[v[1] for v in sites.values()]
    bounds = shp.box(min(xs)-900,-max(ys)-550,max(xs)+900,-min(ys)+550)
    layers = {k:paths(k,bounds) for k in ("legal_boundary","landscape_hard","roads_simple","buildings")}
    template = Path(__file__).with_suffix(".html.in").read_text(encoding="utf8")
    output = template.replace("__LAYERS__",json.dumps(layers)).replace(
        "__SITES__",json.dumps(cards,ensure_ascii=False))
    (DOC/"StreetProps.html").write_text(output,encoding="utf8",newline="\n")
    print(len(cards),"prop locations published")


if __name__ == "__main__":
    main()

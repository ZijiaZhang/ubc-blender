"""Render an offline campus terrain register. Run after TerrainRelief.py.

Uses only the project snapshots. No third-party map tiles or panorama imagery.
"""
import base64
from collections import Counter
import csv
import json

import numpy as np
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from scipy.ndimage import gaussian_filter
import shapely as sh

from TerrainRelief import Elevation, EN, ORIGIN, OUT, PITCH, features

DISTRICTS = {
    "GradeCentral": "校园中轴", "GradeNorth": "北校区", "GradeWest": "西校区",
    "GradeEast": "东校区", "GradeSouth": "南校区及东南片区", "GradeCoast": "沿海陡岸",
}
OUTPUT = OUT.with_name("TerrainReview.html")


def relief_image(dtm):
    """A small muted hypsometric raster with synthetic NW illumination."""
    z = dtm.z[::2, ::2]
    live = np.isfinite(z)
    # Normalised smoothing avoids artificial scarps on the edge of loaded sectors.
    weight = gaussian_filter(live.astype("f"), 1.0)
    smooth = gaussian_filter(np.where(live, z, 0.0), 1.0) / np.maximum(weight, 1e-5)
    v, u = np.gradient(smooth, 2*PITCH)
    shade = np.clip(34*(u+v) - 20*np.hypot(u,v), -55., 17.)
    color = np.array([205,223,208]) + np.clip(smooth[..., None]/102,0,1)*np.array([34,19,19])
    rgb = np.clip(color+shade[...,None],0,255).astype("uint8")
    rgb[~live] = [225,232,230]
    with MemoryFile() as output:
        with output.open(driver="PNG",width=z.shape[1],height=z.shape[0],count=3,
                         dtype="uint8",transform=from_origin(
                             *dtm.first, 2*PITCH, 2*PITCH)) as image:
            image.write(rgb.transpose(2,0,1))
        png = base64.b64encode(output.read()).decode("ascii")
    x,y = dtm.first-ORIGIN
    return [x-PITCH,y+PITCH,z.shape[1]*PITCH*2,z.shape[0]*PITCH*2,png]


def segments(geom, tolerance):
    result = []
    for item in sh.get_parts(geom.simplify(tolerance, preserve_topology=True)):
        for line in sh.get_rings(item) if item.geom_type == "Polygon" else (item,):
            xy = sh.get_coordinates(line)
            result.append(np.round(xy-ORIGIN,1).ravel().tolist())
    return result


def vectors(dtm):
    roads, _ = features("GIS/ubcv_roads_simple")
    footprints, buildings = features("Buildings/ubcv_buildings")
    paths, attrs = features("GIS/ubcv_routes")
    r = [seg for geom in roads for seg in segments(geom, 1.0)]
    b = [seg for geom in footprints for seg in segments(geom, .35)]
    labels = []
    for geom, data in zip(footprints, buildings):
        xy = geom.representative_point()
        labels.append([round(xy.x-ORIGIN[0],1), round(xy.y-ORIGIN[1],1),
                       data["BLDG_CODE"] or data["BLDG_UID"],round(geom.area)])
    labels.sort(key=lambda a:-a[3])
    walks, stairs = [], []
    for geom, data in zip(paths,attrs):
        if data["PEDESTRIAN_ACCESS"] == "Y" and data["ROAD_TYPE"] != "Bldg_Inside":
            (stairs if data["STAIRS"] == "Y" else walks).extend(segments(geom, .55))
    return dict(roads=r, buildings=b, labels=labels, boundary=segments(dtm.boundary,.1),
                walks=walks, stairs=stairs, relief=relief_image(dtm),
                roadCount=len(roads), buildingCount=len(buildings))


def index():
    with OUT.with_suffix(".csv").open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or len(set(r["id"] for r in rows)) != len(rows):
        raise ValueError("Expected nonempty unique terrain grid IDs")
    if set(r["district"] for r in rows) != set(DISTRICTS):
        raise ValueError("District names differ from the field notes")
    for r in rows:
        x,y = float(r["east_m"]),float(r["north_m"])
        for key in ("street_view","road_street_view"):
            if not r[key].startswith("https://www.google.com/maps/@?"):
                raise ValueError(f"Invalid request in {r['id']}")
        if r["priority"] not in ("P1","P2","P3") or r["scope"] not in ("campus","context"):
            raise ValueError(f"Unexpected group for {r['id']}")
        r["x"],r["y"] = x,y
        for key in ("camera","road"):
            e,n = EN.transform(float(r[key+"_lon"]),float(r[key+"_lat"]))
            r[key+"_xy"] = [round(e-ORIGIN[0],2),round(n-ORIGIN[1],2)]
    print("Targets",len(rows))
    for name in ("district","scope","priority"):
        print(name,dict(Counter(r[name] for r in rows)))
    return rows


PAGE = r"""<!doctype html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UBC · 地形与街景核查地图</title>
<style>
:root{--ink:#163938;--teal:#12675e;--dim:#526b6a;--border:#d9e1dc;--paper:#fbfcf9;--p1:#c84324;--p2:#9b6311;--p3:#3f6b89;color-scheme:light}
*{box-sizing:border-box}
body{margin:0;background:#ecf0eb;color:var(--ink);font:14px/1.45 "Segoe UI","Microsoft YaHei UI","PingFang SC",sans-serif;font-variant-numeric:tabular-nums}
main{display:flex;flex-direction:column;height:100vh;height:100dvh}
header,.filters,.stack,.title,.legend,.nav,.buttons,.source,.numbers,.pills{display:flex;align-items:center}
header{background:#103e3c;color:#fff;justify-content:space-between;padding:14px 22px}
header svg{margin-right:14px;flex:none}
h1,h2,p{margin:0}
h1{font-size:20px;line-height:1.3;font-weight:600;letter-spacing:.04em}
small,.small{font-size:12px}
header small{color:#b8d8d1;text-transform:uppercase;letter-spacing:.12em;font-size:10px}
a{color:var(--teal);text-underline-offset:3px}
a:hover{color:var(--ink)}
header a{color:#e6f5ed;text-decoration:none;font-size:13px}
header a:hover{color:#fff;text-decoration:underline}
header nav{display:flex;gap:18px;align-items:center}
button,input,select,.button{background:#fff;color:inherit;font:inherit;border-radius:7px;border:1px solid #cbd8d2;min-height:36px;padding:7px 11px}
button,select,.button{cursor:pointer}
button:hover,.button:hover{border-color:#63988e;background:#edf6f3}
:focus-visible{outline:3px solid #31998b;outline-offset:2px}
button:disabled{opacity:.45;cursor:auto}
.filters{padding:11px 18px;gap:9px;background:var(--paper);border-bottom:1px solid var(--border);flex-wrap:wrap}
.filters input{flex:1;min-width:195px;max-width:410px}
.filters select{max-width:210px}
.filters #number{margin-left:auto;color:var(--dim);white-space:nowrap;font-size:13px}
#number b{font-size:17px;color:var(--teal)}
.layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(345px,28vw);min-height:0;flex:1}
.map{position:relative;isolation:isolate;background:#e1e8e6;overflow:hidden;min-height:260px}
canvas{position:absolute;display:block;width:100%;height:100%;touch-action:none;cursor:grab}
.card{background:rgba(255,255,252,.96);border-radius:9px;box-shadow:0 2px 10px #143f3920,0 0 0 1px #103e3c16}
.controls{position:absolute;right:16px;top:18px;display:flex;flex-direction:column;overflow:hidden}
.controls button{border-radius:0;border-width:0 0 1px 0;font-size:19px;line-height:20px;min-width:40px;font-weight:600}
.controls button:last-child{font-size:12px;border:0}
.legend{position:absolute;left:16px;top:18px;gap:12px;padding:9px 12px;font-size:12px;pointer-events:none}
.dot{display:inline-block;border-radius:50%;width:9px;height:9px;margin-right:5px;background:var(--c)}
.line{display:inline-block;width:16px;border-top:2px solid #15756a;vertical-align:middle;margin-right:5px}
.scale{position:absolute;left:16px;bottom:14px;font-size:12px;pointer-events:none;padding:6px 9px}
#rule{height:6px;border:solid var(--ink);border-width:0 1.5px 1.5px;margin-bottom:2px}
.north{position:absolute;right:21px;bottom:26px;font:bold 13px monospace;text-align:center;pointer-events:none}
.north svg{display:block}
.caption{position:absolute;bottom:15px;left:50%;transform:translateX(-50%);font-size:12px;white-space:nowrap;padding:6px 11px;pointer-events:none;color:var(--dim)}
#tip{position:absolute;z-index:2;background:#113835;color:white;border-radius:6px;padding:7px 11px;pointer-events:none;font-size:12px;max-width:240px;white-space:pre-line}
aside{min-height:0;overflow:auto;border-left:1px solid #c9d6d1;background:var(--paper);padding:18px 20px}
.nav{gap:7px;padding-bottom:14px;border-bottom:1px solid var(--border)}
.nav span{flex:1;font-size:13px}
.nav button{padding:4px 8px;min-height:30px;font-size:12px}
.pills{gap:6px;margin-top:18px;flex-wrap:wrap}
.pill{padding:3px 8px;border-radius:4px;background:#e8efeb;font-size:12px}
#pr{color:#fff;font-weight:700}
#uid{font:600 13px Consolas,monospace;margin-left:auto}
h2{font-size:22px;line-height:1.24;margin:10px 0 4px;overflow-wrap:anywhere}
.muted{color:var(--dim)}
#address{margin-bottom:14px}
#metrics{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:14px 0 12px}
.stat{border:1px solid var(--border);background:#fff;border-radius:8px;padding:10px 12px}
.stat span{display:block;font-size:12px;color:var(--dim)}
.stat b{display:block;font-size:22px;font-weight:600;line-height:1.45}
.stat small{font-size:11px;color:var(--dim)}
#point{line-height:1.6;font-size:13px}
.buttons{gap:8px;flex-wrap:wrap;margin:13px 0 8px}
.button{display:block;text-decoration:none;text-align:center;font-weight:500;flex:1;min-width:110px}
.primary{background:var(--teal);border-color:var(--teal);color:#fff}
.primary:hover{background:#0b4e47;color:white}
#pin,#meta{white-space:pre-line;line-height:1.65}
details{margin-top:13px;padding:11px 0;border-top:1px solid var(--border);font-size:13px}
summary{cursor:pointer;font-weight:600;padding-bottom:5px}
#local{display:inline-block;font-size:13px;margin-top:10px}
.notice{margin-top:15px;background:#f5eedb;color:#564926;border-left:3px solid #ac8233;padding:10px 12px;font-size:12px;line-height:1.6}
.source{border-top:1px solid var(--border);background:var(--paper);padding:6px 16px;font-size:11px;justify-content:space-between;gap:10px;color:var(--dim)}
#empty{padding:24px 0}
@media(max-width:900px){.layout{grid-template-columns:minmax(0,1fr) 326px}.caption{display:none}.legend{gap:8px;flex-wrap:wrap;max-width:calc(100% - 100px)}.filters{padding:8px}.source{flex-wrap:wrap;gap:0}}
@media(max-width:720px){
main{height:auto}header{padding:12px}header svg,header small,.source span:first-child{display:none}header nav{gap:9px}h1{font-size:16px}
.layout{display:block}.map{height:50vh;height:50dvh}aside{border-left:0;border-top:1px solid var(--border);overflow:visible}
.filters input{min-width:100%;max-width:none}.filters{gap:5px}.filters select{font-size:12px;flex:1;min-width:0;padding:6px 4px}
.filters #number{margin-left:5px;font-size:12px}.legend{left:12px;top:12px;padding:6px 9px;font-size:11px}.controls{right:10px;top:12px}
}
</style>
</head>
<body>
<main>
<header>
<div class="title"><svg width="41" height="41" viewBox="0 0 42 42" fill="none" stroke="#b9e0c9" stroke-width="1.55" aria-hidden="true"><path d="M2 14C9 1 28 0 32 11S46 24 34 34 11 41 5 32 8 24 2 14Z"/><path d="M7 15C13 7 25 5 28 14S39 23 31 30 14 36 10 30 12 22 7 15Z"/><path d="M13 16Q20 8 25 18T25 28Q17 33 15 25Z"/><ellipse cx="20" cy="21" rx="2.7" ry="3.8"/></svg>
<div><h1>UBC 校园高差地图</h1><small>Vancouver · Point Grey</small></div></div>
<nav><a href="TerrainRelief.md" target="_blank">筛选依据 ↗</a><a href="TerrainRelief.csv" download>下载表格 ↓</a></nav>
</header>
<section class="filters" aria-label="筛选候选点">
<input id="q" type="search" aria-label="搜索" placeholder="搜索编号、建筑、道路，如 IRSC 或 TR099-099">
<select id="district" aria-label="分区"><option value="">全部分区</option></select>
<select id="priority" aria-label="优先级"><option value="">全部优先级</option><option>P1</option><option>P2</option><option>P3</option></select>
<select id="scope" aria-label="校园法定边界"><option value="">校内及周边</option><option value="campus">校内</option><option value="context">边界外</option></select>
<select id="kind" aria-label="筛选依据"><option value="">全部类型</option><option value="entrance">入口附近</option><option value="route">步行路线</option><option value="steps">标明楼梯</option><option value="relief20">20 米高差</option><option value="relief6">6 米高差</option><option value="high-bank">高岸坡</option></select>
<button id="clear">重置</button><span id="number" aria-live="polite"></span>
</section>
<section class="layout">
<div class="map">
<canvas id="map" tabindex="0" aria-label="高差候选点地图。用方向键移动，用加号、减号缩放。"></canvas>
<div class="legend card"><span><i class="dot" style="--c:var(--p1)"></i>P1 优先</span><span><i class="dot" style="--c:var(--p2)"></i>P2</span><span><i class="dot" style="--c:var(--p3)"></i>P3</span><span><i class="line"></i>校园边界</span></div>
<div class="controls card"><button id="plus" aria-label="放大">+</button><button id="minus" aria-label="缩小">−</button><button id="fit">全览</button><button id="locate">定位</button></div>
<div class="north">N<svg width="24" height="33" viewBox="0 0 24 33" aria-hidden="true"><path fill="#163938" d="M12 1L2 31L12 25L22 31Z"/><path fill="#e7eeec" d="M12 5L12 24L20 29Z"/></svg></div>
<div class="scale card"><div id="rule"></div><div id="distance"></div></div>
<div class="caption card">滚轮缩放 · 拖动平移 · 点选查看详情</div>
<div id="tip" hidden></div>
</div>
<aside>
<div class="nav"><span id="index"></span><button id="prev" aria-label="上一处">← 上一处</button><button id="next" aria-label="下一处">下一处 →</button></div>
<p id="empty" hidden>没有符合条件的网格。清空搜索或放宽筛选条件。</p>
<section id="details">
<div class="pills"><span class="pill" id="pr"></span><span class="pill" id="zone"></span><span class="pill" id="bd"></span><span id="uid"></span></div>
<h2 id="place"></h2>
<p id="address" class="muted small"></p>
<div id="metrics"></div>
<p id="point"></p>
<div class="buttons"><a class="button primary" target="_blank" rel="noopener noreferrer" id="near">近路街景 ↗</a><a class="button" target="_blank" rel="noopener noreferrer" id="road">车行道街景 ↗</a></div>
<p id="pin" class="muted small"></p>
<a id="local" target="_blank">本区街景核查笔记 ↗</a>
<details><summary>坐标与来源编号</summary><p class="muted small" id="meta"></p></details>
</section>
<section class="notice"><strong>高差是核查线索。</strong> 地面数据约为 2016 年，可能跨越挡墙、桥面或已改建区域。坡度信号不能当作通行面实测值。街景按钮会联网请求附近照片，实际落点与拍摄日期以 Google 地图为准。各点的核实情况见分区笔记。</section>
</aside>
</section>
<footer class="source"><span id="provenance"></span><span>离线底图 · UBC Geodata (PDDL) · NRCan HRDEM (<a href="https://open.canada.ca/en/open-government-licence-canada/" target="_blank" rel="noopener noreferrer">OGL Canada</a>)</span></footer>
</main>
<script type="application/json" id="payload">@@DATA@@</script>
<script>
'use strict';
const el=id=>document.getElementById(id), d=JSON.parse(el('payload').textContent);
const map=el('map'), ctx=map.getContext('2d'), tip=el('tip'), palette={P1:'#c84324',P2:'#9b6311',P3:'#3f6b89'};
const controls=['q','district','priority','scope','kind'];
const kinds={entrance:'入口',route:'步行线',steps:'楼梯',relief20:'20 米高差',relief6:'6 米高差'};
const basemap=new Image(), [leftEdge,topEdge,imgWidth,imgHeight,png]=d.relief;
let width=0,height=0,ratio=1,cx=0,cy=0,scale=.2,chosen,visible=[],dots=[],redrawing=false;
const inside=x=>x.scope==='campus';
const hits=x=>x.trim().toLowerCase().replace(/\s+/g,' ');
for(const p of d.rows){
    p.filter=hits([p.id,p.building,p.building_name,p.door_uid,p.area,p.camera_route,p.sector,
        d.districts[p.district],p.district,p.route_type,p.route_ids,p.door_ids].join(' '));
}
for(const [k,v] of Object.entries(d.districts)){
    el('district').add(new Option(v,k));
}
el('provenance').textContent=d.buildingCount+' 处建筑 · '+d.roadCount+' 条道路记录 · UTM 10N · 地面采样间距 2 米';
function clamp(v,min,max){return Math.max(min,Math.min(v,max))}
function path(lines,close=false){
    const p=new Path2D();
    for(const l of lines){
        p.moveTo(l[0],l[1]);
        for(let i=2;i<l.length;i+=2)p.lineTo(l[i],l[i+1]);
        if(close)p.closePath();
    }
    return p;
}
const roads=path(d.roads),footprints=path(d.buildings,true),border=path(d.boundary,true);
const trails=path(d.walks),stairs=path(d.stairs);
function line(layer,col,weight){
    ctx.strokeStyle=col;
    ctx.lineWidth=weight/scale;
    ctx.stroke(layer);
}
const screen=(x,y)=>[(x-cx)*scale+width/2,(cy-y)*scale+height/2];
function update(){
    if(!redrawing){
        redrawing=true;
        requestAnimationFrame(paint);
    }
}
function paint(){
    redrawing=false;
    ctx.setTransform(ratio,0,0,ratio,0,0);
    ctx.clearRect(0,0,width,height);
    ctx.save();
    ctx.translate(width/2,height/2);
    ctx.scale(scale,-scale);
    ctx.translate(-cx,-cy);
    if(basemap.naturalWidth){
        ctx.save();
        ctx.translate(leftEdge,topEdge);
        ctx.scale(1,-1);
        ctx.drawImage(basemap,0,0,imgWidth,imgHeight);
        ctx.restore();
    }
    ctx.fillStyle='rgba(255,255,244,.22)';
    ctx.fill(border,'evenodd');
    ctx.lineJoin='round';
    ctx.lineCap='round';
    line(roads,'#b3c3bc',clamp(9*scale,1.8,34));
    line(roads,'#fffef9',clamp(7*scale,1,32));
    if(scale>.38){
        line(trails,'#b3bfb3',clamp(2.5*scale,1.6,12));
        line(trails,'#fffef7',clamp(2*scale,.95,10));
        ctx.setLineDash([1.2,1.2]);
        line(stairs,'#435e55',clamp(2*scale,1.2,6));
        ctx.setLineDash([]);
    }
    ctx.fillStyle='#b6c7bc';
    ctx.fill(footprints,'evenodd');
    line(footprints,'#83998e',clamp(.46*scale,.5,1.4));
    line(border,'#15756a',1.8);
    if(chosen){
        const cellX=(Number(chosen.id.slice(2,5))-100)*50;
        const cellY=(Number(chosen.id.slice(6))-100)*50;
        ctx.fillStyle='rgba(234,149,54,.2)';
        ctx.fillRect(cellX,cellY,50,50);
        ctx.strokeStyle='#9c5417';
        ctx.lineWidth=1.25/scale;
        ctx.strokeRect(cellX,cellY,50,50);
    }
    ctx.restore();
    if(scale>.58){
        const labels=[];
        ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='600 11px Segoe UI, sans-serif';
        for(const [x,y,label,area] of d.labels){
            const [u,v]=screen(x,y);
            if(u<0||v<0||u>width||v>height||area*scale*scale<900||
               labels.some(([a,b])=>Math.abs(u-a)<45&&Math.abs(v-b)<18))continue;
            labels.push([u,v]);
            ctx.strokeStyle='#e7eee8';ctx.lineWidth=3;ctx.strokeText(label,u,v);
            ctx.fillStyle='#35564e';ctx.fillText(label,u,v);
        }
    }
    dots=[];
    for(let i=visible.length-1;i>=0;i--){
        const p=visible[i],[x,y]=screen(p.x,p.y);
        if(x< -14||y< -14||x>width+14||y>height+14)continue;
        const r=clamp(scale*18,1.9,5)+(p.priority==='P1'?1.2:p.priority==='P2'?0.45:0);
        dots.push({p,x,y,r});
        ctx.beginPath();
        ctx.arc(x,y,r,0,2*Math.PI);
        ctx.fillStyle=palette[p.priority];ctx.fill();
        ctx.lineWidth=.9;ctx.strokeStyle='#fffffd';ctx.stroke();
    }
    if(chosen){
        const [x,y]=screen(chosen.x,chosen.y);
        if(scale>.6){
            const [u,v]=screen(...chosen.camera_xy);
            ctx.setLineDash([5,4]);ctx.strokeStyle='#142f30';ctx.lineWidth=1.5;
            ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.stroke();ctx.setLineDash([]);
            ctx.fillStyle='#fff';ctx.fillRect(u-4,v-4,8,8);ctx.strokeRect(u-4,v-4,8,8);
        }
        for(const [r,color] of [[10,'#113c39'],[8,'#fff'],[5,palette[chosen.priority]]]){
            ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fillStyle=color;ctx.fill();
        }
    }
    const steps=[1,2,5,10,20,50,100,200,500,1000,2000];
    const meters=steps.filter(m=>m*scale<94).pop()||1;
    el('rule').style.width=meters*scale+'px';
    el('distance').textContent=meters+' 米';
}
function fit(){
    const points=visible.length?visible:d.rows;
    const x=points.map(p=>p.x),y=points.map(p=>p.y);
    const w=Math.max(...x)-Math.min(...x),h=Math.max(...y)-Math.min(...y);
    cx=(Math.max(...x)+Math.min(...x))/2;
    cy=(Math.max(...y)+Math.min(...y))/2;
    scale=clamp(Math.min(Math.max(120,width-116)/(w+70),Math.max(110,height-140)/(h+70)),.03,4);
    update();
}
function locate(){
    if(!chosen)return;
    cx=chosen.x;cy=chosen.y;scale=clamp(Math.min(width,height)/160,1,6);update();
}
function zoom(amount,x=width/2,y=height/2){
    const next=clamp(scale*amount,.03,14);
    cx+=(x-width/2)*(1/scale-1/next);
    cy-=(y-height/2)*(1/scale-1/next);
    scale=next;tip.hidden=true;update();
}
function resize(){
    const first=!width;
    width=map.clientWidth;height=map.clientHeight;
    ratio=Math.min(2.5,window.devicePixelRatio||1);
    map.width=Math.round(width*ratio);map.height=Math.round(height*ratio);
    if(first)fit();else update();
}
function put(k,t){el(k).textContent=t}
function fmt(v,n=2){return v===''?'—':Number(v).toFixed(n)}
function metric(label,val,unit,note){
    const block=document.createElement('div');
    block.className='stat';
    for(const [tag,value] of [['span',label],['b',val===''?'—':fmt(val)+unit],['small',val===''?'未达筛选条件':note]]){
        const child=document.createElement(tag);child.textContent=value;block.appendChild(child);
    }
    el('metrics').appendChild(block);
}
function show(p){
    chosen=p;tip.hidden=true;
    el('empty').hidden=!!p;el('details').hidden=!p;
    el('prev').disabled=el('next').disabled=visible.length<2;
    el('locate').disabled=!p;
    put('index',p?'第 '+(visible.indexOf(p)+1)+' / '+visible.length+' 处':'没有结果');
    update();
    if(!p)return;
    put('uid',p.id);put('pr',p.priority);el('pr').style.background=palette[p.priority];
    put('zone',d.districts[p.district]);put('bd',inside(p)?'校内':'边界外');
    const near=Number(p.building_m)<65;
    put('place',near?p.building_name:p.area);
    put('address',(near?p.building+' · '+p.area:'临近 '+p.building)+' · 距建筑轮廓 '+fmt(p.building_m,1)+' 米');
    el('metrics').replaceChildren();
    metric('20 米内高差',p.relief20_m,' m','水平间距 '+fmt(p.run20_m)+' 米');
    metric('6 米内高差',p.relief6_m,' m','水平间距 '+fmt(p.run6_m)+' 米');
    metric('步行线坡度信号',p.route_grade_pct,'%','路线长度 '+fmt(p.route_run_m)+' 米');
    metric('入口周边高差',p.door_relief_m,' m','以入口为中心，半径 6 米');
    put('point','主目标为'+kinds[p.target_type]+'。'+(p.route_stairs==='Y'?'最陡路段有楼梯标记。':'')+
        '同格各项峰值可能位于不同位置。');
    el('near').href=p.street_view;el('road').href=p.road_street_view;
    put('pin','建议近路机位距目标 '+fmt(p.camera_m,1)+' 米，朝向 '+fmt(p.heading,1)+'°。\n'+
        '车行道机位距目标 '+fmt(p.road_m,1)+' 米，朝向 '+fmt(p.road_heading,1)+'°。'+
        (Number(p.camera_m)>40?'\n距离较远，可能受树林或地形遮挡。':'')+
        (p.camera_route_id===p.road_route_id&&p.camera_lat===p.road_lat&&p.camera_lon===p.road_lon?'\n两条链接请求同一机位。':''));
    el('local').href=p.district+'.md';
    put('meta',[
        '目标  '+p.lat+', '+p.lon,'近路机位  '+p.camera_lat+', '+p.camera_lon,
        '花园坐标  '+p.garden_x+', '+p.garden_y+' 米',
        'UE 水平坐标  X '+Math.round(100*p.north_m)+'，Y '+Math.round(100*p.east_m)+' 厘米',
        '场景分区  '+p.sector,
        p.route_ids?'路线编号  '+p.route_ids.replaceAll('|','、'):'',
        p.door_ids?'入口编号  '+p.door_ids.replaceAll('|','、'):'',
        p.relief20_m?'20 米样本  '+p.low20_z+' 至 '+p.high20_z+' 米':'',
        p.relief6_m?'6 米样本  '+p.low6_z+' 至 '+p.high6_z+' 米':'',
        '格网北向上。橙框是所选 50 米网格。放大后，白色方块是建议近路机位。'
    ].filter(Boolean).join('\n'));
}
function filter(){
    const [query,zone,rank,scope,kind]=controls.map(key=>el(key).value);
    const q=hits(query).split(' ');
    visible=d.rows.filter(p=>(!zone||p.district===zone)&&(!rank||p.priority===rank)&&
        (!scope||p.scope===scope)&&(!kind||p.flags.split('|').includes(kind)||(kind==='route'&&p.route_id!==''))&&
        q.every(word=>p.filter.includes(word)));
    el('number').innerHTML='<b>'+visible.length+'</b> / '+d.rows.length+' 个网格';
    const focus=visible.find(p=>p.id==='TR099-099');
    show(visible.includes(chosen)?chosen:(focus||visible[0]));
    fit();
}
function step(by){
    if(!chosen)return;
    const p=visible[(visible.indexOf(chosen)+by+visible.length)%visible.length];
    show(p);
    const [x,y]=screen(p.x,p.y);
    if(x<55||y<70||x>width-55||y>height-45){cx=p.x;cy=p.y;update()}
}
function pick(x,y){
    let best=13,hit=null;
    for(const dot of dots){
        const delta=Math.hypot(x-dot.x,y-dot.y);
        if(delta<=best){hit=dot.p;best=delta}
    }
    return hit;
}
function here(event){
    const box=map.getBoundingClientRect();
    return [event.clientX-box.left,event.clientY-box.top];
}
const fingers=new Map();
let start,dragged=false;
map.onpointerdown=e=>{
    if(e.button!==0)return;
    map.setPointerCapture(e.pointerId);
    start=here(e); fingers.set(e.pointerId,start); dragged=fingers.size>1;
    tip.hidden=true;map.style.cursor='grabbing';
};
map.onpointermove=e=>{
    const [x,y]=here(e);
    if(!fingers.has(e.pointerId)){
        if(e.pointerType!=='mouse')return;
        const p=pick(x,y);tip.hidden=!p;
        map.style.cursor=p?'pointer':'grab';
        if(p){
            put('tip',p.id+' · '+p.priority+' · '+p.building+'\n'+p.area);
            tip.style.left=clamp(x+14,4,width-tip.offsetWidth-4)+'px';
            tip.style.top=clamp(y+14,4,height-tip.offsetHeight-4)+'px';
        }
        return;
    }
    const [lx,ly]=fingers.get(e.pointerId);
    if(fingers.size===2){
        const [ox,oy]=Array.from(fingers.entries()).find(([id])=>id!==e.pointerId)[1];
        const a=Math.hypot(lx-ox,ly-oy),b=Math.hypot(x-ox,y-oy);
        if(a>10&&b>10)zoom(b/a,ox,oy);
    }else if(Math.hypot(x-start[0],y-start[1])>3||dragged){
        dragged=true;cx-=(x-lx)/scale;cy+=(y-ly)/scale;update();
    }
    fingers.set(e.pointerId,[x,y]);
};
map.onpointerup=e=>{
    if(!fingers.has(e.pointerId))return;
    fingers.delete(e.pointerId);
    if(!dragged){const p=pick(...here(e));if(p)show(p)}
    map.style.cursor='grab';
};
map.onpointercancel=e=>{fingers.delete(e.pointerId);dragged=true;map.style.cursor='grab'};
map.onpointerleave=()=>{tip.hidden=true};
map.addEventListener('wheel',e=>{
    e.preventDefault();
    zoom(Math.exp(-clamp(e.deltaY,-120,120)*.0026),...here(e));
},{passive:false});
map.ondblclick=e=>zoom(1.9,...here(e));
map.onkeydown=e=>{
    switch(e.key){
        case 'ArrowLeft':cx-=60/scale;break;
        case 'ArrowRight':cx+=60/scale;break;
        case 'ArrowUp':cy+=60/scale;break;
        case 'ArrowDown':cy-=60/scale;break;
        case '+':case '=':zoom(1.5);break;
        case '-':zoom(1/1.5);break;
        case 'Home':fit();break;
        default:return;
    }
    e.preventDefault();update();
};
for(const key of controls)el(key).addEventListener(key==='q'?'input':'change',filter);
el('clear').onclick=()=>{for(const key of controls)el(key).value='';chosen=null;filter()};
el('plus').onclick=()=>zoom(1.65);el('minus').onclick=()=>zoom(1/1.65);
el('fit').onclick=fit;el('locate').onclick=locate;
el('prev').onclick=()=>step(-1);el('next').onclick=()=>step(1);
basemap.onload=update;basemap.src='data:image/png;base64,'+png;
new ResizeObserver(resize).observe(map);
const deepLink=location.hash.substring(1).toUpperCase();
if(d.rows.some(p=>p.id===deepLink))el('q').value=deepLink;
resize();filter();
</script>
</body>
</html>
"""


def main():
    rows = index()
    data = dict(rows=rows, districts=DISTRICTS, **vectors(Elevation()))
    # Keep all geodata in this single file and escape potential HTML delimiters.
    encoded = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",",":"))
    OUTPUT.write_text(PAGE.replace("@@DATA@@",encoded.replace("<",r"\u003c")), encoding="utf-8", newline="\n")
    print(OUTPUT, OUTPUT.stat().st_size, "bytes",data["roadCount"],"roads",data["buildingCount"],"buildings")


if __name__ == "__main__":
    main()

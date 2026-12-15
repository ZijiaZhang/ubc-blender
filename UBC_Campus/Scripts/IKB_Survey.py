"""Reproject IKB reference panoramas and draw local UBC GIS, entirely offline.

Run with .venv/Scripts/python.exe UBC_Campus/Scripts/IKB_Survey.py.
No downloads, scene changes, inferred camera altitudes or stored user offsets.
"""
import csv
import json
import math
import sys
from urllib.parse import urlencode

sys.dont_write_bytecode = True
import Geo as geo
import numpy as np
import shapely as shp

BASE = geo.DOC
GEOD = geo.pyproj.Geod(ellps='WGS84')
ORIGIN = geo.plaza(0., 0.)
AXES = np.array([geo.plaza(1., 0.) - ORIGIN, geo.plaza(0., 1.) - ORIGIN])
AREA = shp.box(-112, -97, 159, 89)
NAMES = {'A': '西门近景', 'B': '回望喷泉', 'S': '南行', 'N': '北行'}


def garden(xy):
    return (xy - ORIGIN) @ AXES.T


def direction(lon, lat, bearing):
    # Project a short geodesic to account for UTM meridian convergence.
    x, y, _ = GEOD.fwd(lon, lat, bearing, 10.)
    dx, dy = np.diff(garden(geo.project(np.array([[lon, lat], [x, y]]))), axis=0)[0]
    return math.degrees(math.atan2(dx, dy)) % 360


def points():
    with (BASE / 'IKB_Observations.csv').open(encoding='utf-8-sig') as f:
        records = list(csv.DictReader(f))
    assert [r['id'] for r in records] == ['A', 'B'] + [f'S{i+1}' for i in range(7)] + [f'N{i+1}' for i in range(10)]
    for r in records:
        lat, lon, head = map(float, (r['latitude'], r['longitude'], r['heading']))
        en = geo.project(np.array([[lon,lat]]))[0]
        a, b = garden(en)
        assert np.linalg.norm(geo.plaza(a, b) - en) < 1e-8
        assert np.max(np.abs(np.asarray(geo.wgs84(*en)) - [lon, lat])) < 1e-8
        label = NAMES[r['id'][0]]
        def m(v):
            return f'{v:.6f}'
        r.update(label=label, utm_e_m=m(en[0]+geo.ORIGIN[0]), utm_n_m=m(en[1]+geo.ORIGIN[1]),
                 garden_x=m(a), garden_y=m(b), garden_heading_deg=m(direction(lon,lat,head)),
                 blender_x=m(en[0]), blender_y=m(en[1]), blender_z='',
                 godot_x=m(en[0]), godot_y='', godot_z=m(-en[1]),
                 url='https://www.google.com/maps/@?' + urlencode(dict(
                     api=1, map_action='pano', pano=r['pano'], heading=r['heading'],
                     viewpoint=r['latitude']+','+r['longitude'], pitch=15.9 if r["id"]=="A" else (2.21 if r["id"].startswith("S") else 0), fov=90 if r["id"]=="A" else 75)))
    return records


def path(coords):
    return 'M'+' '.join(f'{x:.2f},{-y:.2f}' for x,y in coords)


def basemap():
    clip = shp.transform(AREA, lambda xy: xy @ AXES + ORIGIN)
    layers = []
    for name, kind in [('landscape_hard','paving'),('landscape_soft','plant'),
                       ('roads_simple','walk'),('municipal_waterfeatures','pond'),
                       ('buildings','building'),('campus_trees','tree')]:
        chunk = []
        for p, geom in geo.read(name):
            if not geom.intersects(clip):
                continue
            local = shp.transform(geom.intersection(clip), garden).simplify(.067)
            if kind == 'tree':
                for pt in geo.parts(local,'Point'):
                    chunk.append(f'<circle cx="{pt.x:.2f}" cy="{-pt.y:.2f}" r="1.54"/>')
            elif kind == 'walk':
                for line in geo.parts(local,'LineString'):
                    chunk.append(f'<path d="{path(line.coords)}"/>')
            else:
                for poly in geo.parts(local):
                    d = ''.join(path(r.coords)+'Z' for r in [poly.exterior, *poly.interiors])
                    chunk.append(f'<path d="{d}"/>')
        assert chunk, name
        layers.append(f'<g class="{kind}">' + ''.join(chunk) + '</g>')
    return '\n'.join(layers)


PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>IKB 西门 · 街景定位图</title>
<style>
:root{--ink:#193735;--muted:#526860;--line:#d6ded6;--jade:#006456;--sand:#fbfcf9;--mono:Consolas,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--sand);color:var(--ink);font:14px/1.5 'Segoe UI','Microsoft YaHei',sans-serif}
header,.row,nav,.controls{display:flex;align-items:center;gap:9px}
header{padding:16px 25px;background:#153c39;color:#fff;justify-content:space-between}
header strong{font-size:20px}header small{font:12px var(--mono);letter-spacing:.12em;color:#c3deda}
a{color:var(--jade);text-decoration:none}a:hover{text-decoration:underline}
header a{font-size:13px;color:white;padding:7px 11px;border:1px solid #ffffff47;border-radius:7px}
main{display:grid;grid-template-columns:minmax(0,1fr) 410px;height:calc(100dvh - 70px);min-height:650px}
section{position:relative;isolation:isolate;overflow:hidden;background:#eff0e7}
aside{overflow:auto;padding:20px 22px;border-left:1px solid var(--line)}
button,input,.btn{font:inherit;border:1px solid #ced8d1;border-radius:7px;background:white;color:var(--ink)}
button,.btn{padding:7px 11px;font-weight:600;cursor:pointer}
button:hover,.btn:hover{background:#e7f2ec;text-decoration:none}
button:focus-visible,input:focus-visible,a:focus-visible,[role=button]:focus-visible{outline:3px solid #da803a}
#map{display:block;width:100%;height:100%;touch-action:none;cursor:grab;user-select:none}
#map:active{cursor:grabbing}
#base{fill-rule:evenodd;stroke-linejoin:round}
.plant{fill:#cedfc2;stroke:#9ab496;stroke-width:.12}.tree{fill:#81ac78;fill-opacity:.27;stroke:#739e71;stroke-width:.13}
.paving{fill:#fcfaf3;stroke:#bcbfb2;stroke-width:.12}
.pond{fill:#94cbd0;stroke:#4b8b93;stroke-width:.22}
.walk{stroke:#9b9e90;stroke-width:.22;stroke-dasharray:.83 .8;fill:none}
.building{fill:url(#hatch);stroke:#66817e;stroke-width:.25}
#captions{font-size:12px;font-weight:600;fill:#3c5753;text-anchor:middle;paint-order:stroke;stroke:#f9faf4;stroke-width:3;pointer-events:none}
#pins g{cursor:pointer}#pins text{font:700 12px var(--mono);text-anchor:middle;user-select:none;pointer-events:none}
.panel,.controls{position:absolute;background:#fffffff2;border:1px solid #d9e0d7;border-radius:10px;box-shadow:0 3px 9px #133e3212}
.panel{left:16px;padding:10px 13px}
.key{top:16px;font-size:12px}.key b{margin-right:8px}.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin:0 4px 0 8px}
.controls{right:14px;bottom:14px;padding:4px;gap:2px}.controls button{border:0;min-width:37px;background:none}
.controls button:hover{background:#ecf3ef}
#scale{bottom:14px;font-size:12px;pointer-events:none}
#bar{display:block;border:solid var(--ink);border-width:0 2px 2px;height:7px}
#north{position:absolute;right:13px;top:11px;pointer-events:none}
nav{display:grid;grid-template-columns:repeat(10,1fr);gap:4px}
nav button{padding:7px 0;font:600 13px var(--mono);min-width:0}
nav button:nth-child(-n+2){grid-column:span 5;font-family:inherit}
nav button:nth-child(10){grid-column:1}
nav button[aria-pressed=true]{background:var(--c);border-color:var(--c);color:white}
.row{justify-content:space-between;flex-wrap:wrap}
h1,h2,p{margin:0}h1{font-size:20px;margin:5px 0}h2{font-size:14px}
p,small,.hint{color:var(--muted);font-size:12px}
hr{border:0;border-top:1px solid var(--line);margin:16px 0}
.mono,td,input{font:14px/1.45 var(--mono);font-variant-numeric:tabular-nums}
#source{margin-top:3px}.btn{color:white;background:var(--jade);border-color:var(--jade);display:inline-block;font-size:13px}
.btn:hover{background:#005347}
.fields{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:10px 0}
label{font-size:12px;font-weight:600}input{margin-top:4px;width:100%;padding:7px}
table{border-collapse:collapse;width:100%;margin:9px 0}
tr{border-bottom:1px solid #dbe2db}td,th{padding:7px 2px}
th{text-align:left;font-size:12px}td{text-align:right}td button,#clear{font-size:12px;padding:4px 7px}
#status{min-height:21px;color:var(--jade)}details{font-size:12px;color:var(--muted)}summary{cursor:pointer;font-weight:600}
#copyText{width:100%}
@media(max-width:850px){main{grid-template-columns:1fr;height:auto;min-height:0}section{height:60dvh;min-height:415px}aside{padding:16px}header{padding:12px;gap:5px}header small{display:none}header strong{font-size:17px}.key{left:7px;top:7px;padding:7px;font-size:11px}.key b{display:none}#north{right:3px;top:1px}.panel#scale{left:8px;bottom:8px}.controls{right:8px;bottom:8px}nav button{padding:10px 0}th{font-size:11px}td{font-size:13px}}
</style></head>
<body>
<header><div class="row"><strong>IKB 西门 · 街景定位图</strong><small>UBC VANCOUVER　 /　 LIBRARY GARDEN</small></div>
<div class="row"><a href="IKB.html">返回 IKB</a><a download href="IKB_Projection.csv">坐标表 ↓</a></div></header>
<main><section aria-label="校园平面图">
<svg id="map" xmlns="http://www.w3.org/2000/svg" aria-label="可拖动、缩放，点选查看机位">
<defs><pattern id="hatch" width="1.36" height="1.36" patternUnits="userSpaceOnUse" patternTransform="rotate(40)">
<rect width="1.36" height="1.36" fill="#d6e0dc"/><path d="M0 0V1.36" stroke="#96afa5" stroke-width=".14"/></pattern></defs>
<g id="base">__BASE__</g><g id="captions"></g><g id="view"></g><g id="pins"></g></svg>
<div class="panel key"><b>19 个机位</b><i class="dot" style="background:#a74b21"></i>西门 / 喷泉<i class="dot" style="background:#016f62"></i>南行<i class="dot" style="background:#305d95"></i>北行</div>
<svg id="north" width="75" height="81" viewBox="-37 -37 74 81" aria-label="真北">
<circle r="26" fill="#ffffffeb"/><g transform="rotate(__NORTH__)"><path d="M0 -21L-8 14 0 9 8 14Z" fill="#133a38"/><path d="M0 -16V8L6 11Z" fill="#89aa97"/></g><text x="19" y="-21" font-size="12" font-weight="700">N</text></svg>
<div id="scale" class="panel"><span id="metres"></span><i id="bar"></i></div>
<div class="controls"><button id="less" aria-label="缩小">−</button><button id="more" aria-label="放大">＋</button><button id="centre">定位</button><button id="fit">全览</button></div>
</section>
<aside>
<div class="row" style="margin-bottom:10px"><h2>选择机位</h2><small>南行 151.55°　北行 332.67°</small></div>
<nav id="tabs" aria-label="机位列表"></nav>
<hr>
<div class="row"><h1 id="title"></h1><a class="btn" id="open" target="_blank" rel="noopener noreferrer">Google 街景 ↗</a></div>
<div class="mono" id="gps"></div><p id="source"></p>
<hr>
<div class="row"><h2>手动校准 · 米</h2><button id="clear">重置此点</button></div>
<div class="fields">
<label>花园 ΔX<input type="number" id="dx" step=".1" inputmode="decimal"></label>
<label>花园 ΔY<input type="number" id="dy" step=".1" inputmode="decimal"></label>
<label>高程 h · 选填<input type="number" id="z" step=".01" placeholder="未知"></label>
</div>
<p>向右为 +X，向上为 +Y。虚线连接原位和校准点。每个机位单独调整，刷新后恢复原值。</p>
<table><thead><tr><th>坐标系</th><th style="text-align:right">X</th><th style="text-align:right">Y</th><th style="text-align:right">Z</th><th></th></tr></thead>
<tbody id="values"></tbody></table><input readonly hidden id="copyText" aria-label="待复制坐标">
<p id="status" aria-live="polite"></p>
<p style="margin-bottom:8px"><b>Godot 巡看</b>　按 O 依次查看 A、B、S1–S7、N1–N10，按 C 在同一编号的原始落点与人工取景间切换，按 I 看细节。游戏按场景地面估算行人视高。视线受挡时可自由飞离。</p>
<details><summary>坐标换算与数据说明</summary>
<p>经纬度为 WGS 84。UTM 10N（EPSG 32610）减去项目原点 __ORIGIN__ 米后得到 Blender 的东、北坐标。花园坐标以钟塔为原点，绕项目 Z 轴旋转 28°。Godot 取东、高、负北。方位角自真北顺时针量取。</p>
<p>UBC GIS 提供建筑、路网、绿地、水体和树位，树冠大小为示意。相机来源为街景元数据，未嵌入影像。机位与视向供外观比对，不能作为实测。街景链接需联网。</p></details>
<p style="margin-top:9px">机位仅供参考。未填写的高程以 h 保留，复制后请替换。<a href="IKB_Observations.csv">原始记录</a></p>
</aside></main>
<script>
const rows=__POINTS__,basis=__AXES__, $=id=>document.getElementById(id),map=$('map');
let active=0,cx=26,cy=-4,s=5,w,h,base=5;
const offsets=rows.map(()=>[0,0,'']);
const tone=r=>({S:'#016f62',N:'#305d95'}[r.id[0]]||'#a74b21');
const sx=x=>w/2+(x-cx)*s, sy=y=>h/2-(y-cy)*s;
const fmt=x=>Number(x).toFixed(3);
const labels=[[0,4,'钟塔'],[12.2,-25.8,'Buck 喷泉'],[55,-14.3,'Irving K. Barber'],[55,-17.4,'Learning Centre'],[55,-20.7,'学习中心'],[20,26,'Learners’ Walk',-90],[-16,-33,'IRSHDC'],[-36,-15.6,'图书馆花园']];
const tabs=rows.map((r,i)=>{
 const b=document.createElement('button');b.textContent=r.id+(i<2?'  '+r.label:'');
 b.style.setProperty('--c',tone(r));b.onclick=()=>select(i);$('tabs').append(b);return b;
});
function draw(){
 const r=rows[active],off=offsets[active],x=sx(+r.garden_x+off[0]),y=sy(+r.garden_y+off[1]),col=tone(r);
 $('base').setAttribute('transform','translate('+sx(0)+' '+sy(0)+') scale('+s+')');
 const names = s<5.35 ? [labels[0],[6.5,-26,'Buck 喷泉'],[56,-17,'IKB'],[9,26,'Learners’ Walk',-90],labels[6]] : labels;
 $('captions').innerHTML=names.filter(([a,b,t])=>Math.min(sx(a),w-sx(a))>t.length*5.9).map(([a,b,t,ang=0])=>'<text transform="translate('+sx(a)+' '+sy(b)+') rotate('+ang+')">'+t+'</text>').join('');
 const len=Math.max(46,Math.min(145,11*s));
 $('view').innerHTML='<g transform="translate('+x+' '+y+') rotate('+r.garden_heading_deg+')" fill="'+col+'"><path d="M0 0 L'+(-len*.61)+' '+(-len*.793)+' A'+len+' '+len+' 0 0 1 '+(len*.61)+' '+(-len*.793)+'Z" opacity=".16"/><path d="M0 0 V-'+len+'" stroke="'+col+'" stroke-width="1.8"/><path d="M0 -'+len+'l-4 10h8Z"/></g>';
 const html=rows.map((p,i)=>{
  const a=sx(p.garden_x),b=sy(p.garden_y),c=tone(p),on=active===i;
  const compact=s<5.35;
  let dx=i===2||i===3?-34:33,dy=i===0?-13:i===1?13:0;
  if(compact){
   dx=i<2?47:i%2===0?-34:33;
   dy=i===0?-5:i===1?16:i===3?18:i===5?6:0;
  }
  let parts='<g data-point="'+i+'" transform="translate('+a+' '+b+')" fill="'+c+'" stroke="'+c+'"><title>'+p.id+' · '+p.heading+'°</title>';
  parts+='<path d="M0 0L'+dx+' '+dy+'" stroke-width="1"/><circle r="12" fill="transparent" stroke="none"/><circle r="4.7" stroke="white" stroke-width="1.4"/>';
  parts+='<path d="M0 -13L-3 -6H3Z" transform="rotate('+p.garden_heading_deg+')" stroke="white" stroke-width=".65"/>';
  parts+='<rect x="'+(dx-17)+'" y="'+(dy-11)+'" width="34" height="22" rx="6" fill="'+(on?c:'#fff')+'"/><text x="'+dx+'" y="'+(dy+4)+'" stroke="none" fill="'+(on?'white':c)+'">'+p.id+'</text></g>';
  return parts;
 });
 html.push(html.splice(active,1)[0]);
 $('pins').innerHTML=html.join('')+'<g pointer-events="none" fill="none" stroke="'+col+'" stroke-width="2"><path stroke-dasharray="4 3" d="M'+sx(r.garden_x)+' '+sy(r.garden_y)+'L'+x+' '+y+'"/><circle cx="'+x+'" cy="'+y+'" r="9"/><circle cx="'+x+'" cy="'+y+'" r="3" fill="'+col+'"/></g>';
 const m=[1,2,5,10,20,50].filter(n=>n*s<95).pop()||1;
 $('metres').textContent=m+' m';$('bar').style.width=m*s+'px';
}
function fit(){
 w=map.clientWidth;h=map.clientHeight;base=Math.min((w-64)/64,(h-118)/94);s=base;cx=26;cy=-6;draw();
}
function focusPoint(){cx=+rows[active].garden_x+offsets[active][0];cy=+rows[active].garden_y+offsets[active][1];draw()}
function zoom(f,x=w/2,y=h/2){
 let next=Math.max(base*.68,Math.min(base*6,s*f));
 cx+=(x-w/2)*(1/s-1/next);cy-=(y-h/2)*(1/s-1/next);s=next;draw();
}
function update(){
 let r=rows[active],dx=+$('dx').value,dy=+$('dy').value,z=$('z').value;
 offsets[active]=[dx,dy,z];
 let e=+r.blender_x+basis[0][0]*dx+basis[1][0]*dy,n=+r.blender_y+basis[0][1]*dx+basis[1][1]*dy;
 let a=fmt(e),b=fmt(n),v=z===''?'h':fmt(z);
 $('values').innerHTML=[['原始花园',fmt(r.garden_x),fmt(r.garden_y),'—'],['校准花园',fmt(+r.garden_x+dx),fmt(+r.garden_y+dy),'—'],['Blender',a,b,v],['Godot',a,v,fmt(-n)]].map(([t,i,j,k],l)=>'<tr><th>'+t+'</th><td>'+i+'</td><td>'+j+'</td><td>'+k+'</td><td>'+(l<2?'':'<button aria-label="复制 '+t+'" data-value="'+(l===3?'Vector3':'')+'('+i+', '+j+', '+k+')">复制</button>')+'</td></tr>').join('');
 $('copyText').hidden=true;$('status').textContent='';draw();
}
function select(i){
 active=i;const r=rows[i];
 tabs.forEach((b,j)=>b.setAttribute('aria-pressed',i===j));
 $('title').textContent=r.id+' · '+r.label+' '+Number(r.heading).toFixed(2)+'°';
 $('gps').textContent=(+r.latitude).toFixed(7)+', '+(+r.longitude).toFixed(7);
 $('source').textContent=r.date+'　'+r.credit+'　·　'+(i+1)+' / 19';
 $('open').href=r.url;
 ['dx','dy','z'].forEach((id,j)=>$(id).value=offsets[i][j]);update();
 if(sx(r.garden_x)<45||sx(r.garden_x)>w-56||sy(r.garden_y)<33||sy(r.garden_y)>h-32)focusPoint();
}
$('values').onclick=async ev=>{
 const txt=ev.target.dataset.value;if(!txt)return;
 try{await navigator.clipboard.writeText(txt);$('status').textContent='已复制 '+txt}
 catch{let field=$('copyText');field.hidden=false;field.value=txt;field.select();$('status').textContent='已选中坐标，请手动复制'}
};
for(const id of ['dx','dy','z'])$(id).oninput=update;
$('clear').onclick=()=>{offsets[active]=[0,0,''];select(active)};
$('fit').onclick=fit;$('centre').onclick=focusPoint;
$('more').onclick=()=>zoom(1.32);$('less').onclick=()=>zoom(.76);
map.addEventListener('wheel',ev=>{ev.preventDefault();const b=map.getBoundingClientRect();zoom(ev.deltaY>0?.84:1.19,ev.clientX-b.left,ev.clientY-b.top)},{passive:false});
const touches=new Map();
function distance(){const [a,b]=[...touches.values()];return Math.hypot(a.x-b.x,a.y-b.y)}
map.onpointerdown=ev=>{
 const item=ev.target.closest('[data-point]');
 touches.set(ev.pointerId,{x:ev.clientX,y:ev.clientY,i:item?.dataset.point,travel:0});
 if(touches.size>1)touches.forEach(t=>t.travel=100);
 map.setPointerCapture(ev.pointerId);
};
map.onpointermove=ev=>{
 const t=touches.get(ev.pointerId);if(!t)return;
 const d=touches.size===2?distance():0;
 const dx=ev.clientX-t.x,dy=ev.clientY-t.y;t.x=ev.clientX;t.y=ev.clientY;t.travel+=Math.hypot(dx,dy);
 if(d>0)zoom(distance()/d);
 else if(touches.size===1&&t.travel>4){cx-=dx/s;cy+=dy/s;draw()}
};
map.onpointerup=ev=>{
 const t=touches.get(ev.pointerId);touches.delete(ev.pointerId);
 if(t&&t.travel<=4&&t.i!==undefined)select(+t.i);
};
map.onpointercancel=map.onlostpointercapture=ev=>touches.delete(ev.pointerId);
new ResizeObserver(fit).observe(map);fit();select(Math.max(0,rows.findIndex(r=>r.id===location.hash.slice(1))));
</script></body></html>
"""


def main():
    data = points()
    north = direction(*geo.wgs84(*ORIGIN), 0.)
    html = (PAGE.replace('__BASE__', basemap()).replace('__POINTS__', json.dumps(data, ensure_ascii=False))
            .replace('__AXES__',json.dumps(AXES.tolist())).replace('__NORTH__',f'{north:.4f}')
            .replace('__ORIGIN__',str(geo.ORIGIN)))
    (BASE/'IKB_Points.html').write_text(html,encoding='utf-8')
    with (BASE/'IKB_Projection.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)
    print('IKB',len(data),'stations, local north',round(north,4))


if __name__ == '__main__':
    main()


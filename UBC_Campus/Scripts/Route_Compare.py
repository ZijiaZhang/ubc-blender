"""Static comparison page. Reads local pose records. No map tiles, frames or web fonts embedded."""
from pathlib import Path
import json,csv
D=Path(__file__).resolve().parents[1]/"Documentation"
P=D/"Previews/v011"
titles={'HennTurn':'Hennings · 门廊与五级石阶','HennRoute':'Agricultural · 球形路灯',
        'BuchTurn':'Buchanan · B 座南门','BuchRoute':'Memorial · 横街与绿篱',
        'LassTurn':'Wyman · 弧形座席','LassRoute':'Lasserre · 林荫步道'}
with (D/'Route_Projection.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
station=json.loads((P/'Build.json').read_text())['stations']
for r,t in zip(rows,station,strict=True):
    assert r['id']==t['id']
    r.update(t)
html=r"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Buchanan · Hennings · Wyman · UBC Vancouver</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f0;color:#153833;font:15px/1.55 "Segoe UI","Microsoft YaHei",sans-serif}
a{color:#00695c;text-underline-offset:4px}header{background:#113c38;color:white}header a{color:#f0f7d4;text-decoration:none}
.row,nav,header>div{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
header>div,main{width:min(1420px,94vw);margin:auto}header>div{min-height:56px;justify-content:space-between}header b{font-size:17px}
small,code,.num{font:12px/1.6 Consolas,monospace;letter-spacing:.05em}header small{color:#b1d5c9;margin-left:12px}
main{padding:22px 0 36px}nav{gap:5px}button,select{font:inherit;padding:8px 15px;color:#194b44;border:1px solid #ccd8ce;border-radius:7px;background:white;cursor:pointer}button:hover,select:hover{border-color:#3d8072}
button[aria-pressed=true]{color:white;background:#196454;border-color:#196454}select{width:min(335px,60vw)}
.end{justify-content:space-between}#view{position:relative;aspect-ratio:1920/1090;background:#143832;border-radius:9px;overflow:hidden;isolation:isolate;--split:48%}
img{display:block;position:absolute;inset:0;width:100%;height:100%;object-fit:cover}#left{clip-path:inset(0 calc(100% - var(--split)) 0 0)}
#view input{position:absolute;inset:0;margin:0;opacity:0;cursor:ew-resize;width:100%;height:100%;touch-action:pan-y}
#view:focus-within{outline:3px solid #0a876d;outline-offset:3px}
#divider{position:absolute;width:2px;height:100%;background:white;left:var(--split);pointer-events:none;box-shadow:0 0 6px #0006}
#divider b{position:absolute;display:grid;place-items:center;left:0;top:50%;transform:translate(-50%,-50%);border:2px solid white;border-radius:100%;width:41px;height:41px;color:white;font-size:21px;background:#0f3739ce}
.cap{position:absolute;top:15px;background:#102c2edb;color:white;padding:5px 12px;font-size:13px;border-radius:5px;pointer-events:none}
#l{left:15px}#r{right:15px}.controls{padding:10px 0}.controls button{font-size:13px;padding:4px 12px}
h1{font-size:clamp(20px,2.2vw,30px);line-height:1.35;letter-spacing:-.02em;margin:0}
.layout{margin-top:18px;display:grid;grid-template-columns:minmax(0,1fr) 268px;gap:25px}
aside{border-left:1px solid #ced9cf;padding-left:22px}p{font-size:14px;margin:12px 0;color:#456057}
#notes{padding-top:14px;border-top:1px solid #cad7ce}#keys{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;margin:15px 0}
#keys button{font-size:13px;padding:6px 3px}
#keys.regular{grid-template-columns:repeat(2,1fr)}
#keys.regular button{padding:6px 4px}
small{color:#56766c}.num{display:inline-block;color:#356d61;font-weight:bold;padding:1px 0}
h2{font-size:18px;margin:8px 0}kbd{display:inline-block;font:13px Consolas;background:white;padding:3px 7px;border-radius:4px;border:1px solid #c6d6cb}
#info{font-size:14px}#info b{color:#0e6554}#info a{display:inline-block;margin-top:9px}
#status{font-size:13px;min-height:19px}footer{border-top:1px solid #c6d6cb;padding:14px 0;margin-top:15px;color:#65756c;font-size:12px}
@media(max-width:960px){.layout{grid-template-columns:1fr;gap:12px}aside{border:0;padding:0}#keys,#keys.regular{grid-template-columns:repeat(5,1fr)}header small{display:none}button,select{font-size:14px;padding:7px}#divider b{height:29px;width:29px}h1{margin:5px 0}.cap{font-size:11px;padding:4px 8px;top:8px}#l{left:8px}#r{right:8px}nav{width:100%}nav button{flex:1}#keys.regular{grid-template-columns:repeat(3,1fr)}}
</style>
<header><div><b>Buchanan · Hennings · Wyman <small>UBC VANCOUVER　/　V011</small></b><div class="row"><a href="Previews/v011/Routes.mp4">24 秒漫游 ▶</a>　<a id="map" href="Campus_Exterior.html">全校四周核对 ↗</a></div></div></header>
<main>
<div class="row end">
<nav aria-label="对照方式"><button>更新前后</button><button>渲染对照</button><button>街景机位</button></nav><nav id="weather"><button id="cloudy">阴天</button><button id="sunny">晴天</button></nav>
<div class="row"><button id="prev" aria-label="上一处">←</button><select id="where" aria-label="选择位置"></select><button id="next" aria-label="下一处">→</button></div></div>
<div class="layout"><section>
<div id="view">
<img id="right" alt=""><img id="left" alt="">
<div id="divider"><b>↔</b></div><span id="l" class="cap"></span><span id="r" class="cap"></span>
<input id="split" type="range" min="0" max="100" step=".1" value="48" aria-label="拖动查看左右画面">
</div>
<div class="row end controls"><div class="row"><button id="fullL">只看左图</button><button id="both">对半</button><button id="fullR">只看右图</button></div><div class="row"><a id="rawL" target="_blank">左图原图</a><a id="rawR" target="_blank">右图原图</a></div></div>
<div id="status" role="status"></div>
</section>
<aside><span id="count" class="num"></span><h1 id="heading"></h1><div id="info"></div><div id="keys"></div>
<div id="notes"><h2>在 Godot 里查看</h2><p><kbd>U</kbd> 切换 IKB 和步道　<kbd>I</kbd> 看细节　<kbd>O</kbd> 巡看街景点</p><p><kbd>C</kbd> 切换原始投影与构图调整。按住 Shift 再按 I 或 O 往回看。</p><p><kbd>F</kbd> 步行或飞行　<kbd>V</kbd> 返回花园</p></div></aside>
</div>
<footer>UBC 校园 GIS · EPSG 32610　/　Google Maps 街景仅供外部目视参考。此页全部图像均为本地 3D 渲染。<a href="Route_Projection.csv">下载投影坐标</a>　<a href="Previews/v011/Build.json">建模记录</a></footer>
</main>
<script>
const names=__TITLES__, stations=__STATIONS__, $=id=>document.getElementById(id), tabs=[...document.querySelectorAll('nav:first-child button')];
let cloud=true,mode=0,idx=0,items=[],base='Previews/v011/';
function cut(n){
 $('split').value=n;$('view').style.setProperty('--split',n+'%');
 $('l').hidden=n<16;$('r').hidden=n>84;
}
$('split').oninput=e=>cut(Number(e.target.value));
$('fullL').onclick=()=>cut(100);$('fullR').onclick=()=>cut(0);$('both').onclick=()=>cut(50);
function change(m,key){
 mode=m;tabs.forEach((b,i)=>b.setAttribute('aria-pressed',i===mode));
 items=mode==2?stations.map(o=>[o.id,o.id+' · '+o.label]):Object.entries(names);
 $('where').replaceChildren();$('keys').replaceChildren();$('keys').className=mode==2?'':'regular';
 items.forEach(([k,t],i)=>{
  $('where').add(new Option(t,k));let b=document.createElement('button');
  b.textContent=mode==2?k:t.split(' · ')[1];b.title=t;b.onclick=()=>pick(i);$('keys').append(b);
 });
 pick(Math.max(0,items.findIndex(([k])=>k===key)));
}
function pick(i){
 idx=(i+items.length)%items.length;let [k,t]=items[idx];
 $('where').selectedIndex=idx;[...$('keys').children].forEach((b,n)=>b.setAttribute('aria-pressed',n===idx));
 $('heading').textContent=t;$('count').textContent=String(idx+1).padStart(2,'0')+' / '+items.length;
 $('weather').hidden=mode===2;
 $('weather').style.display=mode===2?'none':'flex';
 $('cloudy').setAttribute('aria-pressed',cloud);$('sunny').setAttribute('aria-pressed',!cloud);
 let lighting=cloud?'Cloud':'';
 let a='Godot'+lighting+'Before/'+k,b='Godot'+lighting+'After/'+k,l='Godot · 更新前',r='Godot · 更新后';
 $('map').href='Campus_Exterior.html';$('view').style.aspectRatio=k=='MallLook'?'2556/1387':'1920/1090';
 $('info').innerHTML='<p>同一机位和日照下，左图关闭本次新增的三段场景和远景窗格。远景窗格只作体量参考。拖动分隔线查看变化。</p>';
 if(mode==1){
  a=(cloud?'Soft/':'')+k;l='Blender · Cycles';r='Godot · Forward+';
  $('info').innerHTML='<p>两个渲染器共用机位和焦距。植被、天空与反射分别计算，画面光照会有差异。</p>';
 }else if(mode==2){
  a='GodotStations/GPS_'+k;b='GodotStations/Frame_'+k;l='原始投影';r='人工取景';
  let p=stations[idx];$('map').href='Campus_Exterior.html#'+k;$('view').style.aspectRatio='1440/816';
  $('info').innerHTML='<p><b>'+p.credit+'　'+p.date+'</b><br><code>'+p.latitude+'°　'+p.longitude+'°</code><br>原始朝向 '+p.heading+'°　平移 '+p.shift_m.toFixed(2)+' m<br>花园 ΔX '+p.dx_m.toFixed(2)+'　ΔY '+p.dy_m.toFixed(2)+'</p><p>两图均为 Godot 晴天渲染，街景仅供外部实拍参考。右图参考道路、门廊或场地轴线调整视线，平移量只描述构图变化。<br><a href="'+p.url+'" target="_blank" rel="noopener noreferrer">查看此处 Google 街景 ↗</a></p>';
 }
 $('l').textContent=l;$('r').textContent=r;
 $('status').textContent='';
 for(let [id,path,label,ln] of [['left',a,l,'rawL'],['right',b,r,'rawR']]){
  let el=$(id);el.alt=t+' '+label;el.onerror=()=>$('status').textContent='无法载入该视图，请保留 Previews 文件夹的原有位置。';el.src=base+path+'.png';$(ln).href=el.src;
 }
 cut(mode==2?50:46);
}
$('cloudy').onclick=()=>{cloud=true;pick(idx)};$('sunny').onclick=()=>{cloud=false;pick(idx)};
tabs.forEach((b,i)=>b.onclick=()=>change(i,items[idx]?.[0]));
$('prev').onclick=()=>pick(idx-1);$('next').onclick=()=>pick(idx+1);$('where').onchange=e=>pick(e.target.selectedIndex);
document.onkeydown=e=>{if(!['SELECT','INPUT'].includes(e.target.tagName)&&['ArrowRight','ArrowLeft'].includes(e.key))pick(idx+(e.key=='ArrowRight'?1:-1))};
const id=location.hash.slice(1);change(stations.some(x=>x.id===id)?2:0,id||'HennTurn');
</script></html>"""
(D/'Routes.html').write_text(html.replace('__TITLES__',json.dumps(titles,ensure_ascii=False)).replace('__STATIONS__',json.dumps(rows,ensure_ascii=False)),encoding='utf-8')
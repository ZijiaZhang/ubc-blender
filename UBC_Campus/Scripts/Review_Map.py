"""Generate an offline review map from the same projected sources as Blender.

Run with the project's GIS interpreter after Generate_Buildings.py. Keep the
NorthUp render beside the document in Previews/v001. All vectors are embedded.
"""
import csv
import json
import struct
from Geo import DOC, EXTENT, ORIGIN, TILE, read, parts

WEST, SOUTH, EAST, NORTH = EXTENT.bounds
WIDTH, HEIGHT = EAST - WEST, NORTH - SOUTH
RENDER = "Previews/v001/NorthUp.png"


def path_data(shape):
    """SVG metres, Y down. Each interior ring contributes an even-odd hole."""
    rings = []
    for polygon in parts(shape):
        for ring in (polygon.exterior, *polygon.interiors):
            xy = " ".join(f"{x-WEST:.2f},{NORTH-y:.2f}" for x, y in list(ring.coords)[:-1])
            rings.append("M" + xy + "Z")
    if not rings:
        raise ValueError("Expected polygonal map data")
    return "".join(rings)


def assemble():
    if (WEST, SOUTH, EAST, NORTH) != (-1280, -3328, 2304, 1536):
        raise ValueError("Recheck the orthographic camera after changing project bounds")
    if (DOC / RENDER).exists():
        with (DOC / RENDER).open("rb") as stream:
            size = struct.unpack(">II", stream.read(24)[16:24])
        if size != (2464, 3344):
            raise ValueError(f"Unexpected NorthUp image dimensions {size}")
    with (DOC / "Building_Inventory.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    footprints = {p["BLDG_UID"]: (p["BLDG_CODE"], g) for p, g in read("buildings")}
    if len({r["uid"] for r in rows}) != len(rows) or len(rows) != len(footprints):
        raise ValueError("Inventory and geographic IDs must agree")
    for row in rows:
        code, g = footprints[row["uid"]]
        if code != row["code"] or not EXTENT.covers(g):
            raise ValueError(f"Check inventory and extent for {code}")
        a, b, c, d = g.bounds
        row["bounds"] = [round(t, 2) for t in (a-WEST, NORTH-d, c-WEST, NORTH-b)]
        row["path"] = path_data(g)
    boundary = "".join(path_data(g) for _, g in read("legal_boundary"))
    return dict(width=WIDTH, height=HEIGHT, north=NORTH, west=WEST, tile=TILE,
                origin=ORIGIN, rows=sorted(rows, key=lambda row: row["name"].casefold()),
                boundary=boundary)


PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>UBC Vancouver · Phase 1 review map</title>
<style>
:root{--ink:#193835;--teal:#056f69;--muted:#526967;--line:#d6dfda;--paper:#fcfcf9;--accent:#a34a28}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);background:var(--paper);font:14px/1.4 "Segoe UI",Arial,sans-serif;display:grid;grid-template-columns:340px 1fr;grid-template-rows:minmax(0,1fr) auto;height:100vh;height:100dvh}
button,input{font:inherit;color:inherit}
button{border:0;background:none;cursor:pointer;padding:0}
button:hover,a:hover{color:var(--teal)}
:focus-visible{outline:2px solid #078d82;outline-offset:-2px}
a{color:inherit;text-underline-offset:2px}
button svg{width:19px;height:19px;vertical-align:middle}
h1,h2,p{margin:0}
h1,h2{font:normal 34px/1.05 Cambria,Georgia,serif;letter-spacing:-.8px}
h2{font-size:26px;line-height:1.1;letter-spacing:-.45px}
aside{min-height:0;display:flex;flex-direction:column;border-right:1px solid #bdcac5;background:var(--paper)}
header{padding:24px 22px 0}
.caption,.keyTitle{font:600 10.5px/1.25 "Segoe UI",Arial,sans-serif;text-transform:uppercase;letter-spacing:1.6px}
.caption{color:var(--teal);display:flex;align-items:center;gap:10px;margin-bottom:10px}
.caption:before{content:"";display:inline-block;background:var(--teal);width:24px;height:2px}
.sub{color:var(--muted);margin:7px 0 18px;font-size:13px}
.search{display:flex;align-items:center;gap:9px;border:1px solid #afbfba;background:white;padding:0 11px;height:42px;border-radius:5px}
.search:focus-within{border-color:var(--teal);box-shadow:0 0 0 2px #176a6715}
.search svg{width:18px;flex:none}
.search input{width:100%;min-width:0;background:none;outline:0;border:0;padding:0;font-size:14px}
.search input::placeholder{color:#617471}
.filters{margin-top:12px;display:flex;gap:17px}
.filters button{font-size:12px;color:var(--muted);padding:6px 0 11px;border-bottom:2px solid transparent}
.filters button[aria-pressed=true]{border-color:var(--teal);font-weight:600;color:var(--teal)}
.filters i{font-style:normal;font-size:11px;font-variant-numeric:tabular-nums}
.body{overflow:auto;scrollbar-width:thin;min-height:0;flex:1;border-top:1px solid var(--line)}
.row{display:grid;width:100%;grid-template-columns:1fr 56px;gap:10px;align-items:center;text-align:left;border-bottom:1px solid #e4e9e6;padding:12px 22px;line-height:1.25;font-weight:600}
.row small{display:block;color:var(--muted);font-weight:400;font-size:12px;margin-top:4px}
.row:hover,.row:focus-visible{background:#e5f1ed}
.row code{justify-self:end;color:var(--muted);font:12px Consolas,monospace}
.row.marked code:before{content:"";display:inline-block;width:5px;height:5px;background:var(--accent);border-radius:50%;margin:0 5px 2px 0}
#details{padding:18px 22px}
.actions{display:flex;justify-content:space-between;align-items:center;color:var(--teal);margin-bottom:18px}
.actions button{font-weight:600;font-size:13px}
.actions button:hover{text-decoration:underline}
.record{font:12px Consolas,monospace;color:var(--muted);margin-bottom:6px}
.note{font-size:13px;color:#783619;background:#f8eada;padding:9px 12px;border-left:2px solid var(--accent);margin-top:12px}
.section{border-top:1px solid var(--line);padding-top:14px;margin-top:14px}
dl{font-size:13px;margin:7px 0 0;display:grid;grid-template-columns:auto 1fr;gap:6px 12px}
dt{color:var(--muted)}
dd{margin:0;text-align:right;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.empty{padding:24px 22px;color:var(--muted)}
#map{overflow:hidden;position:relative;min-width:0;min-height:0;isolation:isolate;background:radial-gradient(#c9d3cd 0.65px,transparent .9px) 0 0/16px 16px,#e7ede8}
#canvas{display:block;width:100%;height:100%;touch-action:none;user-select:none;cursor:grab}
#canvas.moving{cursor:grabbing}
#world path,#world use{vector-effect:non-scaling-stroke;stroke-linejoin:round}
#frame{fill:#d0dcd7;stroke:#43605a;stroke-width:1}
#grid{pointer-events:none;stroke:#173e39;stroke-opacity:.47;stroke-width:.8;fill:none}
#edge{pointer-events:none;fill:none}
#edge path{stroke:#244038;stroke-width:2.4;opacity:.86}
#edge use{stroke:#fff9de;stroke-width:1.4;stroke-dasharray:5 4}
#plots path{fill:var(--base,transparent);cursor:pointer;fill-rule:evenodd}
#pin{pointer-events:none;stroke:#863813;fill:none;stroke-width:2;filter:drop-shadow(0 0 1px #fff)}
#plots path:hover,#plots path.over{fill:#ffffff75;stroke:#044f4b;stroke-width:1.55}
#plots path.active{fill:#ec6a2666;stroke:#7b2907;stroke-width:2.1}
#canvas.moving #plots{pointer-events:none}
#lead{pointer-events:none;fill:none;stroke:#fdfbf0;stroke-width:1.25px;paint-order:stroke}
#lead circle{fill:#134b44;stroke-width:2}
#labels{pointer-events:none;position:absolute;inset:0}
#labels button{position:absolute;pointer-events:auto;transform:translateY(-50%);white-space:nowrap;font-size:12px;font-weight:600;line-height:1.2;padding:6px 9px;border-radius:3px;background:#fffef6f5;box-shadow:0 1px 4px #082b312d}
#labels button:hover,#labels button:focus-visible{background:#165b54;color:white}
#tip{position:absolute;background:#113a36;color:#fff;padding:6px 9px;border-radius:3px;box-shadow:0 2px 8px #15292c35;max-width:255px;font-size:12px;pointer-events:none}
.tools,.layers,.ruler,#north,#warning{position:absolute;border-radius:5px;background:#fcfcf9f7;box-shadow:0 2px 7px #15292c16,0 0 0 1px #263f3819}
.tools{right:18px;top:18px;overflow:hidden}
.tools button{display:block;width:39px;height:39px;border-bottom:1px solid var(--line);font-size:23px;line-height:1}
.tools button:last-child{border-bottom:0}
.tools button:hover{background:#e7f0ec}
#north{left:18px;top:18px;display:grid;justify-items:center;gap:2px;width:40px;font-size:11px;font-weight:700;padding:6px 0 8px;pointer-events:none}
.layers{left:18px;bottom:18px;padding:10px 12px;display:flex;gap:14px;font-size:12px}
.layers label{display:flex;gap:5px;align-items:center;cursor:pointer}
.layers input{margin:0;accent-color:var(--teal)}
.ruler{right:18px;bottom:18px;display:grid;justify-items:center;padding:6px 11px 9px;pointer-events:none;font-size:11px;font-variant-numeric:tabular-nums}
#scale{border:solid var(--ink);border-width:0 1.5px 2px;height:5px;margin-top:1px}
#warning{top:18px;left:50%;transform:translateX(-50%);color:#8b3d1e;padding:7px 12px;font-size:12px}
.legend{border-top:1px solid var(--line);padding:16px 22px 18px}
.keyTitle{color:#475f59;font-size:10px;letter-spacing:1.4px}
.swatches{display:grid;grid-template-columns:repeat(2,1fr);gap:6px 9px;margin-top:9px;font-size:12px}
.swatches span{display:flex;align-items:center;gap:8px}
.swatches i{width:16px;height:10px;border-radius:1px;border:1px solid #1a373526;background:var(--swatch)}
footer{grid-column:1/-1;border-top:1px solid #ccd6cf;color:#536560;padding:8px 18px;font-size:11px;display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 16px}
[hidden]{display:none!important}
@media(max-width:980px){body{grid-template-columns:300px 1fr}header{padding:18px 15px 0}.row,#details,.legend{padding-left:15px;padding-right:15px}.filters{gap:12px}.layers{padding:8px;gap:10px;left:10px;bottom:10px}.ruler{bottom:10px;right:10px}.tools{right:10px;top:10px}#north{left:10px;top:10px}}
@media(max-width:740px){body{grid-template-columns:1fr;grid-template-rows:minmax(235px,54%) minmax(200px,1fr) auto;overflow:auto}#map{grid-row:1}aside{grid-row:2;border-right:0}header{padding:12px 15px 0;display:grid;grid-template-columns:1fr auto;gap:7px 10px;align-items:center}.caption{margin:0;font-size:10px;grid-column:2;grid-row:1}.caption:before,.sub.intro{display:none}h1{font-size:23px}.search{grid-column:1/-1;height:35px}.filters{margin:0;grid-column:1/-1;justify-content:space-between}.filters button{padding:2px 0 6px}.legend{padding-top:7px;padding-bottom:7px}.legend .keyTitle{display:none}.swatches{grid-template-columns:repeat(3,1fr);margin:0;gap:3px 5px;font-size:11px}.swatches span{gap:4px}.tools button{height:33px;width:33px}.ruler{font-size:10px}.layers{font-size:11px}.row{padding-top:8px;padding-bottom:8px}footer{font-size:10px;line-height:1.2;padding:5px 11px}#where{display:none}#details{padding-top:8px}.actions{margin-bottom:8px}}
@media(max-width:395px){.caption{letter-spacing:0;font-size:9px}.swatches i{width:10px}.layers{gap:7px}h1{font-size:21px}}
@media(max-height:650px) and (min-width:741px){header{padding-top:13px}.caption,.sub.intro{display:none}h1{margin-bottom:12px;font-size:26px}.legend{padding-top:10px;padding-bottom:10px}}
</style>
</head>
<body>
<aside aria-label="Building register">
<header>
 <div class="caption">Point Grey &nbsp; / &nbsp; Phase 01</div>
 <h1>UBC Vancouver</h1>
 <p class="sub intro">Select a footprint to inspect its blockout.</p>
 <label class="search"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><circle cx="10" cy="10" r="6.8"/><path d="m15 15 6 6"/></svg><input id="query" type="search" aria-label="Search buildings" placeholder="Name, code, address or sector" autocomplete="off"></label>
 <nav class="filters" aria-label="Filter register">
  <button data-set="all" aria-pressed="true">All <i></i></button>
  <button data-set="review" aria-pressed="false" title="Records requiring review">Flagged <i></i></button>
  <button data-set="planned" aria-pressed="false" title="Under construction or preconstruction">Planned <i></i></button>
 </nav>
</header>
<div id="results" class="body"></div>
<div id="details" class="body" aria-live="polite" hidden></div>
<div class="legend">
 <div class="keyTitle">Phase 1 surfaces</div>
 <div class="swatches">
  <span><i style="--swatch:#efe9de"></i>Building</span><span><i style="--swatch:#f3c597"></i>Planned roof</span>
  <span><i style="--swatch:#707780"></i>Road</span><span><i style="--swatch:#d7cbb8"></i>Pedestrian</span>
  <span><i style="--swatch:#91ad69"></i>Lawn</span><span><i style="--swatch:#475f50"></i>Forest</span>
 </div>
</div>
</aside>
<main id="map">
 <svg id="canvas" tabindex="0" role="group" aria-label="North-up campus map. Arrow keys pan, plus and minus zoom, Home fits the campus." xmlns="http://www.w3.org/2000/svg">
  <g id="world">
   <rect id="frame" width="3584" height="4864"/>
   <image id="base" href="__RENDER__" width="3584" height="4864" preserveAspectRatio="none"/>
   <path id="grid" hidden="hidden"/>
   <g id="plots"></g>
   <g id="edge"><path id="legal"/><use href="#legal"/></g>
  </g>
  <g id="lead"></g><circle id="pin" r="9" hidden="hidden"/>
 </svg>
 <div id="labels"></div>
 <div id="north" aria-label="Grid north">N<svg width="18" height="23" viewBox="0 0 18 23" aria-hidden="true"><path d="M9 1 1 22 9 17 17 22Z" fill="#193835"/><path d="M9 6V16L15 20Z" fill="#dbe6de"/></svg></div>
 <div class="tools">
  <button id="plus" title="Zoom in (+)" aria-label="Zoom in">+</button>
  <button id="minus" title="Zoom out (−)" aria-label="Zoom out">−</button>
  <button id="fit" title="Fit campus (Home)" aria-label="Fit campus"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M3 9V3H9M15 3H21V9M21 15V21H15M9 21H3V15"/><circle cx="12" cy="12" r="2"/></svg></button>
 </div>
 <div class="layers"><label><input id="boundary" type="checkbox" checked>Legal boundary</label><label><input id="sectors" type="checkbox">256 m grid</label></div>
 <div class="ruler"><span id="length"></span><span id="scale"></span></div>
 <div id="tip" hidden></div>
 <div id="warning" hidden>NorthUp.png missing. Showing vector footprints.</div>
</main>
<footer>
 <span><a href="Building_Inventory.csv">Inventory</a> · <a href="Official_References.md">UBC Geodata</a> · NRCan elevation. Contains information licensed under the <a href="https://open.canada.ca/en/open-government-licence-canada/">Open Government Licence – Canada</a>.</span>
 <span id="where">WGS 84 / UTM 10N · EPSG:32610</span>
</footer>
<script id="data" type="application/json">__DATA__</script>
<script>
"use strict";
const $=id=>document.getElementById(id);
const data=JSON.parse($("data").textContent),{rows,width:W,height:H,tile}=data;
const canvas=$("canvas"),world=$("world"),plots=$("plots"),tip=$("tip"),query=$("query");
const list=$("results"),detail=$("details"),tabs=[...document.querySelectorAll("[data-set]")];
const byCode=new Map(rows.map(r=>[r.code,r]));
const svg=(tag,attrs)=>{const e=document.createElementNS(canvas.namespaceURI,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);return e};
const html=(tag,parent,text,cls)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;parent.append(e);return e};
const fmt=(v,n=1)=>Number(v).toLocaleString("en-CA",{maximumFractionDigits:n});
const title=v=>v.replace(/([a-z])([A-Z])/g,"$1 $2");
const normal=v=>v.normalize("NFD").toLowerCase().replace(/[\u0300-\u036f]/g,"").replace(/[^\p{L}\p{N}]+/gu," ").trim();
const aliases={CLCK:"UBC clock tower Main Mall",IBLC:"IKBLC IKB Irving Main Library Main Mall",KLIB:"Sedgewick",MOA:"museum",NEST:"student union"};
for(const r of rows){
 r.key=normal([r.name,r.code,r.uid,r.address,r.neighbourhood,r.sector,title(r.usage),aliases[r.code]||""].join(" "));
 r.shape=svg("path",{d:r.path,"data-code":r.code});
 plots.append(r.shape);
}
$("legal").setAttribute("d",data.boundary);
let lines="";
for(let x=tile;x<W;x+=tile)lines+="M"+x+" 0V"+H;
for(let y=tile;y<H;y+=tile)lines+="M0 "+y+"H"+W;
$("grid").setAttribute("d",lines);
$("boundary").onchange=e=>$("edge").toggleAttribute("hidden",!e.target.checked);
$("sectors").onchange=e=>$("grid").toggleAttribute("hidden",!e.target.checked);
const checkImage=new Image();
checkImage.onerror=()=>{$("warning").hidden=false;for(const r of rows)r.shape.style.setProperty("--base",r.construction==="Complete"?"#faf5e9":"#efbc92")};
checkImage.src=$("base").getAttribute("href");

let w=0,h=0,z=1,x=0,y=0,minZ=1,home=true,selected=null,filter="all",oldScroll=0;
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
const spot=r=>[+r.x_m-data.west,data.north-r.y_m];
const points=[
 ["MOA","Museum of Anthropology",-1,-.066],["CLCK","Ladner Clock Tower",-1,.002],
 ["KLIB","Koerner Library",-1,.075],["STAD","Thunderbird Stadium",-1,0],
 ["FRM1","UBC Farm",-1,.047],["CHAN","Chan Centre",1,-.06],
 ["NEST","AMS Student Nest",1,0],["KPAV","UBC Hospital",1,.046],
 ["WCOM","Wesbrook Community Centre",1,-.045]
];
function labels(){
 const group=$("labels"),lead=$("lead");group.replaceChildren();lead.replaceChildren();
 if(!home||w<780||h<570||selected)return;
 for(const [code,name,direction,offset] of points){
  const r=byCode.get(code);if(!r)continue;
  const [a,b]=spot(r),u=x+a*z,v=y+b*z;
  const button=html("button",group,name),right=direction>0;
  const end=right?Math.min(w-20-button.offsetWidth,x+W*z+14):Math.max(20+button.offsetWidth,x-14);
  const top=v+h*offset;
  button.style.left=(right?end:end-button.offsetWidth)+"px";button.style.top=top+"px";
  button.onclick=()=>select(r,true);
  lead.append(svg("path",{d:"M"+u+" "+v+"L"+(end-direction*17)+" "+top+"H"+end}));
  lead.append(svg("circle",{cx:u,cy:v,r:4.3}));
 }
}
function mark(){
 const pin=$("pin");
 pin.toggleAttribute("hidden",true);
 if(!selected)return;
 const [a,b,c,d]=selected.bounds;
 if(z*Math.max(c-a,d-b)>16)return;
 pin.setAttribute("cx",x+(a+c)*z/2);pin.setAttribute("cy",y+(b+d)*z/2);
 pin.toggleAttribute("hidden",false);
}
function draw(){
 x=clamp(x,Math.min(w/2-W*z,w-W*z-10),Math.max(10,w/2));
 y=clamp(y,Math.min(h/2-H*z,h-H*z-10),Math.max(10,h/2));
 world.setAttribute("transform","translate("+x+" "+y+") scale("+z+")");
 const limit=Math.min(115,w*.22)/z,base=10**Math.floor(Math.log10(limit));
 const distance=base*([5,2,1].find(n=>n*base<=limit)||1);
 $("length").textContent=distance>=1000?distance/1000+" km":distance+" m";
 $("scale").style.width=(distance*z)+"px";
 mark();if(home||$("lead").childElementCount)labels();
 tip.hidden=true;
}
function fit(){
 z=minZ;x=(w-W*z)/2;y=(h-H*z)/2;home=true;draw();
}
function resize(){
 const a=(w/2-x)/z,b=(h/2-y)/z;
 w=canvas.clientWidth;h=canvas.clientHeight;
 minZ=Math.min((w-18)/W,(h-18)/H);
 if(home)fit();else{z=Math.max(minZ,z);x=w/2-z*a;y=h/2-z*b;draw()}
}
function zoom(factor,px=w/2,py=h/2){
 const next=clamp(z*factor,minZ,15);
 if(next===minZ){fit();return}
 x=px-(px-x)*next/z;y=py-(py-y)*next/z;z=next;home=false;draw();
}
function focusPlot(r){
 const [a,b,c,d]=r.bounds;
 z=clamp(Math.min(w/(c-a+130),h/(d-b+130)),minZ,10);
 x=(w-z*(a+c))/2;y=(h-z*(b+d))/2;home=false;draw();
}
$("plus").onclick=()=>zoom(1.45);$("minus").onclick=()=>zoom(1/1.45);
$("fit").onclick=()=>{clear();fit()};
const valid={all:r=>true,review:r=>!!r.review,planned:r=>r.construction!=="Complete"};
function search(){
 const q=normal(query.value),tokens=q.split(" ");
 const matched=rows.filter(r=>tokens.every(t=>r.key.includes(t)));
 for(const tab of tabs){
  tab.setAttribute("aria-pressed",tab.dataset.set===filter);
  tab.querySelector("i").textContent=matched.filter(valid[tab.dataset.set]).length;
 }
 const visible=matched.filter(valid[filter]);
 if(q){
  const rank=r=>normal(r.code)===q?0:normal(r.name).startsWith(q)?1:2;
  visible.sort((a,b)=>rank(a)-rank(b));
 }
 const frag=document.createDocumentFragment();
 for(const r of visible){
  const button=html("button",frag,undefined,"row"+(r.review?" marked":""));
  const label=html("span",button,r.name);
  html("small",label,r.address||r.neighbourhood);html("code",button,r.code);
  button.onclick=()=>select(r,true);
  button.onmouseenter=()=>r.shape.classList.add("over");
  button.onmouseleave=()=>r.shape.classList.remove("over");
 }
 if(!visible.length)html("p",frag,"No matches. Try another name or select All.","empty");
 list.replaceChildren(frag);list.scrollTop=0;
}
function clear(){
 if(selected){selected.shape.classList.remove("active");selected=null;list.hidden=false;detail.hidden=true;list.scrollTop=oldScroll}
 mark();labels();
}
function select(r,focus){
 if(!selected)oldScroll=list.scrollTop;
 if(selected)selected.shape.classList.remove("active");
 selected=r;r.shape.classList.remove("over");r.shape.classList.add("active");
 plots.append(r.shape);
 list.hidden=true;detail.hidden=false;detail.replaceChildren();detail.scrollTop=0;
 const actions=html("div",detail,undefined,"actions");
 const back=html("button",actions,"← Register");back.onclick=clear;
 html("button",actions,"Zoom to building").onclick=()=>focusPlot(r);
 html("p",detail,r.code+"  /  "+r.uid,"record");html("h2",detail,r.name);
 html("p",detail,[r.address,title(r.usage)].filter(Boolean).join(" · "),"sub");
 if(r.review)html("p",detail,"Review — "+r.review.split(" | ").join(" · "),"note");
 function section(name,values){
  html("div",detail,name,"keyTitle section");const dl=html("dl",detail);
  for(const [k,v] of values){html("dt",dl,k);html("dd",dl,v||"Unrecorded")}
 }
 const metres=v=>v?fmt(v,2)+" m":"";
 section("Model",[
  ["Stage",r.stage],["Sector",r.sector],["Model height",metres(r.model_height_m)],
  ["GIS height",metres(r.reported_height_m)],["Height source",r.height_source],
  ["Grade",metres(r.grade_m)],["Footprint",fmt(r.area_m2)+" m²"],["Parts",r.parts],["Triangles",fmt(r.triangles,0)]
 ]);
 section("UBC record",[
  ["Construction",title(r.construction)],["Levels incl. below grade",r.total_floors_incl_basement],
  ["Mapped entrances",r.entrance_points],["Inside boundary",fmt(r.in_boundary_pct,2)+"%"],
  ["Source",r.footprint_source],["Last edit",r.edited.replace(/^(\d{4})(\d{2})(\d{2}).*/,"$1-$2-$3")]
 ]);
 section("Footprint centroid",[
  ["Local X, Y",fmt(r.x_m,2)+", "+fmt(r.y_m,2)+" m"],["Latitude",r.latitude+"°"],["Longitude",r.longitude+"°"]
 ]);
 if(focus)focusPlot(r);else{tip.hidden=true;mark();labels()}
}
for(const tab of tabs)tab.onclick=()=>{clear();filter=tab.dataset.set;search()};
query.oninput=()=>{clear();search()};
query.onkeydown=e=>{if(e.key==="Enter"){list.querySelector("button")?.click();query.blur()}};
const local=e=>{const box=canvas.getBoundingClientRect();return [e.clientX-box.left,e.clientY-box.top]};
canvas.onwheel=e=>{e.preventDefault();zoom(Math.exp(-clamp(e.deltaY*(e.deltaMode?16:1),-240,240)*.0028),...local(e))};
canvas.ondblclick=e=>{if(!e.target.dataset.code)zoom(1.8,...local(e))};
const pointers=new Map();
let drag=null;
function midpoint(){
 const [[u,v],[a,b]=[u,v]]=[...pointers.values()];return [(u+a)/2,(v+b)/2,Math.hypot(u-a,v-b)];
}
canvas.onpointerdown=e=>{
 if(e.button!==0)return;
 const [u,v]=local(e);pointers.set(e.pointerId,[u,v]);canvas.setPointerCapture(e.pointerId);
 if(pointers.size===1)drag={u,v,code:e.target.dataset.code,moved:false};else drag.moved=true;
};
canvas.onpointermove=e=>{
 const [u,v]=local(e);
 if(pointers.has(e.pointerId)){
  const [a,b,d]=midpoint();pointers.set(e.pointerId,[u,v]);const [c,f,l]=midpoint();
  if(!drag.moved&&Math.hypot(u-drag.u,v-drag.v)<4)return;
  drag.moved=true;home=false;canvas.classList.add("moving");x+=c-a;y+=f-b;
  if(d>0&&l>0)zoom(l/d,c,f);else draw();
  return;
 }
 const r=byCode.get(e.target.dataset.code);tip.hidden=!r;
 if(r){tip.textContent=r.code+"  ·  "+r.name;tip.style.left=Math.min(u+12,w-tip.offsetWidth-8)+"px";tip.style.top=Math.max(5,v-tip.offsetHeight-9)+"px"}
 const a=(u-x)/z,b=(v-y)/z;
 $("where").textContent=(a>=0&&a<=W&&b>=0&&b<=H)?"Local   X "+fmt(a+data.west)+" m   ·   Y "+fmt(data.north-b)+" m":"WGS 84 / UTM 10N · EPSG:32610";
};
function end(e){
 if(!pointers.delete(e.pointerId)||pointers.size)return;
 canvas.classList.remove("moving");
 if(e.type==="pointerup"&&!drag.moved){if(drag.code)select(byCode.get(drag.code),false);else clear()}
 drag=null;
}
canvas.onpointerup=end;canvas.onpointercancel=end;canvas.onlostpointercapture=end;
canvas.onpointerleave=()=>{tip.hidden=true;$("where").textContent="WGS 84 / UTM 10N · EPSG:32610"};
document.addEventListener("keydown",e=>{
 if(e.ctrlKey||e.metaKey||e.altKey)return;
 if(e.key==="Escape"){clear();return}
 if(e.target===query)return;
 if(e.key==="/"){e.preventDefault();query.focus();return}
 if(["+","=","-","Home"].includes(e.key)){e.preventDefault();if(e.key==="Home")$("fit").click();else zoom(e.key==="-"?1/1.45:1.45);return}
 if(e.target===canvas&&e.key.startsWith("Arrow")){
  e.preventDefault();home=false;x+=e.key==="ArrowLeft"?64:e.key==="ArrowRight"?-64:0;y+=e.key==="ArrowUp"?64:e.key==="ArrowDown"?-64:0;draw();
 }
});
search();resize();new ResizeObserver(resize).observe(canvas);
</script>
</body>
</html>
"""


if __name__ == "__main__":
    source = assemble()
    payload = json.dumps(source, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    output = DOC / "Review_Map.html"
    page = PAGE.replace("__RENDER__", RENDER).replace("__DATA__", payload)
    output.write_text(page, encoding="utf-8", newline="\n")
    print(output, len(source["rows"]), "records", output.stat().st_size, "bytes")

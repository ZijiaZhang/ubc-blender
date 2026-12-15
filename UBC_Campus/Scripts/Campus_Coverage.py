"""Audit the merged campus TIN and create its standalone Chinese coverage map.

Read-only inputs. No scene files, saved previews or GIS source files are altered.
Run with project Python. Coordinates are metres in the campus translation of
EPSG:32610. All reported areas are projected XY areas, accumulated in float64.
"""
from pathlib import Path
import base64
import csv
import hashlib
import json
import struct
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'Build'/'Campus'/'Union.npz'
DOC=ROOT/'Documentation'
OUT=DOC/'Previews'/'v005'
WEST,SOUTH=-1280.,-3328.
STEP,COLS,ROWS=256,14,19
COUNT=COLS*ROWS
TARGETS=(17,12,16,10)
TABLE=[
 ('Ground','一般地面','#404946'), ('Forest','林地','#294940'), ('Wild','自然植被','#3f5c48'),
 ('Farm','农田','#9d9453'), ('Garden','花园','#a29475'), ('Lawn','草坪','#749363'),
 ('Planting','种植区','#51755b'), ('Field','运动场','#6b956f'), ('Turf','人工草地','#649983'),
 ('Sand','沙地','#ad9b77'), ('Trail','步道','#85e4e2'), ('Access','通行车道','#6f7673'),
 ('PathGap','连接步行道','#f58b66'), ('Road','道路','#858782'), ('Driveway','出入车道','#78766c'),
 ('Parking','停车区','#635f5a'), ('Concrete','混凝土面','#f8edde'), ('Pedestrian','人行铺装','#f4c562'),
 ('Pool','水池','#448eb3'), ('Ocean','海域','#172e3e')]
C=len(TABLE)

def sid(k):
    return 'SEC_%03d_%03d'%divmod(int(k),ROWS)

def rings_for_tile(pairs,xy,offset):
    # A region may touch itself at a corner. Directed edge cycles, filled using
    # even-odd parity, preserve those contacts and any enclosed holes.
    table={}
    for a,b in pairs.tolist():table.setdefault(a,[]).append(b)
    seen=0; paths=[]; signed=0.
    while table:
        start=next(iter(table));i=start;ring=[]
        while True:
            ring.append(i);q=table[i];dest=q.pop()
            if not q:del table[i]
            seen+=1
            if dest==start:break
            i=dest
        pos=xy[ring]-offset
        signed+=.5*(np.sum(pos[:,0]*np.roll(pos[:,1],-1))-np.sum(pos[:,1]*np.roll(pos[:,0],-1)))
        # Remove collinear vertices only for display. Quantization uses one
        # globally continuous scale and permits a few metres of boundary offset.
        if len(pos)>3:
            u=pos-np.roll(pos,1,axis=0);w=np.roll(pos,-1,axis=0)-pos
            keep=np.abs(u[:,0]*w[:,1]-u[:,1]*w[:,0])>1.e-8
            if keep.sum()>=3:pos=pos[keep]
        uv=np.rint((pos+4.)*240.)
        assert uv.min()>=0 and uv.max()<65536
        paths.append(struct.pack('<I',len(uv))+uv.astype('<u2').tobytes())
    assert seen==len(pairs)
    return signed,paths

def audit():
    names=json.loads((SOURCE.parents[1]/'Phase1'/'surface.json').read_text(encoding='utf-8'))['materials']
    assert names==[q[0] for q in TABLE]
    with np.load(SOURCE,allow_pickle=False) as data:
        v,f,mat,owner=(data[k] for k in ('xyz','tri','mat','sector'))
    assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
    assert f.shape==(len(owner),3) and len(owner)==len(mat)
    assert np.array_equal(np.unique(owner),np.arange(COUNT)) and mat.min()==0 and mat.max()==C-1
    assert np.bincount(f.ravel(),minlength=len(v)).min()>0
    coords=v[:,:2];nv=len(v)
    perm=owner.argsort(kind='stable')
    nf=np.bincount(owner)
    cuts=np.r_[0,nf.cumsum()]
    areas=np.zeros((COUNT,C),dtype='d')
    faces=np.zeros((COUNT,C),dtype='i')
    nvertex=[];pack=bytearray();boundary=[];inside=0;vector_error=0.
    # Each triangle is counted exactly once using the sector ID from Union.npz.
    # Sector-internal edges cancel only when their endpoints and direction match.
    for k in range(COUNT):
        ii=perm[cuts[k]:cuts[k+1]]
        ff=f[ii];mm=mat[ii]
        a,b,c=coords[ff].transpose(1,0,2)
        signed=.5*((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))
        assert signed.min()>0,(k,signed.min())
        areas[k]=np.bincount(mm,weights=signed,minlength=C)
        faces[k]=np.bincount(mm,minlength=C)
        nvertex.append(int(len(np.unique(ff))))
        e=ff[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
        key=np.minimum(*e.T).astype('int64')*nv+np.maximum(*e.T)
        order=key.argsort()
        same=np.diff(key[order])==0
        assert not (same[1:]&same[:-1]).any()
        p=order[:-1][same];q=order[1:][same];inside+=len(p)
        assert np.array_equal(e[p],e[q,::-1])
        outer=np.ones(len(e),bool)
        outer[p]=False;outer[q]=False
        boundary.append(np.column_stack([e[outer],np.full(outer.sum(),k,'i')]))
        different=mm[p//3]!=mm[q//3]
        outer[p[different]]=True;outer[q[different]]=True
        idx=np.flatnonzero(outer); classes=mm[idx//3]
        off=(WEST+k//ROWS*STEP,SOUTH+k%ROWS*STEP)
        for code in np.flatnonzero(areas[k]):
            value,rings=rings_for_tile(e[idx[classes==code]],coords,off)
            vector_error=max(vector_error,abs(areas[k,code]-value))
            assert abs(areas[k,code]-value)<1.e-5
            pack.extend(struct.pack('<HHI',k,code,len(rings)))
            pack.extend(b''.join(rings))

    rim=np.vstack(boundary)
    e=rim[:,:2];t=rim[:,2]
    keys=np.minimum(*e.T).astype('int64')*nv+np.maximum(*e.T)
    order=keys.argsort();same=np.diff(keys[order])==0
    assert not (same[1:]&same[:-1]).any()
    p=order[:-1][same];q=order[1:][same]
    assert np.array_equal(e[p],e[q,::-1])
    mask=np.ones(len(e),bool);mask[p]=False;mask[q]=False
    # Unpaired edges are allowed only on the outer rectangle, inclusive of corners.
    free=coords[e[mask]]
    on_frame=np.zeros(len(free),bool)
    for j,mark in ((0,WEST),(1,SOUTH),(0,WEST+STEP*COLS),(1,SOUTH+STEP*ROWS)):
        on_frame|=(free[:,:,j]==mark).all(1)
    assert on_frame.all()
    perimeter=np.linalg.norm(free[:,1]-free[:,0],axis=1).sum()
    assert abs(perimeter-2*(COLS+ROWS)*STEP)<1.e-6
    assert 2*(inside+len(p))+len(free)==3*len(f)
    expected={(k,k+ROWS) for k in range(COUNT-ROWS)}
    expected.update((k,k+1) for k in range(COUNT) if k%ROWS<ROWS-1)
    ids=np.minimum(t[p],t[q])*COUNT+np.maximum(t[p],t[q])
    assert {divmod(int(i),COUNT) for i in np.unique(ids)}==expected
    connections=[];numbers=np.zeros(COUNT,dtype=int)
    for a,b in sorted(expected):
        sel=ids==a*COUNT+b
        idx=np.where(t[p[sel]]==a,p[sel],q[sel]); rev=np.where(t[p[sel]]==a,q[sel],p[sel])
        pair=e[idx].copy();pair=pair[np.lexsort((pair[:,1],pair[:,0]))]
        other=e[rev,::-1];other=other[np.lexsort((other[:,1],other[:,0]))]
        assert np.array_equal(pair,other)
        # One unbroken polyline per adjacent sector pair.
        vertices,degree=np.unique(pair,return_counts=True)
        assert (degree==1).sum()==2 and degree.max()<=2
        adj={}
        for x,y in pair.tolist():
            adj.setdefault(x,[]).append(y);adj.setdefault(y,[]).append(x)
        visited=set();todo=[int(vertices[0])]
        while todo:
            i=todo.pop()
            if i in visited:continue
            visited.add(i);todo+=adj[i]
        assert len(visited)==len(vertices)
        axis=0 if b-a==ROWS else 1
        line=(WEST+STEP*(b//ROWS)) if axis==0 else (SOUTH+STEP*(b%ROWS))
        err=float(np.max(abs(coords[vertices,axis]-line)))
        sign=hashlib.sha256(v[pair].astype('<f8').tobytes()).hexdigest()
        connections.append(dict(a=a,b=b,edges=int(sel.sum()),distinct_vertices=len(vertices),
                  reverse_xyz_exact=True,one_chain=True,xyz_sha256=sign,nominal_offset_max_m=err))
        numbers[[a,b]]+=1
    tile_sum=areas.sum(axis=1)
    assert abs(tile_sum.sum()-COUNT*STEP**2)<1.e-5
    def selection(c):
        val=areas[:,list(c)].sum(axis=1)
        return dict(codes=list(c),m2=float(val.sum()),sectors=int((val>0).sum()),
                    triangles=int(faces[:,list(c)].sum()))
    stats=dict(source=str(SOURCE.relative_to(ROOT).as_posix()),
        source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),surface='合并地形',
        crs='EPSG:32610',utm_origin_m=[481536,5457152],bounds_m=[WEST,SOUTH,WEST+STEP*COLS,SOUTH+STEP*ROWS],
        cols=COLS,rows=ROWS,step_m=STEP,sector_id='19 * column + row, counted from southwest',
        sectors=COUNT,nonempty_sectors=int((nf>0).sum()),vertices=nv,triangles=len(f),horizontal_m2=float(areas.sum()),
        nominal_grid_m2=COUNT*STEP**2,sector_area_min_m2=float(tile_sum.min()),
        sector_area_max_m2=float(tile_sum.max()),area_from='Unsigned XY area of positively oriented original triangles, grouped by owner and mat',
        paved=selection((12,16,17)),paved_and_trail=selection(TARGETS),
        surfaces=[dict(code=i,key=name,label=label,m2=float(areas[:,i].sum()),
                   sectors=int((areas[:,i]>0).sum()),triangles=int(faces[:,i].sum())) for i,(name,label,_) in enumerate(TABLE)],
        checks=dict(interior_same_sector_edges=inside,shared_sector_edges=len(p),perimeter_edges=len(free),
                perimeter_m=float(perimeter),interior_unmatched=0,nonmanifold_edges=0,unexpected_neighbors=0,
                expected_neighbors=len(expected),matching_neighbors=len(connections),shared_endpoint_delta_xyz_m=0.,
                geographic_ownership_note='Adjacent meshes share exact endpoints. Some assigned edges depart from the ideal 256 m square at the regraded garden.',
                max_ideal_line_offset_m=max(c['nominal_offset_max_m'] for c in connections),
                prequantization_contour_area_max_error_m2=float(vector_error)),
        neighbors=connections)
    rows=[]
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/'Sector_Coverage.csv').open('w',newline='',encoding='utf-8-sig') as fp:
        w=csv.writer(fp)
        w.writerow(['sector','sector_key','column','row','distinct_vertices','triangles','matched_neighbors','horizontal_m2',
                   'paved_12_16_17_m2','paved_and_trail_m2']+[f'{i:02d}_{item[0]}_m2' for i,item in enumerate(TABLE)])
        for k in range(COUNT):
            nums=[tile_sum[k],areas[k,[12,16,17]].sum(),areas[k,list(TARGETS)].sum(),*areas[k]]
            w.writerow([k,sid(k),*divmod(k,ROWS),nvertex[k],nf[k],numbers[k]]+['%.9f'%x for x in nums])
            rows.append([int(nf[k]),nvertex[k],*[round(float(a),7) for a in areas[k]]])
    (OUT/'Coverage.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False),encoding='utf-8')
    print('sectors',COUNT,'adjacent chains',len(connections),'shared edges',len(p),'boundary edges',len(free),
          'path bytes',len(pack),'stats',stats['checks'],flush=True)
    data=dict(table=TABLE,rows=rows,total=[int(len(f)),nv,*areas.sum(0).tolist()],
              seams=len(connections),segments=len(p),source=stats['source_sha256'],
              withPaving=stats['paved']['sectors'],withTrail=stats['paved_and_trail']['sectors'])
    return data,base64.b64encode(pack).decode('ascii')


HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<title>合并地形 · 地表覆盖核查 · UBC 温哥华校区</title>
<style>
:root{color-scheme:dark;--ink:#f4f3ec;--muted:#abbab9;--fine:#788e90;--line:#344548;--accent:#f1cb83;--mint:#97dec6;--bg:#101719;--panel:#172225}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.6 "Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;font-variant-numeric:tabular-nums}
button,input{font:inherit;color:inherit;cursor:pointer}
button{border:1px solid var(--line);background:#1b292c;border-radius:7px;padding:6px 11px}
button:hover,button[aria-pressed=true]{color:var(--accent);background:#2c3938;border-color:#8a7a54}
button:focus-visible,a:focus-visible,input:focus-visible,canvas:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
p,h1,h2,figure{margin:0}a{color:var(--accent);text-underline-offset:4px}
main{max-width:1280px;margin:auto;padding:20px 28px}
header,.row,.tools,footer,.links,.nums{display:flex;align-items:center;justify-content:space-between;gap:12px}
header{padding-bottom:17px}h1{font-weight:620;font-size:27px;line-height:1.25;letter-spacing:1px}
h1 span{color:var(--muted);font-size:15px;font-weight:400;margin-left:13px;letter-spacing:0}
.eyebrow{font:600 11px/1.6 "Segoe UI",sans-serif;color:var(--mint);letter-spacing:2px;margin-bottom:3px}
.links{gap:18px;white-space:nowrap;font-size:13px}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 353px;gap:16px;align-items:start}
.map{height:clamp(625px,calc(100dvh - 158px),1050px);border-radius:13px;position:relative;background:#101a1e;overflow:hidden;border:1px solid var(--line)}
#plan{width:100%;height:100%;display:block;cursor:grab;touch-action:none;background:radial-gradient(ellipse at 48% 46%,#20323755,transparent)}
#plan:active{cursor:grabbing}
.tools,.north,.zoom,.status,.scale{position:absolute;z-index:1;user-select:none}
.tools{left:14px;top:14px;gap:6px}
.tools button,.zoom button{background:#152225ef;box-shadow:0 2px 4px #0b14174d;font-size:13px;line-height:23px;font-weight:550}
.tools button:hover,.zoom button:hover{background:#293d41}
.north{right:19px;top:15px;display:grid;justify-items:center;font:bold 11px/1.3 "Segoe UI";color:#eee;pointer-events:none}
.zoom{top:86px;right:13px;display:grid;gap:5px}
.zoom button{font:400 23px/1.1 "Segoe UI";padding:4px;width:35px;height:36px}
.status,.scale{bottom:12px;background:#10191ee0;border-radius:5px;padding:5px 8px;font-size:12px;pointer-events:none}
.status{left:12px;max-width:68%;color:#d0dcde}
.scale{right:12px;text-align:center;font-size:11px}
#bar{border:1px solid #d2dcde;height:6px;border-top:0;width:55px}
aside{display:flex;flex-direction:column;gap:13px}
.panel{border:1px solid var(--line);border-radius:13px;background:var(--panel);padding:17px 18px}
.muted,.hint,footer{color:var(--muted)}
.hint{font-size:12px}
h2{font-size:16px;font-weight:620}
.nums{margin-top:12px;gap:7px}
.nums>div{flex:1;font-size:12px;color:var(--muted)}
strong{color:var(--mint);font-size:21px;font-weight:560;line-height:1.3;display:block}
strong small{color:var(--fine);font-size:13px}
#qa{padding:12px 17px 15px}
#qa .nums{margin-top:0}
#qa p{border-top:1px solid var(--line);padding-top:10px;margin-top:12px}
#search{display:flex;align-items:center;gap:5px}
#search input{font-size:13px;width:66px;background:#101a1d;border:1px solid var(--line);border-radius:6px;text-align:center;padding:5px 0}
#search button,#all{font-size:12px;padding:5px 8px}
#area{font-size:29px;font-weight:560;line-height:1.3;margin:9px 0 4px}
#area span{font-size:15px;color:var(--muted)}
#selectors{margin:13px 0 11px}
.line{display:grid;grid-template-columns:14px minmax(0,1fr) auto;align-items:center;gap:9px;font-size:13px;width:100%;padding:7px 5px;text-align:left;border:1px solid transparent;background:transparent}
.line b{font-weight:550}
.line i{display:block;width:12px;height:12px;border-radius:3px;box-shadow:inset 0 0 0 1px #fff2}
.line span small{font-size:11px;font-family:monospace;opacity:.73;margin-right:7px}
.line:hover{border-color:var(--line)}
.total{border-top:1px solid var(--line);padding:11px 4px;font-size:13px}
.total b{color:var(--accent);font-size:16px;font-weight:560}
details{margin:3px 0 5px;border-top:1px solid var(--line)}
details summary{padding:9px 3px 3px;cursor:pointer;color:var(--muted);font-size:13px}
#others{max-height:235px;overflow:auto;padding-right:5px}
#info{border-top:1px solid var(--line);padding-top:11px}
footer{font-size:12px;padding:13px 1px;align-items:flex-start;gap:20px}
footer p:last-child{text-align:right;max-width:53%}
#selectlabel{line-height:1.4}
@media(max-width:900px){main{padding:14px}.layout{grid-template-columns:minmax(0,1fr) 315px;gap:10px}.panel{padding:14px}.links{gap:10px}}
@media(max-width:740px){.layout{display:flex;flex-direction:column}.map,aside{width:100%}.map{height:71dvh;min-height:460px}.links{font-size:12px}h1{font-size:21px}h1 span{display:none}main{padding:11px}.tools button{padding:4px 8px}.north{right:13px}.zoom{right:8px}.tools{left:8px;top:9px}footer{display:grid;gap:5px}footer p:last-child{text-align:left;max-width:none}.eyebrow{font-size:10px;letter-spacing:1px}.status{font-size:11px;left:7px;bottom:7px;max-width:68%}.scale{right:7px;bottom:7px}.links a{white-space:normal}}
dialog{box-sizing:border-box;background:#111a1c;color:#f4f3ec;border:1px solid #344548;border-radius:10px;padding:15px;width:min(96vw,1480px);max-height:97dvh}
dialog::backdrop{background:#03080ae0}
dialog img{display:block;object-fit:contain;width:100%;height:min(69dvh,56vw);margin:11px auto;background:#080d0e}
#photos,#photoBar{display:flex;align-items:center;gap:7px;flex-wrap:wrap}
#photos button{font-size:13px}
#photoBar span{margin-right:auto}
#closePhoto{margin-left:auto}
.links{flex-wrap:wrap}
@media(max-width:740px){header{flex-wrap:wrap}dialog{padding:9px}#photos button{padding:5px 6px}}
</style>
</head>
<body>
<main>
<header>
<div><div class="eyebrow">UBC · 温哥华校区　 /　 v005</div><h1>合并地形<span>地表覆盖与分区接缝核查</span></h1></div>
<div class="links"><button id="frames">查看 8 个渲染机位</button><a href="Previews/v005/Sector_Coverage.csv" download>分区表 CSV</a><a href="Previews/v005/Validation.json" download>存档检查 JSON</a></div>
</header>
<div class="layout">
<figure class="map" aria-label="北向上的合并地形分类图">
<canvas id="plan" tabindex="0" aria-label="地表分类图。滚轮缩放，拖动平移，点击选区。键盘可使用方向键和加减号。">请使用支持 Canvas 的浏览器打开。</canvas>
<div class="tools"><button id="fit">全图</button><button id="garden">图书馆花园</button><button id="grid" aria-pressed="false">分区线</button></div>
<div class="north">N<svg width="21" height="33" viewBox="0 0 21 33"><path d="M10.5 1L1 31l9.5-6V1" fill="#f6f3ec"/><path d="M10.5 1L20 31l-9.5-6V1" fill="#8da9aa"/></svg></div>
<div class="zoom"><button id="plus" aria-label="放大">+</button><button id="minus" aria-label="缩小">−</button></div>
<div class="status" id="status">滚轮缩放 · 拖动平移 · 点击查分区</div>
<div class="scale"><span id="measure"></span><div id="bar"></div></div>
</figure>
<aside>
<section class="panel" id="qa">
<div class="nums"><div><strong>266 <small>/ 266</small></strong>已核查分区</div><div><strong>499 <small>/ 499</small></strong>接缝吻合</div><div><strong>0</strong>内部未配对边</div></div>
<p class="hint">源地形有 <span id="matched"></span> 条跨区共享边。添加路缘和细分后，Blender 存档中的 70,723 条跨区共享边也已通过检查。<a href="Previews/v005/Coverage.json" download>源网格记录</a></p>
</section>
<section class="panel">
<div class="row"><h2 id="selectlabel">全部分区</h2>
<form id="search"><input id="sector" type="number" min="0" max="265" placeholder="0–265" required aria-label="分区编号 0 至 265"><button>定位</button><button id="all" type="button">全部</button></form>
</div>
<div id="area" aria-live="polite"></div>
<div class="hint" id="counts"></div>
<div id="selectors">
<div class="row hint"><span>点选类别以突出显示</span><span>投影面积 · m²</span></div>
<div id="focus"></div>
<div class="row total"><span>铺装小计　17 + 12 + 16</span><b id="paved"></b></div>
<div class="row total"><span>铺装与步道合计</span><b id="sum"></b></div>
<details><summary>其余 16 类地表</summary><div id="others"></div></details>
</div>
<p id="info" class="hint"></p>
</section>
</aside>
</div>
<footer>
<p>v005 地形源网格 · EPSG:32610 · 网格北向上<br>工作范围包含近海与周边地块，面积按三角形水平投影计算。</p>
<p>此图仅供模型核查，不能作为现场照片或竣工测量凭证。缩小时细窄路径加粗以便阅读。分区线为 256 米参考网格，花园局部接缝与参考线有细微偏移。</p>
</footer>
</main>
<dialog id="gallery" aria-label="Blender 地面渲染">
<div id="photos"><button id="closePhoto">关闭 ×</button></div>
<img id="photo" alt="">
<div id="photoBar"><span id="caption" aria-live="polite"></span><button id="earlier">查看 v004</button><button id="place">地图定位</button><a id="original" target="_blank" rel="noopener">打开原图 ↗</a></div>
</dialog>
<script>
"use strict";
const D=__PAYLOAD__,raw=atob("__ATLAS__"),binary=new Uint8Array(raw.length);
for(let i=0;i<raw.length;i++)binary[i]=raw.charCodeAt(i);
const stream=new DataView(binary.buffer),tiles=Array.from({length:266},()=>[]),W=3584,H=4864;
let pos=0;
function u16(){const n=stream.getUint16(pos,true);pos+=2;return n}
function u32(){const n=stream.getUint32(pos,true);pos+=4;return n}
while(pos<stream.byteLength){
 const id=u16(),code=u16(),nr=u32(),ox=(id/19|0)*256-4,oy=H-id%19*256+4,p=new Path2D();
 for(let r=0;r<nr;r++){
  let n=u32();p.moveTo(ox+u16()/240,oy-u16()/240);
  while(--n>0)p.lineTo(ox+u16()/240,oy-u16()/240);
  p.closePath()
 }
 tiles[id][code]=p
}
const $=id=>document.getElementById(id),cv=$("plan"),g=cv.getContext("2d",{alpha:true}),
 fmt=(x,d=0)=>x.toLocaleString("zh-CN",{minimumFractionDigits:d,maximumFractionDigits:d}),
 codeSet=[17,12,16,10],order=[19,0,1,2,3,4,5,6,7,8,9,11,13,14,15,18,16,17,12,10];
let width,height,ratio,base,zoom=1,cx=W/2,cy=H/2,chosen=-1,filter=-1,showGrid=false,pending=false;
const buttons=[],Overview=document.createElement("canvas");
let cached=-2;
function populate(){
 $("matched").textContent=fmt(D.segments);
 for(let c of [...codeSet,...D.table.map((t,i)=>i).filter(c=>!codeSet.includes(c))]){
  const a=document.createElement('button');a.className="line";a.title=D.table[c][0];a.setAttribute("aria-pressed","false");
  a.innerHTML='<i style="background:'+D.table[c][2]+'"></i><span><small>'+String(c).padStart(2,'0')+'</small>'+D.table[c][1]+'</span><b></b>';
  a.onclick=()=>{filter=filter===c?-1:c;update();schedule()};
  $(codeSet.includes(c)?"focus":"others").append(a);buttons[c]=a
 }
}
function update(){
 let r=chosen<0?D.total:D.rows[chosen],values=r.slice(2),area=values.reduce((a,b)=>a+b),total=values[17]+values[12]+values[16];
 $("selectlabel").textContent=chosen<0?"全部分区":"分区 "+String(chosen).padStart(3,"0");
 $("sector").value=chosen<0?'':chosen;
 $("area").innerHTML=fmt(area,chosen<0?0:2)+' <span>m²</span>';
 $("counts").textContent=fmt(r[0])+' 个三角形　·　'+fmt(r[1])+' 个顶点';
 buttons.forEach((b,i)=>{
  b.querySelector('b').textContent=fmt(values[i],2);
  b.setAttribute('aria-pressed',String(filter===i));
 });
 $("paved").textContent=fmt(total,2);
 $("sum").textContent=fmt(total+values[10],2);
 let txt=chosen<0?D.withPaving+' 个分区含铺装，计入步道后覆盖 '+D.withTrail+' 个分区。':'列 '+(chosen/19|0)+' · 行 '+chosen%19+'，编号从西南角开始，先向北再向东。';
 if(filter>=0)txt+=' 当前突出显示'+D.table[filter][1]+'，共涉及 '+D.rows.filter(row=>row[filter+2]>0).length+' 个分区。再次点选可取消。';
 $("info").textContent=txt
}
function paint(ctx,ids,sz){
 ctx.lineJoin='round';ctx.lineCap='round';
 const list=filter<0?order:order.filter(c=>c!==filter).concat(filter);
 for(let c of list){
  ctx.fillStyle=D.table[c][2];ctx.strokeStyle=D.table[c][2];
  const bold=filter===c||filter<0&&codeSet.includes(c);
  ctx.globalAlpha=filter<0||filter===c?1:.205;
  const w=filter===c?1.5:c===10||c===12?1.03:.84;
  ctx.lineWidth=w/sz;
  for(let id of ids){
   const p=tiles[id][c];if(!p)continue;
   ctx.fill(p,"evenodd");
   if(bold&&sz<1.04)ctx.stroke(p)
  }
 }
 ctx.globalAlpha=1
}
function overview(){
 if(cached===filter)return;
 const fac=.54;
 Overview.width=Math.ceil(W*fac);Overview.height=Math.ceil(H*fac);
 const ctx=Overview.getContext('2d');
 ctx.setTransform(fac,0,0,fac,0,0);
 ctx.fillStyle='#263437';ctx.fillRect(0,0,W,H);
 paint(ctx,Array.from(tiles.keys()),Math.max(.155,base));
 cached=filter
}
function schedule(){if(!pending){pending=true;requestAnimationFrame(draw)}}
function draw(){
 pending=false;
 const s=base*zoom,x=width/2-cx*s,y=height/2-cy*s;
 const visible=[];
 for(let k=0;k<tiles.length;k++){
  const a=(k/19|0)*256,b=H-(k%19+1)*256;
  if(x+(a+258)*s>=0&&x+(a-2)*s<width&&y+(b+258)*s>=0&&y+(b-2)*s<height)visible.push(k)
 }
 g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);
 g.setTransform(s*ratio,0,0,s*ratio,x*ratio,y*ratio);
 if(s<=.315){overview();g.drawImage(Overview,0,0,W,H)}
 else{g.fillStyle='#263437';g.fillRect(0,0,W,H);paint(g,visible,s)}
 g.lineWidth=1/s;g.strokeStyle='#cadbda48';g.strokeRect(0,0,W,H);
 if(showGrid){
  g.lineWidth=.72/s;g.strokeStyle='#deeeee5c';g.beginPath();
  for(let i=1;i<14;i++){g.moveTo(256*i,0);g.lineTo(256*i,H)}
  for(let i=1;i<19;i++){g.moveTo(0,256*i);g.lineTo(W,256*i)}
  g.stroke();
  if(s>.25){
   g.font='500 '+12/s+'px sans-serif';g.textAlign='center';
   for(let k of visible){
    const u=(k/19|0)*256+128,v=H-k%19*256-128;
    g.fillStyle='#07191ba9';g.fillRect(u-17/s,v-10/s,34/s,18/s);
    g.fillStyle='#eee';g.fillText(String(k).padStart(3,'0'),u,v+3/s)
   }
  }
 }
 if(chosen>=0){
  let u=(chosen/19|0)*256,v=H-(chosen%19+1)*256;
  g.fillStyle='#fff5cd16';g.fillRect(u,v,256,256);
  g.strokeStyle='#0c181d';g.lineWidth=4/s;g.strokeRect(u,v,256,256);
  g.strokeStyle='#ffe2a7';g.lineWidth=2/s;g.strokeRect(u,v,256,256)
 }
 if(marker){
  const [u,v]=marker;
  g.beginPath();g.arc(u,v,9/s,0,2*Math.PI);g.strokeStyle='#0a1217';g.lineWidth=5/s;g.stroke();
  g.lineWidth=2.5/s;g.strokeStyle='#ffda88';g.stroke()
 }
 g.setTransform(1,0,0,1,0,0);
 const length=[1,2,5,10,20,50,100,200,500,1000].filter(m=>m*s<=93).pop()||1;
 $("measure").textContent=length+' 米';$("bar").style.width=(length*s)+'px'
}
function resize(){
 width=cv.clientWidth;height=cv.clientHeight;ratio=Math.min(2,devicePixelRatio||1);
 cv.width=Math.round(width*ratio);cv.height=Math.round(height*ratio);
 base=Math.min((width-23)/W,(height-105)/H);
 cached=-2;schedule()
}
function fit(){marker=null;cx=W/2;cy=H/2;zoom=1;chosen=filter=-1;update();schedule()}
function locate(k){
 if(k<0||k>=266||!Number.isInteger(k))return;
 chosen=k;cx=(k/19|0)*256+128;cy=H-k%19*256-128;zoom=Math.min(width,height)*.7/(base*256);constrain();update()
}
function constrain(){
 cx=Math.max(0,Math.min(W,cx));cy=Math.max(0,Math.min(H,cy));schedule()
}
function magnify(f,px=width/2,py=height/2){
 const z=Math.max(1,Math.min(310,zoom*f));
 cx+=(px-width/2)/base*(1/zoom-1/z);cy+=(py-height/2)/base*(1/zoom-1/z);zoom=z;
 if(z===1){cx=W/2;cy=H/2}constrain()
}
function hit(pt){
 const u=cx+(pt.x-width/2)/(base*zoom),v=cy+(pt.y-height/2)/(base*zoom);
 if(u<0||u>=W||v<0||v>=H)return [-1,-1];
 const id=Math.floor(u/256)*19+18-Math.floor(v/256);
 // The edited garden crosses the reference grid locally. Pick exact polygons.
 for(let k of [id,id-19,id+19,id-1,id+1]){
  if(!tiles[k])continue;
  for(let c of order)if(tiles[k][c]&&g.isPointInPath(tiles[k][c],u,v,"evenodd"))return [k,c]
 }
 return [id,-1]
}
function point(e){let b=cv.getBoundingClientRect();return {x:e.clientX-b.left,y:e.clientY-b.top}}
let fingers=new Map(),origin=null,moved=false;
function gap(){const [a,b]=fingers.values();return Math.hypot(a.x-b.x,a.y-b.y)}
cv.onpointerdown=e=>{cv.setPointerCapture(e.pointerId);fingers.set(e.pointerId,point(e));origin=point(e);moved=fingers.size>1};
cv.onpointermove=e=>{
 const p=point(e),last=fingers.get(e.pointerId);
 if(last){
  if(fingers.size>1){
   const old=gap();fingers.set(e.pointerId,p);if(old>3)magnify(gap()/old,p.x,p.y);moved=true;
  }else{
   if(Math.hypot(origin.x-p.x,origin.y-p.y)>4)moved=true;
   if(moved){cx-=(p.x-last.x)/(base*zoom);cy-=(p.y-last.y)/(base*zoom);constrain()}
   fingers.set(e.pointerId,p)
  }
 }else{
  let [id,c]=hit(p);$("status").textContent=id<0?'滚轮缩放 · 拖动平移 · 点击查分区':'分区 '+id+(c<0?'':'　·　'+D.table[c][1]+' '+String(c).padStart(2,'0'))
 }
};
cv.onpointerup=e=>{if(!moved&&fingers.size===1){chosen=hit(point(e))[0];update();schedule()}fingers.delete(e.pointerId)};
cv.onpointercancel=e=>fingers.delete(e.pointerId);
cv.ondblclick=e=>locate(hit(point(e))[0]);
cv.addEventListener('wheel',e=>{e.preventDefault();const p=point(e);magnify(Math.exp(-.0017*Math.max(-280,Math.min(280,e.deltaY*(e.deltaMode?24:1)))),p.x,p.y)},{passive:false});
cv.onkeydown=e=>{
 let d=65/(base*zoom),a=e.key;
 if(a==='+'||a==='=')magnify(1.5);else if(a==='-')magnify(1/1.5);else if(a==='0'||a==='Escape')fit();
 else if(a==='ArrowLeft')cx-=d;else if(a==='ArrowRight')cx+=d;else if(a==='ArrowUp')cy-=d;else if(a==='ArrowDown')cy+=d;
 else return;e.preventDefault();constrain()
};
$("plus").onclick=()=>magnify(1.6);$("minus").onclick=()=>magnify(.625);
$("fit").onclick=fit;
$("all").onclick=()=>{chosen=filter=-1;update();schedule()};
$("garden").onclick=()=>{cx=1290.44;cy=1480.45;zoom=.82*Math.min(width,height)/(base*285);filter=chosen=-1;update();constrain()};
$("grid").onclick=()=>{showGrid=!showGrid;$("grid").setAttribute("aria-pressed",String(showGrid));schedule()};
$("search").onsubmit=e=>{e.preventDefault();locate(Number($("sector").value))};
let marker=null,active=0,old=false;
const shots=[
 ['AxisWide','Main Mall',-108,127,'原花园范围边缘向南看'],
 ['ExtendedMall','铺装近景',-107,127,'砖缝与草地交界'],
 ['EastLawn','东区草坡',1024,-518.92,'东西分区交界 · X = 1024 m'],
 ['Wesbrook','Wesbrook',1280,-1651.12,'东西分区交界 · X = 1280 m'],
 ['NorthWalk','北区花坛',-256,319,'东西分区交界 · X = −256 m'],
 ['SouthCampus','南校区',1792,-2537,'东西分区交界 · X = 1792 m'],
 ['MallOblique','图书馆片区',-72,26,'中央花园与周围街区'],
 ['FullCampus','全图',512,-896,'完整场景 · 含海面与周边地块']
];
function imageAt(i,before=false){
 active=i;old=before;
 const [file,title,,,text]=shots[i],url='Previews/v005/'+(old?'Before/':'')+file+'.png';
 $('photo').alt=title;$('photo').src=url;$('original').href=url;
 $('caption').textContent=(old?'v004':'v005')+'　·　'+text;
 $('earlier').hidden=i>1;$('earlier').textContent=old?'返回 v005':'查看 v004';
 for(const btn of $('photos').querySelectorAll('button[data-index]'))btn.setAttribute('aria-pressed',String(Number(btn.dataset.index)===i));
}
shots.forEach((item,i)=>{
 const el=document.createElement('button');el.dataset.index=i;el.textContent=item[1];
 el.onclick=()=>imageAt(i);$('photos').insertBefore(el,$('closePhoto'));
});
$('frames').onclick=()=>{imageAt(active);$('gallery').showModal()};
$('closePhoto').onclick=()=>$('gallery').close();
$('earlier').onclick=()=>imageAt(active,!old);
$('place').onclick=()=>{
 $('gallery').close();if(active===7){fit();return}
 chosen=filter=-1;showGrid=true;$('grid').setAttribute('aria-pressed','true');
 cx=1280+shots[active][2];cy=1536-shots[active][3];marker=[cx,cy];
 zoom=.8*Math.min(width,height)/(base*(active===6?490:126));update();constrain()
};
populate();update();resize();
new ResizeObserver(resize).observe(cv)
</script>
</body>
</html>
'''

def main():
    data,encoded=audit()
    page=HTML.replace('__PAYLOAD__',json.dumps(data,ensure_ascii=False,separators=(',',':'))).replace('__ATLAS__',encoded)
    (DOC/'Campus_Coverage.html').write_text(page,encoding='utf-8')

if __name__=='__main__':
    main()

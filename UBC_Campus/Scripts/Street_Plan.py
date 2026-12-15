"""Offline location diagram generated from terrain classes. Run with project .venv."""
import numpy as np
import shapely as shp
from pathlib import Path
from ast import parse,literal_eval,Assign
from math import cos,sin,radians
import json

root=Path(__file__).resolve().parents[1]
dest=root/'Documentation'/'Previews'/'v006'
dest.mkdir(exist_ok=True,parents=True)
a=radians(28)
R=np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])
rect=shp.box(-122,-96,46,72)
style={0:'#e4dfd4',1:'#859e82',2:'#b5bd93',3:'#cdceb4',4:'#a9be93',5:'#bed3a6',
       6:'#8ca785',7:'#bdd28d',8:'#bbd397',9:'#dfcba4',10:'#e7d9bc',11:'#d5d3ca',
       12:'#eeebe4',13:'#aeb3b0',14:'#d0ccc1',15:'#c5c5c5',16:'#e6e3d9',
       17:'#f6f3eb',18:'#75aab2',19:'#74a0ae'}
lines=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-122 -72 168 168">','<g transform="scale(1 -1)">']
for code in ['004_012','004_013','005_012','005_013']:
    d=np.load(root/'Build'/'Campus'/('SEC_'+code+'.npz'))
    p=(d['xyz'][:,:2]-[10.44009164,55.54872128])@R.T
    pts=p[d['tri']]
    idx=np.flatnonzero((pts[:,:,0].max(1)>-122)&(pts[:,:,0].min(1)<46)&(pts[:,:,1].max(1)>-96)&(pts[:,:,1].min(1)<72))
    for key,c in style.items():
        group=pts[idx[d['mat'][idx]==key]]
        if not len(group):continue
        shape=shp.coverage_union_all(shp.polygons(group)).intersection(rect).simplify(.17)
        parts=shp.get_parts(shape)
        paths=[]
        for ring in shp.get_rings(parts):
            if ring.length<1.6:continue
            paths.append('M'+' '.join('%.2f,%.2f'%tuple(p) for p in shp.get_coordinates(ring)[:-1])+'Z')
        if paths:lines.append('<path fill="'+c+'" fill-rule="evenodd" d="'+''.join(paths)+'"/>')
lines.extend(['<rect x="-2.1" y="-2.1" width="4.2" height="4.2" fill="#3a4751"/>',
              '<path d="M9 -14 L11 -12 H14 L16 -14 V-22 L14 -24 H11 L9 -22Z" fill="#59979f"/>',
              '</g><g font-family="Arial" fill="#334535" font-size="5.3" font-weight="bold">',
              '<text x="-4" y="-6" text-anchor="end">Ladner</text>',
              '<text x="-78" y="45" text-anchor="middle" transform="rotate(-90 -78 45)">MAIN MALL</text>',
              '<text x="-34" y="55" text-anchor="middle">Library Garden</text></g>',
              '<g transform="translate(30,-55) rotate(28)"><path d="M0 -10L-3 1L0 0L3 1Z" fill="#26342d"/><text x="0" y="8" text-anchor="middle" font-size="6">N</text></g>',
              '<path d="M-112 83v3h20v-3" stroke="#29382e" fill="none"/><text x="-89" y="88" font-size="6">20 m</text></svg>'])
(dest/'Plan.svg').write_text('\n'.join(lines),encoding='utf8')
shots=next(literal_eval(n.value) for n in parse((root/'Scripts/Street_Views.py').read_text('utf8')).body if isinstance(n,Assign) and n.targets[0].id=='SHOTS')
(dest/'Angles.js').write_text('const angles='+json.dumps(shots,indent=1)+';\n',encoding='utf8')
print('Mapped',len(shots),'camera angles.')

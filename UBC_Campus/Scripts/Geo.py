"""Shared georeferencing. Geometry is local easting, northing, absolute height in metres."""
from functools import lru_cache
from pathlib import Path
import json
import csv
import numpy as np
import pyproj
import shapely as s
import rasterio
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "References"
DOC = ROOT / "Documentation"
BUILD = ROOT / "Build" / "Phase1"
BUILD.mkdir(exist_ok=True, parents=True)
ORIGIN = 481536, 5457152
TILE = 256
IX = range(-5,9)
IY = range(-13,6)
EXTENT = s.box(IX.start*TILE,IY.start*TILE,IX.stop*TILE,IY.stop*TILE)
PROJ = pyproj.Transformer.from_crs(4326,32610,always_xy=True)
INV = pyproj.Transformer.from_crs(32610,4326,always_xy=True)

def save(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')

def table(path, rows):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)

def sector(i,j):
    return f"SEC_{i-IX.start:03}_{j-IY.start:03}"

def owner(x,y):
    return sector(int(x//TILE),int(y//TILE))

def tiles():
    for i in IX:
        for j in IY:
            yield sector(i,j), i*TILE, j*TILE

def wgs84(x,y):
    return INV.transform(x+ORIGIN[0],y+ORIGIN[1])

def project(coords):
    x,y=PROJ.transform(coords[:,0],coords[:,1])
    return np.column_stack((x-ORIGIN[0],y-ORIGIN[1]))

@lru_cache(None)
def read(layer):
    folder='Buildings' if layer.startswith(('building','subbuilding')) else 'GIS'
    file=REF / folder / ('ubcv_'+layer+'.geojson')
    features=json.loads(file.read_text(encoding='utf-8-sig'))['features']
    attrs,geom=zip(*[(r['properties'],s.geometry.shape(r['geometry'])) for r in features if r['geometry']])
    geom=s.transform(geom,project)
    for idx in np.where(~s.is_valid(geom))[0]:
        geom[idx]=s.make_valid(geom[idx])
    return list(zip(attrs,geom))

def parts(g,kind='Polygon'):
    if g.is_empty:
        return
    if g.geom_type==kind:
        yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms:
            yield from parts(p,kind)

class Heights:
    def __init__(self):
        with rasterio.open(REF/'Terrain'/'dem.tif') as d:
            assert d.crs.to_epsg()==32610 and d.transform.a==2 and d.transform.e==-2
            self.transform=d.transform
            self.dtm=d.read(1)
            self.missing=self.dtm==d.nodata
            self.dtm[self.missing]=-3
        with rasterio.open(REF/'Terrain'/'dsm.tif') as d:
            assert d.transform == self.transform and d.crs.to_epsg()==32610
            self.dsm=d.read(1)
            self.dsm[self.dsm==d.nodata]=-3
        self.origin=np.array([self.transform.c+1,self.transform.f-1])-ORIGIN
        self.step=np.array([2.,-2.])

    def sample(self, pts, dsm=False):
        rc=((np.asarray(pts)-self.origin)/self.step)[:,::-1].T
        return map_coordinates(self.dsm if dsm else self.dtm,rc,order=1,mode="constant",cval=-3.)

    def z(self,x,y):
        return float(self.sample([[x,y]])[0])

    def cells(self,g):
        lo=np.array(g.bounds[:2])
        hi=np.array(g.bounds[2:])
        x,y=np.mgrid[lo[0]//2*2+1:hi[0]:2,lo[1]//2*2+1:hi[1]:2]
        valid=s.contains_xy(g,x,y)
        return np.column_stack((x[valid],y[valid]))

# Site-aligned basis used only for plaza detail and cameras, leaving grid north unchanged.
TOWER=read('buildings')
TOWER=next(np.array(g.centroid.coords[0]) for p,g in TOWER if p['BLDG_CODE']=='CLCK')
C,S=np.cos(np.deg2rad(28)),np.sin(np.deg2rad(28))
ROT=np.array([[C,S],[-S,C]])
def plaza(x,y):
    return np.array([x,y]) @ ROT + TOWER

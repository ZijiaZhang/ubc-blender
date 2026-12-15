import osmium as o
import shapely as s
from shapely.ops import transform
from pyproj import Transformer
from collections import Counter
t = Transformer.from_crs(4326,32610,always_xy=True).transform
p='UBC_Campus/References/GIS/OSM/ubc.osm.pbf'
f=o.geom.WKBFactory()
features=[]
for i in o.FileProcessor(p).with_locations().with_areas():
    if not i.is_area(): 
        if 'clock tower' in i.tags.get('name','').lower():print(i.id,dict(i.tags))
        continue
    tags=dict(i.tags)
    if i.orig_id() in (1424987,11678160,11683817) or 'building' in tags or 'building:part' in tags:
        g = s.from_wkb(f.create_multipolygon(i))
        name=tags.get('name','')
        if i.orig_id() in (1424987,11678160,11683817):
            print(i.orig_id(),name,len(g.geoms),s.area(transform(t,g)),g.bounds,g.is_valid)
            if i.orig_id()==1424987:campus=g
            if i.orig_id()==11678160:admin=g
        if 'building' in tags or 'building:part' in tags:
            features.append((i.orig_id(),g,tags))
        if any(n in name.lower() for n in ('clock tower','irving','koerner','buchanan','anthropology','beaty','angus','nest','chemistry','hospital','doug mitchell','chan centre','computer science','biological sciences','engineering','thunderbird stadium','library','orchard','bookstore')):print(i.orig_id(),name,g.centroid,dict((k,v) for k,v in tags.items() if k in {'building','building:part','height','building:levels','roof:height'}))
print('bad',len([i for i,g,tg in features if not g.is_valid]))
for area in (campus,admin):
    matches=[tg for i,g,tg in features if area.intersects(g.representative_point()) and 'building' in tg]
    print('counts',len(matches),sum('height' in tg for tg in matches),sum('building:levels' in tg for tg in matches),sum('name' in tg for tg in matches))
    print(Counter(tg['building'] for tg in matches))

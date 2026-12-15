"""Preserve the official tree census. Represent woodland outside it with DSM-based canopy proxies."""
from collections import Counter,defaultdict
import re
from scipy.ndimage import maximum_filter,gaussian_filter
from scipy.spatial import cKDTree
from Geo import *

def anchor(xyz,tri,pts):
    # Query the actual TIN (rather than the source raster) for trunk and camera ground.
    if len(pts)==0:return [],[]
    coords=xyz[tri,:2].astype(float)
    index=s.STRtree(s.polygons(coords))
    r,c=index.query(s.points(pts),predicate='intersects')
    assert len(np.unique(r))==len(pts)
    hit=np.zeros(len(pts),int)
    hit[r]=c
    a,b,c=xyz[tri[hit]].astype(float).transpose(1,0,2)
    n=np.cross(b-a,c-a)
    z=a[:,2]-np.sum(n[:,:2]*(pts-a[:,:2]),axis=1)/n[:,2]
    return z,hit

def generate(dem):
    rng=np.random.default_rng(9123)
    roofs=s.STRtree([g.buffer(.3) for p,g in read('buildings')])
    records=defaultdict(list)
    points=[]
    skip=Counter()
    for p,g in read('campus_trees'):
        if p.get('LIVE_TREE')=='Dead' or re.match('removed|dead|missing|snag|hedge',p.get('TREE_STATUS') or '',flags=re.I):
            skip['status']+=1;continue
        if roofs.query(g,predicate='intersects').size:
            skip['inside building or within 30cm']+=1;continue
        x,y=g.coords[0]
        species=p.get('TAXA') or ''
        pine=bool(re.match('Pseudotsuga|Pinus|Sequoia|Thuja|Picea|Abies|Tsuga|Cedrus|Taxus|Cupress|Larix|Chamaecyparis|Calocedrus',species,re.I)
                  or p.get('TREE_TYPE') in ('Coniferous','C'))
        h=p.get('THEIGHT') or 0
        src='UBC'
        if not 1<=h<=60:
            offsets=np.array([[0,0],[2,0],[-2,0],[0,2],[0,-2]])
            q=dem.sample(offsets+[x,y],True)-dem.z(x,y)
            h=float(np.percentile(q,75));src='DSM estimate'
            if not 3<=h<=53:
                h=rng.uniform(5,14) if pine else rng.uniform(3.2,8.8);src='proxy'
        widths=[w for w in [p.get('CROWNWIDTH1'),p.get('CROWNWIDTH2')] if w and .5<w<27]
        w=float(np.mean(widths)) if widths else min(16,h*rng.uniform(.28,.48) if pine else h*rng.uniform(.53,.86))
        kind='Conifer' if pine else 'Broadleaf'
        variant=int(rng.integers(5)) if pine else int(rng.choice(7,p=[.21,.24,.19,.14,.11,.08,.03]))
        row=[x,y,0,round(h,2),round(w,2),round(rng.uniform(0,6.283),3),kind+str(variant),
             str(p['OBJECTID']),species,src,'measured' if widths else 'proxy']
        records[owner(x,y)].append(row);points.append((x,y))
    index=cKDTree(points)
    dh=np.maximum(dem.dsm-dem.dtm,0)
    avg=gaussian_filter(dh,1)
    # Local peaks at least ~8 m apart. Do not infer street trees or garden plants this way.
    yy,xx=np.where((avg==maximum_filter(avg,size=9))&(avg>7)&(dh<57)&(dem.dtm>1))
    xy=np.column_stack((xx,yy))*dem.step+dem.origin
    valid=s.contains_xy(EXTENT,*xy.T)&(index.query(xy)[0]>7)
    woods=[g for p,g in read('psrp')]+[g for p,g in read('landscape_soft') if p['LSSOFT_TYPE']=='Wild']
    possible=s.STRtree(woods).query(s.points(xy),predicate='within')[0]
    valid[np.unique(roofs.query(s.points(xy),predicate='within')[0])]=False
    for i in np.unique(possible):
        if not valid[i]:continue
        x,y=xy[i]
        h=float(dh[yy[i],xx[i]])
        w=min(15,h*rng.uniform(.31,.52))
        records[owner(x,y)].append([x,y,0,round(h,2),round(w,2),round(rng.uniform(0,6.283),3),
            'Canopy'+str(rng.integers(5)),f'peak_{xx[i]}_{yy[i]}','','DSM woodland proxy','proxy'])
    # Eye positions are pinned to the final ground triangles.
    views={
        'LibraryGarden':(plaza(-74,-9),plaza(29,-11),98.7,23),
        'Koerner':(plaza(-68,-2),plaza(-128,-18),100.3,28),
        'MainMall':(plaza(-70,119),plaza(-78,-75),95.0,32),
        'Clock':(plaza(-43,27),plaza(3,-8),99.0,24),
        'Barber':(plaza(3,-22),plaza(51,-17),94.2,23)}
    cameras={}
    result={};stats=Counter()
    surface=json.loads((BUILD/'surface.json').read_text())['materials']
    for key,x,y in tiles():
        rows=records[key]; cams=[k for k,(a,b,z,l) in views.items() if owner(*a)==key]
        if not rows and not cams:continue
        tile=np.load(BUILD/(key+'.npz'))
        pts=np.array([r[:2] for r in rows]+[views[k][0] for k in cams])
        heights,hits=anchor(tile['xyz'],tile['tri'],pts)
        mat=tile['mat'][hits]
        keep=[]
        for r,z,m in zip(rows,heights,mat):
            if r[6].startswith('Canopy') and surface[m] not in ['Forest','Wild']:
                skip['peak outside woodland']+=1;continue
            if surface[m] in ['Road','Ocean','Pool','Field','Turf']:
                skip['surface conflict']+=1;continue
            r[:3]=[round(v,4) for v in (r[0],r[1],z)]
            keep.append(r)
            stats[r[9]]+=1
        for i,k in enumerate(cams,start=len(rows)):
            a,b,z,l=views[k]
            cameras[k]=dict(eye=[*a,heights[i]+1.7],target=[*b,z],lens=l,surface=surface[mat[i]])
        if keep:result[key]=keep
    print('tree instances',sum(stats.values()),stats,'skipped',skip)
    save(BUILD/'cameras.json',cameras)
    save(BUILD/'trees.json',result)
    save(BUILD/'tree_stats.json',dict(height=stats,skipped=skip))
    headers='x y ground height crown_width yaw prototype source_id taxa height_source crown_source'.split()
    table(DOC/'Tree_Inventory.csv',[dict(sector=k,**dict(zip(headers,r))) for k,rows in result.items() for r in rows])

if __name__=='__main__':
    generate(Heights())

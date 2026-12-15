"""Make a single conforming ground skin per tile. Road edges cut the terrain itself.
No overlaid pavement cards. All boundary types are preserved in the face materials.
"""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import time
from Geo import *

MATS=['Ground','Forest','Wild','Farm','Garden','Lawn','Planting','Field','Turf','Sand',
      'Trail','Access','PathGap','Road','Driveway','Parking','Concrete','Pedestrian','Pool','Ocean']
WIDTH={'Service':4,'Local':6,'Collector':7,'Arterial':8,'Sidewalk':1.75,'Trail':1.6,
       'Ramp':1.8,'Driveway':3,'Primary Pathway':3,'Local Access Pathway':1.6}
class SurfacePlan:
    def __init__(self,dem):
        self.dem=dem
        bands=[]
        def add(name,geom):
            if geom.intersects(EXTENT):
                for p in parts(geom):
                    q=s.set_precision(p.simplify(.075),.001)
                    for poly in parts(q):
                        if poly.area>.025:
                            bands.append((MATS.index(name),poly))
        for p,g in read('psrp'): add('Forest',g)
        for p,g in read('beach'): add('Sand',g)
        for p,g in read('landscape_soft'):
            k=p['LSSOFT_TYPE']
            if k=='Field' and p['LS_CLASS']=='Astro': k='Turf'
            if 'Planting' in k: k='Planting'
            add(k,g)
        hard=read('landscape_hard')
        for p,g in hard: add(p['LSHARD_TYPE'],g)
        for p,g in read('municipal_waterfeatures'):
            if p['STATUS']=='Active': add('Pool',g)
        for p,g in read('water'): add('Ocean',g)
        # Only add approximate-width sections missing from the mapped hardscape.
        # Buffer the coverage instead of each route to avoid double-wide paths.
        hard_shapes=[g.simplify(.06) for p,g in hard]
        coverage=s.union_all(s.buffer(hard_shapes,.38,quad_segs=2),grid_size=.01)
        tree=s.STRtree([coverage])
        s.prepare(coverage)
        rows=[]
        raw=[]; paths=[]; source=[]
        for n,(p,g) in enumerate(read('routes')):
            kind=p['ROAD_TYPE']
            if kind=='Bldg_Inside' or not g.intersects(EXTENT):
                continue
            segment=g.intersection(EXTENT)
            for line in parts(segment,'LineString'):
                if line.length<.01:continue
                coords=s.get_coordinates(line.segmentize(3))
                paths.append([kind, p['NAME'] or '', np.column_stack((coords,dem.sample(coords)+.18)).round(3).tolist()])
                rows.append(dict(feature_index=n,name=p['NAME'],type=kind,length_m=round(line.length,3),
                    pedestrian=p['PEDESTRIAN_ACCESS'],bike=p['BIKE_ACCESS'],vehicle=p['VEHICLE_ACCESS'],
                    stairs=p['STAIRS'],surface=p['SURFACE_TYPE'],jurisdiction=p['JURISDICTION']))
                if kind in WIDTH and not coverage.covers(line):
                    raw.append(line)
                    source.append(kind)
        save(BUILD/'routes.json',paths)
        table(DOC/'Route_Inventory.csv',rows)
        # Split local masks by tile for efficient clipping with small features.
        mask=[]
        for key,x,y in tiles():
            b=s.box(x,y,x+TILE,y+TILE)
            if coverage.intersects(b):
                mask.append(s.clip_by_rect(coverage,*b.bounds).buffer(0))
        masks=s.STRtree(mask)
        gaps=Counter()
        for g,k in zip(raw,source):
            remaining=g
            for ix in masks.query(g):
                remaining=remaining.difference(mask[ix])
            for line in parts(remaining,'LineString'):
                if line.length<1.15:continue
                typ='Trail' if k=='Trail' else ('Access' if WIDTH[k]>=4 else 'PathGap')
                add(typ,line.simplify(.12).buffer(WIDTH[k]/2,quad_segs=3))
                gaps[typ]+=line.length
        print('Routes',len(rows),'gap widths on m',gaps,flush=True)
        self.types=np.array([m for m,p in bands],np.uint8)
        self.geoms=np.array([p for m,p in bands])
        self.idx=s.STRtree(self.geoms)
        self.bound=read('legal_boundary')[0][1]
        self.sea=read('water')[0][1]
        s.prepare(self.sea)
        save(BUILD/'surface.json',dict(materials=MATS,route_parts=len(rows),
            route_m=round(sum(r['length_m'] for r in rows),1),gap_m=gaps,estimated_width_m=WIDTH))

    def mesh(self,args):
        key,x,y=args
        tile=s.box(x,y,x+TILE,y+TILE)
        path=BUILD/(key+'.npz')
        if self.sea.covers(tile):
            # Ocean-only sectors still share exact 2 m perimeter samples.
            edge=s.get_coordinates(tile.segmentize(2))[:-1]
            xy=np.vstack((edge,[x+128,y+128]))
            a=np.arange(len(edge))
            tri=np.stack((a,(a+1)%len(edge),a*0+len(edge)),axis=1)
            mat=np.full(len(tri),MATS.index('Ocean'),np.uint8)
        else:
            ids=self.idx.query(tile,predicate='intersects')
            # Precision and clipping before noding keep the same XYs on neighbouring tiles.
            clip=s.intersection(self.geoms[ids],tile,grid_size=.001)
            good=s.area(clip)>.000001
            clip=clip[good]; ids=ids[good]
            step=2 if -256<=x<256 and -256<=y<256 else 4
            if self.bound.distance(tile)>350: step=8
            a=np.arange(step,TILE,step)
            v=np.stack((a+x,a*0+y,a+x,a*0+y+TILE),axis=1)
            h=np.stack((a*0+x,a+y,a*0+x+TILE,a+y),axis=1)
            grid=s.linestrings(np.concatenate((v,h)).reshape(-1,2,2))
            edges=[tile.segmentize(2).exterior,*grid]
            edges.extend(s.boundary(s.get_parts(clip[s.get_dimensions(clip)==2])))
            network=s.union_all(edges,grid_size=.001)
            regions=s.get_parts(s.polygonize(s.get_parts(network)))
            # Assign materials to regions, then triangulate while respecting holes.
            labels=np.zeros(len(regions),np.uint8)
            if len(ids):
                r,c=s.STRtree(clip).query(s.point_on_surface(regions),predicate='intersects')
                np.maximum.at(labels,r,self.types[ids[c]])
            tris,source=s.get_parts(s.constrained_delaunay_triangles(regions),return_index=True)
            pts=s.get_coordinates(tris).reshape(-1,4,2)[:,:3].copy()
            mat=labels[source]
            # Integer mm keys eliminate duplicate vertices without a weld modifier.
            mm=np.rint(pts.reshape(-1,2)*1000).astype(np.int32)
            _,ix,inv=np.unique(mm.view('i8').reshape(-1),return_index=True,return_inverse=True)
            xy=mm[ix]*.001
            tri=inv.reshape(-1,3)
        a,b,c=xy[tri].transpose(1,0,2)
        cross=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
        tri[cross<0]=tri[cross<0,::-1]
        area=float(np.abs(cross).sum()/2)
        assert abs(area-TILE*TILE)<.003,(key,area)
        keep=np.abs(cross)>1e-9
        tri=tri[keep]; mat=mat[keep]
        z=self.dem.sample(xy)
        wet=np.unique(tri[mat==MATS.index('Ocean')])
        z[wet]=0
        z[s.intersects_xy(self.sea,xy[:,0],xy[:,1])]=0
        # Round height only to avoid floating point drift at shared edges.
        xyz=np.column_stack((xy,z.round(4))).astype('f4')
        np.savez(path,xyz=xyz,tri=tri.astype('i4'),mat=mat)
        return dict(sector=key,x=x,y=y,vertices=len(xyz),triangles=len(tri),
                    min_z=float(z.min()),max_z=float(z.max()),area=area)

def generate(dem):
    start=time.time()
    plan=SurfacePlan(dem)
    print('Plan prepared in',round(time.time()-start,1),'s',flush=True)
    with ThreadPoolExecutor(8) as pool:
        rows=[]
        for i,row in enumerate(pool.map(plan.mesh,tiles())):
            rows.append(row)
            if i%30==0: print(i,row['sector'],round(time.time()-start,1),'s',flush=True)
    table(DOC/'Sector_Inventory.csv',rows)
    print(sum(r["triangles"] for r in rows),'ground triangles',flush=True)

if __name__=='__main__':
    generate(Heights())

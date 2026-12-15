"""Resolve surveyed Acadia planting bays within its coarse garden parcel."""
from Geo import *

scene=read('landscape_soft')
garden=next(g for p,g in scene if p['OBJECTID']==3661)
u=np.array([.882,.471]);u/=np.linalg.norm(u)
v=np.array([-u[1],u[0]])
rows=[]
for item,g in scene:
    if item['LSSOFT_TYPE']!='PlantingBed' or not g.intersects(garden):continue
    box=s.get_coordinates(g.minimum_rotated_rectangle)[:4]
    centre=box.mean(0)
    nx=round(np.ptp(box@u)/3.05)
    ny=round(np.ptp(box@v)/2.44)
    for i in range(nx):
        for j in range(ny):
            mid=centre+u*3.05*(i-(nx-1)*.5)+v*2.44*(j-(ny-1)*.5)
            axis=s.LineString([mid-1.32*u,mid+1.32*u])
            if g.covers(axis.buffer(.58,cap_style='flat')):
                rows.append(np.round(axis.coords,5).tolist())
print('Acadia',len(rows))
path=ROOT/'Build/SiteWorks/Acadia.json'
save(path,rows)

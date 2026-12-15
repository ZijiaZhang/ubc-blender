"""Derive football layouts and clip paint onto the existing campus ground triangles.
Run with the project's .venv Python. Rebuild after replacing terrain or UBC GIS.
"""
from Geo import *
from math import acos, cos, sin, pi, tau

# UBC GIS IDs anchor each rectangle. Sizes in metres (inset from turf perimeter).
# sportfacilities.ubc.ca/thunderbird-park/ publishes the first three dimensions.
# The NSDC + UNA designs are estimates, not surveyed stripe positions.
LAYOUTS = {
    4161: ('Ken Woods', 120*.9144, 75*.9144, 'UBC Sport Facilities'),
    4171: ('Harry Warren', 110*.9144, 71*.9144, 'UBC Sport Facilities'),
    3656: ('MacInnes Family', 88.5, 44.5, 'UBC Sport Facilities'),
    3641: ('NSDC west grass', 105., 68., 'Estimated'),
    3642: ('NSDC east grass', 105., 68., 'Estimated'),
    4167: ('South Turf', 105., 68., 'Estimated'),
    3644: ('Wesbrook Community', 105., 68., 'Estimated'),
}
OUT=ROOT/'Build/Athletic'
OUT.mkdir(exist_ok=True, parents=True)


def paint(length,width,mini=False):
    # World dimension of painted outer extent. Main full-size markings follow
    # IFAB Law 1, with a smaller interpretation for the two across-field games.
    mark=.078 if mini else .111
    x,y=(length-mark)/2,(width-mark)/2
    circle=6. if mini else 9.15
    goal=4.88 if mini else 7.32
    pen=10. if mini else 16.5
    kick=7.5 if mini else 11.
    frame=3.5 if mini else 5.5
    lines=[]
    def line(*p):
        lines.append(s.LineString(p))
    def arc(cx,cy,r,a,b):
        t=np.linspace(a,b,max(17,int((b-a)*r/.21)))
        line(*np.c_[cx+r*np.cos(t),cy+r*np.sin(t)])
    line((-x,-y),(x,-y),(x,y),(-x,y),(-x,-y))
    line((0.,-y),(0.,y))
    arc(0.,0.,circle,0.,tau)
    for k in (-1,1):
        for d in (pen,frame):
            r=goal/2+d
            line((k*x,-r),(k*(x-d),-r),(k*(x-d),r),(k*x,r))
        a=acos((pen-kick)/circle)
        t=np.linspace(-a,a,81)
        line(*np.c_[k*(x-kick-circle*np.cos(t)),circle*np.sin(t)])
        for j in (-1,1):
            t=np.linspace(0,pi/2,24)
            line(*np.c_[k*(x-np.cos(t)),j*(y-np.sin(t))])
    return s.union_all([s.buffer(g,.5*mark,join_style='mitre',cap_style='flat') for g in lines]+
                       [s.Point(k*(x-kick),0.).buffer(.142) for k in (-1,0,1)], grid_size=.0001)


def clip(ink,tri):
    # Work in local XY to preserve well under millimetre precision across
    # sector boundaries. Triangulate each painted patch on its own TIN face.
    footprint=s.polygons(tri[:,:,:2])
    use=s.intersects(footprint,ink)
    pieces=s.intersection(footprint[use],ink)
    facets,source=s.get_parts(s.constrained_delaunay_triangles(pieces),return_index=True)
    p=s.get_coordinates(facets).reshape(-1,4,2)[:,:3,:]
    mask=s.area(facets)>1.e-8
    p=p[mask]; host=tri[use][source[mask]]
    norm=np.cross(host[:,1]-host[:,0],host[:,2]-host[:,0])
    z=host[:,0:1,2]-np.sum((p-host[:,0:1,:2])*norm[:,None,:2],axis=2)/norm[:,2:3]
    baked=np.concatenate((p,z[:,:,None]),axis=2)[:,::-1,:]
    backwards=np.cross(baked[:,1]-baked[:,0],baked[:,2]-baked[:,0])[:,2]<0
    baked[backwards]=baked[backwards,::-1,:]
    return baked, float(s.area(pieces).sum()/ink.area)


def main():
    data=[]
    for p,g in read('landscape_soft'):
        ref=p['OBJECTID']
        if ref not in LAYOUTS or p['LSSOFT_TYPE']!='Field': continue
        name,l,w,source=LAYOUTS[ref]
        rect=s.get_coordinates(g.minimum_rotated_rectangle)[:4]
        centre=rect.mean(0)
        edges=np.diff(rect,axis=0)
        u=edges[np.linalg.norm(edges,axis=1).argmax()]
        u=u/np.linalg.norm(u)
        if u[0]<0: u=-u
        basis=np.array([u,[-u[1],u[0]]])
        local=s.transform(g,lambda points:(points-centre)@basis.T)
        field=s.box(-l/2,-w/2,l/2,w/2)
        assert local.covers(field), (ref,field.difference(local).area)
        kind=8 if p['LS_CLASS']=='Astro' else 7
        patches=[]
        sectors=[]
        for key,x,y in tiles():
            if not s.box(x,y,x+TILE,y+TILE).intersects(g):continue
            b=np.load(BUILD/(key+'.npz'))
            t=b['xyz'][b['tri'][b['mat']==kind]].astype('d')
            t[:,:,:2]=(t[:,:,:2]-centre)@basis.T
            mask=(np.abs(t[:,:,:2])<np.array([l/2+8,w/2+8])).all(axis=2).any(axis=1)
            if mask.any():
                patches.append(t[mask])
                sectors.append(key)
        tri=np.concatenate(patches)
        full=paint(l,w)
        white,coverage=clip(full,tri)
        assert coverage>.995,(name,coverage)
        extra=np.empty((0,3,3))
        goals=[[k*l/2,0,k,0,False] for k in (-1,1)]
        if ref==3644:
            across=paint(64.,44.,True)
            junior=s.union_all([s.transform(across,lambda p:np.c_[k*l/4-p[:,1],p[:,0]]) for k in (-1,1)])
            extra,portion=clip(junior.difference(full),tri)
            assert portion>.995
            goals.extend([[k*l/4,32.*j,0,j,True] for k in (-1,1) for j in (-1,1)])
        report=dict(id=ref,title=name,ubc_name=p['NAME'],surface=p['LS_CLASS'],axis=u.tolist(),
                    centre=centre.tolist(),length=l,width=w,size_basis=source,sectors=sectors,
                    uncovered_percent=round(100*(1-coverage),5),goals=goals,paint_triangles=len(white)+len(extra))
        print(name,len(white),len(extra),coverage,sectors,flush=True)
        np.savez_compressed(OUT/(str(ref)+'.npz'),white=white.astype('f'),junior=extra.astype('f'),surface=tri.astype('f'))
        data.append(report)
    assert len(data)==len(LAYOUTS)
    save(OUT/'Fields.json',data)

if __name__=='__main__': main()

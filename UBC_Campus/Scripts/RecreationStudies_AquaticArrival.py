"""South-facing aquatic entrance and the folded strip above the foyer."""
from mathutils import Vector
import Garden_Materials as gm
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Form, Run, scan_table
from RecreationStudies_Lamps import Lamps


MODULE='AquaticArrivalMall'
VIEWS=('PoolTerrace','PoolLantern')
SCANS=scan_table('Pool court')


def pavers(s):
    # UBC 692 meets the grass of 2827. A staggered inset and dark perimeter
    # end before the MacInnes approach or the transit-side through route.
    grid=Form()
    palette=[s.basic('Silver paver '+str(i),(.224*t,.226*t,.225*t),.893)
             for i,t in enumerate((.644,.823,.888,.991,1.,1.112,1.233))]
    edge=s.basic('Damp joint',(.073,.079,.084),.811)
    x0,x1=300.567,331.113
    def at(u,v,dz):
        x=x0+(x1-x0)*u
        head=-169.916+(x-303.217)*.041 if x>303.217 else -169.916
        y=-174.992+(head+174.992)*v
        return (x,y,s.ground(x,y)+dz)
    n,m=101,23
    for j in range(m):
        for i in range(n+1):
            a=max(0.,(i-.5*(j%2))/n)
            b=min(1.,(i+1.-.5*(j%2))/n)
            if a>=b:
                continue
            uv=((a+.00018,(j+.017)/m),(b-.00018,(j+.017)/m),
                (b-.00018,(j+.983)/m),(a+.00018,(j+.983)/m))
            pts=[at(u,v,.018) for u,v in uv]
            k=palette[1+(i%3)] if j in (0,m-1) else s.rng.choice(palette)
            grid.add(pts,[(0,1,2),(0,2,3)],k)
            s.stats['court_pavers']+=1
    for i in range(n):
        a=at(i/n,.014,.022)
        b=at((i+1)/n,.014,.022)
        s.beam(a,b,.023,.021,edge,grid)
    # Fine-grained extension under the roof between the GIS eave and glass.
    for j in range(4):
        for i in range(48):
            pts=[]
            for a,b in ((.008,.018),(.992,.018),(.992,.982),(.008,.982)):
                x=306.81+(i+a)*.431
                y=-169.749+.043*(x-306.81)+(j+b)*.331
                pts.append((x,y,s.ground(x,y)+.023))
            grid.add(pts,[(0,1,2),(0,2,3)],s.rng.choice(palette))
            s.stats['court_pavers']+=1
    s.put(grid,'Running bond court on pedestrian polygon 692')


def glasshead(s,lamps):
    k=s.key('Pool strip')
    tint=(.312,.713,.822)
    _,bs=gm.basic(k,tint,.293,.013,k)
    bs.inputs['Emission Color'].default_value=(*tint,1.)
    bs.inputs['Emission Strength'].default_value=1.36
    heads=[Vector(p) for p in ((306.657,-168.322,93.861),(309.989,-168.203,94.497),
             (327.743,-167.433,91.642),(354.989,-161.849,96.782),(392.826,-161.849,93.936))]
    for i,(a,b) in enumerate(zip(heads,heads[1:])):
        n=(2,9,13,17)[i]
        w=Run(tuple(a.xy),tuple(b.xy))
        for j in range(n):
            u,v=w.length*j/n,w.length*(j+1)/n
            z,t=a.z+(b.z-a.z)*j/n,a.z+(b.z-a.z)*(j+1)/n
            s.beam(w.p(.084,u+.042,z-.083),w.p(.084,v-.042,t-.083),.033,.031,k,s.lights)
            s.beam(w.p(.081,u+.012,z+.042),w.p(.081,v-.012,t+.042),.062,.071,s.rail)
            w.box(s.trim,.103,u,z-.082,.082,.082,.183,s.al)
            s.stats['additional_lenses']+=1
            if i<3:
                w.box(s.trim,.078,(u+v)/2,88.201,.156,v-u-.081,.071,s.dark)
                for h in (88.244,90.709 if i!=2 else 90.83):
                    w.box(s.trim,.087,u+.065,h,.122,.158,.092,s.rail)
        for j in range(1,n):
            u=j*w.length/n
            z=a.z+(b.z-a.z)*j/n
            s.beam(w.p(.041,u,z-.191),w.p(-.225,u,z-.04),.037,.038,s.rail)
    # Deep sheet-metal cheek above the automatic door.
    for i in range(14):
        y=-168.17+i*.242
        s.trim.box((306.143,y,90.511),(.408,.014,.047),s.rail)
    for y in (-168.18,-165.129):
        s.trim.box((306.441,y,89.334),(.131,.086,2.227),s.pearl)
        s.trim.box((306.409,y,88.339),(.186,.118,.228),s.stain)
    for y in (-167.912,-165.592):
        lamps.disc(306.122,y,90.47,.087)
    for x in (378.182,381.732):
        for i in range(4):
            y=-168.85+i*.524
            z=89.03+(i+1)*.171
            s.trim.box((x,y,z-.058),(.16,.493,.076),s.stain)
        for j in range(5):
            y=-166.713+j*1.151
            u=377.957 if x<379.965 else 381.973
            s.lights.box((u,y,89.832),(.134,.212,.036),s.dark)
            s.lights.box((u,y,89.855),(.088,.184,.013),lamps.lens)
            s.stats['additional_lenses']+=1


def build(scene):
    s=Addition(scene,'Pool court','VBL10071',505,'Aquatics · Evening entrance',MODULE,
               'AQUA and hardscape 692. Acton Ostry and UBC Properties Trust dusk photographs',
               (337.563,-166.642,89.641))
    s.stats['court_pavers']=0
    lamps=Lamps(s)
    pavers(s)
    glasshead(s,lamps)
    s.eye('PoolTerrace',304.216,-177.284,(315.731,-167.436,91.461),19.813)
    s.eye('PoolLantern',370.993,-175.603,(380.057,-163.529,92.463),23.716)
    return s.finish()


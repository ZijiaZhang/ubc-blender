"""Nobel Park pond and Collings Field, pending user testing.

Field 3640 fits into hardscape 975. The outer and inner arcs determine
the orientation of the infield and fence. The cut on the northeast leaves
space for the spectator and team benches.
"""
from math import ceil,cos,sin,pi,tau
from mathutils import Vector
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,rail,CEDAR
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,ZINC,ALLOY,SLAB,EDGE,strip,edges,horizontal_cut
from LandscapeStudies_Lower import trail
from LandscapeStudies_Nest import radial
from LandscapeStudies_Pathways import stream
from LandscapeStudies_Shore import intersection
from LandscapeStudies_Smith import pond
from LandscapeStudies_Wordsworth import water_assets,pad
from Maquette import Form


MODULE="NobelGardens"
VIEWS=("NobelField","NobelPath")
EARTH="Collings | Infield"
LINE="Collings | Chalk"
WIRE="Collings | Fence"
POOL=((321.67,-2344.88),(318.94,-2343.02),(317.02,-2346.37),(315.86,-2346.95),
      (312.05,-2349.91),(308.45,-2351.66),(307.55,-2352.72),(307.18,-2355.94),
      (308.08,-2358.8),(309.82,-2361.08),(313.26,-2363.99),(314.43,-2364.62),
      (317.34,-2372.4),(319.4,-2375.26),(322.31,-2377.48),(327.18,-2378.22),
      (330.3,-2377.74),(331.89,-2377.11),(334.17,-2375.31),(335.03,-2372.59),
      (335.12,-2369.07),(334.7,-2368.11),(332.46,-2365.43),(330.92,-2362.7),
      (326.62,-2358.92),(322.16,-2352.46),(320.89,-2349.95),(320.7,-2348.55),
      (320.73,-2346.63))
CREEK=(((320.69,-2339.43),(325.17,-2342.28)),((328.65,-2328.14),(330.96,-2329.98)),
       ((337.31,-2320.91),(339.244,-2323.381)),((342.12,-2317.89),(343.12,-2320.35)),
       ((351.69,-2313.82),(354.08,-2316.15)),((354.94,-2309.23),(357.08,-2312.26)),
       ((366.87,-2264.19),(370.43,-2265.11)))
FENCE=((412.38,-2374.06),(372.25,-2377.61),(372.13,-2383.29),(372.48,-2388.97),
       (373.29,-2394.59),(374.58,-2400.13),(376.31,-2405.54),(378.49,-2410.79),
       (381.1,-2415.84),(384.12,-2420.65),(387.53,-2425.2),(391.31,-2429.45),
       (395.43,-2433.37),(399.86,-2436.94),(404.57,-2440.13),(409.53,-2442.91),
       (414.7,-2445.28),(420.05,-2447.21),(425.55,-2448.68),(431.15,-2449.7),
       (436.81,-2450.25),(445.85,-2401.66))
FIELD=FENCE+((446.9,-2380.44),(442.21,-2374.79))
GREEN=((435.59,-2437.52),(437.71,-2407.96),(434.78,-2409.14),(431.70,-2409.81),
       (428.54,-2409.96),(425.41,-2409.57),(422.39,-2408.65),(419.57,-2407.24),
       (417.03,-2405.38),(414.84,-2403.11),(413.06,-2400.51),(411.75,-2397.64),
       (410.74,-2393.03),(410.73,-2389.88),(411.26,-2386.77),(412.30,-2383.79),
       (413.83,-2381.03),(383.52,-2380.08),(382.25,-2383.58),(380.64,-2390.83),
       (380.31,-2398.26),(381.26,-2405.62),(382.22,-2409.22),(385.04,-2416.09),
       (389.,-2422.38),(391.38,-2425.24),(396.83,-2430.29),(399.86,-2432.44),
       (406.43,-2435.93),(409.92,-2437.23),(413.50,-2438.23),(420.87,-2439.27),
       (428.30,-2439.04))


def ground(site,loops,finish,z=.029):
    """Trim terrain patches to contour rings and preserve grass cut-outs."""
    f=Form()
    segs=[e for contour in loops for e in edges(contour)]
    levels=sorted({y for contour in loops for _,y in contour})
    for low,high in zip(levels,levels[1:]):
        m=ceil((high-low)/.944)
        if m<1:continue
        for j in range(m):
            y=low+(high-low)*j/m
            h=low+(high-low)*(j+1)/m
            mid=(y+h)*.5
            active=sorted((e for e in segs if min(e[0][1],e[1][1])<mid<max(e[0][1],e[1][1])),
                          key=lambda e:intersection(e,mid))
            for a,b in zip(active[::2],active[1::2]):
                base=[(intersection(e,u),u) for e,u in ((a,y),(b,y),(b,h),(a,h))]
                for k in range(int(min(x for x,_ in base)//1.),ceil(max(x for x,_ in base))):
                    shape=horizontal_cut(base,k,1)
                    if len(shape)<3:continue
                    shape=horizontal_cut(shape,k+1,-1)
                    if len(shape)<3:continue
                    poly=[site.pt(x,v,z) for x,v in shape]
                    faces=[(0,t,t+1) for t in range(1,len(poly)-1)
                           if (poly[t]-poly[0]).cross(poly[t+1]-poly[0]).z>1.e-6]
                    if faces:f.add(poly,faces,finish)
    return f


def mesh_fence(site,line,height):
    frame,mesh=Form(),Form()
    for p,q in zip(line,line[1:]):
        p,q=Vector(p),Vector(q)
        span=(q-p).length
        n=ceil(span/2.876)
        for i in range(n):
            a,b=[site.pt(*p.lerp(q,t)) for t in (i/n,(i+1)/n)]
            frame.stem(a-UP*.182,a+UP*(height+.052),.046,.046,ZINC,8)
            frame.stem(a+UP*height,b+UP*height,.029,.029,ALLOY,7)
            for j in range(1,13):
                foot=a.lerp(b,j/13)
                mesh.stem(foot+UP*.069,foot+UP*height,.005,.005,WIRE,4)
            for j in range(1,ceil(height/.236)):
                mesh.stem(a+UP*(j*.236),b+UP*(j*.236),.005,.005,WIRE,4)
    frame.stem(b-UP*.15,b+UP*(height+.052),.046,.046,ZINC,8)
    return frame,mesh


def diamond(site):
    site.put("Tamped infield",ground(site,(FIELD,GREEN),EARTH))
    mark=Form()
    home=Vector((440.549,-2381.745))
    first=Vector((-.032,-.9995)).normalized()
    third=Vector((-first.y,first.x))*-1.
    rotation=first.to_3d().to_track_quat("X","Z").to_matrix()
    for d in (first,third):
        strip(site.pt,home,home+d*61.59,.083,mark,LINE,.067)
    for u,v in ((0.,0.),(18.29,0.),(18.29,18.29),(.0,18.29)):
        pt=site.pt(*(home+first*u+third*v),.086)
        mark.box(pt,(.383,.383,.068),LINE,rotation)
    pitch=home+(first+third)*8.638
    mark.box(site.pt(*pitch,.067),(.112,.604,.052),LINE,rotation)
    for j in range(64):
        a,b=[pitch+radial(tau*k/64.).xy*2.439 for k in (j,j+1)]
        strip(site.pt,a,b,.056,mark,LINE,.071)
    site.put("Softball diamond",mark)
    for k,(line,height) in enumerate(((FENCE,1.741),
                     (((425.758,-2374.417),(442.21,-2374.79),(446.9,-2380.44),(446.171,-2394.547)),4.708))):
        poles,grid=mesh_fence(site,line,height)
        site.put("Posts "+str(k+1),poles)
        site.put("Fence mesh "+str(k+1),grid)
    frame=Form()
    for x,y,yaw in ((417.041,-2375.408,-.019),(445.572,-2398.282,-1.632)):
        v=radial(yaw)
        w=UP.cross(v)
        rot=v.to_track_quat("X","Z").to_matrix()
        p=site.pt(x,y)
        for sign in (-1.,1.):
            for depth in (-1.,1.):
                q=p+v*(2.718*sign)+w*depth*.713
                frame.stem(site.pt(*q.xy,-.19),q+UP*2.432,.053,.053,ZINC,9)
            q=p+v*sign*2.126
            frame.stem(site.pt(*q.xy,-.19),q+UP*.407,.054,.054,ZINC,9)
        for j in range(6):
            frame.box(p+UP*.432+w*((j-2.5)*.079),(4.997,.071,.066),CEDAR,rot)
        frame.box(p+UP*2.49,(5.789,1.861,.133),WIRE,rot)
    site.put("Team shelters",frame,True)


def build(scene):
    site=Garden(scene,"428 | Nobel · Collings Field",MODULE,"Nobel Park",
                "UBCV 3640 / 975, VWF10062 / VWF10078, UNA Collings Field.")
    water_assets()
    gm.basic(EARTH,(.314,.167,.089),.914,.0,EARTH)
    gm.basic(LINE,(.781,.736,.623),.825,.0,LINE)
    gm.basic(WIRE,(.032,.058,.044),.584,.313,WIRE)
    diamond(site)
    surface,rim,g=pond(site,POOL,72.826,10062)
    for x,y in ((311.31,-2355.709),(322.714,-2373.61),(332.48,-2371.848)):
        p=Vector((x,y,72.835))
        for i in range(16):
            pad(g,p+radial(i*2.399)*(.286+i*.067),i*1.482,.128,i%5==0)
    site.put("Pond",surface)
    site.put("Shore",rim)
    site.planting("Lily banks",g)
    stream(site,"North channel",CREEK,10078)
    site.put("Greenway edge",trail(site,[(327.11,-2345.49),(348.55,-2371.45),(350.23,-2375.34)],1.774,SLAB,EDGE))
    site.view(VIEWS[0],(421.224,-2377.479),(428.247,-2398.136,.544),24.132)
    site.view(VIEWS[1],(335.782,-2356.124),(320.144,-2364.71,.177),26.73)
    return dict(cameras=list(VIEWS),field=3640,water=["VWF10062","VWF10078"])

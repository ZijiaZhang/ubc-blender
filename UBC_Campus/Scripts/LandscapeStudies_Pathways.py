"""Village Lane biofiltration channels. Pending user testing.

The north edge is at left looking along each pair of surveyed banks.
The south-edge inlet flares west, the eastern stream angles to McCrae Lane.
"""
from math import ceil,sin,cos,tau
from mathutils import Vector
import bpy
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS
from LandscapeStudies_Community import Garden,boulder,STONE
from LandscapeStudies_Crescent import UP,SLAB,EDGE,strip,apron
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk
from LandscapeStudies_Village import WATER
from Maquette import Form


MODULE="PathwaysGardens"
VIEWS=("PathwaysStream","PathwaysTerrace")
WEST=(((558.04,-1922.92),(558.04,-1927.65)),
      ((564.38,-1922.784),(564.38,-1927.61)),
      ((566.05,-1922.75),(566.05,-1926.51)),
      ((568.05,-1922.705),(568.05,-1924.71)),
      ((569.53,-1922.673),(569.53,-1924.49)),
      ((627.45,-1921.43),(627.45,-1923.281)),
      ((630.21,-1919.00),(633.72,-1923.15)))
EAST=(((639.87,-1921.02),(639.12,-1922.83)),
      ((673.59,-1920.35),(673.26,-1922.2)),
      ((707.83,-1935.05),(707.21,-1936.49)))
PLAZA=((630.411,-1919.029),(633.837,-1923.097),(635.068,-1924.673),
       (635.046,-1930.502),(638.14,-1930.494),(638.154,-1925.025),
       (639.228,-1922.111),(640.523,-1919.029))
SAND="Village | Tinted plank"
FLASH="Village | Riffle"
GOLD=((.285,.178,.044),(.261,.145,.044),(.238,.197,.078))
GREEN=((.042,.129,.037),(.112,.169,.042),(.112,.189,.068),(.126,.176,.029))


def reed(g,p,h):
    r=g.rng
    g.sedge(p,h*.884,.128)
    d=radial(r.uniform(0.,tau))
    head=p+UP*h+d*r.uniform(.011,.187)
    stalk(g,p,head,.006,(.119,.163,.033))
    w=.013*UP.cross(d)
    tip=head+UP*.091
    g.part((head-w,head+w,tip-w,tip+w,tip+UP*.019),
           [(0,1,2),(1,3,2),(2,3,4)],r.choice(GOLD),[.628,.842,.771,1.03,1.188])


def stream(site,name,banks,seed):
    waves,gravel=Form(),Form()
    clumps=Understory(seed)
    r=clumps.rng
    pairs=[]
    for (a,b),(u,v) in zip(banks,banks[1:]):
        a,b,u,v=map(Vector,(a,b,u,v))
        count=ceil(max((u-a).length,(v-b).length)/.434)
        pairs.extend((a.lerp(u,i/count),b.lerp(v,i/count)) for i in range(count))
    pairs.append(tuple(map(Vector,banks[-1])))
    # Fit each section to both banks and the interior, then spread sharp
    # changes of grade across a few adjacent sections. The water has a slight
    # fall like a shallow rill, with a fine turned-down edge behind the stone.
    heights=[max(site.pt(*a.lerp(b,k/8)).z for k in range(9))+.04 for a,b in pairs]
    last=None
    for i,(a,b) in enumerate(pairs):
        level=max(heights[j]-.026*abs(j-i) for j in range(max(0,i-5),min(i+6,len(pairs))))
        section=[Vector((*a.lerp(b,k/10),level+.0026*sin(.746*i+.872*k))) for k in range(11)]
        if last:
            for q in range(10):
                waves.add([last[q],last[q+1],section[q+1],section[q]],[(0,1,2),(0,2,3)],WATER)
            for k in (0,-1):
                v,w=last[k],section[k]
                waves.add((v,w,w-UP*.688,v-UP*.688),[(0,1,2,3)],EDGE)
            if i%7==2:
                for _ in range(4):
                    p=section[r.randint(1,9)]+UP*.005
                    d=(b-a).normalized().to_3d()*r.uniform(.078,.185)
                    waves.add((p-d,p+UP.cross(d)*.062,p+d),[(0,2,1)],FLASH)
        if i==0 or i==len(pairs)-1:
            v,w=section[0],section[-1]
            waves.add((v,w,w-UP*.603,v-UP*.603),[(0,1,2,3)],EDGE)
        last=section
        for v,w in ((a,b),(b,a)):
            d=(w-v).normalized()
            across=Vector((-d.y,d.x))
            for j in range(4):
                centre=v+d*r.uniform(-.057,.131)+across*r.uniform(-.221,.221)
                size=r.uniform(.074,.236)
                place=Vector((*centre,level-r.uniform(.024,.077)))
                boulder(gravel,r,place,size,STONE if r.random()<.721 else EDGE)
            if min(i,len(pairs)-1-i)<3:continue
            pt=site.pt(*(v-d*r.uniform(.062,.271)),-.028)
            if i%4==1:
                reed(clumps,pt,r.uniform(.453,.921))
            else:
                clumps.sedge(pt,r.uniform(.212,.394),.145)
            for j in range(2):
                point=v-d*r.uniform(.352,1.44)+across*r.uniform(-.166,.166)
                if site.hit(*point)[1]!=6:continue
                base=site.pt(*point,-.026)
                if r.random()<.473:
                    clumps.sedge(base,r.uniform(.212,.602),.119)
                else:
                    tint=r.choice(GREEN)
                    for _ in range(3):
                        clumps.shoot(base,r.uniform(.271,.762),.293,tint)
    site.put(name+" current",waves)
    site.put(name+" riprap",gravel)
    site.planting(name+" iris and rush",clumps)


def build(scene):
    site=Garden(scene,"308 | Pathways · Village Lane channels",MODULE,"Village stream",
                "UBCV VWF10080 & 10081, UBC GRI inventory, hardscape 354 and route 6613.")
    gm.materials[STONE]=bpy.data.materials[STONE]
    gm.meters[STONE]=1.4
    gm.basic(SAND,(.389,.314,.239),.83,.0,SAND)
    gm.basic(FLASH,(.226,.341,.288),.312,.072,FLASH)
    stream(site,"West",WEST,10081)
    stream(site,"East",EAST,10080)
    p=apron(PLAZA,site.pt)
    p.m=[SAND if mat==SLAB else mat for mat in p.m]
    site.put("Inlet forecourt",p)
    f=Form()
    for a,b in zip(PLAZA,PLAZA[1:]):
        strip(site.pt,a,b,.132,f,SLAB,.026)
    for x in (635.444,637.724):
        strip(site.pt,(x,-1919.074),(x,-1930.494),.083,f,SLAB,.027)
    site.put("Pale stone bands",f)
    site.view(VIEWS[0],(636.012,-1921.303),(626.441,-1922.413,.12),28.347)
    site.view(VIEWS[1],(639.844,-1919.61),(647.217,-1921.769,.197),28.153)
    return dict(cameras=list(VIEWS),water=["VWF10080","VWF10081"],route=6613)

"""Beaty Biodiversity north courtyard wetland. Pending user testing."""
from math import tau,sin
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,CEDAR
from LandscapeStudies_College import blossom
from LandscapeStudies_Community import Garden,STONE,boulder
from LandscapeStudies_Crescent import UP,SLAB,EDGE
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk
from LandscapeStudies_Pathways import reed,FLASH
from LandscapeStudies_Village import WATER
from LandscapeStudies_Wordsworth import water_assets
from LandscapeStudies_MainMall import BARK
from Maquette import Form
import Garden_Materials as gm
import bpy


MODULE="CoreGardens"
VIEWS=("CoreGreen","CoreCanopy")
WEST=-27.545
EAST=23.94


def duckweed(g,p):
    r=g.rng
    for i in range(13):
        origin=p+radial(i*2.4)*r.uniform(.011,.099)
        d=radial(r.uniform(0.,tau))*r.uniform(.003,.009)
        v=UP.cross(d)*.762
        g.part((origin-d,origin+v,origin+d,origin-v),[(0,2,1),(0,3,2)],
               r.choice(((.168,.237,.033),(.206,.331,.084),(.121,.249,.039))),
               [.74,1.14,.86,1.43])


def habitat(f,g,base,yaw,L):
    d=radial(yaw)
    side=UP.cross(d)
    r=g.rng
    a=base-d*(L*.5)+UP*.022
    b=base+d*(L*.5)+UP*.057
    f.stem(a,b,.145,.128,BARK,13)
    f.stem(a-d*.006,a,.111,.114,CEDAR,13)
    f.stem(b,b+d*.009,.099,.101,CEDAR,13)
    for i in range(8):
        u=r.uniform(.05,.94)
        p=a.lerp(b,u)
        t=side*r.uniform(-.24,.24)+UP*r.uniform(.117,.237)
        f.stem(p,p+t,.033,.016,BARK,7)
        if i<2:
            f.stem(p+t,p+t+d*.119+UP*.083,.015,.005,BARK,6)
    for j in range(17):
        p=a.lerp(b,r.uniform(.073,.876))
        angle=r.uniform(-.881,.881)
        q=p+side*(.132*sin(angle))+UP*(.115-.056*angle**2)
        g.sedge(q,r.uniform(.025,.073),.121)


def build(scene):
    site=Garden(scene,"488 | Campus core · Beaty wetland",MODULE,"Beaty wetland",
                "UBCV VWF10064 and bed 3318 north half. Biodiversity Research Centre species notes.")
    water_assets()
    gm.materials[BARK]=bpy.data.materials[BARK]
    gm.meters[BARK]=1.41
    channel,wall,logs=Form(),Form(),Form()
    g=Understory(10064)
    r=g.rng
    # The courtyard drops over a metre towards the east. Section the trough
    # across the fall, keeping a horizontal waterline in every transverse cut.
    def mark(t):
        x=WEST+(EAST-WEST)*t
        y=-467.173+.023*t
        z=max(site.pt(x,y-k*.134).z for k in range(9))+.034
        return Vector((x,y,z))
    for i in range(106):
        a,b=mark(i/106.),mark((i+1)/106.)
        mid=a.lerp(b,.5)
        rot=(b-a).to_track_quat("X","Z").to_matrix()
        for j in range(2):
            offset=Vector((0.,-1.062*j,0.))
            wall.box(mid+offset-UP*.223,((b-a).length-.005,.088,.542),EDGE if j else SLAB,rot)
        for j in range(5):
            off=Vector((0.,-.211*j,0.))
            step=Vector((0.,-.211,0.))
            channel.add((a+off,a+off+step,b+off+step,b+off),[(0,1,2),(0,2,3)],WATER)
        for j in range(4):
            p=a.lerp(b,r.uniform(.01,.98))+Vector((.0,-r.uniform(.114,.964),.007))
            if i%11 in (1,2,3):duckweed(g,p)
            if i%13 in (5,6,7,8):
                if j==1:
                    head=p+UP*r.uniform(.62,1.183)+radial(i)*.111
                    g.sedge(p-UP*.076,.682,.143)
                    stalk(g,p-UP*.027,head,.007,(.164,.211,.043))
                    stalk(g,head,head+UP*.161,.019,(.094,.046,.017))
                elif j==2:
                    g.sedge(p-UP*.053,.56,.087)
                    if i%3==0:
                        stem=p+UP*r.uniform(.427,.651)
                        stalk(g,p,stem,.006,(.047,.136,.032))
                        blossom(g,stem,.058,(.741,.459,.027))
            if j==3 and i%3==0:
                boulder(wall,r,p-UP*.063,.139,STONE)
        if i in (9,33,65,80,98):habitat(logs,g,mid+Vector((0.,-.503,.009)),r.uniform(-.244,.244),1.523)
        if mid.x>=19.97:continue
        for j in range(6):
            y=r.uniform(-469.634,-468.377)
            q=site.pt(r.uniform(a.x,b.x),y,-.039)
            if j%3:reed(g,q,r.uniform(.527,.98))
            else:g.sedge(q,r.uniform(.341,.652),.22)
    for p in (mark(0.),mark(1.)):
        wall.box(p+Vector((0.,-.531,-.216)),(.081,1.062,.516),EDGE)
    site.put("Runoff",channel)
    site.put("Jointed edges",wall)
    site.put("Habitat logs",logs)
    site.planting("Cattail, iris, duckweed and reed grass",g)
    site.view(VIEWS[0],(-24.003,-465.579),(-17.337,-467.864,.313),27.742)
    site.view(VIEWS[1],(15.433,-465.416),(7.308,-467.805,.526),25.81)
    return dict(cameras=list(VIEWS),water="VWF10064",bed=3318)

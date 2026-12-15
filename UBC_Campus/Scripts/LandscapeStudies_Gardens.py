"""Two public allotment gardens. Pending user testing.

The UNA plot diagrams guide the counts and arrangement within GIS areas
3659 and 3639. All offsets and angles are metric in the Garden frame.
"""
from math import sin,cos,tau
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,CEDAR,rail
from LandscapeStudies_Community import Garden
from LandscapeStudies_College import blossom
from LandscapeStudies_Crescent import UP,ZINC,ALLOY,EDGE
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,leaf,stalk
from LandscapeStudies_Nobel import ground
from Maquette import Form
import bpy
import Garden_Materials as gm


MODULE="AllotmentGardens"
VIEWS=("HawthornPlots","NobelGarden")
HAWTHORN=((-41.69,-1234.12),(-48.64,-1240.48),(-60.1,-1238.53),(-63.96,-1256.98),(-60.72,-1257.5),
      (-64.49,-1277.83),(-58.19,-1278.44),(-57.14,-1285.86),(-49.35,-1287.01),(-41.78,-1281.63),
      (-40.02,-1270.31),(-43.8,-1265.69),(-46.82,-1265.08))
NOBEL=((370.37,-2366.61),(410.59,-2363.95),(412.84,-2353.52),(381.09,-2345.79),(368.28,-2346.38))
SOIL="Garden | Earth"
PLANK="Allotment | Cedar edging"
DUST="Allotment | Fine gravel"
LEAF=((.046,.139,.051),(.072,.174,.044),(.129,.197,.054),(.018,.072,.028),(.093,.17,.104))


def hawthorn():
    # Thirty-six pairs in three columns. Three further pairs face the shed.
    k=0
    for col in range(3):
        for row in range(12):
            k+=1
            for s in (-1,1):yield k,2.771+4.213*col+s*.758,2.683+2.949*row,1.414,2.023,.0
    for j in range(3):
        for s in (-1,1):yield 37+j,18.296+s*.758,2.738+3.051*j,1.414,2.095,.0


def nobel():
    # The long southern row and west pairs follow the parcel boundaries.
    for k in range(2):yield 1+k,1.653+1.456*k,16.174,1.256,1.904,.133
    for k in range(8):yield 3+k,1.617+1.443*(k%2),12.691-2.68*(k//2),1.27,1.971,.041
    for k in range(14):yield 11+k,5.742+1.63*k,14.659-.116*k,1.393,1.908,-.061
    for k in range(16):yield 25+k,5.761+1.633*k,11.382-.091*k,1.394,1.941,-.059
    for k in range(8):yield 41+k,12.376+1.637*k,7.778-.044*k,1.381,1.922,.0
    for k in range(8):yield 49+k,5.744+1.611*(k%4),7.627-2.852*(k//4),1.396,1.953,.0
    for k in range(20):yield 57+k,1.546+1.936*k,1.561,1.626,1.879,.0
    for k in range(8):yield 77+k,21.629+1.787*k,4.526,1.423,1.783,.0


def crop(f,g,p,d,style):
    r=g.rng
    tone=r.choice(LEAF)
    if style in (1,4):
        # A staked climber or a bush bean. Use opposite, ascending leaf pairs.
        h=r.uniform(.853,1.188) if style==1 else r.uniform(.317,.486)
        if style==1:f.stem(p-UP*.038,p+UP*(h+.061),.011,.009,CEDAR,6)
        root=p+d*.021
        stalk(g,root,root+UP*h,.011,(.089,.139,.032))
        for j in range(8):
            q=root+UP*h*(j+1)/8
            leaf(g,q,radial(j*2.4),.036,.144,.109,tone)
    elif style==3:
        stem=p+UP*r.uniform(.329,.59)
        stalk(g,p,stem,.014,(.062,.139,.036))
        for j in range(4):
            leaf(g,p.lerp(stem,(j+.4)/5.),radial(j*2.4),.068,.163,.08,tone)
        blossom(g,stem,.064,r.choice(((.78,.299,.024),(.743,.58,.068),(.683,.121,.037))))
    else:
        for j in range(7):
            leaf(g,p,radial(j*2.4),.036+j*.021,.172-j*.016,.103,tone)


def shed(site,f,p,angle):
    v=radial(angle)
    w=UP.cross(v)
    rot=v.to_track_quat('X','Z').to_matrix()
    for sign in (-1.,1.):
        for j in range(17):
            centre=p+v*sign*1.172+w*((j-8)*.11)
            f.box(centre+UP*.931,(.077,.104,2.531),PLANK,rot)
        for j in range(21):
            centre=p+w*sign*.953+v*((j-10)*.109)
            f.box(centre+UP*.931,(.104,.066,2.524),CEDAR,rot)
        ridge=p+UP*2.697
        edge=p+w*(sign*1.17)+UP*2.118
        a,b=ridge-v*1.36,ridge+v*1.36
        c,d=edge+v*1.36,edge-v*1.36
        f.add((a,b,c,d),[(0,1,2,3),(3,2,1,0)],ZINC)
        f.stem(a,d,.042,.042,PLANK,7)
        f.stem(b,c,.042,.042,PLANK,7)
        for j in range(14):
            u=v*((j-6.5)*.203)
            f.stem(ridge+u,edge+u,.016,.016,ALLOY,6)
        q=p+v*sign*1.159
        f.add((q+UP*2.686,q+w*.953+UP*2.185,q-w*.953+UP*2.185),
              [(0,1,2),(2,1,0)],PLANK)
    f.box(p-w*1.021+UP*1.023,(.953,.061,2.048),PLANK,rot)
    f.box(p-w*1.081+UP*1.792,(.688,.062,.217),EDGE,rot)
    f.stem(p-w*1.024+v*.36+UP*.988,p-w*1.184+v*.36+UP*.988,.032,.032,ALLOY,9)


def garden(site,name,poly,angle,origin,plots,shed_uv,seed):
    frame,stakes,earth=Form(),Form(),Form()
    g=Understory(seed)
    r=g.rng
    u=radial(angle)
    v=UP.cross(u)
    def pos(x,y):
        q=Vector(origin)+u.xy*x+v.xy*y
        return site.pt(*q.xy)
    for k,x,y,width,length,yaw in plots:
        p=pos(x,y)
        high=max(site.pt(*(p+u*i*.5*width+v*j*.5*length).xy).z for i in (-1,1) for j in (-1,1))
        p.z=high+.164
        d=radial(angle+yaw)
        w=UP.cross(d)
        rot=d.to_track_quat("X","Z").to_matrix()
        earth.box(p-UP*.274,(width-.057,length-.06,.551),SOIL,rot)
        # Individual timber beds rather than an undivided field of plants.
        for sign in (-1,1):
            frame.box(p+w*((length-.034)*sign*.5)-UP*.237,(width,.034,.578),PLANK,rot)
            frame.box(p+d*((width-.037)*sign*.5)-UP*.237,(.037,length-.065,.579),CEDAR,rot)
            for end in (-1,1):
                base=p+w*((length-.161)*sign*.5)+d*((width-.145)*end*.5)
                frame.box(base-UP*.072,(.079,.079,.316),PLANK,rot)
        count=3 if k%6 else 2
        for row in range(count):
            style=r.choice((0,1,2,3,4))
            for j in range(4):
                if r.random()<.139:continue
                x=width*((row+.5)/count-.5)+r.uniform(-.046,.046)
                y=length*((j+.5)/4.-.5)+r.uniform(-.077,.077)
                crop(stakes,g,p+d*x+w*y,d,style)
    shed(site,frame,pos(*shed_uv),angle)
    site.put(name+" gravel",ground(site,(poly,),DUST,.024))
    site.put(name+" walls and shed",frame,True)
    site.put(name+" soil",earth)
    site.put(name+" stakes",stakes)
    site.planting(name+" annual crops",g)


def build(scene):
    site=Garden(scene,"558 | Gardens · Community plots",MODULE,"UNA gardens",
                "UBCV garden boundaries 3659, 3639 and UNA Hawthorn and Nobel community garden maps.")
    gm.materials[SOIL]=bpy.data.materials[SOIL]
    gm.meters[SOIL]=1.386
    gm.basic(DUST,(.225,.193,.142),.947,.0,DUST)
    gm.basic(PLANK,(.223,.129,.078),.833,.0,PLANK)
    garden(site,"Hawthorn",HAWTHORN,-.172,(-64.49,-1277.83),hawthorn(),(12.21,-2.573),3659)
    garden(site,"Nobel",NOBEL,.066,(370.37,-2366.61),nobel(),(35.57,8.035),3639)
    site.view(VIEWS[0],(-55.152,-1238.836),(-54.872,-1249.061,.715),25.472)
    site.view(VIEWS[1],(382.147,-2345.099),(386.324,-2354.26,.55),26.923)
    return dict(cameras=list(VIEWS),gardens=[3659,3639])

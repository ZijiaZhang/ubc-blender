"""George Cunningham Building, 2146 East Mall · production pending testing.

UBC records the 1961 teaching wing and 1971 addition as VBL10039.
Keep the route under the research bridge open at pedestrian level.
"""
from math import atan2, cos, hypot, pi, sin
from random import Random
import numpy as np


PLAN = ((154.2,-409.278),(147.23,-409.336),(147.065,-424.557),
        (186.643,-424.819),(186.739,-418.385),(189.817,-418.407),
        (189.802,-439.596),(194.062,-439.587),(194.05,-441.295),
        (195.861,-441.309),(195.855,-442.143),(201.213,-442.182),
        (201.231,-439.644),(205.816,-439.645),(205.887,-409.321),
        (197.272,-409.259),(197.282,-407.786),(191.007,-407.741),
        (190.995,-409.254),(189.91,-409.251),(189.92,-413.658),
        (186.806,-413.657),(186.808,-409.271),(158.368,-409.211))
ORIGINAL = PLAN[:5]+PLAN[21:]
RESEARCH = PLAN[5:21]
CONNECTOR = (PLAN[4],PLAN[5],PLAN[20],PLAN[21])
WEST_LINK = ((154.2,-409.278),(158.368,-409.211),(158.35,-399.81),(154.2,-399.82))
FINISH = (
    ('Lime','Coping','concrete_wall_007',(1.638,1.599,1.482)),
    ('Piers','Coping','concrete_wall_007',(1.521,1.503,1.438)),
    ('Aged concrete','Coping','concrete_wall_007',(.799,.761,.715)),
    ('Drip','Coping','concrete_wall_007',(.488,.457,.424)),
    ('Warm aggregate','Grit','gravel_concrete_02',(1.241,1.008,.754)),
    ('Sand aggregate','Grit','gravel_concrete_02',(1.201,1.041,.84)),
    ('Peach aggregate','Grit','gravel_concrete_02',(1.211,.973,.712)),
    ('Walk','Coping','concrete_wall_007',(1.14,1.125,1.084)),
    ('Seat stone','Coping','concrete_wall_007',(1.065,1.019,.946)),
    ('Roof ballast','Grit','gravel_concrete_02',(.829,.815,.792)),
)
SCANS={'Cunningham | '+label:('Architecture/'+scan+'_base.jpg',list(tint))
       for label,base,scan,tint in FINISH}


def build(scene):
    import bpy
    import Garden_Materials as gm
    from Campus_Access import Grade,group,camera
    from Maquette import Form
    from mathutils import Matrix,Vector
    frame=scene.objects['EPSG 32610 · Garden frame']
    station=frame.matrix_world.copy()
    surface=Grade(scene)
    col=group(scene,'168 | East Mall · George Cunningham Building','CunninghamMall')
    col['source_uid']='VBL10039'
    col['status']='Production, pending testing'
    col['sources']='UBCV PLAN, VBST10042, VBST10609, NRCan 2 m DSM, UBC Pharmaceutical Sciences, Google Maps'
    rng=Random(10039)
    stats=dict(uid='VBL10039',status='pending testing',panes=0,bays=0,doors=0,
               east_link_m=102.637,west_link_m=100.691,treads=0)
    def grade(x,y):return surface(*(station@Vector((x,y,0))).xy)
    def asset(label,f,solid=False,bevel=0.):
        ob=gm.asset(col,'Cunningham | '+label,f,bevel,np.mean(f.v,axis=0))
        ob.parent=frame
        if solid:ob['collider']='mesh'
        if bevel:ob.modifiers[0].segments=2
        return ob
    def proxy(label,pt,dims,R=None):
        ob=bpy.data.objects.new('Cunningham | '+label,None)
        col.objects.link(ob)
        ob.parent=frame
        ob.location=pt
        ob.empty_display_size=.021
        if R is not None:ob.rotation_euler=R.to_euler()
        ob['collider']='box'
        ob['size_m']=list(dims)
    def use(label,size=1.):
        key='cunn_'+label
        gm.materials[key]=bpy.data.materials[label]
        gm.meters[key]=size
        return key
    def scanned(label,base,scan,tint):
        m=bpy.data.materials['Garden | '+base].copy()
        m.name='Cunningham | '+label
        n=next(n for n in m.node_tree.nodes if n.type=='MIX_RGB' and
               n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        n.inputs[2].default_value=(*tint,1.)
        return use(m.name,1.986 if base=='Grit' else 2.571)
    white,pier,cast,drip,warm,sand,peach,pave,stone,roof=[scanned(*args) for args in FINISH]
    panes=[use('Street | Reflected daylight '+str(n)) for n in range(5)]
    silver=use('Garden | Aluminium')
    zinc=use('Garden | Pewter')
    dark=use('Garden | Slate')
    gm.basic('cunn_blue',(.043,.109,.185),.381,.192,'Cunningham | Blue enamel')
    blue='cunn_blue'
    shadow=use('IBLC | Shadow')
    light=use('Barber | Opal')
    gm.basic('cunn_satin',(.715,.699,.627),.372,.314,'Cunningham | Metal enamel')
    satin='cunn_satin'
    def edge(a,b):
        x,y=a
        u,v=b
        R=Matrix.Rotation(atan2(v-y,u-x),3,'Z')
        base=Vector((x,y,0))
        def P(c,d,z):return base+R@Vector((c,-d,z))
        def B(f,c,d,z,w,t,h,k):f.box(P(c,d,z),(w,t,h),k,R)
        return hypot(u-x,v-y),P,B,R
    def volume(name,ring,lo,hi,k):
        n=len(ring)
        f=Form()
        f.add([(x,y,z) for z in (lo,hi) for x,y in ring],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],k)
        f.add([(x,y,hi) for x,y in ring],[tuple(range(n))],roof)
        f.add([(x,y,lo) for x,y in ring],[tuple(reversed(range(n)))],pier)
        ob=asset(name,f,True)
        ob['uid_plan']='VBL10039'
        ob['base_m']=lo
        ob['roof_m']=hi
    volume('Original wing',ORIGINAL,86.342,102.367,warm)
    volume('Research addition',RESEARCH,86.342,102.637,sand)
    volume('Research link',CONNECTOR,91.819,102.637,cast)
    volume('Passage to Wesbrook',WEST_LINK,93.464,100.691,pier)
    spandrels,framework,metal,glazing,stains,plant,entry,letters=(Form() for _ in range(8))
    def glass(B,c,d,lo,hi,w,n,transom=None,k=zinc):
        pitch=w/n
        B(metal,c,d-.055,(hi+lo)*.5,w+.096,.081,hi-lo+.118,shadow)
        for i in range(n):
            u=c+pitch*(i+.5-.5*n)
            B(glazing,u,d,(lo+hi)*.5,pitch-.026,.058,hi-lo,
              panes[rng.choice((0,1,1,2,2,2,3,4))])
            stats['panes']+=1
        for i in range(n+1):
            B(metal,c+pitch*(i-n*.5),d+.032,(lo+hi)*.5,.037,.076,hi-lo+.051,k)
        for z in (lo,hi):B(metal,c,d+.037,z,w+.072,.086,.054,k)
        if transom is not None:B(metal,c,d+.037,transom,w,.094,.034,k)
        B(metal,c,d+.084,lo-.037,w+.108,.177,.031,silver)
        B(stains,c,d+.067,lo-.089,w+.064,.095,.026,drip)
    def bays(a,b,n,research=False):
        length,P,B,R=edge(PLAN[a],PLAN[b])
        pitch=(length-.34)/n
        top=102.637 if research else 102.367
        for i in range(n):
            c=.17+(i+.5)*pitch
            stats['bays']+=1
            B(spandrels,c,.035,88.562,pitch,.144,2.884,cast)
            glass(B,c,.127,89.106,90.071,pitch-.441,4,k=silver)
            # Narrow five-light upper windows alternate with coloured
            # aggregate panels inside a deep, white concrete grid.
            for j,(z1,z2) in enumerate(((91.384,92.449),(95.306,96.351),(99.237,100.281))):
                tint=rng.choice((sand,warm,warm,peach)) if not research else rng.choice((sand,sand,warm))
                p0=90.603 if not j else z1-2.815
                B(spandrels,c,.146,(p0+z1)*.5,pitch-.272,.318,z1-p0,tint)
                B(spandrels,c,.076,(z1+z2)*.5,pitch-.274,.169,z2-z1,shadow)
                glass(B,c,.196,z1,z2,pitch-.427,5,z1+.273 if (i+j)%4==0 else None)
                B(framework,c,.299,z1-.047,pitch-.337,.176,.091,stone)
                if j==2:B(spandrels,c,.127,(z2+top-.767)*.5,pitch-.272,.296,top-.767-z2,tint)
                for t in (-1,1):
                    h=rng.uniform(.061,.267)
                    B(stains,c+t*(pitch*.5-.331),.312,z1-.101-.5*h,.022,.014,h,cast)
                if (i*2+j)%9==1:
                    d=(pitch-.427)/5
                    B(metal,c+d,.244,z2-.258,d-.041,.056,.445,dark)
                    for h in range(5):
                        B(metal,c+d,.293,z2-.416+h*.073,d-.064,.061,.022,silver)
        for i in range(n+1):
            c=.17+i*pitch
            B(framework,c,.212,(top+90.119)*.5,.367,.484,top-90.119,pier)
            B(framework,c,.448,(top+90.119)*.5,.292,.047,top-90.119,white)
            for z in (90.783,94.698,98.621):
                B(stains,c,.474,z,.284,.007,.013,stone)
        B(framework,length*.5,.227,90.388,length,.556,.548,white)
        B(framework,length*.5,.196,top-.309,length,.582,.619,white)
        B(stains,length*.5,.453,top-.645,length,.081,.043,drip)
        B(stains,length*.5,.467,90.124,length,.083,.043,cast)
    # The 1961 UBC photograph shows twelve bays on the long south
    # elevation and a broad blind wall facing East Mall.
    bays(2,3,12)
    bays(22,23,8)
    bays(0,1,2)
    bays(13,14,9,True)
    bays(5,6,6,True)
    length,P,B,R=edge(PLAN[1],PLAN[2])
    B(framework,length*.5,.184,90.369,length,.491,.603,white)
    B(framework,length*.5,.177,102.053,length,.482,.628,white)
    for i in range(2):
        c=(i+.5)*length*.5
        glass(B,c,.122,89.082,90.036,length*.5-.486,8,k=silver)
        B(framework,c+length*.25-.124,.114,89.457,.219,.272,1.428,pier)
    for i in range(9):
        for j in range(7):
            B(spandrels,(i+.5)*length/9,.043,91.455+j*1.576,
              length/9-.009,.164,1.566,rng.choice((sand,sand,sand,warm)))
    for c in (.138,length-.138):B(framework,c,.141,96.179,.294,.369,11.231,pier)
    # Three punched bays on the northeast return. Service recesses and
    # shorter ends retain the surveyed jogs of the research wing.
    for a,b,n in ((14,15,3),(16,17,2),(10,11,2),(6,7,1),(12,13,1),(3,4,2),(21,22,1)):
        length,P,B,R=edge(PLAN[a],PLAN[b])
        for i in range(n):
            c=(i+.5)*length/n
            w=min(2.094,length/n-.723)
            for z in (91.306,95.239,99.153):
                glass(B,c,.115,z,z+1.216,w,3,z+.908,silver)
                B(framework,c,.151,z-.088,w+.203,.289,.132,pier)
            if a in (14,16):glass(B,c,.133,88.927,90.034,w,3,k=silver)
        B(framework,length*.5,.144,90.394,length,.337,.403,pier)
    for ring,indices,bottom,levels,lites in (
            (WEST_LINK,(1,3),93.464,2,10),(CONNECTOR,(0,2),91.819,3,4)):
        top=100.691 if ring is WEST_LINK else 102.637
        dz=(top-bottom)/levels
        for i in indices:
            length,P,B,R=edge(ring[i],ring[(i+1)%4])
            for j in range(levels):
                base=bottom+dz*j
                B(framework,length*.5,.081,base+.221,length,.261,.441,white)
                glass(B,length*.5,.102,base+.539,base+dz-.226,length-.204,lites,
                      base+dz-.861,silver)
            B(framework,length*.5,.097,top-.092,length,.261,.209,white)
            for c in (.066,length-.066):
                B(metal,c,.135,(top+bottom)*.5,.117,.197,top-bottom,satin)
        x0,x1=min(p[0] for p in ring),max(p[0] for p in ring)
        y0,y1=min(p[1] for p in ring),max(p[1] for p in ring)
        for y in np.arange(y0+.749,y1,.937):
            metal.box(((x0+x1)*.5,y,bottom-.026),(x1-x0-.124,.042,.053),satin)
            if int(y*3)%3==1:
                entry.box(((x0+x1)*.5,y,bottom-.059),(1.232,.126,.069),light)
    for ring,top in ((ORIGINAL,102.367),(RESEARCH,102.637),
                     (WEST_LINK,100.691),(CONNECTOR,102.637)):
        for a,b in zip(ring,ring[1:]+ring[:1]):
            length,P,B,R=edge(a,b)
            B(plant,length*.5,-.081,top+.086,length+.015,.246,.182,pier)
            B(plant,length*.5,-.077,top+.186,length+.049,.294,.035,zinc)
    for x,y,w,t,base,top in ((166.405,-415.021,33.566,4.419,102.367,104.67),
                              (197.123,-423.016,5.637,23.903,102.637,104.67)):
        plant.box((x,y,(base+top)*.5),(w,t,top-base),cast)
        plant.box((x,y,top+.051),(w+.254,t+.254,.107),silver)
        for side in (-1,1):
            for j in range(11):
                if w>t:
                    plant.box((x,y+side*(t*.5+.042),base+.469+.119*j),(w-.687,.139,.052),zinc)
                else:
                    plant.box((x+side*(w*.5+.042),y,base+.469+.119*j),(.139,t-.691,.052),zinc)
    for x,y,h in ((151.876,-415.072,1.031),(164.795,-415.394,.691),
                  (175.911,-415.163,1.226),(177.25,-415.039,1.472),
                  (179.701,-414.967,1.277),(197.787,-423.102,.813),(197.799,-432.62,.695)):
        plant.box((x,y,104.912),(.862,.836,.409),stone)
        plant.stem((x,y,105.036),(x,y,105.036+h),.237,.232,silver,12)
        plant.stem((x,y,105.033+h),(x,y,105.147+h),.337,.341,zinc,12)
    west_floor=90.758
    east_floor=max(88.172,grade(187.83,-416.01)+.056)
    def typeface(text,position,width,rotation):
        curve=bpy.data.curves.new('Cunningham lettering','FONT')
        curve.body=text
        curve.align_x=curve.align_y='CENTER'
        curve.extrude=.017
        curve.resolution_u=3
        obj=bpy.data.objects.new('Cunningham lettering',curve)
        col.objects.link(obj)
        try:
            m=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(curve)
        factor=width/(max(v.co.x for v in m.vertices)-min(v.co.x for v in m.vertices))
        vertices=[Vector(position)+rotation@Vector((v.co.x,-v.co.z,v.co.y))*factor for v in m.vertices]
        faces=[tuple(t.vertices) for t in m.loop_triangles if t.area>1.e-10]
        bpy.data.meshes.remove(m)
        letters.add(vertices,faces,satin)
    # The west entrance is aligned to stairs 2283. At the eastern
    # bridge the second leaf has the WESB UID in the door layer.
    for row,x,y,z,dx,dy in ((512,155.901,-409.448,west_floor,-1,0),
                            (545,187.255,-415.928,east_floor,0,1),
                            (366,190.021,-416.149,east_floor,0,-1)):
        _,P,B,R=edge((x,y),(x+dx,y+dy))
        d=.334 if row==512 else (-.417 if row==545 else .322)
        B(entry,0,d-.127,z+1.338,1.288,.261,2.736,dark)
        B(glazing,0,d+.022,z+1.171,1.041,.078,2.227,panes[1])
        for u in (-.515,.515):B(entry,u,d+.069,z+1.164,.082,.103,2.328,silver)
        for a,h in ((.149,.213),(.938,.074),(2.269,.099)):
            B(entry,0,d+.067,z+a,1.013,.089,h,silver)
        for a in (.813,1.317):
            entry.stem(P(.331,d+.117,z+a),P(.331,d+.226,z+a),.017,.017,silver)
        entry.stem(P(.331,d+.226,z+.762),P(.331,d+.226,z+1.37),.021,.021,silver)
        glass(B,0,d+.025,z+2.402,z+2.666,1.127,1,k=silver)
        if row==512:
            for u,w in ((-1.314,1.179),(1.075,.948)):
                glass(B,u,d+.019,z+.137,z+2.667,w,2,z+2.355,silver)
            B(entry,0,d+.159,z+2.544,1.122,.062,.222,dark)
            typeface('2146',P(0,d+.195,z+2.537),.659,R)
            B(entry,0,d+.656,z+2.674,3.244,1.187,.064,shadow)
        elif row==545:
            B(entry,.874,d+.052,z+1.034,.181,.186,.273,silver)
            B(entry,.874,d+.16,z+1.034,.156,.039,.239,blue)
        proxy('Entrance '+str(row),P(0,d-.024,z+1.328),(1.213,.317,2.659),R)
        stats['doors']+=1
    for label,f in (('Aggregate infill',spandrels),('Exposed concrete structure',framework),
                    ('Sash and transom metalwork',metal),('Daylight glazing',glazing),
                    ('Weathering and drips',stains),('Raised plant and ventilation',plant),
                    ('Entrance hardware',entry)):
        asset(label,f)
    stair,slab,rails,accents,paving,sign,rack=(Form() for _ in range(7))
    def strip(x0,x1,y0,y1,n,m):
        for i in range(n):
            for j in range(m):
                corners=[]
                for a,b in ((0,0),(1,0),(1,1),(0,1)):
                    x=x0+(x1-x0)*(i+a)/n+.005*(1-2*a)
                    y=y0+(y1-y0)*(j+b)/m+.005*(1-2*b)
                    corners.append((x,y,grade(x,y)+.019))
                paving.add(corners+[(x,y,z-.058) for x,y,z in corners],
                           [(0,1,2),(0,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                           rng.choice((pave,pave,pave,stone)))
    def connect(x0,y0,z0,x1,y1,z1,w,steps=0,bars=False):
        length,P,B,R=edge((x0,y0),(x1,y1))
        actual=hypot(length,z1-z0)
        S=R@Matrix.Rotation(-atan2(z1-z0,length),3,'Y')
        point=P(length*.5,0,(z0+z1)*.5)+S@Vector((0,0,-.132))
        proxy('Tread contact' if steps else 'Path contact',point,(actual,w,.264),S)
        if steps:
            for i in range(steps):
                c=(i+.5)*length/steps
                z=z0+(z1-z0)*(i+1)/steps
                bottom=min(z0,z1)-.371
                B(stair,c,0,(z+bottom)*.5,length/steps,w,z-bottom,stone if i%5 else cast)
                B(accents,c-.5*length/steps+.037,0,z+.002,.044,w-.027,.004,drip)
                B(accents,c-.5*length/steps,0,z-.024,.012,w-.037,.042,zinc)
            stats['treads']+=steps
        else:
            slab.box(point,(actual,w,.264),pave,S)
            count=max(1,round(length/1.258))
            for i in range(1,count):
                accents.box(P(length*i/count,0,z0+(z1-z0)*i/count+.003),(.011,w-.021,.006),cast,S)
            for side in (-1,1):
                v=side*(w*.5-.071)
                p0=P(0,v,z0-.151)
                p1=P(length,v,z1-.151)
                a=grade(p0.x,p0.y)-.154
                b=grade(p1.x,p1.y)-.154
                if min(z0-a,z1-b)>.321:
                    slab.add([p0,p1,(p1.x,p1.y,b),(p0.x,p0.y,a)],
                             [(3,2,1,0) if side>0 else (0,1,2,3)],cast)
        if bars:
            n=max(2,round(length/1.327))
            for side in (-1,1):
                v=side*(w*.5-.126)
                for j in range(n+1):
                    u=length*j/n
                    z=z0+(z1-z0)*j/n
                    rails.stem(P(u,v,z-.057),P(u,v,z+.945),.023,.023,silver)
                    accents.stem(P(u,v,z-.034),P(u,v,z+.051),.058,.058,zinc,10)
                rails.stem(P(0,v,z0+.944),P(length,v,z1+.944),.026,.026,silver)
                proxy('Rail',P(length*.5,v,(z0+z1)*.5+.489),(actual,.061,.914),S)
    # Landing and two flights from the East Mall panorama. The upper
    # access remains on the covered outside path beneath the west link.
    low=grade(146.681,-404.542)+.022
    mid=low+(west_floor-low)*5/14
    connect(146.681,-404.542,low,148.359,-404.542,mid,3.974,5,True)
    connect(148.359,-404.542,mid,150.294,-404.542,mid,3.974,0,True)
    connect(150.294,-404.542,mid,153.372,-404.542,west_floor,3.974,9,True)
    connect(153.372,-404.542,west_floor,158.589,-404.542,west_floor,3.974)
    connect(155.927,-406.529,west_floor,155.927,-409.366,west_floor,3.378)
    connect(163.123,-404.542,grade(163.123,-404.542)+.023,
            158.589,-404.542,west_floor,3.974,14,True)
    for x,y,w,t in ((155.981,-402.617,5.181,.193),(154.304,-407.789,.199,2.553),
                    (157.553,-407.789,.199,2.553),(154.201,-406.497,1.663,.172),
                    (158.113,-406.497,.946,.172)):
        bottom=grade(x,y)-.257
        slab.box((x,y,(west_floor+bottom)*.5),(w,t,west_floor-bottom),cast)
        slab.box((x,y,west_floor+.319),(w,t,.643),pier)
        slab.box((x,y,west_floor+.664),(w+.034,t+.034,.059),stone)
        u,v=(w*.5-.074,0) if w>t else (0,t*.5-.074)
        rails.stem((x-u,y-v,west_floor+.951),(x+u,y+v,west_floor+.951),.026,.026,silver)
        for s in (-1,1):
            rails.stem((x+s*u,y+s*v,west_floor+.671),(x+s*u,y+s*v,west_floor+.954),.022,.022,silver)
        proxy('Parapet',(x,y,west_floor+.443),(w,t,.917))
    strip(144.214,146.678,-406.714,-402.585,2,4)
    strip(163.141,181.659,-406.996,-403.196,15,3)
    strip(144.242,145.844,-425.898,-406.721,2,15)
    strip(144.297,184.391,-427.147,-425.936,32,1)
    # Public route under the research span. Grade at the accessible
    # door rises towards the lawn south of the teaching wing.
    landing=grade(187.833,-406.387)+.159
    connect(187.833,-405.425,landing,187.833,-407.556,landing,2.241)
    connect(187.833,-407.556,landing,187.833,-414.874,east_floor,1.716)
    connect(187.833,-414.874,east_floor,187.833,-418.407,east_floor,1.716)
    connect(187.833,-418.407,east_floor,187.833,-420.742,east_floor+.182,1.716)
    southern=grade(187.833,-426.229)+.074
    connect(187.833,-420.742,east_floor+.182,187.833,-422.193,southern,1.716,4,True)
    connect(187.833,-422.193,southern,187.833,-426.229,southern,1.716)
    connect(187.833,-426.229,southern,187.833,-442.408,grade(187.833,-442.408)+.056,1.716)
    connect(187.833,-426.229,southern,184.391,-426.229,grade(184.391,-426.229)+.022,1.466)
    connect(186.714,-406.387,landing,185.136,-406.387,landing,1.942)
    connect(185.136,-406.387,landing,181.659,-404.984,
            grade(181.659,-404.984)+.029,1.942,8,True)
    connect(188.953,-406.387,landing,195.792,-406.387,landing+.128,1.731)
    connect(195.792,-406.387,landing+.128,198.239,-406.387,
            grade(198.239,-406.387)+.059,1.731,4,True)
    strip(198.239,206.394,-407.438,-405.532,7,2)
    # Single sign and dark Sheffield stand visible at the foot of
    # the entry stair on the 2024 East Mall frontage.
    x,y=147.186,-407.491
    h=grade(x,y)
    _,P,B,R=edge((x,y),(x,y-1))
    B(sign,0,0,h+.953,.959,.163,1.998,blue)
    B(sign,0,0,h+.187,1.041,.214,.452,dark)
    for txt,z,width in (('UBC',1.761,.364),('George',1.387,.441),
                        ('Cunningham',1.242,.814),('Building',1.089,.505),('2146 East Mall',.614,.744)):
        typeface(txt,P(0,.086,h+z),width,R)
    proxy('Directory',P(0,0,h+.973),(1.041,.219,1.961),R)
    x,y=145.327,-401.038
    h=grade(x,y)
    for side in (-1,1):
        rack.stem((x,y+side*.312,h-.133),(x,y+side*.312,h+.543),.026,.026,dark)
        rack.stem((x,y+side*.312,h-.037),(x,y+side*.312,h+.036),.059,.059,zinc)
    def bend(i):return (x,y+.312*cos(i*pi/12),h+.543+.312*sin(i*pi/12))
    for i in range(12):rack.stem(bend(i),bend(i+1),.026,.026,dark)
    proxy('Cycle loop',(x,y,h+.431),(.062,.688,.857))
    asset('Exterior stairs',stair)
    asset('Access decks and retaining stone',slab)
    asset('Handrails',rails)
    asset('Tread markers and anchors',accents)
    asset('Sawn concrete paving',paving)
    asset('Directory',sign,bevel=.006)
    asset('Sheffield stand',rack)
    asset('Inlaid lettering',letters)
    for label,x,y,focus,lens in (
            ('CunninghamEntry',140.181,-404.267,(155.846,-406.923,94.015),20.518),
            ('CunninghamCourt',173.941,-432.894,(169.814,-424.641,94.242),16.321),
            ('CunninghamEast',214.543,-407.753,(199.582,-418.004,93.792),21.128)):
        camera(col,label,(x,y,grade(x,y)+1.628),focus,lens).parent=frame
    stats['cameras']=[o.name for o in col.objects if o.type=='CAMERA']
    stats['colliders']=sum('collider' in o for o in col.objects)
    stats['walk_panels']=len(paving.v)//8
    return stats

"""Brock Commons North · 6177 Walter Gage Road. Pending testing."""
from UniversityStudies_Focal import Boulevard,SCANS


BASE=((171.591,160.094),(195.999,159.896),(195.999,206.806),(171.71,206.806))
FOOT=((175.153,163.218),(179.556,163.181),(179.552,160.037),BASE[1],BASE[2],
      (175.266,206.806))
TOWER=((176.243,160.923),(195.576,160.834),(195.576,193.118),(176.243,193.118))


def cladding(s,forms,B,u,v,lo,hi,tint,rib=False,depth=.116):
    walls,trim=forms
    n=max(1,round((v-u)/1.081))
    m=max(1,round((hi-lo)/1.336))
    for i in range(n):
        w=(v-u)/n
        for j in range(m):
            h=(hi-lo)/m
            B(walls,u+w*(i+.5),depth,lo+(j+.5)*h,w-.013,.183,h-.015,tint)
    if rib:
        n=max(1,round((v-u)/.203))
        for i in range(n):
            B(trim,u+(i+.5)*(v-u)/n,depth+.113,(lo+hi)*.5,.037,.052,hi-lo,tint)


def build(scene):
    from Maquette import Form
    s=Boulevard(scene,'Brock North','308 | Walter Gage Road · Brock Commons North',
                'BrockNorthMall','VBL10423',(0.,0.),(1.,0.))
    s.col['sources']='UBC BRCN · entry 936 · HCMA AN000 AN204 AN311 AN312 · Kenneth Chan August 2023'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    ceramic=s.paint('Satin panels',(.714,.735,.746),.476,.153)
    dove=s.paint('Pearl panels',(.581,.607,.643),.527,.122)
    blue=s.paint('Steel blue glass',(.048,.064,.099),.236,.307)
    ebony=s.paint('Dark extrusion',(.024,.027,.034),.386,.401)
    birch=s.paint('Birch soffit',(.738,.629,.439),.67,.012)
    ice=s.paint('Glazed marker',(.437,.762,.747),.211,.084)
    shell,glass,frame,trim,roof,wood,street,letters=(Form() for _ in range(8))
    walls=shell,trim
    views=frame,glass
    s.shell('Ground floor',FOOT,81.71,87.731,ebony,cast,birch)
    s.shell('Overhanging podium',BASE,87.731,92.25,blue,pave,birch)
    s.shell('Sixteen residential levels',TOWER,92.25,136.25,blue,pave,cast)
    s.shell('Set back roof service block',((181.321,168.273),(191.728,168.273),
            (191.728,186.017),(181.321,186.017)),136.25,139.25,dove,pearl,cast)
    s.stats.update(podium=92.25,upper_rows=16,roof=136.25,mech=139.25)
    for i,a in enumerate(TOWER):
        L,P,B,R=s.edge(a,TOWER[(i+1)%4])
        count=6 if i%2==0 else 10
        pitch=(L-4.757)/(count-1)
        for j in range(count):
            c=2.379+j*pitch
            w=1.699 if j in (0,count-1) else (1.023 if i%2==0 else 1.294)
            u=0. if j==0 else prev
            v=c-w*.5
            cladding(s,walls,B,u,v,92.257,136.389,ceramic if (i+j)%3 else dove)
            prev=c+w*.5
            for floor in range(16):
                z=92.25+2.75*floor
                B(frame,c,.056,z+1.362,w,.168,2.729,blue)
                s.window(views,B,c,.123,w-.069,z+.493,z+2.493,
                         2 if j in (0,count-1) else 1,ebony,z+1.856)
                B(trim,c,.161,z+.016,w,.064,.058,ebony)
        cladding(s,walls,B,prev,L,92.257,136.389,ceramic)
        B(trim,L*.5,.066,136.389,L+.196,.336,.064,s.al)
        B(trim,L*.5,-.112,136.298,L,.12,.143,s.zinc)
    for x in (181.288,191.771):
        for j in range(70):roof.box((x,168.483+j*.249,137.731),(.079,.122,2.871),s.zinc)
    for y in (168.242,186.052):
        for j in range(18):roof.box((186.529,y,136.459+j*.143),(10.345,.118,.043),s.al)
    # The fluted podium wraps around both sides of the entrance recess.
    for i,a in enumerate(BASE):
        L,P,B,R=s.edge(a,BASE[(i+1)%4])
        n=8 if i%2==0 else 14
        pitch=L/n
        for j in range(n):
            u=j*pitch
            q=u+pitch*.69
            cladding(s,walls,B,u,q,87.746,92.612,pearl if j%3 else ceramic,True)
            s.window(views,B,(q+u+pitch)*.5,.078,pitch*.31-.039,87.812,92.322,1,ebony,90.121)
        B(trim,L*.5,-.015,92.626,L+.112,.488,.064,s.al)
        if i==3:
            for j in range(12):
                B(wood,L*.5,-.148-.283*j,87.714,L,.278,.045,birch if j%4 else pearl)
            for j in range(10):
                B(trim,2.375+j*4.624,-1.807,87.682,.235,.241,.023,s.opal)
        if i==0:B(wood,3.958,-1.491,87.691,7.93,3.071,.061,birch)
    for i,a in enumerate(FOOT):
        L,P,B,R=s.edge(a,FOOT[(i+1)%6])
        n=max(1,round(L/3.541))
        for j in range(n):
            u=j*L/n
            v=(j+1)*L/n
            c=(u+v)*.5
            z=s.grade(*P(c,.134,0.).xy)
            if i in (2,3,4) and j%3!=1:
                cladding(s,walls,B,u,v,z-.273,87.701,pearl,True)
                continue
            entrance=i==5 and j==n-1
            s.window(views,B,c,.071,v-u-.079,z+.052,87.691,2 if entrance else 3,ebony,z+2.514)
            for h in (.607,1.204):
                B(trim,c,.118,z+h,v-u-.021,.018,.041,ice)
            if entrance:
                for d in (-.091,.091):B(trim,c+d,.189,z+1.221,.023,.071,.548,s.enamel)
                s.lettering(letters,'Brock Commons North',P(c-.822,.157,z+1.472),R,1.006,s.opal)
                s.stats['shop_doors']=2
    for y in (164.993,175.521,186.085,196.671,205.827):
        x=172.095
        z=s.grade(x,y)
        street.box((x,y,(z+87.714)*.5),(.417,.467,87.714-z+.126),cast)
        s.proxy('Arcade pier',(x,y,(z+87.714)*.5),(.43,.47,87.714-z+.126))
    s.strip(street,168.654,175.081,160.106,206.531,6,36,pave,band)
    s.strip(street,174.022,176.373,149.159,160.061,2,8,pave,band)
    for x in (176.347,177.531,178.684):
        z=s.grade(x,159.362)
        street.stem((x,159.362,z-.118),(x,159.362,z+.871),.087,.087,ebony,10)
        s.proxy('Loading bollard',(x,159.362,z+.443),(.175,.175,.886))
    for y in (174.43,182.144,191.202):
        x=170.912
        z=s.grade(x,y)
        street.box((x,y,z+.179),(.677,3.965,.469),cast)
        for j in range(6):
            wood.box((x-.286+j*.114,y,z+.443),(.105,3.981,.079),cedar if j%4 else teak)
        s.proxy('East Mall seat',(x,y,z+.183),(.691,3.952,.524))
    for name,f in (('Light panel grid',shell),('Stacked glazing',glass),
                   ('Sealed blue backpans',frame),('Fluting and flashings',trim),
                   ('Roof ribs',roof),('Entrance soffit',wood),('West arcade',street),
                   ('Door lettering',letters)):s.put(name,f)
    s.view('BrockNorthRoad',168.628,149.137,(183.037,161.619,96.446),20.)
    s.view('BrockNorthGreen',168.283,204.976,(174.818,180.925,92.366),24.)
    return s.finish()

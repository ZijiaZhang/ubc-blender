"""Former Counselling Services Annex · mapped exterior. Pending testing."""
from math import cos,sin,pi
from UniversityStudies_Focal import Boulevard,SCANS


PLAN=((161.163,35.973),(161.154,40.237),(142.104,40.201),(142.146,17.2),
      (162.414,17.236),(162.406,21.569),(164.642,21.573),(164.615,35.979))
FLOOR=85.3948
TOP=88.9064


def build(scene):
    from Maquette import Form
    s=Boulevard(scene,'Counselling','288 | East Mall · Modular annex',
                'CounsellingMall','VBL10421',(0.,0.),(1.,0.))
    s.col['sources']='CNSL · DP19014T R1 · Ryder Architecture DP1.02 DP2.02 DP3.01 · 1930 East Mall'
    s.col['occupation']='Former Counselling Services facility. Current usage unresolved.'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    ash=s.paint('Rain screen',(.346,.366,.371),.697,.016)
    edge=s.paint('Panel joint',(.088,.105,.118),.578,.149)
    door=s.paint('Door frame',(.067,.071,.074),.362,.331)
    wood,glass,metal,walls,roof,apron,rails,letters=(Form() for _ in range(8))
    views=metal,glass
    service=(PLAN[0],PLAN[1],PLAN[2],PLAN[3],(158.479,17.229),(158.477,18.213),
             (162.411,18.221),*PLAN[5:])
    s.shell('Module plinth',service,82.874,FLOOR-.043,cast,cast,cast)
    s.shell('Single storey',service,FLOOR-.043,TOP-.173,s.grey,pave,cast)
    s.shell('Recessed entrance head',((158.479,17.229),PLAN[4],(162.411,18.221),(158.477,18.213)),
            88.111,TOP-.173,s.carbon,cast,cedar)
    s.stats.update(floor_m=FLOOR,parapet_m=TOP)

    # Five lights north, five west, five south and four east. Width and
    # height are the typical dimensions on Ryder's DP3.01 elevations.
    for i,a in enumerate(PLAN):
        L,P,B,R=s.edge(a,PLAN[(i+1)%8])
        B(roof,L*.5,-.079,TOP-.155,L,.183,.283,ash)
        B(roof,L*.5,-.063,TOP-.034,L+.051,.313,.068,s.al)
        B(metal,L*.5,.059,TOP-.21,L,.077,.055,edge)
        x0=.989 if i==4 else 0.
        x1=L-3.934 if i==3 else L
        n=max(1,round((x1-x0)/1.144))
        for j in range(n):
            c=x0+(j+.5)*(x1-x0)/n
            w=(x1-x0)/n
            B(walls,c,.026,87.033,w-.017,.069,3.25,ash if i!=4 else s.grey)
            B(walls,c,.031,84.283,w-.014,.054,2.177,mortar if j%4 else cast)
            B(metal,c,.084,FLOOR,w-.007,.072,.074,s.zinc)
            B(metal,c,.065,88.071,w-.015,.018,.017,edge)
        count={1:5,2:5,3:5,6:4}.get(i,0)
        if not count:continue
        for j in range(count):
            c=((j+.5)*(x1-x0)/count if i!=2 else 4.263+(j+.5)*(L-4.263)/5.)
            h=1.93
            lo=FLOOR+.411
            w=.914
            s.window(views,B,c,.113,w,lo,lo+h,1,door,lo+1.367)
            t=.212 if i==1 else .428
            for off in (-.548,.548):
                B(wood,c+off,t*.5+.051,lo+h*.5,.132,t,h+.269,teak)
            for z in (lo-.094,lo+h+.094):B(wood,c,t*.5+.052,z,1.115,t,.111,cedar)
            B(metal,c,t+.063,lo-.154,1.211,.096,.019,s.al)
            if i!=1:
                for k in range(3):
                    B(wood,c-.336+k*.341,.421,lo+1.733,.035,.074,.437,teak)
        if i==2:
            for c in (4.117,11.148,18.498):
                z=s.grade(*P(c,.169,0).xy)
                B(metal,c,.134,(z+88.621)*.5,.116,.111,88.621-z,s.al)
                B(metal,c,.234,88.551,.283,.349,.167,s.zinc)
        if i==1:
            for c in (.421,9.438,18.504):
                B(metal,c,.169,88.635,.171,.341,.076,s.zinc)

    _,P,B,R=s.edge((158.477,18.213),(162.411,18.221))
    s.window(views,B,1.982,.098,1.981,FLOOR+.013,FLOOR+2.556,2,door,FLOOR+2.133)
    for x in (.395,3.547):B(walls,x,.089,86.788,.841,.107,2.742,s.carbon)
    for x in (1.881,2.104):B(metal,x,.229,86.468,.026,.072,.602,s.enamel)
    for j in range(9):B(wood,1.965,.053+j*.11,88.093,3.916,.102,.029,cedar)
    B(metal,1.964,1.001,88.452,3.958,.128,.618,s.carbon)
    s.lettering(letters,'1930 East Mall',P(1.951,1.076,88.483),R,1.568,s.opal)
    s.stats['shop_doors']=2
    _,P,B,R=s.edge(PLAN[2],PLAN[3])
    B(walls,2.193,.093,FLOOR+1.093,1.146,.114,2.186,door)
    B(walls,2.193,.169,FLOOR+1.055,.919,.059,2.11,s.al)
    B(metal,2.566,.253,FLOOR+1.037,.045,.071,.316,s.enamel)
    B(metal,2.193,.242,FLOOR+2.301,1.271,.499,.069,s.zinc)
    s.stats['shop_doors']+=1
    # Rooftop screen 13 ft 9 in by 18 ft 9 in.
    cx,cy=154.192,29.813
    roof.box((cx,cy,89.08),(3.774,5.249,.724),s.grey)
    for x in (-2.096,2.096):
        for y in (-2.858,2.858):roof.box((cx+x,cy+y,89.283),(.08,.08,1.131),s.zinc)
    for j in range(8):
        for sign in (-1.,1.):
            wood.box((cx+sign*2.121,cy,88.933+j*.123),(.051,5.786,.079),teak)
            wood.box((cx,cy+sign*2.889,88.933+j*.123),(4.242,.051,.079),teak)
    for j in range(6):roof.box((149.996,21.414+j*3.501,TOP-.158),(15.114,.076,.053),s.enamel)

    # Surveyed paving 692 leaves a 1.5 m wide strip on the west face.
    # The old site grade falls northward. Retain the raised return here.
    ramp=Form()
    def access(x0,x1,ys,zs,guard=False):
        for y0,y1,z0,z1 in zip(ys,ys[1:],zs,zs[1:]):
            ramp.add([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1),
                      (x0,y0,z0-.186),(x1,y0,z0-.186),(x1,y1,z1-.186),(x0,y1,z1-.186)],
                     [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],pave)
            if guard:
                n=max(1,round((y1-y0)/.141))
                for x in (x0+.039,x1-.039):
                    for j in range(n):
                        y=y0+(y1-y0)*j/n
                        z=z0+(z1-z0)*j/n
                        rails.box((x,y,z+.504),(.021,.026,1.032),s.zinc)
                        if j%8==0:
                            base=s.grade(x,y)-.111
                            rails.box((x,y,(z+base)*.5),(.084,.102,z-base),s.al)
                    for h in (.106,.946,1.031):
                        rails.stem((x,y0,z0+h),(x,y1,z1+h),.022,.022,s.al,8)
                    s.proxy('Ramp rail',(x,(y0+y1)*.5,(z0+z1)*.5+.511),
                            (.051,y1-y0,1.007+abs(z1-z0)))
    access(159.286,161.614,(9.369,15.719,18.023),
           (s.grade(160.464,9.369)+.023,FLOOR,FLOOR))
    access(140.632,142.047,(18.718,20.42,28.003,29.474,35.501),
           (s.grade(141.32,18.718)+.026,85.031,85.223,85.223,FLOOR),True)
    access(140.614,142.041,(35.5,38.923),(FLOOR,FLOOR))
    rails.box((140.643,37.216,FLOOR+.504),(.067,3.441,1.023),s.zinc)
    rails.box((141.321,38.916,FLOOR+.504),(1.481,.071,1.023),s.zinc)
    s.put('Raised walks',ramp,True)
    s.strip(apron,142.206,158.872,14.331,17.092,20,4,pave,band)
    for j in range(4):
        x=147.649+1.114*j
        y=15.418
        z=s.grade(x,y)
        trace=[(x,y-.436,z-.068)]+[(x,y-.436*cos(k*pi/10),z+.469+.436*sin(k*pi/10))
                                      for k in range(11)]+[(x,y+.436,z-.068)]
        for a,b in zip(trace,trace[1:]):rails.stem(a,b,.027,.027,s.al,8)
        s.proxy('Cycle rack',(x,y,z+.449),(.064,.931,.909))
    for title,f in (('Wood hoods and screen',wood),('Window lights',glass),('Leaders and edges',metal),
                   ('Cement panels',walls),('Roof and plant',roof),('Paving',apron),
                   ('Ramp rails and cycle racks',rails),('Building address',letters)):s.put(title,f)
    s.view('CounsellingNorth',137.745,41.062,(145.27,32.89,86.233),24.)
    s.view('CounsellingSouth',155.693,9.392,(157.458,17.725,86.947),21.)
    return s.finish()

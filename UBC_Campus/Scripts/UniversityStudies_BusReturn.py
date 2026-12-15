"""UBC Exchange · east platform along the Aquatic Centre. Pending testing."""
from UniversityStudies_Detail import Detail,SCANS


def build(scene):
    from Maquette import Form
    s=Detail(scene,'Return platform','581 | Student Union · East bus shelter',
             'BusReturnMall','VBL10354','UBC hard road 557, TransLink, Kenneth Chan, OSM 684991010')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    rail=s.paint('Painted steel',(.028,.031,.034),.391,.556)
    edge=s.paint('Blue glass edge',(.196,.382,.378),.145,.306)
    board=s.paint('Transit blue',(.011,.049,.145),.428,.158)
    marker=s.paint('Transit yellow',(.856,.621,.021),.443,.068)
    # Northbound local abscissa. The shelter is independent of the
    # elevated residence garden. The covered strip lies west of road
    # 557. It ends before the platform begins to curve to the west.
    L,P,B,R=s.edge((400.008,-176.919),(399.903,-96.222))
    n=12
    pitch=L/n
    heights=[s.grade(*P(i*pitch,0.,0.).xy)+3.757 for i in range(n+1)]
    panels=Form()
    s.col['attribution']='© OpenStreetMap contributors · https://www.openstreetmap.org/copyright'
    s.stats.update(bays=n,posts=n+1,seats=0,canopy_length_m=L)
    for i in range(n+1):
        x=pitch*i
        h=heights[i]
        g=h-3.757
        B(s.trim,x,0.,(h+g)*.5,.216,.203,h-g+.179,rail)
        B(s.trim,x,0.,g+.081,.327,.323,.214,s.zinc)
        B(s.trim,x,0.,h-.241,.238,.497,.334,rail)
        B(s.trim,x,1.048,h-.176,.126,3.322,.197,rail)
        s.proxy('Platform support',P(x,0.,(g+h)*.5),(.233,.228,h-g),R)
        for t in (-1.,1.):
            for k in (-1.,1.):
                s.accents.stem(P(x+.129*t,.117*k,g+.183),P(x+.129*t,.117*k,g+.212),.013,.013,s.enamel,6)
        if i in (2,6,10):
            B(s.trim,x,.569,h-.567,.104,.91,.619,board)
            B(s.trim,x,.569,h-.848,.114,.919,.094,marker)
            for side in (-1.,1.):
                _,Q,D,A=s.edge(tuple(P(x,.569,0.).xy),tuple(P(x,.569-side,0.).xy))
                s.lettering(s.accents,'T',Q(0.,.063,h-.523),A,.277,white)
        if i==n:continue
        end=heights[i+1]
        for v,r in ((0.,.118),(2.377,.067)):
            s.trim.stem(P(x,v,h-.191),P(x+pitch,v,end-.191),r,r,rail,4)
        for j in range(4):
            u=x+pitch*j*.25
            v=u+pitch*.25
            a=h+(end-h)*j*.25
            b=h+(end-h)*(j+1)*.25
            B(s.wall,u,1.074,a-.086,.127,3.351,.215,teak if j==2 else cedar)
            for d in (-.518,.748,1.63,2.704):
                B(s.trim,u,d,a+.053,.078,.104,.167,s.al)
                B(s.accents,u,d,a+.143,.126,.112,.027,s.enamel)
            for d0,d1 in ((-.639,1.077),(1.089,2.812)):
                panels.add([P(u+.008,d0,a+.152),P(u+.008,d1,a+.152),
                            P(v-.008,d1,b+.152),P(v-.008,d0,b+.152)],[(0,1,2,3)],s.clear)
                s.stats['panes']+=1
            for d in (-.643,1.083,2.817):
                s.trim.stem(P(u,d,a+.149),P(v,d,b+.149),.018,.018,edge,5)
            if j==1:
                B(s.trim,u,1.53,a-.214,.109,1.477,.049,rail)
                B(s.trim,u,1.53,a-.247,.081,1.433,.026,s.opal)
                B(s.lantern,u,1.53,a-.263,.079,.519,.014,s.sconce)
                s.stats['sconces']+=1
        if i in (1,4,7,10):
            c=x+.5*pitch
            z=s.grade(*P(c,.367,0).xy)
            for j in range(4):
                B(s.wall,c,.184+.121*j,z+.44,2.887,.112,.073,teak)
            for sign in (-1.,1.):
                B(s.trim,c+1.139*sign,.366,z+.187,.114,.449,.534,rail)
                for t in range(4):
                    p=c+sign*1.139
                    d=.184+t*.121
                    s.accents.stem(P(p,d,z+.472),P(p,d,z+.484),.012,.012,s.zinc,8)
            s.proxy('Platform seat',P(c,.366,z+.191),(2.892,.485,.573),R)
            s.stats['seats']+=1
    s.put('Laminated roof glass',panels)
    # Narrow paving ribbon only. Stop before the public road and keep
    # the original aquatic approach slabs, pavilion crossing and podium.
    for i in range(116):
        u=L*i/116+.005
        v=L*(i+1)/116-.005
        for j in range(7):
            p=-.671+.627*j+.005
            q=p+.617
            pts=[]
            for x,d in ((u,p),(u,q),(v,q),(v,p)):
                t=P(x,d,0.)
                t.z=s.grade(t.x,t.y)+.021
                pts.append(t)
            s.wall.add(pts,[(0,1,2),(2,3,0)],band if j==6 or i%16==1 else pave)
    s.view('BusReturnEntry',402.277,-181.724,(400.994,-155.237,s.grade(401.,-155.237)+2.682),32)
    s.view('BusReturnTurn',397.083,-92.143,(400.464,-113.184,s.grade(401.,-113.184)+2.684),27)
    return s.complete()

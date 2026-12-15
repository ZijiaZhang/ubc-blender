"""Georgia Point and Oakwood · Ross Drive. Production pending testing."""
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import GEOP,OAKR


def tower(s,red,slate,frame,cream):
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    z0=81.834
    top=125.765
    pitch=(top-z0)/14
    s.volume('Georgia Point · splayed tower',GEOP[0],78.414,top,cream)
    for r,j,L,P,B,R in s.fronts(GEOP[0]):
        c=L*.5
        B(s.trim,c,.103,top-.057,L+.019,.364,.182,pearl)
        if L<1.3:continue
        if j in (0,14):
            low=2 if j==0 else 3
            high=13 if j==0 else 14
            a=z0+low*pitch-.403
            b=z0+high*pitch
            # Framing changes level between the two splayed planes.
            for u in (.419,L-.419):
                B(s.wall,u,.452,(a+b)*.5,.916,1.036,b-a,white)
            for z in (a,b):B(s.wall,c,.459,z,L+.025,1.063,1.422,white)
            widths=(.174,.148,.166,.114,.112,.118,.168)
            if j==14:widths=widths[::-1]
            prev=.852
            for i,k in enumerate(widths):
                w=k*(L-1.704)
                x=prev+w*.5
                terracotta=i in ((1,2,3,4) if j==0 else (3,4,5,6))
                B(s.wall,x,.142,(a+b)*.5,w,.315,b-a,red if terracotta else slate)
                for t in range(max(1,round(w/.159))):
                    u=prev+(t+.5)*.159
                    if u>prev+w:break
                    s.wall.add([P(u+ds,.303,h) for ds,h in ((0.,a),(.014,a),(.014,b),(0.,b))],
                               [(0,1,2,3)],umber if terracotta else coal)
                for f in range(14):
                    z=z0+f*pitch
                    if low<=f<high:
                        narrow=i in (0,2,5)
                        w1=min(w*.689,.837 if narrow else 1.446)
                        s.window(s.lights,B,x,.401,w1,z+.788,z+2.657,1 if narrow else 2,frame)
                        B(s.trim,x,.324,z+.102,w,.057,.032,drip)
                    else:
                        s.window(s.lights,B,x,.113,w-.067,z+.164,z+pitch-.142,2,frame,z+2.096)
                prev+=w
            continue
        if L<2.179:continue
        n=max(1,round(L/3.375))
        w=L/n
        for i in range(n):
            x=(i+.5)*w
            deck=(j in (5,6,13) and i in (0,n-1)) or j==3
            for f in range(14):
                z=z0+f*pitch
                if j==10 and f==0:
                    s.doors(P,B,c,2.977,frame)
                    B(s.decor,c,.977,z+2.998,4.664,2.318,.139,coal)
                    continue
                if deck and f>0:
                    s.balcony((s.trim,s.rail),P,B,R,x,z,w-.089,1.308,pearl)
                lo=z+(.121 if deck or f==0 else .574)
                s.window(s.lights,B,x,.134,w*(.822 if deck else .513),lo,z+2.666,
                         2 if w>3. or deck else 1,frame,z+.911 if deck else None)
                if not deck and f%2==0:B(s.trim,x,.085,z,w,.136,.043,mortar)
    s.roof.box((116.455,-2007.067,126.167),(9.226,18.725,.954),mortar)
    s.roof.box((116.455,-2007.067,126.731),(9.546,19.004,.239),pearl)


def townhouses(s,red,slate,frame,cream):
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    azure=s.paint('Door turquoise',(.016,.235,.317),.523,.193)
    for k,block in enumerate(OAKR):
        floor=81.496-k*.672
        top=floor+10.528
        s.volume('Oakwood · row '+str(k+1),block,76.674,top,cream)
        for r,j,L,P,B,R in s.fronts(block):
            c=L*.5
            B(s.trim,c,.059,top+.062,L+.061,.208,.192,pearl)
            B(s.wall,c,.109,floor+3.551,L,.361,.399,white)
            if L<1.29:continue
            end=j in (2,24)
            slot=not end and L<3.467
            if end:
                for level in range(3):
                    z=floor+3.478*level
                    for u in (L*.276,L*.726):
                        s.window(s.lights,B,u,.148,1.86,z+.656,z+2.947,2,frame,z+1.145)
                continue
            if slot:
                s.courses(P,L,.007,floor-.52,top,103,.011,band)
                z=s.grade(*P(c,.228,0.).xy)
                if L>1.857:
                    B(s.decor,c,.065,z+1.195,1.071,.117,2.398,azure)
                    B(s.trim,c+.378,.148,z+1.135,.042,.077,.391,s.al)
                    B(s.decor,c,.689,z+2.714,L+.168,1.569,.149,frame)
                    B(s.decor,c,.689,z+2.601,L+.103,1.428,.059,cedar)
                    for i in range(13):B(s.decor,.071,.726,z+.131+i*.16,.103,1.343,.089,teak)
                    B(s.decor,.084,.174,z+1.252,.134,.156,2.564,cedar)
                    s.stats['shop_doors']+=1
                for side in (-1.,1.):
                    s.window(s.lights,B,c+side*L*.2,.138,L*.189,floor+4.228,floor+6.417,1,frame)
                s.window(s.lights,B,c,.118,L-.377,floor+7.16,floor+9.779,2,frame)
                s.guard((s.trim,s.rail),P,B,.024,L-.024,.482,floor+7.041)
                continue
            # Recessed pale masonry at grade. Three-sided white border
            # captures two paired, weathered rust and grey bays.
            B(s.wall,c,.194,floor+7.017,L,.429,6.877,slate)
            B(s.wall,c,.546,top-.213,L+.066,1.246,.514,white)
            for side in (-1.,1.):
                B(s.wall,c+side*(L*.5-.221),.47,floor+6.96,.426,1.211,7.138,white)
            n=2 if L>5.811 else 1
            for i in range(n):
                w=(L-.936)/n
                x=.468+(i+.5)*w
                lo=max(floor+.482,s.grade(*P(x,.207,0.).xy)+.389)
                s.window(s.lights,B,x,.142,w*.718,lo,max(lo+1.119,floor+2.846),2,frame,lo+.511)
                B(s.wall,x-w*.36,.429,floor+6.925,w*.226,.105,6.338,red)
                for level in (1,2):
                    z=floor+level*3.478
                    s.window(s.lights,B,x+w*.101,.516,w*.657,z+.617,z+2.581,2,frame,z+1.064)
            if L>9.214:
                z=s.grade(*P(c,.277,0.).xy)
                B(s.decor,c,.117,z+1.176,1.027,.218,2.348,azure)
                B(s.trim,c+.372,.241,z+1.121,.057,.079,.353,s.al)
                B(s.decor,c,.664,z+2.711,2.189,1.393,.151,frame)
                B(s.decor,c,.664,z+2.597,2.081,1.317,.054,cedar)
                s.stats['shop_doors']+=1
                for u,v in ((.172,c-.969),(c+.969,L-.172)):
                    s.hedge(P,B,R,u,v,1.104,.881,.539,.294)
            else:s.hedge(P,B,R,.172,L-.172,1.104,.881,.539,.294)
        # Small roof boxes occur in pairs down the long wings.
        L,P,B,R=s.edge(block[0][0][2],block[0][0][3])
        for q in range(5):
            for side in (-1.,1.):
                u=L*.5+side*1.821
                d=-5.188-q*9.824
                B(s.roof,u,d,top+.516,1.204,1.025,.934,cast)
                B(s.roof,u,d,top+1.027,1.348,1.166,.112,pearl)
    # Brick centre lane with staggered sand and graphite margins.
    L,P,B,R=s.edge((132.742,-2037.513),(161.113,-2079.426))
    tile=s.paint('Warm court brick',(.378,.194,.122),.712,.018)
    for i in range(159):
        for j in range(10):
            vertices=[]
            for a,b in ((0,0),(1,0),(1,1),(0,1)):
                x,y=P(L*(i+a)/159+.005*(1-2*a),1.613-(j+b)*.322-.005*(1-2*b),0.).xy
                vertices.append((x,y,s.grade(x,y)+.017))
            s.path.add(vertices,[(0,1,2),(0,2,3)],tile if 3<=j<7 else s.rng.choice((cast,band,pave)))


def build(scene):
    s=House(scene,'Georgia Oak','438 | Ross Drive · Georgia Point and Oakwood',
            'GeorgiaOakMall','VBL10247','UBC GEOP OAKR, DP17028, UBC Properties, Wesbrook Properties')
    s.col['second_uid']='VBL10255'
    red=s.paint('Oxidised panel',(.321,.096,.038),.609,.164)
    slate=s.paint('Ribbed grey',(.064,.061,.061),.534,.236)
    frame=s.paint('Black aluminium',(.021,.023,.022),.326,.411)
    cream=s.paint('Pale masonry',(.582,.52,.411),.721,.011)
    tower(s,red,slate,frame,cream)
    townhouses(s,red,slate,frame,cream)
    s.view('GeorgiaOakEntry',141.107,-2021.249,(118.726,-2008.318,96.665),18)
    s.view('GeorgiaOakCourt',132.539,-2037.118,(145.374,-2053.724,84.903),25)
    return s.complete()

"""Wordsworth tower and cityhomes. Pending testing."""
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import WSW1,WSW2


def tower(s,gold,black,slate):
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    base=82.157
    lobby=86.041
    top=131.299
    level=(top-lobby)/15
    s.volume('Birney tower',WSW1[0],79.719,top,slate)
    for r,j,L,P,B,R in s.fronts(WSW1[0]):
        B(s.roof,L*.5,.411,top-.09,L+.092,1.353,.238,pearl)
        if L<1.433:continue
        front=j in (7,20)
        if j==20:
            groups=[(0.,3.371,'dark'),(3.371,12.651,'brass'),(12.651,15.732,'gold'),
                    (15.732,21.403,'dark'),(21.403,L,'west')]
        elif j==7:
            groups=[(0.,4.552,'dark'),(4.552,6.819,'gold'),(6.819,16.997,'brass'),(16.997,L,'dark')]
        elif j in (1,5,9):groups=[(0.,L,'dark')]
        else:groups=[(0.,L,'end')]
        for u,v,kind in groups:
            w=v-u
            c=u+w*.5
            bronze=kind in ('gold','brass')
            wrap=kind in ('end','west')
            if bronze:B(s.wall,c,.047,(base+top)*.5,w,.124,top-base,gold)
            m=max(1,round(w/(2.823 if kind=='dark' else 3.313)))
            pitch=w/m
            for t in range(m):
                centre=u+pitch*(t+.5)
                if kind=='west':
                    z=s.doors(P,B,centre,pitch-.603,black)
                    s.window(s.lights,B,centre,.166,pitch-.364,z+2.737,lobby-.16,3,black)
                else:
                    s.window(s.lights,B,centre,.151,pitch-.293,base+.137,lobby-.189,
                             max(2,round(pitch/1.226)),black,lobby-1.062)
                for k in range(15):
                    z=lobby+k*level
                    tall=wrap or bronze
                    width=pitch-(.094 if wrap else .417 if bronze else .676)
                    bottom=z+(.144 if tall else .408)
                    hi=z+level-.347
                    s.window(s.lights,B,centre,.199,width,bottom,hi,
                             max(1,round(width/1.209)),black,hi-.398)
                    if not wrap:
                        B(s.trim,u+t*pitch,.122,z+level*.5,.027,.046,level,coal)
                        B(s.trim,centre,.122,z+.054,pitch,.041,.021,coal)
            for k in range(15):
                z=lobby+level*k
                if kind=='dark' and k not in (1,14):continue
                if wrap and j in (4,6,8,10,11,13,15,16,17,19,21,22):continue
                rail=k>.5 and kind!='dark'
                depth=1.512 if wrap or kind=='brass' else 1.091
                if k>=12:depth+=.332
                B(s.wall,c,depth*.5,z-.135,w+.021,depth+.025,.266,white)
                B(s.trim,c,depth,z-.124,w+.016,.062,.323,white)
                if rail:
                    s.guard((s.trim,s.rail),P,B,u+.051,v-.051,depth-.057,z)
                    for side in (u+.04,v-.04):
                        B(s.rail,side,depth*.51,z+.592,.018,depth-.098,.986,s.clear)
                        B(s.trim,side,depth*.51,z+1.097,.036,depth-.118,.047,black)
                    s.stats['balconies']+=1
        if j==20:
            centre=L-2.249
            B(s.decor,centre,1.988,85.666,7.442,4.238,.289,gold)
            B(s.decor,centre,1.947,85.842,7.162,4.145,.084,coal)
            B(s.decor,centre,1.229,87.339,7.698,2.737,.683,slate)
            for x in (centre-2.153,centre+1.764):
                g=s.grade(*P(x,1.248,0.).xy)
                s.trim.stem(P(x,1.248,g-.217),P(x,1.248,87.159),.267,.267,pearl,12)
                s.proxy('Lobby pier',P(x,1.248,(g+87.159)*.5),(.467,.467,87.159-g),R)
            s.hedge(P,B,R,.354,centre-2.792,1.969,1.321,.682,.579)
            for i in range(10):
                for t in range(6):
                    points=[]
                    for a,b in ((0,0),(1,0),(1,1),(0,1)):
                        x,y=P(centre-1.915+(t+a)*.638+.004*(1-2*a),(i+b)*.724+.004*(1-2*b),0.).xy
                        points.append((x,y,s.grade(x,y)+.022))
                    s.path.add(points,[(0,2,1),(0,3,2)],band if i in (6,8) else pave)
            s.roof.box((294.426,-2038.711,top+1.645),(14.423,6.238,3.266),mortar,R)
            s.roof.box((294.426,-2038.711,top+3.311),(14.566,6.333,.133),slate,R)
            for k in range(24):
                u=P(3.791+k*.603,-12.181,top+1.604)
                s.roof.box(u,(.187,.286,3.122),drip,R)


def cityhomes(s,gold,black,slate):
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    moss=s.paint('Sedum',(.087,.156,.048),.823,.013)
    for module,block in enumerate(WSW2):
        floor=(80.473,80.524,81.179,81.179)[module]
        roof=floor+9.595
        s.volume('Birney homes '+str(module+1),block,floor-2.711,roof,slate)
        for r,j,L,P,B,R in s.fronts(block):
            if L<.15:continue
            B(s.wall,L*.5,0.,roof+.131,L,.205,.372,slate)
            B(s.trim,L*.5,0.,roof+.343,L+.115,.242,.056,drip)
            frontage=j in ((1,3) if module<2 else (0,2) if module==2 else (1,3))
            count=(2 if module<2 else 9) if frontage else 3
            pitch=L/count
            if pitch<1.519:continue
            yard=j in (1,2) if module<2 else (j==2 if module==2 else j==1)
            for k in range(count):
                u=k*pitch
                c=u+pitch*.5
                if frontage and not yard:
                    # Three planted roof strips per row and a thin
                    # pale margin at each outside corner.
                    for t in range(3):
                        B(s.roof,c,-1.94-t*3.251,roof+.094,pitch-.041,2.707,.116,moss)
                if not frontage:
                    for f in range(3):
                        z=floor+f*3.185
                        s.window(s.lights,B,c,.155,1.353,z+.693,z+2.911,2,black)
                    continue
                z=s.grade(*P(c,.291,0.).xy)
                B(s.wall,c,.026,floor+1.415,pitch,.137,3.445,coal)
                if not yard:
                    s.doors(P,B,u+pitch*.22,1.117,black,z,1)
                    s.window(s.lights,B,u+.684*pitch,.166,pitch*.478,z+.202,z+2.587,2,black)
                    B(s.trim,u+pitch*.22,.664,z+2.776,1.818,1.327,.137,cedar)
                    s.hedge(P,B,R,u+pitch*.48,u+pitch*.932,1.242,.736,.76,.26)
                else:s.window(s.lights,B,c,.158,pitch-.698,z+.137,z+2.784,3,black)
                b=u+.401*pitch
                B(s.wall,b,.256,floor+6.314,pitch*.776,.638,6.336,s.grey)
                for f in (1,2):
                    z=floor+f*3.185
                    s.window(s.lights,B,b,.677,pitch*.547,z+.278,z+2.792,2,black,z+2.234)
                    s.window(s.lights,B,u+.902*pitch,.117,pitch*.151,z+.196,z+2.871,1,black)
                    B(s.trim,b,.594,z+.033,pitch*.757,.051,.053,drip)
                    if f==2 and yard:
                        s.balcony((s.trim,s.rail),P,B,R,c,z,pitch*.713,1.417,cedar)
    s.stats['cityhomes']=22


def build(scene):
    s=House(scene,'Wordsworth','418 | Birney Avenue · Wordsworth','WordsworthMall',
            'VBL10445','UBC WSW1 WSW2, Polygon, Birney exterior gallery, 2026 listings')
    s.col['second_uid']='VBL10446'
    gold=s.paint('Ochre panel',(.562,.357,.123),.438,.346)
    black=s.paint('Mullions',(.019,.023,.026),.379,.395)
    slate=s.paint('Dark zinc',(.091,.121,.159),.492,.18)
    tower(s,gold,black,slate)
    cityhomes(s,gold,black,slate)
    s.view('WordsworthEntry',268.127,-2035.128,(280.887,-2037.367,86.339),22)
    s.view('WordsworthCourt',254.681,-2070.856,(279.141,-2050.738,99.871),22)
    return s.complete()

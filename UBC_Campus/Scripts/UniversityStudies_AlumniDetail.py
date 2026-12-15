"""Robert H. Lee Alumni Centre · terrace signs and cedar ceiling lights."""
from UniversityStudies_Detail import Detail,SCANS
from UniversityStudies_Alumni import RING,DOORS


def build(scene):
    s=Detail(scene,'Lee frontage','508 | University Boulevard · Lee threshold and terrace',
             'AlumniDetailMall','VBL10256','UBCV ALUM, Lee north and south, Jordan Plumb, HCMA')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    # Extend the existing recessed lamp at every other bay in the cedar
    # soffit. The new disc sits 2 mm below the legacy opal face.
    split=(165.469,-277.822)
    for a,b,n,depth in ((4,5,14,4.73),(5,6,11,1.889),(6,split,7,1.823),
                        (split,7,15,1.823),(7,8,8,1.683),(3,4,19,1.74)):
        L,P,B,R=s.edge(*(RING[p] if isinstance(p,int) else p for p in (a,b)))
        for i in range(1,n,2):
            u=i*L/n
            s.lantern.stem(P(u,-depth*.41,90.012),P(u,-depth*.41,90.017),.048,.048,s.sconce,16)
            s.stats['sconces']+=1
        # Small dark recess and drip below the folded metal upper sill.
        B(s.trim,L*.5,.079,90.053,L-.022,.042,.021,s.carbon)
        for i in range(n):
            c=(i+.5)*L/n
            for side in (-1.,1.):
                s.bolt(P,c+side*(L/n*.5-.089),.114,90.129,.009)
    # Buttons and four light fittings at the north and south nameboards.
    x,y=DOORS[525]
    for a,b,n,z in ((DOORS[263],(144.571,-273.338),2,86.641),
                    ((186.187,-273.939),(186.186,-271.833),2,86.641),
                    (DOORS[313],(144.559,-255.814),4,s.grade(164.394,-255.636)+.032),
                    ((x,y),(186.187,-281.538),4,86.641)):
        L,P,B,R=s.edge(a,b)
        w=1.027*n
        for i in range(n):
            c=1.027*(i+.5-.5*n)
            s.pullplate(P,B,c,.341,z,1.027)
            B(s.trim,c,.321,z+2.371,.91,.023,.038,s.al)
            for j in (-1.,1.):s.bolt(P,c+.393*j,.338,z+2.512,.01)
        B(s.accents,0.,.326,z+.033,w+.124,.214,.033,s.zinc)
        B(s.trim,w*.5+.056,.274,z+.972,.141,.167,.239,s.al)
        s.accents.stem(P(w*.5+.056,.357,z+.981),P(w*.5+.056,.382,z+.981),.053,.05,s.enamel,16)
        if n==4:
            for c in (-2.192,2.192):
                B(s.trim,c,.285,z+3.219,.647,.301,.091,s.carbon)
                B(s.lantern,c,.309,z+3.17,.588,.195,.015,s.sconce)
                s.stats['sconces']+=1
    _,P,B,R=s.edge((160.763,-279.397),(185.329,-285.92))
    s.channel(P,B,.354,9.208,-.493,86.641)
    # Pale aggregate pieces with saw cuts and thin seams in the broad
    # return landing. Terminate each joint before the rail bases.
    for i in range(1,8):
        B(s.wall,i*9.562/8,-1.51,86.643,.011,2.623,.004,cast)
    # Two-sided blue directory in the lower sedge strip east of the stairs.
    _,P,B,R=s.edge((173.992,-285.827),(187.77,-289.683))
    z=s.grade(*P(.233,0,0).xy)
    for u in (-.483,.949):
        B(s.trim,u,0,z+.787,.077,.119,1.727,s.al)
        B(s.trim,u,0,z+.011,.195,.183,.043,s.dark)
    B(s.wall,.233,0,z+1.017,1.381,.084,1.26,s.blue)
    B(s.trim,.233,.046,z+.765,1.323,.01,.012,white)
    for text,h,w in (('Robert H. Lee',1.497,.841),('Alumni Centre',1.357,.911),
                     ('UBC Welcome Centre',1.074,.991),('Graham Lee Innovation Centre',.916,1.169),
                     ('6163 University Boulevard',.567,1.114)):
        s.lettering(s.accents,text,P(.233,.051,z+h),R,w,white)
    s.proxy('Directory',P(.233,0,z+.823),(1.513,.116,1.667),R)
    # Existing service face. Box trims, hinges, threshold bump strip and
    # rainscreen return stop short of the higher slit in the masonry.
    _,P,B,R=s.edge(RING[0],RING[1])
    for u in (1.45,2.542):
        for h in (86.923,87.831,88.796):
            B(s.accents,u,.172,h,.045,.031,.171,s.al)
            s.bolt(P,u,.189,h,.009)
    for u in (8.928,13.451):
        s.lamp(P,B,u,.103,89.315)
        B(s.wall,u,.061,87.234,.31,.118,.911,drip)
        B(s.accents,u,.128,87.27,.185,.038,.451,s.black)
        s.bolt(P,u,.153,87.431,.017)
    B(s.trim,11.192,.17,86.627,3.677,.077,.103,s.carbon)
    B(s.trim,11.192,.128,90.047,4.037,.279,.093,s.zinc)
    for i in range(17):
        x=172.704+i*.827
        for t in (-.288,.288):
            y=-254.473+t
            z=s.grade(x,-254.473)+.017
            s.trim.box((x,y,z+.012),(.156,.149,.019),s.zinc)
            for sign in (-1.,1.):
                u,v=x+.055*sign,y+.051*sign
                s.accents.stem((u,v,z+.021),(u,v,z+.037),.009,.009,s.al,6)
    s.view('AlumniDetailEntry',169.773,-288.419,(164.26,-275.78,88.499),31)
    s.view('AlumniDetailCourt',197.243,-257.669,(191.607,-267.916,89.441),25)
    return s.complete()

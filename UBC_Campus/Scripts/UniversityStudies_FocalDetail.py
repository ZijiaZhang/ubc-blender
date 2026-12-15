"""Focal · warm arcade lights and street furniture in the building frame."""
from math import atan2,pi,sin,cos
from UniversityStudies_Detail import Detail,SCANS
from UniversityStudies_Focal import OUTLINE


def build(scene):
    from mathutils import Matrix,Vector
    s=Detail(scene,'Focal shopfront','558 | University Boulevard · Focal terrace lighting',
             'FocalDetailMall','VBL10232','UBC FOCL 67, 72, 74, GBL elevation photographs, UBCPT')
    s.rot=Matrix.Rotation(atan2(-.27198630,.96230112),3,'Z')
    s.base=Vector((239.592,-296.154,0))
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    spans=(((5.046,1.121),(22.317,1.025),1.526,((10.839,2),)),
           ((22.317,1.025),(33.804,.961),1.42,((9.178,1),)),
           ((33.804,.961),(45.779,.894),1.42,((8.739,1),)),
           (OUTLINE[10],OUTLINE[11],1.42,((4.178,1),(7.273,2))),
           (OUTLINE[12],OUTLINE[13],1.42,((3.214,2),)),
           (OUTLINE[13],OUTLINE[14],1.42,((2.181,2),)),
           ((60.412,10.477),(60.412,16.213),1.42,((3.759,1),)),
           (OUTLINE[0],OUTLINE[1],1.42,((6.814,2),)),
           (OUTLINE[1],OUTLINE[2],1.42,((5.893,2),(10.987,2))),
           (OUTLINE[2],OUTLINE[3],1.42,((2.563,2),(11.639,2))),
           (OUTLINE[3],OUTLINE[4],1.16,((3.168,2),)))
    for a,b,d,doors in spans:
        L,P,B,R=s.edge(a,b)
        n=max(1,round(L/1.519))
        for i in range(n):
            u=L*i/n
            # Stainless standoffs, end plates, sloping tension rods
            # and the narrow lens under every second awning light.
            B(s.trim,u,.217,91.618,.124,.151,.676,s.carbon)
            B(s.trim,u,d+.121,91.356,.114,.088,.163,s.al)
            s.accents.stem(P(u,.291,91.874),P(u,d+.116,91.419),.013,.013,s.al,8)
            s.bolt(P,u,.293,91.906,.012)
            s.bolt(P,u,d+.166,91.361,.012)
            if i%2==0:
                B(s.lantern,u+.5*L/n,.497,91.213,.104,.137,.019,s.sconce)
                s.stats['sconces']+=1
        for c,count in doors:
            z=s.grade(*P(c,.293,0).xy)+.031
            for i in range(count):
                u=c+(i+.5-count*.5)*1.022
                B(s.accents,u,.418,z+.128,.869,.019,.161,s.zinc)
                for side in (-1.,1.):s.bolt(P,u+side*.396,.428,z+.183,.009)
                B(s.accents,u,.397,z+1.382,.832,.031,.021,white)
            B(s.accents,c,.418,z+.023,count*1.022+.087,.174,.032,s.al)
    # Existing glazed western enclosure with thin black mullions and
    # hanging pendants, paired with the field-side striped upper valance.
    for a,b in (((5.046,1.121),(.657,1.093)),((.657,1.093),(1.652,9.432))):
        L,P,B,R=s.edge(a,b)
        n=max(1,round(L/1.872))
        for i in range(n):
            c=(i+.5)*L/n
            s.trim.stem(P(c,.436,90.446),P(c,.436,91.529),.014,.014,s.black,8)
            s.trim.stem(P(c,.436,90.301),P(c,.436,90.491),.101,.061,s.carbon,12)
            for j in range(5):
                a0=-pi*.5+j*pi/5
                a1=a0+pi/5
                s.lantern.stem(P(c,.436,90.196+.143*sin(a0)),P(c,.436,90.196+.143*sin(a1)),
                               max(.002,.143*cos(a0)),max(.002,.143*cos(a1)),s.sconce,14)
            s.stats['sconces']+=1
    L,P,B,R=s.edge(OUTLINE[2],OUTLINE[3])
    for i in range(37):
        c=12.971+(i+.5)*.154
        B(s.trim,c,.563,90.539,.151,.069,.647,s.carbon if i%2==0 else pearl)
    B(s.trim,15.82,.483,90.882,5.828,.327,.061,s.black)
    # Three previously modeled pedestrian poles on the southern paving.
    # Maintain their opal profile while connecting the light to dusk.
    for x,y in ((13.488,-4.751),(30.472,-5.191),(45.484,-4.967)):
        g=s.grade(x,y)
        s.lenses.box((x+.482,y,g+4.962),(.504,.143,.018),s.globe)
        s.stats['downlights']+=1
        s.accents.stem((x,y,g-.048),(x,y,g+.061),.172,.159,s.zinc,16)
        for j in range(4):
            a=x+.127*cos(pi*.5*j)
            b=y+.127*sin(pi*.5*j)
            s.accents.stem((a,b,g+.043),(a,b,g+.087),.017,.017,s.al,6)
    for i in range(10):
        x=17.383+i*.831
        g=s.grade(x,-4.511)
        for d in (-1.,1.):
            y=-4.511+.298*d
            s.accents.stem((x,y,g-.064),(x,y,g+.043),.074,.074,s.zinc,12)
            for t in (-.049,.049):
                s.accents.stem((x+t,y,g+.034),(x+t,y,g+.059),.01,.01,s.al,6)
    # East stair arcade. Small low benches in painted segments leave
    # the existing entry, cafe tables and mullions unaltered.
    colours=[s.paint('Seat '+str(i),c,.529,.068) for i,c in enumerate(
             ((.712,.144,.249),(.476,.149,.581),(.027,.416,.433),(.847,.535,.104),(.056,.173,.425)))]
    for i,(x,y,angle) in enumerate(((67.951,4.804,.017),(67.938,8.052,-.147),(68.408,11.122,.07))):
        R=Matrix.Rotation(angle,3,'Z')
        g=s.grade(x,y)
        for j in range(5):
            p=Vector((x,y,g+.259))+R@Vector((0.,(j-2)*.446,0.))
            s.wall.box(p,(.868,.443,.467),colours[(j*3+i*2)%5],R)
        s.trim.box((x,y,g+.035),(.712,2.06,.183),s.carbon,R)
        s.proxy('Painted bench',(x,y,g+.245),(.866,2.221,.492),R)
    s.view('FocalDetailEntry',40.812,-6.367,(46.762,.894,89.818),25)
    s.view('FocalDetailCourt',72.051,11.569,(61.224,7.123,91.668),23)
    return s.complete()

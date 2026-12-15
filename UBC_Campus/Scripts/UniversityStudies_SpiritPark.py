"""Spirit Park Apartments. Production pending testing."""
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import SPPA


def build(scene):
    s=House(scene,'Spirit Park','378 | Osoyoos Crescent · Spirit Park','SpiritParkMall',
            'VBL10074','UBC SPPA, 112, 448, 921, 922, August 2024 Osoyoos, UBC Housing')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    buff=s.paint('Butter siding',(.647,.568,.371),.68,.012)
    sand=s.paint('Straw siding',(.578,.468,.317),.676,.011)
    s.shingle=s.paint('Burnt sienna roof',(.237,.068,.037),.714,.027)
    clay=[s.paint('Terra cotta '+str(i),t,.761,.008) for i,t in enumerate(
        ((.244,.062,.037),(.292,.081,.042),(.327,.099,.062)))]
    floor=96.662
    eave=108.737
    s.volume('Osoyoos twin end courts',SPPA[0],94.518,eave,sand)
    _,P0,B0,R0=s.edge((608.067,-1064.207),(623.097,-1066.572))
    rings,verts,faces=SPPA[0]
    def hipped(x,y,h):
        # Size transition between the main hip and square end roofs.
        along=(x-608.067)*.1554+(y+1064.207)*.9878
        return (x,y,eave+.017+3.539*h*max(.032,min(1.,(31.49-abs(along))*.275)))
    s.roof.add([hipped(*p) for p in verts],faces,s.shingle)
    for u in (-11.601,11.601):
        for v in (-35.472,35.472):
            B0(s.roof,u,v,eave+.451,11.201,11.747,.931,cast)
            B0(s.roof,u,v,eave+.961,11.372,11.938,.121,pearl)
    doors={58:5.512,28:6.926,9:2.882,35:6.513}
    for r,j,L,P,B,R in s.fronts(SPPA[0]):
        wall=sand if j in (52,56,60,64) else buff
        B(s.wall,L*.5,.031,floor+1.389,L,.103,3.914,clay[0])
        B(s.wall,L*.5,.036,floor+7.667,L,.121,8.665,wall)
        for z in (floor+3.311,floor+9.084,eave-.113):
            B(s.trim,L*.5,.143,z,L+.026,.206,.139,white)
        B(s.trim,L*.5,.258,eave-.026,L+.087,.123,.114,drip)
        if L<.551:continue
        s.courses(P,L,.103,floor+3.44,eave-.137,43,.012,band)
        if j in doors or j in (52,56,60,64):
            s.brick(s.wall,P,0.,L,.091,floor-.572,floor+3.233,clay)
        else:s.courses(P,L,.089,floor-.572,floor+3.233,36,.008,mortar)
        if L>=5.317:
            s.trim.stem(P(.114,.179,floor-.227),P(.114,.179,eave-.173),.046,.046,white,8)
        if L<2.21:continue
        if j in doors:
            u=doors[j]
            z=s.doors(P,B,u,2.074,white)
            B(s.decor,u,1.053,z+2.708,3.151,2.097,.149,white)
            B(s.decor,u,1.053,z+2.828,3.247,2.183,.099,drip)
            if j==58:
                B(s.decor,u+1.671,.154,z+1.786,.762,.081,.327,s.blue)
                s.lettering(s.decor,'2715',P(u+1.671,.201,z+1.786),R,.462,white)
                s.hedge(P,B,R,.975,3.623,1.041,1.108,.688)
                s.hedge(P,B,R,7.532,9.723,1.041,1.058,.779)
        paired=j in (50,54,58,62,66)
        n=2 if paired else max(1,round(L/3.544))
        pitch=L/n
        for i in range(n):
            c=pitch*(i+.5)
            w=min(pitch*.666,2.433)
            rail=j in (52,56,60,64) or j in (20,24) and i in (1,4)
            if paired:
                s.gable(P,c,.561,min(2.037,pitch*.508),eave-.383,1.424,sand,white)
                B(s.wall,c,.281,eave-.762,w+.427,.554,.799,sand)
            for f in range(4):
                if f==0 and j in doors and abs(c-doors[j])<w*.5+1.263:continue
                z=floor+f*3.012
                d=.582 if paired and f==3 else .17
                lo=z+(.089 if rail and f else .664)
                hi=z+2.488
                B(s.wall,c,d-.048,(lo+hi)*.5,w+.186,.179,hi-lo+.198,pearl)
                s.window(s.lights,B,c,d+.099,w,lo,hi,3 if w>2.106 else 2,white,hi-.664)
                if rail and f:
                    s.terrace(B,c,min(w+.612,L-.031),z,1.139,white,pearl)
                    for side in (-1.,1.):
                        B(s.wall,c+side*(w*.5+.244),.606,z+1.386,.12,1.113,2.999,sand)
    # A rotated grade-following walk runs from route 2389 to Osoyoos.
    for i in range(13):
        for j in range(2):
            points=[]
            for a,b in ((0,0),(1,0),(1,1),(0,1)):
                x,y=P0(7.981+(i+a)*.945+.005*(1-2*a),1.038-(j+b)*1.043-.005*(1-2*b),0.).xy
                points.append((x,y,s.grade(x,y)+.019))
            s.path.add(points,[(0,1,2),(0,2,3)],band if i in (2,10) else pave)
    s.view('SpiritParkEntry',628.083,-1067.908,(615.911,-1066.051,100.392),21)
    s.view('SpiritParkCourt',617.612,-1018.552,(609.825,-1038.551,102.165),25)
    return s.complete()

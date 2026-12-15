"""Point Grey Apartments, Osoyoos Crescent. Production pending testing."""
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import PGRA


def build(scene):
    s=House(scene,'Point Grey','348 | Osoyoos Crescent · Point Grey Apartments','GreyMall',
            'VBL10145','UBC PGRA, entrance 683, path 6043, Acadia Park Housing, Living Lab')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    straw=s.paint('Pale lap',(.566,.479,.339),.723,.013)
    linen=s.paint('Flax siding',(.642,.551,.413),.698,.011)
    clay=[s.paint('Kiln '+str(i),rgb,.746,.008) for i,rgb in enumerate(
        ((.264,.076,.042),(.318,.097,.052),(.236,.055,.039)))]
    floor=94.887
    eave=106.934
    s.volume('Osoyoos four-storey wings',PGRA[0],92.794,eave,straw)
    s.shingle=s.paint('Russet tile',(.205,.059,.028),.742,.014)
    # The four square end pavilions have level roof areas. Suppress
    # the hips there, preserving the main ridge on the centre line.
    rings,verts,faces=PGRA[0]
    s.roof.add([(x,y,eave+.015+2.924*h*max(.071,1.-max(0.,abs(y+1261.84)-14.)*
                max(0.,abs(x-616.57)-3.)*.052)) for x,y,h in verts],faces,s.shingle)
    for x in (603.523,629.347):
        for y in (-1237.461,-1286.491):
            s.roof.box((x,y,107.475),(9.073,12.255,1.133),cast)
    for r,j,L,P,B,R in s.fronts(PGRA[0]):
        c=L*.5
        x,y=P(c,0.,0.).xy
        entrance=624.<x<625. and -1263.<y<-1261.
        B(s.trim,c,.131,eave-.058,L+.059,.277,.144,pearl)
        B(s.trim,c,.265,eave+.017,L+.072,.106,.116,drip)
        B(s.wall,c,.037,floor+1.248,L,.137,3.525,clay[1])
        B(s.trim,c,.121,floor+3.035,L+.028,.229,.136,white)
        B(s.wall,c,.028,floor+7.507,L,.084,8.973,linen if j%4==0 else straw)
        if L<.561:continue
        s.courses(P,L,.074,floor+3.046,eave-.031,48,.013,band)
        if x>623.5 and -1277.15<=y<=-1246.811:
            s.brick(s.wall,P,0.,L,.108,floor-.46,floor+2.961,clay)
        else:
            s.courses(P,L,.109,floor-.421,floor+2.96,31,.009,mortar)
        if j%4==0:
            z=s.grade(*P(.131,.178,0.).xy)
            s.trim.stem(P(.131,.178,z+.093),P(.131,.178,eave-.084),.054,.054,pearl,7)
        if L<2.34:continue
        if (3.67<L<4.72 and (abs(y+1261.84)>26. or j%3==0)) or entrance:
            s.gable(P,c,.219,L*.474,eave-.214,1.275,linen,white)
        n=max(1,round(L/3.995))
        pitch=L/n
        for i in range(n):
            u=(i+.5)*pitch
            w=min(2.393,pitch*.653)
            terrace=3.181<pitch<4.861 and (j+2*i)%4==1
            if L>7. and abs(y+1261.84)<15.:
                s.gable(P,u,.226,1.651,eave-.147,1.057,linen,white)
            if entrance:
                z=s.doors(P,B,u,2.249,white)
                B(s.decor,u,1.311,z+2.727,4.173,2.646,.164,pearl)
                B(s.decor,u,1.311,z+2.829,4.284,2.753,.128,drip)
                for side in (-1.,1.):
                    q=u+side*1.819
                    B(s.decor,q,2.383,z+1.272,.183,.182,2.748,white)
                    B(s.decor,q,2.383,z+.282,.428,.423,.782,clay[0])
                    B(s.decor,q,2.383,z+.693,.482,.465,.077,pearl)
                B(s.decor,u+1.763,.16,z+1.677,.765,.059,.313,s.blue)
                s.lettering(s.decor,'2875',P(u+1.763,.194,z+1.677),R,.436,white)
                s.hedge(P,B,R,-5.697,-.138,2.822,1.121,.867)
                s.hedge(P,B,R,L+.14,L+5.24,2.822,.932,.704)
            for k in range(1 if entrance else 0,4):
                z=floor+k*2.994
                lo=z+(.109 if terrace else .689)
                hi=z+2.468
                B(s.wall,u,.139,(lo+hi)*.5,w+.24,.166,hi-lo+.238,white)
                s.window(s.lights,B,u,.283,w,lo,hi,3 if pitch>3.722 else 2,pearl,hi-.534)
                if terrace and k:s.terrace(B,u,w+.562,z,1.254,pearl,pearl)
    s.strip(s.path,624.851,638.79,-1263.788,-1261.548,15,3,pave,band)
    s.view('GreyRoad',640.158,-1276.984,(624.623,-1262.332,100.173),24)
    s.view('GreyCourt',638.778,-1262.931,(624.621,-1262.429,98.239),23)
    return s.complete()

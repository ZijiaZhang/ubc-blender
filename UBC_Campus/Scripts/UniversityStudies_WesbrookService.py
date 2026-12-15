"""Generalised streetside massing, public realm only. Pending testing."""
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import TELS,PSAB


def build(scene):
    s=House(scene,'Wesbrook streets','398 | Wesbrook streets · service buildings',
            'WesbrookServiceMall','VBL10046','UBC Campus Planning existing streetscape photos and UBC GIS')
    s.col['second_uid']='VBL10179'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    sand=s.paint('Buff block',(.584,.386,.246),.758,.013)
    oak=s.paint('Brown hip',(.161,.083,.052),.783,.02)
    # The inventory height covers several unlike roofs. Describe the
    # broad street roof and back silhouette without modelling equipment.
    eave=95.965
    s.volume('Wesbrook · low masonry',PSAB[0],87.511,eave,sand)
    for r,j,L,P,B,R in s.fronts(PSAB[0]):
        B(s.trim,L*.5,.247,eave-.098,L+.233,.538,.234,umber)
        if L<1.062:continue
        s.courses(P,L,.009,90.062,eave-.217,26,.011,cast)
        if L>8.:
            n=max(2,round(L/4.133))
            for i in range(n):
                c=(i+.5)*L/n
                grade=s.grade(*P(c,.131,0.).xy)
                lo=max(91.399,min(93.55,grade+.957))
                s.window(s.lights,B,c,.113,min(1.621,.48*L/n),lo,lo+1.427,2,coal)
            if P(L*.5,0.,0.).x<532.:
                s.hedge(P,B,R,.645,L-.706,1.637,1.097,.886)
    def hip(x,y,w,d,h):
        corners=[(x+a*w*.5,y+b*d*.5,eave+.02)
                 for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        dx=max(0.,(w-d)*.5)
        dy=max(0.,(d-w)*.5)
        top=[(x-dx,y-dy,eave+h),(x+dx,y+dy,eave+h)]
        faces=[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)] if dx else [
            (0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)]
        s.roof.add(corners+top,faces,oak)
        for i,pt in enumerate(corners):
            s.trim.stem(pt,corners[(i+1)%4],.129,.129,umber,6)
    hip(537.642,-1367.862,18.017,29.327,3.376)
    hip(535.742,-1344.841,23.898,19.155,3.037)
    hip(541.606,-1335.723,9.926,14.341,2.281)
    hip(558.136,-1357.823,25.735,27.537,4.246)
    s.wall.box((576.757,-1358.521,97.016),(13.462,29.781,2.149),sand)
    s.roof.box((576.757,-1358.521,98.171),(13.917,30.008,.241),umber)
    s.wall.box((589.51,-1378.737,98.772),(4.712,5.204,6.022),sand)
    s.roof.box((589.51,-1378.737,101.822),(4.972,5.454,.109),drip)
    s.volume('Berton · small plinth',TELS[0],83.218,87.045,cast)
    for r,j,L,P,B,R in s.fronts(TELS[0]):
        B(s.roof,L*.5,.043,87.052,L+.137,.147,.096,drip)
        B(s.wall,L*.5,.034,85.547,L,.089,.177,band)
        for i in range(1,5):
            B(s.trim,L*i/5,.013,86.313,.014,.052,1.371,drip)
    s.view('WesbrookServiceEntry',507.284,-1366.262,(535.301,-1352.446,95.072),29)
    s.view('WesbrookServiceCourt',516.363,-1821.187,(528.742,-1813.659,86.154),31)
    return s.complete()

"""Nine on the Park. Add the north garden trellis and rear terrace edges."""
from math import cos, sin, tau
from mathutils import Vector
from RecreationStudies_Additions import Addition
from RecreationStudies_Estate import Estate
from RecreationStudies_Fabric import Form, Run, scan_table


MODULE='NineInfillMall'
VIEWS=('NineParkInfill',)
SCANS=scan_table('Nine court')
# Distinct measured bays retained from the east-wall coordinate frame.
BAYS=((1.665,4.917),(7.032,10.497),(12.314,15.87),(17.597,21.095),
      (22.899,26.417),(28.179,31.848),(33.348,37.216),(38.745,42.475),(43.986,47.757))


def creeper(s,mesh,colours,wood,x,y,z,length,phase):
    r=s.rng
    prev=Vector((x,y,z))
    for i in range(1,23):
        t=i/22.
        p=Vector((x+t*length,y+.102*sin(t*11.8+phase),z+.082*sin(t*8.65+phase)))
        s.line(prev,p,.017,wood)
        for j in range(3):
            d=r.uniform(.108,.472)
            a=r.random()*tau
            end=p+Vector((d*cos(a),d*sin(a),r.uniform(-.518,.267)))
            s.line(p,end,.006,wood)
            for q in range(5):
                h=p.lerp(end,(q+1)/5)
                angle=a+(-1 if q%2 else 1)*r.uniform(.221,1.271)
                ll=r.uniform(.101,.198)
                v=Vector((ll*cos(angle),ll*sin(angle),r.uniform(-.127,.082)))
                u=Vector((v.y*.42,-v.x*.42,r.uniform(.011,.054)))
                points=[h,h+v*.538+u,h+v,h+v*.522-u,h+v*.54+Vector((0.,0.,.023))]
                faces=[(m,(m+1)%4,4) for m in range(4)]
                mesh.add(points,faces+[t[::-1] for t in faces],r.choice(colours))
        prev=p


def trellis(s,e):
    timber=s.basic('Grey cedar',(.104,.093,.072),.812)
    copper=s.basic('Oxidized timber shoes',(.055,.057,.048),.479,.551)
    t=Form()
    leaf=Form()
    colours=[s.basic('Vine leaf '+str(i),rgb,.744) for i,rgb in enumerate(
        ((.048,.101,.016),(.113,.156,.028),(.027,.079,.006),(.037,.072,.012),(.128,.187,.035)))]
    # The walking strip on the north side begins beyond local y=51.07.
    y=50.176
    X=(-20.624,-17.781,-14.941,-12.104,-9.267,-6.431,-3.594,-.756,1.615)
    base=max(s.ground(x,y) for x in X)
    crest=base+2.418
    for j,x in enumerate(X):
        z=s.ground(x,y)
        top=base+1.109
        t.box((x,y,(z-.26+top)/2),(.439,.463,top-z+.26),s.stain)
        for w in (Run((x+.221,y+.231),(x-.221,y+.231)),
                  Run((x-.22,y+.231),(x-.22,y-.231)),
                  Run((x+.22,y-.231),(x+.22,y+.231))):
            e.ashlar(w,z-.059,top,.198)
        t.box((x,y,top+.043),(.538,.539,.093),s.tread)
        t.box((x,y,(top+crest)/2),(.159,.161,crest-top),timber)
        t.box((x,y,top+.204),(.192,.192,.251),copper)
        for dx in (-.048,.048):
            s.line((x+dx,y+.082,top+.245),(x+dx,y+.119,top+.245),.014,s.al)
        for sign in (-1,1):
            if (sign<0 and j==0) or (sign>0 and j==len(X)-1):
                continue
            s.beam((x,y,crest-.587),(x+sign*.618,y,crest-.063),.085,.102,timber,t)
        s.solid('Garden pier',(x,y,(z+top)/2),(.509,.521,top-z+.211))
        if j==len(X)-1:
            continue
        v=X[j+1]
        L=v-x
        lo=min(z,s.ground(v,y))-.071
        hi=base+.466
        t.box(((x+v)/2,y,(lo+hi)/2),(L,.356,hi-lo),s.stone)
        e.ashlar(Run((v-.22,y+.177),(x+.22,y+.177)),lo,hi,.174)
        t.box(((x+v)/2,y,hi+.031),(L,.425,.076),s.tread)
        s.solid('Garden curb',((x+v)/2,y,(lo+hi)/2),(L,.398,hi-lo+.122))
        for k in range(6):
            u=x+(k+.5)*L/6
            t.box((u,y,crest+.117),(.084,1.307,.154),timber)
            for sign in (-1,1):
                t.box((u,y+sign*.681,crest+.137),(.082,.058,.112),timber)
        for k in range(2):
            creeper(s,leaf,colours,timber,x,y+.138+k*.315,crest+.177,L,s.rng.random()*tau)
        a=Vector((x+.063,y+.134,z))
        for k in range(1,19):
            b=Vector((x+.124*cos(k*.887),y+.126*sin(k*.887),z+(crest-z)*k/18))
            s.line(a,b,.021,timber)
            a=b
    for side in (-1,1):
        t.box(((X[0]+X[-1])/2,y+side*.123,crest-.017),(X[-1]-X[0]+.472,.085,.213),timber)
    s.put(t,'Timber trellis and post shoes')
    s.put(leaf,'North return climbing leaves')


def terraces(s):
    # Infill only the narrow gaps between the retained hedge runs.
    ivory=s.basic('Rendered return',(.581,.518,.421),.897)
    bronze=s.basic('Aged bronze',(.033,.032,.026),.489,.587)
    for i,((a,b),(c,d)) in enumerate(zip(BAYS,BAYS[1:])):
        y=(b+c)/2
        w=c-b
        g=s.ground(1.617,y)
        z=96.028
        s.site.box((1.619,y,(g+94.874)/2),(.287,w+.035,94.874-g+.573),s.stone)
        s.solid('Rear terrace return',(1.619,y,(g+94.947)/2),(.316,w+.026,94.947-g+.498))
        s.trim.box((.796,y,(94.417+z)/2),(1.637,.129,z-94.417),ivory)
        s.trim.box((.817,y,z+.041),(1.669,.174,.089),s.tread)
        s.trim.box((1.573,y,94.879),(.393,w+.127,.12),s.tread)
        for u in range(10):
            v=b+w*(u+.5)/10
            s.trim.box((1.679,v,95.241),(.024,.025,.696),bronze)
        for t in (94.966,95.565):
            s.trim.box((1.679,y,t),(.052,w+.037,.048),bronze)
        for j in range(7):
            v=s.rng.uniform(b+.046,c-.046)
            length=s.rng.uniform(.139,.563)
            s.trim.box((1.765,v,94.769-length/2),(.012,.015,length),s.stain)
    # Weather caps and cage at the existing north chimney.
    for i in range(9):
        for side in (-1,1):
            x=-15.93+side*.313
            y=47.414+(i-4)*.072
            s.trim.box((x,y,107.421),(.022,.013,.466),bronze)
            s.trim.box((-15.93+(i-4)*.072,47.414+side*.311,107.421),(.013,.022,.466),bronze)
    for h in (107.287,107.483,107.594):
        for sign in (-1,1):
            s.trim.box((-15.93+sign*.313,47.414,h),(.021,.656,.019),bronze)
            s.trim.box((-15.93,47.414+sign*.312,h),(.657,.02,.019),bronze)


def build(scene):
    s=Addition(scene,'Nine court','VBL10158',455,'Eagles · Nine trellis and terrace',MODULE,
               'NINE survey east datum. Google D13 Aug 2024 and University Homes 9604 and 9607',
               (-8.261,35.421,94.561),'NINE | UTM east wall datum')
    e=Estate(s)
    trellis(s,e)
    terraces(s)
    s.put(e.stones,'North ashlar')
    s.stats.update(piers=9,trellis_spans=8,terrace_dividers=8)
    s.eye('NineParkInfill',4.056,56.781,(-7.832,49.792,96.108),22.118)
    return s.finish()


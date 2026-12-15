"""Exchange Residence · four wings over the open terminal. Pending testing."""
from math import atan2,hypot
from UniversityStudies_Focal import Boulevard,SCANS


# Indices are continuous around the UBC polygon, beginning at the east notch.
POINTS=((470.278,-45.188),(470.932,-45.325),(472.353,-38.53),(458.359,-35.611),
        (457.734,-38.632),(455.263,-38.07),(455.24,-34.871),(451.434,-34.854),
        (451.452,-31.179),(406.457,-31.065),(406.454,-31.954),(405.336,-31.95),
        (405.338,-31.257),(402.594,-31.248),(402.614,-48.675),(447.756,-48.957),
        (447.77,-44.655),(451.601,-44.659),(451.573,-41.43),(456.971,-42.28),
        (450.651,-72.891),(452.046,-73.213),(451.351,-77.014),(453.007,-77.411),
        (452.212,-81.522),(447.033,-80.936),(443.081,-119.699),(445.292,-120.019),
        (444.493,-128.656),(442.347,-128.679),(442.176,-171.321),(456.946,-171.968),
        (456.967,-168.204),(458.316,-168.2),(458.447,-128.88),(456.306,-128.857),
        (456.547,-126.527),(456.018,-126.471),(456.235,-124.397),(456.659,-124.441),
        (456.983,-121.354),(459.08,-121.574),(463.137,-82.269),(458.821,-81.779),
        (459.252,-79.231),(462.527,-79.823),(463.2,-76.606),(464.1,-76.793),
        (465.562,-69.801),(465.112,-69.707),(465.673,-67.027),(466.439,-67.188),
        (470.425,-48.132),(469.694,-47.98))
DECK=((450.65,-72.89),(456.97,-42.28),(451.57,-41.43),(451.6,-44.66),
      (447.77,-44.66),(447.756,-48.957),(402.614,-48.675),(398.63,-48.61),
      (398.64,-56.34),(403.76,-57.39),(416.57,-60.15),(416.58,-161.92),
      (433.05,-178.84),(452.32,-178.85),(452.32,-174.02),(456.95,-174.02),
      (456.946,-171.968),(442.176,-171.321),(442.347,-128.679),(444.493,-128.656),
      (445.06,-123.47),(445.292,-120.019),(443.081,-119.699),(447.033,-80.936),
      (452.212,-81.522),(453.007,-77.411),(451.351,-77.014),(452.046,-73.213))
SOILS=(((403.66,-52.85),(403.76,-57.39),(416.57,-60.15),(416.58,-161.92),
        (433.05,-178.84),(452.32,-178.85),(452.32,-175.18),(441.64,-174.6),
        (431.,-168.17),(431.64,-163.64),(425.94,-158.79),(427.91,-139.76),
        (422.08,-132.01),(427.05,-115.71),(420.17,-79.52),(422.39,-68.72),
        (419.32,-56.23)),
       ((442.18,-169.76),(442.35,-128.68),(439.89,-128.77),(436.36,-163.13)))
PODIUM=96.841


def build(scene):
    from Maquette import Form
    from mathutils import Matrix,Vector
    from LandscapeStudies_Exchange import rooftop
    s=Boulevard(scene,'Exchange','248 | University Boulevard · Exchange Residence',
                'ExchangeMall','VBL10370',(0.,0.),(1.,0.))
    s.col['sources']='EXCH · VBST10454 10646 10647 10648 · DIALOG · hard 849 · soft 3319 and 3320'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    pale=s.paint('Limestone',(.585,.567,.538),.723,.01)
    grey=s.paint('Slate brick',(.147,.139,.129),.754,.016)
    blue=s.paint('Transit blue',(.014,.107,.318),.354,.103)
    yellow=s.paint('Transit yellow',(.832,.514,.033),.577,.02)
    lawn=s.paint('Court grass',(.167,.273,.074),.869,.0)
    dark=s.paint('Window bronze',(.066,.065,.061),.391,.422)
    masonry,glass,trim,panels,bridge,rails,plant,doors,apron,letter=(Form() for _ in range(10))
    views=trim,glass
    guards=trim,rails
    def ring(ids):return tuple(POINTS[i] for i in ids)
    def edges(r):return zip(r,r[1:]+r[:1])

    # The old Timeslider records give four separate heights. Anchor each to
    # its current outline rather than importing the displaced historic shape.
    wings=(('Student Union',ring(range(4,20)),7,31.27),
           ('South',ring((*range(28,36),)),5,22.54046),
           ('Middle',ring((*range(23,29),*range(35,45))),7,31.),
           ('High',ring((19,20,21,22,23,*range(44,54),0,1,2,3,4)),12,48.))
    for index,(name,r,n,height) in enumerate(wings):
        top=90.7186+height
        hi=PODIUM+3.033*n
        s.shell(name+' residence',r,PODIUM,hi,mortar,pearl,cast)
        # Mechanical roof banks and narrow cores stand above the recessed
        # dark cap storey, leaving the upper terrace line visible.
        a,b=((14,15),(29,30),(25,26),(19,20))[index]
        L,P,B,R=s.edge(POINTS[a],POINTS[b])
        B(plant,L*.476,-7.656,(top+hi)*.5,L*.569,5.718,top-hi,cast)
        B(plant,L*.476,-7.656,top-.044,L*.569+.144,5.867,.088,s.al)
        for j in range(max(2,round(L/6.2))):
            c=L*.237+j*4.105
            B(plant,c,-7.646,top+.189,2.444,2.957,.375,s.zinc)
            for u in (-.586,.586):
                plant.stem(P(c+u,-7.65,top+.31),P(c+u,-7.65,top+.504),.482,.463,dark,12)
        for u,v in edges(r):
            length,Q,A,S=s.edge(u,v)
            A(trim,length*.5,-.055,hi-.127,length+.006,.674,.239,s.zinc)
            if length>6.:
                for j in range(round(length/2.)+1):
                    A(plant,j*length/round(length/2.),-.218,hi+.468,.038,.043,.951,s.zinc)
                A(plant,length*.5,-.218,hi+.939,length,.045,.044,s.zinc)
        s.stats[name+'_roof']=round(top,4)

    # Concrete apron and the supported podium. Gaps at the NE let the
    # Wesbrook service entry pass below the tower.
    s.shell('Layover deck',DECK,95.939,PODIUM,cast,pave,drip)
    for i,r in enumerate(SOILS):
        s.shell('Raised soil '+str(i),r,PODIUM-.009,97.004,drip,umber,umber)
    for r in (((422.21,-79.41),(429.91,-80.074),(428.98,-108.847),(425.593,-108.861)),
              ((428.66,-116.37),(433.92,-117.73),(431.53,-132.12),(423.445,-130.79))):
        apron.add([(*v,PODIUM+.017) for v in reversed(r)],[(0,1,2,3)],lawn)
    for idx in (7,8,9,10,11,12,13):
        L,P,B,R=s.edge(DECK[idx],DECK[idx+1])
        B(bridge,L*.5,-.125,96.723,L,.312,1.772,cast)
        B(bridge,L*.5,-.139,97.619,L,.371,.071,pale)
        for j in range(max(1,round(L/3.))):
            B(trim,j*L/max(1,round(L/3.)),.034,96.752,.021,.012,1.65,drip)
        s.proxy('Podium parapet',P(L*.5,-.13,96.827),(L,.307,1.56),R)
    for j in range(10):
        y=-64.617-j*10.687
        for x in (418.753,433.63):
            z=s.grade(x,y)-.18
            bridge.box((x,y,(z+96.)*.5),(.835,.837,96.-z),cast)
            bridge.box((x,y,92.648),(.864,.869,1.742),blue)
            for k in range(4):bridge.box((x,y,89.945+k*.193),(.852,.858,.09),yellow if k%2 else dark)
            s.proxy('Blue pillar',(x,y,(z+96.)*.5),(.852,.852,96.-z))
        bridge.box((429.238,y,95.714),(25.231,.688,.556),drip)
        for x in (421.861,430.848,439.315):
            bridge.stem((x,y,95.395),(x,y,95.441),.158,.175,s.opal,10)
            # Stall lines are intentionally kept clear of the central drive.
            q=(x-1.08,y+2.13)
            apron.box((*q,s.grade(*q)+.021),(.072,3.271,.009),white)

    # Ground buildings are split to retain the drive beneath the tower.
    s.shell('Collegium and housing',wings[0][1],88.912,PODIUM,coal,cast,cast)
    s.shell('South base',wings[1][1],88.912,PODIUM,cast,cast,cast)
    s.shell('Middle base',wings[2][1],88.912,PODIUM,cast,cast,cast)
    s.shell('Entry block',(POINTS[4],POINTS[19],(455.156,-51.784),
                           (469.375,-54.116),*ring((52,53,0,1,2,3))),
            89.871,PODIUM,coal,cast,cast)
    s.shell('Tower south base',((452.54,-63.74),*ring((20,21,22,23,44,45,46,47,48,49,50,51)),
                                (467.08,-65.42)),89.512,PODIUM,cast,cast,cast)

    def facade(a,b,n,count,style,off=0.,depth=None):
        L,P,B,R=s.edge(POINTS[a],POINTS[b])
        L=L if depth is None else depth
        pitch=L/count
        is_end=style in ('tower','shaft','slit')
        field=grey if is_end else pearl
        for j in range(count):
            c=off+pitch*(j+.5)
            corner=style=='shaft' and j in (0,count-1)
            slot=style=='tower' and j<2
            w=(pitch-.11 if corner or slot else
               min(pitch-.48,1.434 if style=='shaft' else (.613 if is_end else 1.551)))
            for k in range(n):
                z=PODIUM+k*3.033
                cap=k==n-1 and not is_end
                tone=grey if cap or k==0 else field
                if cap:w=pitch-.131
                if corner or slot:lo,hi=z+.534,z+2.622
                elif style=='south':lo,hi=z+.362,z+2.627
                elif k==0 or cap:lo,hi=z+.309,z+2.761
                else:lo,hi=z+.853,z+2.516
                for side in (-1.,1.):
                    B(masonry,c+side*(pitch+w)*.25,.119,z+1.516,
                      max(.044,(pitch-w)*.5-.008),.251,3.024,tone)
                back=dark if (k%3!=1 or cap or slot or corner) else field
                for low,high in ((z,lo-.055),(hi+.055,z+3.033)):
                    B(panels,c,.122 if back==field else .06,(low+high)*.5,
                      w+.011,.212 if back==field else .124,high-low,back)
                s.window(views,B,c,.076,w-.074,lo,hi,2 if w>1.23 else 1,dark,
                         hi-.443 if k in (0,n-1) or corner else None)
                if k==0:
                    B(trim,c,.237,z+.044,pitch,.173,.092,s.al)
                if k<2 and pitch-w>.374:
                    for l in range(13):
                        for side in (-1.,1.):
                            x=c+side*(w+pitch)*.25
                            B(trim,x,.248,z+.181+l*.222,(pitch-w)*.5,.01,.01,drip)
            if is_end:B(masonry,c,.141,PODIUM+n*3.033+.488,pitch-.011,.31,1.014,grey)

    facade(8,9,7,14,'north')
    facade(13,14,7,6,'shaft')
    facade(14,15,7,14,'north')
    facade(19,20,12,10,'west')
    facade(2,3,12,6,'tower')
    facade(51,52,12,6,'east')
    facade(47,48,12,2,'east')
    facade(25,26,7,12,'west')
    facade(41,42,7,12,'east')
    facade(29,30,5,14,'south')
    facade(30,31,5,5,'shaft')
    facade(33,34,5,13,'south')
    for a,b,levels in ((18,19,7),(23,24,7),(24,25,7),(27,28,5),(35,40,5),
                       (43,44,7),(45,46,12),(1,2,12),(20,22,12)):
        L,P,B,R=s.edge(POINTS[a],POINTS[b])
        for j in range(levels):
            z=PODIUM+3.033*j
            s.window(views,B,L*.5,.082,L-.111,z+.243,z+2.964,max(1,round(L/1.344)),s.zinc)
            B(trim,L*.5,.093,z+.117,L,.166,.213,s.zinc)
    # North townhouses and common rooms, with full-height lobby bays
    # around the corner of Student Union Boulevard.
    for a,b,count,door,kind in ((8,9,11,None,'house'),(6,7,2,2.027,'main'),
                               (2,3,6,10.681,'main'),(13,14,6,15.793,'side'),
                               (30,31,6,8.546,'side'),(33,34,12,33.123,'side'),
                               (41,42,12,None,'side'),(34,35,1,None,'side'),
                               (44,45,1,1.557,'side')):
        L,P,B,R=s.edge(POINTS[a],POINTS[b])
        for j in range(count):
            c=(j+.5)*L/count
            z=s.grade(*P(c,.329,0).xy)
            if kind=='side' and (door is None or abs(c-door)>L/count):continue
            u=c if door is None else (door if abs(c-door)<=L/count*.5 else c)
            enter=door==u
            w=1.916 if enter else (L/count-.349)
            if enter:
                s.window(views,B,u,.216,w,z+.035,z+3.166,2,s.enamel,z+2.335)
                for off in (-.147,.147):B(doors,u+off,.347,z+1.094,.026,.058,.533,s.enamel)
                s.stats['shop_doors']+=2
                if a==6:
                    B(doors,u,.539,z+3.336,3.712,1.251,.238,dark)
                    s.lettering(letter,'Exchange Residence',P(u,1.175,z+3.335),R,2.194,s.opal)
            else:
                s.window(views,B,c,.105,w,z+.423,PODIUM-.47,
                         max(2,round(w/1.148)),dark,z+2.471)
            B(masonry,c-L/count*.5,.168,(z+PODIUM)*.5,.285,.513,PODIUM-z,grey)
            if kind=='house':
                B(panels,c,.397,z+2.677,w,.677,.167,s.zinc)
                B(panels,c,.519,z+.191,w*.667,.827,.41,cast)
        if kind!='side':
            B(masonry,L*.5,.054,PODIUM-.169,L,.572,.441,grey)

    def stair(title,x0,y0,x1,y1,w):
        L,P,B,R=s.edge((x0,y0),(x1,y1))
        z0=s.grade(x0,y0)+.034
        mid=(PODIUM+z0)*.5
        steps=Form()
        for u,v,lo,hi in ((0.,L*.456,z0,mid),(L*.544,L,mid,PODIUM)):
            n=round((hi-lo)/.155)
            t=(v-u)/n
            for j in range(n):
                z=lo+(j+1)*(hi-lo)/n
                B(bridge,u+(j+.5)*t,0,z-.094,t+.003,w,.188,cast)
                B(trim,u+j*t+.032,0,z+.003,.041,w,.009,pearl)
            steps.add([P(a,b,z) for a,b,z in ((u,w*.5,lo+.051),(v,w*.5,hi),
                                                (v,-w*.5,hi),(u,-w*.5,lo+.051))],[(0,1,2,3)],cast)
            for d in (-w*.5+.07,w*.5-.07):
                for j in range(8):
                    q=u+(v-u)*j/7
                    z=lo+(hi-lo)*j/7
                    B(rails,q,d,z+.485,.055,.053,1.141,s.zinc)
                    if j:
                        p=q-(v-u)/7
                        e=z-(hi-lo)/7
                        rails.add([P(p,d,e+.093),P(q,d,z+.093),P(q,d,z+1.),P(p,d,e+1.)],
                                  [(0,1,2,3)],s.clear)
                rails.stem(P(u,d,lo+1.043),P(v,d,hi+1.043),.032,.032,s.enamel,8)
                length=hypot(v-u,hi-lo)
                rot=R@Matrix.Rotation(-atan2(hi-lo,v-u),3,'Y')
                s.proxy(title+' guard',P((u+v)*.5,d,(lo+hi)*.5+.539),(length,.071,1.104),rot)
                bridge.add([P(u,d,lo-.151),P(v,d,hi-.151),
                            P(v,d,z0-.324),P(u,d,z0-.324)],[(0,1,2,3)],cast)
        B(steps,L*.5,0,mid-.134,L*.088,w,.268,cast)
        for d in (-w*.5+.07,w*.5-.07):
            B(rails,L*.5,d,mid+.563,L*.088,.021,.914,s.clear)
            B(rails,L*.5,d,mid+1.043,L*.088,.051,.055,s.enamel)
        s.put(title+' flight and landing',steps,True)
    stair('West stair',400.846,-25.71,400.846,-48.671,3.323)
    stair('South stair',454.645,-196.02,454.645,-174.02,4.489)
    s.strip(apron,451.56,455.271,-34.68,-26.256,4,8,pave,band)
    for name,f in (('Brick reveals',masonry),('Tower lights',glass),
                   ('Flashings and frames',trim),('Backpans',panels),('Layover structure',bridge),
                   ('Balustrades',rails),('Roof banks',plant),('Exterior entries',doors),
                   ('Garden and apron',apron),('North address',letter)):s.put(name,f)
    s.stats['court_planting']=rooftop(s.col,s.frame)
    s.view('ExchangeWest',397.715,-22.338,(406.784,-42.831,99.414),25.)
    s.view('ExchangeEast',467.717,-134.072,(456.336,-105.952,101.028),24.)
    s.view('ExchangeNorth',443.316,-24.104,(457.415,-36.823,99.19),22.)
    return s.finish()

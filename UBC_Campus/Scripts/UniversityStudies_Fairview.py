"""Fairview Crescent north and east courts · exteriors pending testing."""
from math import sin,cos,pi
from UniversityStudies_Focal import Boulevard,SCANS
from UniversityStudies_FairviewGIS import FAR1


def houses(s,polygons,floors,entrance):
    from Maquette import Form
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    red=s.paint('Oxide frames',(.296,.048,.044),.374,.176)
    buff=s.paint('Ivory siding',(.62,.478,.327),.662,.019)
    buff2=s.paint('Wheat siding',(.538,.409,.269),.685,.009)
    brown=s.paint('Gable stain',(.177,.069,.043),.694,.03)
    clay=[s.paint('Brick '+str(j),rgb,.747,.004) for j,rgb in enumerate(
          ((.283,.081,.048),(.23,.052,.028),(.267,.059,.033),(.175,.044,.039)))]
    shingle=s.paint('Asphalt shingle',(.079,.054,.046),.834,.021)
    capping=s.paint('Roof flashing',(.044,.048,.059),.487,.416)
    ivy=s.paint('Bottle green',(.056,.105,.036),.838,.0)
    s.stats.update(courts=len(polygons),gables=0,porches=0)
    for block,(outline,verts,faces) in enumerate(polygons):
        floor,rise=floors[block]
        eave=floor+8.346
        roof,walls,brick,trim,glass,wood,porch,green=(Form() for _ in range(8))
        label='Court '+str(block+1)+' · '
        # A hip field follows offsets from the exact UBC footprint. The
        # projecting gables are built separately, above the outer drip edge.
        s.shell(label+'residential mass',outline,floor-2.91,eave,umber,coal,cast)
        roof.add([(x,y,eave+rise*h) for x,y,h in verts],faces,shingle)
        for j,a in enumerate(outline):
            b=outline[(j+1)%len(outline)]
            L,P,B,R=s.edge(a,b)
            if L<.043:continue
            wall=s.rng.choice((buff,buff,buff2))
            B(walls,L*.5,.027,floor+1.141,L,.079,4.217,clay[0])
            B(walls,L*.5,.054,floor+5.741,L,.145,5.193,wall)
            B(trim,L*.5,.143,floor+3.166,L+.012,.189,.102,pearl)
            B(trim,L*.5,.183,eave-.051,L+.067,.156,.175,capping)
            B(wood,L*.5,.093,eave-.161,L,.302,.082,teak)
            if L<.667:continue
            # Horizontal lap seams are narrow, vertex-light face strips.
            for k in range(26):
                z=floor+3.378+k*.181
                walls.add([P(x,.13,z+t) for x,t in ((0,0),(L,0),(L,.013),(0,.013))],[(0,1,2,3)],umber)
            for k in range(32):
                z=floor-.326+k*.108
                brick.add([P(x,.071,z+t) for x,t in ((0,0),(L,0),(L,.007),(0,.007))],[(0,1,2,3)],mortar)
            if j%4==0:
                u=.174
                z=s.grade(*P(u,.192,0.).xy)
                trim.stem(P(u,.192,z+.093),P(u,.192,eave-.096),.048,.048,pearl,8)
            if L<2.166:continue
            n=max(1,round(L/3.663))
            pitch=L/n
            for k in range(n):
                c=(k+.5)*pitch
                door=(block,j)==entrance or (L>4.017 and k==0 and j%5==1)
                gable=2.821<L<5.396 and (j+block)%3!=1
                w=min(pitch*.722,2.447)
                z=s.grade(*P(c,.198,0.).xy)
                if door:
                    # Segmental brick arch and arched shadow behind the
                    # running-bond voussoirs. Door leaf inset in the trim.
                    spring=z+1.985
                    rad=min(.988,pitch*.367)
                    for p in range(16):
                        angle=p*pi/16
                        next_angle=(p+1)*pi/16
                        porch.add([P(c,.081,spring-.019),
                                   P(c+rad*cos(angle),.081,spring+.507*sin(angle)),
                                   P(c+rad*cos(next_angle),.081,spring+.507*sin(next_angle))],
                                  [(0,1,2)],s.shade)
                        brick.add([P(c+(rad+t)*cos(q),.181,spring+(.507+t)*sin(q))
                                   for t,q in ((0,angle),(.216,angle),(.216,next_angle-.008),(0,next_angle-.008))],
                                  [(0,1,2,3)],s.rng.choice(clay))
                    B(porch,c,.083,z+.976,rad*2,.023,2.021,s.shade)
                    B(porch,c,.116,z+.949,1.021,.034,1.963,teak)
                    B(trim,c+.422,.161,z+1.08,.056,.059,.149,s.enamel)
                    B(trim,c,.245,z+.032,rad*2+.084,.411,.079,cast)
                    porch.stem(P(c,.113,spring+.898),P(c,.163,spring+.898),.221,.221,s.blue,16)
                    s.stats['porches']+=1
                    s.stats['shop_doors']+=1
                    if pitch>3.252:
                        for d in (-1.,1.):
                            for k2 in range(3):
                                pt=P(c+d*(pitch*.5-.309),.383+.15*k2,z+.252)
                                green.crown(pt,(.336,.294,.477),ivy,s.rng,1)
                else:
                    lo=max(z+.522,floor+.673)
                    s.window((trim,glass),B,c,.124,w,lo,lo+1.573,3,red,lo+1.119)
                for level in (1,2):
                    lo=floor+(.583 if level==1 else .329)+level*2.846
                    depth=.178 if level==1 or not gable else .338
                    h=1.518 if level==1 else 1.638
                    B(wood,c,depth-.051,lo+h*.5,w+.218,.146,h+.221,pearl if level==1 else wall)
                    s.window((trim,glass),B,c,depth+.096,w,lo,lo+h,3,red,lo+1.166)
                    B(trim,c,depth+.13,lo-.069,w+.199,.169,.066,brown)
                if gable:
                    # A pentagonal centre light passes the lintel and rises
                    # to a true, projecting triangular roof.
                    span=pitch*.504
                    bottom=eave-.517
                    ridge=eave+1.264
                    wood.add([P(c-span,.29,bottom),P(c+span,.29,bottom),
                              P(c,.29,ridge)],[(0,1,2)],brown)
                    glass.add([P(c-.49,.329,bottom),P(c+.49,.329,bottom),
                               P(c,.329,bottom+.475)],[(0,1,2)],s.day[1])
                    for d in (-1.,1.):
                        points=[P(c,.614,ridge),P(c+d*span,.614,bottom),
                                P(c+d*span,-2.417,eave+.139),P(c,-2.417,ridge+.153)]
                        roof.add(points,[(0,1,2,3) if d==1 else (3,2,1,0)],shingle)
                        roof.stem(points[0],points[1],.105,.105,pearl,5)
                        roof.stem(points[1],points[2],.083,.083,capping,6)
                        trim.stem(P(c,.343,bottom+.488),P(c+d*.508,.343,bottom),
                                  .042,.042,red,4)
                    s.stats['gables']+=1
        for name,f in (('Hips and gables',roof),('Clapboards',walls),('Red brick',brick),
                       ('Sash frames',trim),('Divided lights',glass),('Gable trim',wood),
                       ('Arched porches',porch),('Entry greens',green)):
            if f.v:s.put(label+name,f)


def build(scene):
    from Maquette import Form
    s=Boulevard(scene,'Fairview One','328 | Fairview Crescent · North and east courts',
                'FairviewMall','VBL10193',(0.,0.),(1.,0.))
    s.col['sources']='FAR1 · UBC 445 · route 610 · Student Housing Fairview Crescent'
    houses(s,FAR1,((98.627,3.738),(97.491,3.237)),(1,90))
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    plant,wall,paths=(Form() for _ in range(3))
    shrub=s.paint('Laurel',(.078,.151,.043),.897,.0)
    # Keep the principal service alignment at y -851.8 and its access spur open.
    s.strip(paths,595.737,597.552,-851.777,-848.681,2,4,pave,band)
    for x,y in ((587.81,-846.216),(590.633,-848.659),(600.928,-846.945)):
        z=s.grade(x,y)
        wall.box((x,y,z+.201),(1.766,1.091,.589),cast)
        wall.box((x,y,z+.516),(1.479,.851,.066),umber)
        for j in range(11):
            plant.crown((x+s.rng.uniform(-.613,.613),y+s.rng.uniform(-.269,.269),z+.607),
                        (.317,.31,s.rng.uniform(.249,.444)),shrub,s.rng,1)
        s.proxy('Garden tub',(x,y,z+.233),(1.766,1.091,.523))
    s.put('Service court planters',wall)
    s.put('Laurel tufts',plant)
    s.put('Front walk',paths)
    s.view('FairviewOne',585.149,-852.24,(597.134,-846.428,100.986),24.)
    s.view('FairviewPath',703.114,-947.597,(711.689,-955.938,101.743),23.)
    return s.finish()

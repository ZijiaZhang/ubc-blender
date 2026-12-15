"""UBC Bookstore. Replace only the detached v020 Street lettering mesh.
All other v020 and v058 surfaces and door collision remain in use.
"""
from UniversityStudies_Detail import Detail,SCANS


def ceramic(s,key,smoke,bright):
    # The v020 strokes mark the type baselines and v058 occupies rows
    # 6,14,22,30,38 and 46. Interleave small original words only in
    # the remaining spaces. Build each silhouette once for both walls.
    import bpy
    from Maquette import Form
    vocabulary=('arch   ash','bay   beach','bough   brook','cove   creek',
                'dean   delta','fall   field','gate   grass','hall   hill',
                'lane   lawn','lens   line','mist   mound','oak   ocean',
                'page   pen','reed   ridge','salal   sand','sea   shade',
                'snow   soil','trail   trunk','walk   water','wind   wing')
    printed=Form()
    types=[]
    for word in vocabulary:
        cv=bpy.data.curves.new('Ceramic print','FONT')
        cv.body=word
        cv.resolution_u=1
        cv.extrude=0.
        ob=bpy.data.objects.new('BOOK type source',cv)
        s.col.objects.link(ob)
        try:
            m=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            try:
                outline=[(v.co.x,v.co.y) for v in m.vertices]
                a=min(x for x,y in outline)
                b=max(x for x,y in outline)
                k=.034/(max(y for x,y in outline)-min(y for x,y in outline))
                y0=min(y for x,y in outline)
                points=[((x-(a+b)*.5)*k,(y-y0)*k) for x,y in outline]
                triangles=[tuple(t.vertices) for t in m.loop_triangles if t.area>1.e-10]
                types.append((points,triangles))
            finally:
                bpy.data.meshes.remove(m)
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(cv)
    low,high=90.377,93.763
    rise=(high-low-.139)/51
    centre=(low+high)/2
    for a,b,n in (((98.337,-308.43),(72.562,-308.43),17),
                  ((98.352,-323.535),(98.352,-308.516),10)):
        L,P,B,R=s.edge(a,b)
        pitch=L/n
        for i in range(n):
            u=(i+.5)*pitch
            for j,row in enumerate((45,44,43,41,39,36,34,31,28,26,23,21,19,17,15,12,10,8,5,3)):
                x=u+((i*7+row*3)%13-6)*.083
                z=low+.081+row*rise+.019
                v,f=types[j]
                printed.add([P(x+dx,.101,z+dy) for dx,dy in v],f,key)
            # The original silver extrusion has a face at .166. The black
            # seal remains visible to each side. Small lips project beyond.
            for side in (-1.,1.):
                B(s.trim,u+side*(pitch*.5-.022),.129,centre,.011,.063,high-low-.132,smoke)
            B(s.trim,u,.172,low+.088,pitch-.043,.043,.048,bright)
            B(s.trim,u,.169,high-.078,pitch-.042,.074,.034,smoke)
            B(s.wall,u,.191,high+.083,pitch-.011,.062,.105,s.enamel)
            B(s.trim,u,.219,low-.028,pitch-.007,.097,.041,bright)
            B(s.trim,u,.243,low-.068,pitch-.006,.028,.037,s.zinc)
            for side in (-1.,1.):
                B(s.accents,u+side*(pitch*.5-.101),.222,low+.014,.071,.015,.018,smoke)
        for i in range(n+1):
            B(s.trim,i*pitch,.169,centre,.021,.014,high-low-.127,smoke)
    # Folded corner post covers the small step in the two GIS edges.
    for x,y,w,t in ((98.454,-308.415,.193,.035),(98.496,-308.444,.036,.18)):
        s.trim.box((x,y,centre),(w,t,high-low-.111),bright)
    s.trim.box((98.429,-308.465,centre),(.136,.101,high-low-.105),smoke)
    s.put('Additional ceramic words',printed)
    s.stats['new_type_groups']=540


def build(scene):
    s=Detail(scene,'Bookstore East','613 | East Mall · Bookstore street glass',
             'BookstoreDetail','VBL10065','UBC BOOK, A201, UBC Studios 2019-07 and 2022-06, Ema Peter, UBC Bird Friendly Design Guidelines')
    white=s.paint('Raised enamel',(.866,.897,.899),.316,.237)
    bright=s.paint('Clear aluminium',(.569,.621,.636),.334,.602)
    smoke=s.paint('Black silicone',(.023,.029,.031),.461,.081)
    frit=s.paint('White type',(.79,.853,.848),.454,.063)
    ceramic(s,frit,smoke,bright)
    _,P,B,R=s.edge((96.733,-330.278),(96.733,-329.278))
    h=s.grade(96.956,-330.278)+.034
    # The surveyed axis and v020 hardware still centre the first pair.
    # Two new leaves share the last stile of that group. The v020 east
    # entrance mass backs both fields. Keep the original collision.
    for side in (-1.,1.):
        c=2.022+side*.5055
        u=c-side*.359
        B(s.trim,c,.031,h+1.327,1.009,.135,2.657,s.dark)
        B(s.glass,c,.128,h+1.327,.942,.061,2.544,s.day[1])
        for z,t in ((.132,.221),(1.016,.061),(2.56,.131)):
            B(s.trim,c,.178,h+z,1.008,.098,t,s.al)
        for z in (.767,1.254):
            s.trim.stem(P(u,.186,h+z),P(u,.293,h+z),.019,.019,s.zinc,10)
        s.trim.stem(P(u,.291,h+.745),P(u,.291,h+1.276),.022,.022,bright,12)
        B(s.accents,c,.163,h+1.481,.213,.008,.041,white)
        s.pullplate(P,B,c,.229,h,1.011)
        B(s.accents,c,.243,h+2.416,.853,.042,.031,s.zinc)
        for t in (-.397,.397):s.bolt(P,c+t,.235,h+2.561,.009)
    for u in (2.022,3.033):B(s.trim,u,.178,h+1.32,.098,.115,2.651,s.enamel)
    B(s.trim,2.049,.263,h+.017,2.012,.164,.026,s.al)
    for i in range(4):
        c=(i-.5)*1.011
        side=-1 if i%2==0 else 1
        for t in (-1.,1.):
            B(s.accents,c+t*.444,.184,h+1.349,.017,.029,2.199,smoke)
        for z in (.293,1.273,2.298):
            s.accents.stem(P(c+side*.487,.243,h+z-.068),
                           P(c+side*.487,.243,h+z+.068),.017,.017,bright,10)
        for z in (.768,1.254):
            u=c-side*.359
            s.accents.stem(P(u,.159,h+z),P(u,.193,h+z),.042,.042,bright,14)
            s.accents.stem(P(u,.192,h+z),P(u,.204,h+z),.031,.028,s.zinc,12)
        if i==1:
            s.accents.stem(P(c,.162,h+1.273),P(c,.174,h+1.273),.083,.083,s.amber,20)
            s.accents.stem(P(c,.174,h+1.273),P(c,.177,h+1.273),.061,.061,smoke,20)
            s.accents.stem(P(c,.177,h+1.273),P(c,.179,h+1.273),.05,.05,s.amber,20)
    for c in (0.,2.022):
        B(s.trim,c,.239,h+1.338,.017,.013,2.507,smoke)
        B(s.trim,c,.216,h+2.664,2.02,.186,.081,bright)
        B(s.trim,c,.263,h+2.711,2.019,.085,.017,smoke)
    for u in (-1.069,3.091):
        B(s.trim,u,.216,h+1.334,.041,.112,2.678,bright)
        B(s.trim,u,.278,h+1.338,.026,.017,2.652,s.zinc)
    # Glazing stop below the fir return. Vertical channel at each of the
    # six existing display bays and a continuous outer soffit reveal.
    for j in range(6):
        u=-1.668+(j+.5)*8.411/6
        B(s.trim,u,.106,90.118,8.411/6-.017,.077,.047,smoke)
        B(s.trim,u,.259,90.173,8.411/6-.014,.449,.049,bright)
        B(s.trim,u,1.603,90.183,8.411/6-.015,.097,.103,smoke)
        B(s.trim,u,1.674,90.213,8.411/6-.009,.047,.085,s.enamel)
    s.stats.update(retained_first_pair=True,new_glazed_leaves=2,entry_datum=h)
    # The previous dark end panel tucks behind the left-hand brick
    # return. Enclose its short exposed side as the sidelight transom.
    B(s.trim,-1.37,.213,h+2.725,.544,.048,.47,s.carbon)
    for z in (2.477,2.968):B(s.trim,-1.37,.221,h+z,.549,.062,.029,bright)
    for u in (-1.639,-1.102):B(s.trim,u,.225,h+2.719,.033,.065,.481,bright)
    _,P,B,R=s.edge((98.367,-335.665),(98.367,-331.948))
    # Raised type uses shallow cast returns and standoff pins against
    # brick. Separate the small caps and lower case to fit the jamb.
    def raised(word,P,c,z,w,t):
        from mathutils import Vector
        import bpy
        cv=bpy.data.curves.new('Raised type','FONT')
        cv.body=word
        cv.resolution_u=4
        cv.extrude=.05
        ob=bpy.data.objects.new('Raised type',cv)
        s.col.objects.link(ob)
        try:
            m=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            try:
                xs,ys,zs=zip(*[tuple(v.co) for v in m.vertices])
                dx,dy,dz=min(xs),min(ys),min(zs)
                kx=w/(max(xs)-dx)
                ky=t/(max(ys)-dy)
                kd=.048/(max(zs)-dz)
                vertices=[P(c+(x-dx)*kx,.042+(d-dz)*kd,z+(y-dy)*ky) for x,y,d in zip(xs,ys,zs)]
                faces=[tuple(t.vertices) for t in m.loop_triangles if t.area>1.e-10]
                s.accents.add(vertices,faces,white)
                # A rear pin centred behind a filled triangle per letter
                # keeps the counters of the raised characters open.
                for j in range(len(word)):
                    xx=c+w*(j+.5)/len(word)
                    xy=min((sum((vertices[k] for k in f),Vector((0.,0.,0.)))/3 for f in faces),
                           key=lambda p:(p-P(xx,.042,z+t*.47)).length)
                    s.trim.stem((98.379,xy.y,xy.z),(98.412,xy.y,xy.z),.009,.009,s.zinc,8)
            finally:bpy.data.meshes.remove(m)
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(cv)
        s.stats['signs']+=1
    raised('UBC',P,.991,h+2.406,.606,.226)
    raised('bookstore',P,1.658,h+2.406,1.875,.327)
    B(s.trim,.513,.054,h+2.573,.814,.085,.469,smoke)
    for u in (.162,.864):
        for z in (2.396,2.747):s.bolt(P,u,.097,h+z,.006)
    s.lettering(s.accents,'6200',P(.342,.11,h+2.584),R,.326,white)
    s.lettering(s.accents,'University',P(.704,.11,h+2.638),R,.341,white)
    s.lettering(s.accents,'Boulevard',P(.704,.11,h+2.525),R,.344,white)
    # Second wordmark on the recessed glass return facing East Mall.
    _,P,B,R=s.edge((94.394,-323.535),(94.394,-312.486))
    for u in (4.735,6.313,7.892):
        B(s.trim,u,.197,h+2.496,.066,.087,.349,s.zinc)
    B(s.trim,6.313,.232,h+2.485,3.499,.049,.074,s.carbon)
    s.lettering(s.accents,'UBC bookstore',P(6.313,.262,h+2.519),R,3.494,white)
    s.view('BookstoreStreet',108.324,-323.834,(98.361,-323.674,90.347),18.75)
    s.view('BookstoreThreshold',101.474,-329.81,(97.638,-330.969,h+1.829),16.82)
    return s.complete()

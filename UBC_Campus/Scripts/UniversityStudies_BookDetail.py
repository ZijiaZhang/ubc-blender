"""Bookstore and NCE · close view details. Production pending testing."""
from UniversityStudies_Detail import Detail,SCANS


def alphabet(s):
    import bpy
    from Maquette import Form
    # Independent vocabulary. Cache a single low-poly outline for each
    # line rather than creating text objects along 27 glazed modules.
    phrases=('alder  atlas  bark','bloom  book  branch','campus  cedar  coast',
             'fern  fir  forest','garden  grove  gull','leaf  library  light',
             'map  maple  moss','paper  park  path','rain  river  root',
             'shore  sky  stone','tree  tide  tower','wave  west  wood')
    outlines=[]
    for text in phrases:
        data=bpy.data.curves.new('Bookstore vocabulary','FONT')
        data.body=text
        data.resolution_u=2
        data.align_x=data.align_y='CENTER'
        data.extrude=0.
        ob=bpy.data.objects.new('Frit type',data)
        s.col.objects.link(ob)
        try:
            mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            p=[(v.co.x,v.co.y) for v in mesh.vertices]
            t=[tuple(face.vertices) for face in mesh.loop_triangles if face.area>1.e-9]
            y0=min(y for x,y in p)
            scale=.036/(max(y for x,y in p)-y0)
            outlines.append(([(x*scale,(y-y0)*scale) for x,y in p],t))
            bpy.data.meshes.remove(mesh)
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(data)
    overlay=Form()
    porcelain=s.paint('White ceramic print',(.735,.784,.803),.476,.021)
    for a,b,n in (((98.337,-308.43),(72.562,-308.43),17),((98.352,-323.535),(98.352,-308.516),10)):
        L,P,B,R=s.edge(a,b)
        pitch=L/n
        for i in range(n):
            for k in range(6):
                points,faces=outlines[k*2+i%2]
                u=(i+.5)*pitch+(.371 if (i+k)%2 else -.371)
                z=90.377+.081+(46-k*8)*(93.763-90.377-.139)/51+.019
                overlay.add([P(u+x,.103,z+y) for x,y in points],faces,porcelain)
    s.put('Ceramic word fragments',overlay)
    s.stats['frit_lines']=162


def build(scene):
    s=Detail(scene,'Bookstore approach','498 | East Mall · Bookstore frit and NCE',
             'BookDetailMall','VBL10065','UBC BOOK, Ema Peter storefront and frit details, UBC NCE 531 and 536')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    alphabet(s)
    # Recessed main entry, north storefront, stair and two NCE groups.
    for x,y,dx,dy,n,g in ((96.733,-330.278,0.,1.,2,None),
                            (84.412,-312.371,-1.,0.,1,None),
                            (91.108,-312.371,-1.,0.,2,None),
                            (67.873,-308.324,-1.,0.,1,87.682),
                            (88.379,-355.59,0.,1.,2,88.825),
                            (93.188,-351.605,1.,0.,1,88.825)):
        _,P,B,R=s.edge((x,y),(x+dx,y+dy))
        if g is None:g=s.grade(*P(0.,.25,0.).xy)+.034
        for j in range(n):
            u=1.011*(j+.5-n*.5)
            s.pullplate(P,B,u,.229,g,1.011)
            B(s.accents,u,.243,g+2.416,.853,.042,.031,s.zinc)
            for offset in (-.397,.397):
                s.bolt(P,u+offset,.235,g+2.561,.009)
        B(s.trim,0.,.263,g+.017,n*1.011+.119,.164,.026,s.al)
        if g==88.825:
            s.channel(P,B,-n*.479,n*.479,.549,g)
            s.lamp(P,B,n*.506+.257,.223,g+2.358)
    # The five original long opal returns remain. Add a short diffuser
    # at each buried centre and the fasteners in the surrounding trim.
    _,P,B,R=s.edge((0.,0.),(1.,0.))
    for x in (76.125,82.103,88.036,93.591,96.931):
        B(s.lantern,x,310.277,90.127,.057,.439,.017,s.sconce)
        s.stats['sconces']+=1
        for i in range(4):
            y=-308.957-i*.846
            for side in (-1.,1.):
                u=x+.057*side
                s.accents.stem((u,y,90.152),(u,y,90.184),.013,.013,s.zinc,6)
    for x,y in ((97.514,-329.393),(97.514,-326.429),(96.196,-321.518),
                (96.196,-318.233),(96.196,-314.885)):
        s.down(P,x,-y,90.198,.085)
    # Under the southeast overhang. Surface conduit and joints give
    # depth to the plain side wall beside the accessible ramp.
    for i in range(6):
        B(s.trim,88.897+i*1.261,354.166,92.837,.052,5.083,.077,s.zinc)
    for y in (-355.369,-352.626):
        for x in (89.462,92.324,94.831):s.down(P,x,-y,92.801,.094)
    for y in (-356.459,-354.601):
        for i in range(8):
            x=103.65-9.45*i/7
            low=s.grade(103.65,-355.53)+.024
            z=low+(88.825-low)*i/7
            for sign in (-1.,1.):
                s.accents.stem((x+.039*sign,y,z+.036),(x+.039*sign,y,z+.047),.011,.011,s.zinc,6)
    # Replace neither the east rack nor its collision. Fit original
    # legs with four-bolt flanges on the paving.
    for j in range(12):
        y=-334.942+j*.342
        for side in (-1.,1.):
            x=99.67+.291*side
            g=s.grade(99.67,y)
            s.trim.box((x,y,g+.029),(.159,.148,.018),drip)
            for t in (-1.,1.):
                for p in (-1.,1.):
                    xx=x+.061*t
                    yy=y+.054*p
                    s.accents.stem((xx,yy,g+.038),(xx,yy,g+.053),.011,.011,s.al,6)
    s.view('BookDetailEntry',94.364,-304.771,(90.338,-308.542,90.386),31)
    s.view('BookDetailCourt',100.118,-352.634,(90.565,-354.973,90.338),24)
    return s.complete()

"""Focal, 6111 University Boulevard · exterior production pending testing."""
from random import Random
from math import atan2,cos,sin,pi,hypot
import numpy as np


# Cross-street origin is the southwest corner of the UBC polygon.
# Axis parallel to its long eastern return at 28° + atan2(-.272,.962).
OUTLINE=((50.16,19.350),(40.398,26.200),(22.389,21.384),(2.2,21.384),
         (2.199,11.627),(3.55,11.627),(3.551,9.533),(1.262,9.533),
         (0.,0.),(45.779,-.226),(45.778,.914),(55.096,.914),(55.096,.576),
         (62.661,.576),(62.661,10.477),(64.693,10.477),(64.694,11.556),
         (66.421,11.557),(64.726,16.718),(64.726,19.35))
FINISHES=(
    ('Porcelain','Coping','concrete_wall_007',(1.828,1.817,1.783)),
    ('Pearl','Coping','concrete_wall_007',(1.684,1.669,1.632)),
    ('Mortar','Coping','concrete_wall_007',(1.241,1.254,1.257)),
    ('Umber','Coping','concrete_wall_007',(.401,.344,.317)),
    ('Coal','Coping','concrete_wall_007',(.343,.306,.297)),
    ('Plinth','Coping','concrete_wall_007',(.864,.821,.764)),
    ('Weathering','Coping','concrete_wall_007',(.481,.462,.438)),
    ('Soffit','Cedar','fine_grained_wood',(1.372,.756,.432)),
    ('Teak','Cedar','fine_grained_wood',(.934,.541,.297)),
    ('Walk','Coping','concrete_wall_007',(1.142,1.134,1.104)),
    ('Band','Coping','concrete_wall_007',(.754,.723,.707)))
SCANS={'Focal | '+label:('Architecture/'+scan+'_base.jpg',list(tint))
       for label,base,scan,tint in FINISHES}


class Boulevard:
    """A metric local system for each frontage, anchored to the Garden frame."""
    def __init__(self,scene,title,groupname,tag,uid,origin,axis):
        import bpy
        import Garden_Materials as gm
        from Campus_Access import Grade,group
        from mathutils import Matrix,Vector
        self.title=title
        self.frame=scene.objects['EPSG 32610 · Garden frame']
        self.rot=Matrix.Rotation(atan2(axis[1],axis[0]),3,'Z')
        self.base=Vector((*origin,0))
        self.station=self.frame.matrix_world.copy()
        self.surface=Grade(scene)
        self.col=group(scene,groupname,tag)
        self.col['source_uid']=uid
        self.col['status']='Production, pending testing'
        self.stats=dict(uid=uid,status='pending testing',panes=0,bricks=0,balconies=0,
                        shop_doors=0,signs=0)
        self.rng=Random(int(uid[3:]))
        def use(name,tile=1.):
            key=title+'_'+name
            gm.materials[key]=bpy.data.materials[name]
            gm.meters[key]=tile
            return key
        def scan(label,base,slug,tint):
            name='Focal | '+label
            if name not in bpy.data.materials:
                m=(bpy.data.materials.get('Garden | '+base) or bpy.data.materials['Garden | Coping']).copy()
                m.name=name
                n=next(n for n in m.node_tree.nodes if n.type=='MIX_RGB' and
                       n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
                n.inputs[2].default_value=(*tint,1.)
            return use(name,1.628 if base=='Cedar' else 2.223)
        self.finishes=[scan(*item) for item in FINISHES]
        self.day=[use('Street | Reflected daylight '+str(i)) for i in range(5)]
        self.al=use('Garden | Aluminium')
        self.zinc=use('Garden | Pewter')
        self.dark=use('Garden | Slate')
        self.opal=use('Barber | Opal')
        self.shade=use('IBLC | Shadow')
        guard='Bosque | Patio guard glass'
        if guard not in bpy.data.materials:
            m,bs=gm.basic(guard,(.349,.561,.578),.112,0.,guard)
            bs.inputs['Alpha'].default_value=.156
            m.diffuse_color=(.349,.561,.578,.156)
        self.clear=use(guard)
        self.enamel=self.paint('Anodized silver',(.632,.668,.671),.357,.467)
        self.grey=self.paint('Spandrel',(.179,.222,.247),.462,.183)
        self.carbon=self.paint('Spandrel shadow',(.087,.092,.102),.423,.211)
        self.blue=self.paint('Awning blue',(.017,.11,.263),.65,.037)
        self.scarlet=self.paint('Sign red',(.55,.031,.033),.397,.087)

    def paint(self,tag,rgb,rough,metal):
        import Garden_Materials as gm
        name=self.title+' | '+tag
        gm.basic(name,rgb,rough,metal,name)
        return name

    def point(self,x,y,z):
        from mathutils import Vector
        return self.base+self.rot@Vector((x,y,z))

    def grade(self,x,y):
        return self.surface(*(self.station@self.point(x,y,0)).xy)

    def put(self,name,f,solid=False,bevel=0.):
        import Garden_Materials as gm
        ob=gm.asset(self.col,self.title+' | '+name,f,bevel,np.mean(f.v,axis=0))
        ob.parent=self.frame
        ob.location=self.base+self.rot@ob.location.copy()
        ob.rotation_euler=self.rot.to_euler()
        if bevel:ob.modifiers[0].segments=2
        if solid:ob['collider']='mesh'
        return ob

    def proxy(self,name,pt,dims,rotation=None):
        import bpy
        ob=bpy.data.objects.new(self.title+' | '+name,None)
        self.col.objects.link(ob)
        ob.parent=self.frame
        ob.location=self.point(*pt)
        ob.rotation_euler=(self.rot if rotation is None else self.rot@rotation).to_euler()
        ob.empty_display_size=.023
        ob['collider']='box'
        ob['size_m']=list(dims)

    def view(self,label,x,y,aim,lens):
        from Campus_Access import camera
        pos=self.point(x,y,self.grade(x,y)+1.643)
        camera(self.col,label,pos,self.point(*aim),lens).parent=self.frame

    def finish(self):
        self.stats['cameras']=[o.name for o in self.col.objects if o.type=='CAMERA']
        self.stats['colliders']=sum('collider' in o for o in self.col.objects)
        return self.stats

    @staticmethod
    def edge(a,b):
        from mathutils import Matrix,Vector
        x,y=a
        u,v=b
        R=Matrix.Rotation(atan2(v-y,u-x),3,'Z')
        pos=Vector((x,y,0))
        def P(c,d,z):return pos+R@Vector((c,-d,z))
        def B(f,c,d,z,w,t,h,k):f.box(P(c,d,z),(w,t,h),k,R)
        return hypot(u-x,v-y),P,B,R

    def shell(self,title,ring,lo,hi,wall,top,ceil):
        from Maquette import Form
        n=len(ring)
        f=Form()
        f.add([(x,y,z) for z in (lo,hi) for x,y in ring],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],wall)
        f.add([(x,y,hi) for x,y in ring],[tuple(range(n))],top)
        f.add([(x,y,lo) for x,y in ring],[tuple(reversed(range(n)))],ceil)
        ob=self.put(title,f,True)
        ob['base_m']=lo
        ob['top_m']=hi

    def lettering(self,f,body,pos,R,w,mat):
        import bpy
        from mathutils import Vector
        cv=bpy.data.curves.new('Boulevard lettering','FONT')
        cv.body=body
        cv.align_x=cv.align_y='CENTER'
        cv.extrude=.016
        cv.resolution_u=3
        ob=bpy.data.objects.new('Boulevard lettering',cv)
        self.col.objects.link(ob)
        try:
            m=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(cv)
        factor=w/(max(v.co.x for v in m.vertices)-min(v.co.x for v in m.vertices))
        vertices=[pos+R@Vector((v.co.x,-v.co.z,v.co.y))*factor for v in m.vertices]
        faces=[tuple(t.vertices) for t in m.loop_triangles if t.area>1.e-10]
        bpy.data.meshes.remove(m)
        f.add(vertices,faces,mat)
        self.stats['signs']+=1

    def brick(self,f,P,left,right,depth,base,top,tints):
        n=max(1,round((top-base)/.112))
        pitch=(top-base)/n
        for i in range(n):
            x=left-.141*(i%2)
            while x<right-.013:
                u=max(left,x)+.004
                v=min(right,x+.282)-.004
                if v>u:
                    z=base+i*pitch+.004
                    h=pitch-.008
                    f.add([P(u,depth,z),P(v,depth,z),P(v,depth,z+h),P(u,depth,z+h)],
                          [(0,1,2,3)],self.rng.choice(tints))
                    self.stats['bricks']+=1
                x+=.282

    def window(self,forms,B,c,d,w,lo,hi,n,frame=None,transom=None):
        trim,glass=forms
        k=frame or self.enamel
        pitch=w/n
        B(trim,c,d-.068,(lo+hi)*.5,w+.117,.104,hi-lo+.106,self.shade)
        for i in range(n):
            u=c+(i+.5-.5*n)*pitch
            B(glass,u,d,(lo+hi)*.5,pitch-.033,.058,hi-lo,
              self.day[self.rng.choice((0,1,1,2,2,3,3,4))])
            self.stats['panes']+=1
        for i in range(n+1):
            B(trim,c+(i-n*.5)*pitch,d+.035,(lo+hi)*.5,.047,.087,hi-lo+.054,k)
        for z in (lo,hi):B(trim,c,d+.039,z,w+.066,.089,.062,k)
        if transom is not None:B(trim,c,d+.041,transom,w,.099,.046,k)
        B(trim,c,d+.071,lo-.039,w+.118,.164,.038,self.al)

    def guard(self,forms,P,B,u,v,d,z):
        trim,glass=forms
        w=v-u
        n=max(1,round(w/1.241))
        for i in range(n):
            B(glass,u+(i+.5)*w/n,d,z+.578,w/n-.02,.017,.994,self.clear)
        for i in range(n+1):
            B(trim,u+i*w/n,d,z+.555,.031,.036,1.086,self.al)
        B(trim,(u+v)*.5,d,z+1.091,w,.053,.041,self.al)
        B(trim,(u+v)*.5,d,z+.071,w,.072,.143,self.enamel)

    def balcony(self,forms,P,B,R,c,z,w,t,wood,skew=0.,offset=0.):
        trim,glass=forms
        ring=((c-w*.5,offset+.063),(c-w*.5+skew,offset+t),
              (c+w*.5,offset+t),(c+w*.5,offset+.063))
        trim.add([P(u,d,z-.186) for u,d in ring],[(3,2,1,0)],wood)
        trim.add([P(u,d,z) for u,d in ring],[(0,1,2,3)],self.grey)
        for a,b in zip(ring,ring[1:]):
            length,Q,A,S=self.edge(tuple(P(*a,0).xy),tuple(P(*b,0).xy))
            A(trim,length*.5,0,z-.094,length,.083,.199,self.enamel)
            self.guard(forms,Q,A,0,length,0,z)
        self.stats['balconies']+=1

    def strip(self,f,x0,x1,y0,y1,n,m,light,dark):
        for i in range(n):
            for j in range(m):
                corners=[]
                for a,b in ((0,0),(1,0),(1,1),(0,1)):
                    x=x0+(x1-x0)*(i+a)/n+.004*(1-2*a)
                    y=y0+(y1-y0)*(j+b)/m+.004*(1-2*b)
                    corners.append((x,y,self.grade(x,y)+.019))
                f.add(corners+[(x,y,z-.048) for x,y,z in corners],
                      [(0,1,2),(0,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                      dark if i%9 in (0,1) else light)


def build(scene):
    from Maquette import Form
    s=Boulevard(scene,'Focal','179 | University Boulevard · Focal','FocalMall',
                'VBL10232',(239.592,-296.154),(.96230112,-.27198630))
    s.col['sources']='UBCV FOCL, VBST10282, GBL Architects, Wesbrook Properties, UBC Properties Trust, Maps'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    trim,glass,tiles,frame,roof,shade,guard=(Form() for _ in range(7))
    panes=(trim,glass)
    rails=(trim,guard)
    # Ground retains the surveyed rear wedge. Apartment walls behind
    # the wedge follow the long parallel runs in the architect photos.
    shops=((5.046,1.121),(45.779,.894),OUTLINE[10],OUTLINE[11],OUTLINE[12],OUTLINE[13],
           (62.661,10.477),(60.412,10.477),(60.412,16.213),(53.878,16.213),
           (53.878,19.35),OUTLINE[0],OUTLINE[1],OUTLINE[2],OUTLINE[3],OUTLINE[4],
           OUTLINE[5],OUTLINE[6],(5.046,9.533))
    lower=92.246
    floor=3.067
    eaves=107.681
    s.shell('Commercial base',shops,85.384,lower,s.shade,cast,pearl)
    s.shell('Charcoal upper wing',((2.2,9.368),(39.343,9.368),(39.343,21.384),(2.2,21.384)),
            lower,eaves,s.carbon,cast,pearl)
    s.shell('Boulevard upper wing',((3.529,.01),(45.779,-.226),(45.779,10.477),(3.529,10.477)),
            lower,104.557,mortar,white,pearl)
    s.shell('Field upper wing',((39.343,10.477),(62.134,10.477),(62.134,19.35),(39.343,19.35)),
            lower,104.557,mortar,white,pearl)
    s.shell('East apartments',((45.779,.914),(55.096,.914),(55.096,.576),(62.661,.576),
                               (62.661,10.477),(45.779,10.477)),
            lower,eaves,s.carbon,cast,pearl)
    s.shell('Terrace floor',((4.735,2.11),(45.779,2.11),(45.779,9.811),
                            (61.353,9.811),(61.353,17.462),(39.343,17.462),
                            (39.343,10.19),(4.735,10.19)),
            104.557,eaves,pearl,cast,pearl)
    # Four long white bands with asymmetric breaks. Natural running
    # bond stops at the reveals, so no opaque pane sits over masonry.
    def ribbon(a,b,bands):
        length,P,B,R=s.edge(a,b)
        def bricks(x0,x1,z0,z1):
            if x1-x0<.041:return
            B(frame,(x0+x1)*.5,.112,(z0+z1)*.5,x1-x0,.223,z1-z0,mortar)
            s.brick(tiles,P,x0,x1,.229,z0,z1,(white,white,pearl))
        for j,spans in enumerate(bands):
            z=lower+j*floor
            bottom=z+.821
            top=z+2.487
            bricks(0,length,z,bottom)
            bricks(0,length,top,z+floor)
            last=0.
            for u,v in spans:
                bricks(last,u,bottom,top)
                n=max(1,round((v-u)/3.922))
                pitch=(v-u)/n
                for k in range(n):
                    x=u+pitch*(k+.5)
                    B(shade,x,.052,(bottom+top)*.5,pitch,.137,top-bottom,s.grey)
                    s.window(panes,B,x,.104,pitch-.564,bottom+.042,top-.047,
                             max(2,round((pitch-.564)/.896)),s.enamel,bottom+.408)
                B(frame,(u+v)*.5,.194,bottom-.017,v-u,.248,.059,white)
                B(frame,(u+v)*.5,.229,top+.016,v-u,.064,.024,s.al)
                last=v
            bricks(last,length,bottom,top)
        B(frame,length*.5,.172,104.689,length,.272,.347,white)
        B(trim,length*.5,.177,104.871,length,.317,.037,s.al)
        s.guard(rails,P,B,.176,length-.14,.158,104.735)
    ribbon((0,0),OUTLINE[9],(
           ((2.422,16.721),(18.019,32.664),(33.788,45.016)),
           ((2.422,25.621),(26.842,31.164),(32.418,45.016)),
           ((2.422,8.948),(10.247,28.535),(29.841,45.016)),
           ((2.422,14.131),(15.393,31.313),(32.562,45.016))))
    ribbon(OUTLINE[19],(39.343,19.35),(
           ((1.42,14.753),(16.109,24.777)),((1.42,4.876),(6.311,24.777)),
           ((1.42,16.745),(17.916,24.777)),((1.42,10.721),(11.987,24.777))))
    for a,b,n in (((4.735,2.11),(45.779,2.11),8),((61.353,17.462),(39.343,17.462),4)):
        length,P,B,R=s.edge(a,b)
        for i in range(n):
            c=(i+.5)*length/n
            s.window(panes,B,c+.634,.104,1.908,104.632,106.974,2)
            s.window(panes,B,c-1.227,.104,.694,105.107,106.974,1)
            B(trim,c-1.895,.153,106.831,.139,.128,.174,s.dark)
            if i:
                B(guard,c-length/n*.5,.889,105.444,.021,1.823,1.722,s.clear)
                B(trim,c-length/n*.5,1.806,105.444,.041,.059,1.722,s.al)
            for u in (-.241,.257):
                B(trim,c+u*length/n,.024,106.048,.011,.069,2.964,mortar)
    def charcoal(a,b,sections):
        length,P,B,R=s.edge(a,b)
        for i,(l,r,p0,p1,skew) in enumerate(sections):
            for c in (l,r-.516):
                B(frame,c+.258,.107,(lower+eaves)*.5,.516,.254,eaves-lower,coal)
                s.brick(tiles,P,c,c+.516,.241,lower,eaves,(umber,coal,coal))
            for j in range(5):
                z=lower+j*floor
                n=max(2,round((r-l-1.032)/1.171))
                pitch=(r-l-1.032)/n
                for k in range(n):
                    u=l+.516+pitch*(k+.5)
                    B(frame,u,.038,z+floor*.5,pitch-.013,.099,floor-.016,
                      s.carbon if k%3 else s.grey)
                w=p1-p0
                c=(p1+p0)*.5
                s.window(panes,B,c,.136,min(2.049,w-.268),z+.197,z+2.535,2,s.dark)
                if p0-l>1.647:
                    s.window(panes,B,(l+p0)*.5,.134,p0-l-1.119,z+.553,z+2.535,2,s.dark,z+.977)
                if r-p1>1.647:
                    s.window(panes,B,(r+p1)*.5,.134,r-p1-1.119,z+.553,z+2.535,2,s.dark,z+.977)
                B(trim,c-w*.391,.241,z+2.308,.118,.137,.148,s.dark)
                if j==0 and c<17 and length>30:continue
                s.balcony(rails,P,B,R,c,z+.161,w,1.724,teak,skew)
        B(trim,length*.5,.187,lower+.041,length,.502,.147,s.al)
    charcoal((39.343,21.384),(2.2,21.384),
             ((0,7.068,2.481,5.448,.534),(7.068,17.11,8.264,15.78,1.014),
              (17.11,26.87,19.181,24.409,.81),(26.87,37.143,29.056,34.913,.887)))
    charcoal((45.779,.9),(62.661,.576),
             ((0,8.008,2.079,5.374,.107),(8.008,16.875,10.209,16.525,0.)))
    # Framed timber reveals at opposite ends. The white frame
    # projects past the cedar return to surround the balcony stack.
    for a,b,depth in ((OUTLINE[7],OUTLINE[8],2.943),(OUTLINE[17],OUTLINE[19],2.792)):
        length,P,B,R=s.edge(a,b)
        B(frame,length*.5,-depth,98.419,length,.218,12.376,cedar)
        for j in range(4):
            z=lower+j*floor
            for c,w,n in ((.226,.886,1),(.479,1.877,2),(.803,.876,1)):
                s.window(panes,B,c*length,-depth+.171,w,z+.251,z+2.51,n,s.enamel,z+.656)
            s.balcony(rails,P,B,R,length*.456,z+.211,length*.533,depth-.301,teak,offset=-depth+.1)
            B(trim,length*.5,-depth+.126,z+.024,length,.046,.036,s.al)
        for u in (.348,length-.348):
            B(frame,u,-depth*.5,98.423,.696,depth+.27,12.359,pearl)
        for z in (92.674,104.2):
            B(frame,length*.5,-depth*.5,z,length,depth+.323,.857,white)
    for a,b in ((OUTLINE[3],OUTLINE[4]),(OUTLINE[13],OUTLINE[14])):
        length,P,B,R=s.edge(a,b)
        for j in range(5):
            z=lower+j*floor
            for c in (.2,.493,.762):
                s.window(panes,B,c*length,.139,1.014,z+.461,z+2.534,2,s.dark,z+.907)
            B(trim,length*.5,.143,z+.156,length,.032,.024,s.dark)
            B(frame,length*.928,.169,z+floor*.5,length*.143,.387,floor-.008,white)
    for x,y,w,t in ((22.673,5.992,38.216,10.572),(20.616,15.602,38.126,13.589),
                    (50.282,14.016,23.609,8.733),(53.543,5.615,20.946,11.497)):
        roof.box((x,y,eaves-.079),(w,t,.134),cedar)
        roof.box((x,y,eaves+.024),(w+.097,t+.097,.098),s.al)
        roof.box((x,y,eaves+.097),(w-.325,t-.319,.063),pearl)
    for x,y,w,t in ((44.127,6.31,11.84,5.951),(11.107,12.063,3.623,2.679)):
        roof.box((x,y,108.264),(w-.511,t-.511,.943),s.grey)
        for i in range(9):
            for side in (-1,1):
                roof.box((x,y+side*t*.5,107.907+i*.112),(w,.086,.049),s.zinc)
                roof.box((x+side*w*.5,y,107.907+i*.112),(.086,t,.049),s.zinc)
        for u in np.linspace(-w*.5,w*.5,round(w/1.31)+1):
            for sign in (-1,1):roof.box((x+u,y+sign*t*.5,108.294),(.089,.093,1.093),s.al)
    for name,f in (('Porcelain ribbon frames',frame),('Running bond',tiles),
                   ('Spandrels',shade),('Sashes and caps',trim),('Daylight glazing',glass),
                   ('Terrace guard glass',guard),('Soffit and roof screen',roof)):
        s.put(name,f)
    _retail(s)
    s.view('FocalBoulevard',37.918,-24.785,(30.082,.154,96.517),19.422)
    s.view('FocalWest',-12.536,-4.809,(5.086,6.354,94.837),19.115)
    s.view('FocalField',24.077,55.089,(30.124,20.487,96.428),19.632)
    return s.finish()


def _retail(s):
    from Maquette import Form
    from mathutils import Matrix,Vector
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    trim,glass,guard,signs,patio,shades,fixtures,walk=(Form() for _ in range(8))
    views=(trim,glass)
    def shop(a,b,doors=(),name='',signpos=0,w=0,awning=1.42,frame=None):
        length,P,B,R=s.edge(a,b)
        z=s.grade(*P(length*.5,.163,0).xy)
        k=frame or s.al
        n=max(1,round(length/1.519))
        pitch=length/n
        for i in range(n):
            c=(i+.5)*pitch
            low=s.grade(*P(c,.047,0).xy)
            B(trim,c,.108,low-.096,pitch,.278,.412,cast)
            s.window(views,B,c,.164,pitch-.031,low+.138,91.894,1,k,90.638)
            B(trim,c,.201,low+.584,pitch,.081,.046,k)
            if awning:
                B(guard,c,awning*.5+.136,91.333,pitch-.014,awning,.036,s.clear)
                B(trim,c-pitch*.5,awning*.5+.136,91.264,.059,awning+.084,.136,s.zinc)
                B(trim,c,awning+.127,91.298,pitch,.064,.095,s.zinc)
                if not i%2:B(fixtures,c,.497,91.248,.114,.149,.063,s.opal)
        for c,count in doors:
            g=s.grade(*P(c,.293,0).xy)+.031
            B(trim,c,.251,g+1.206,count*1.022+.173,.103,2.431,s.shade)
            for i in range(count):
                u=c+(i+.5-count*.5)*1.022
                s.window(views,B,u,.315,.965,g+.056,g+2.364,1,k,g+.969)
                B(trim,u,.369,g+.123,.943,.086,.212,k)
                u+=.324 if i%2==0 else -.324
                for v in (.894,1.343):
                    trim.stem(P(u,.389,g+v),P(u,.519,g+v),.021,.021,k)
                trim.stem(P(u,.519,g+.839),P(u,.519,g+1.401),.025,.025,k)
            s.proxy('Shop threshold',P(c,.171,g+1.191),(count*1.022+.144,.359,2.399),R)
            s.stats['shop_doors']+=count
        if name:
            B(trim,signpos,.349,90.642,w+.512,.189,.613,s.dark)
            s.lettering(signs,name,P(signpos,.451,90.642),R,w,s.opal)
        return length,P,B,R
    # Door records 67, 72 and 74 fall in this retail strip and
    # the residential lobby. Western openings are photograph based.
    _,P,B,R=shop((5.046,1.121),(22.317,1.025),((10.839,2),),
                 'BROWNS CRAFTHOUSE',7.601,8.473,1.526,s.enamel)
    s.lettering(signs,'KITCHEN & BAR',P(13.026,.462,90.648),R,2.299,s.scarlet)
    for c in (8.433,13.317):
        B(fixtures,c,.307,90.202,.178,.216,.224,s.opal)
    shop((22.317,1.025),(33.804,.961),((9.178,1),),'KINTON RAMEN',5.631,4.344)
    shop((33.804,.961),(45.779,.894),((8.739,1),),'SESAME',6.034,3.498)
    _,P,B,R=shop(OUTLINE[10],OUTLINE[11],((4.178,1),(7.273,2)),'FOCAL',4.179,2.511)
    for c in (1.727,5.43):
        B(trim,c,.267,89.021,1.058,.122,2.529,s.carbon)
        B(trim,c+.376,.369,88.854,.073,.121,.142,s.al)
    shop(OUTLINE[12],OUTLINE[13],((3.214,2),),'BODY ENERGY CLUB',3.711,5.912)
    shop(OUTLINE[13],OUTLINE[14],((2.181,2),),'BODY ENERGY CLUB',4.8,5.227)
    shop((60.412,10.477),(60.412,16.213),((3.759,1),))
    shop((60.412,16.213),(53.878,16.213),awning=0.)
    shop((53.878,16.213),(53.878,19.35),awning=0.)
    shop((53.878,19.35),OUTLINE[0],awning=0.)
    # Angular field extension. The striped rear garage screen ends at
    # the pedestrian entrance marked 760 in the UBC parkade record.
    shop(OUTLINE[0],OUTLINE[1],((6.814,2),),'TELUS  |  KOODO',6.32,4.731)
    length,P,B,R=shop(OUTLINE[1],OUTLINE[2],((5.893,2),(10.987,2)), '123DENTAL',6.208,3.842)
    shop(OUTLINE[2],OUTLINE[3],((2.563,2),(11.639,2)))
    for a,b in ((OUTLINE[0],OUTLINE[1]),(OUTLINE[1],OUTLINE[2])):
        l,P,B,R=s.edge(a,b)
        s.window(views,B,l*.5,.135,l-.148,91.803,93.634,max(1,round(l/2.048)),s.enamel,92.684)
        B(trim,l*.5,.128,93.752,l,.284,.237,s.enamel)
        for i in range(4):B(trim,l*.5,.191,91.449+i*.073,l,.126,.036,s.al)
    shades.add([(x,y,93.711) for x,y in (OUTLINE[0],OUTLINE[1],OUTLINE[2],(39.343,21.384))],
               [(0,1,2,3)],mortar)
    for i,k in enumerate((s.dark,pearl,s.grey,s.scarlet,s.dark,pearl,s.dark,s.scarlet,
                          pearl,s.grey,s.dark,pearl,s.scarlet,s.dark,pearl)):
        trim.box((23.523,21.689,87.705+i*.201),(6.795,.068,.192),k)
    for i in range(6):
        trim.box((20.125+i*1.359,21.747,89.132),(.054,.073,3.115),s.al)
    for x,y in ((63.904,12.510),(64.268,18.466),(55.446,18.402)):
        g=s.grade(x,y)
        fixtures.stem((x,y,g-.192),(x,y,92.311),.323,.327,cast,18)
        s.proxy('East arcade column',(x,y,(g+92.266)*.5),(.64,.64,92.266-g))
    # West pavilion glazing wraps the two facets of the dark patio.
    shop(OUTLINE[3],OUTLINE[4],((3.168,2),),awning=1.16,frame=s.dark)
    for a,b in (((5.046,1.121),(.657,1.093)),((.657,1.093),(1.652,9.432)),
                ((1.652,9.432),(5.046,9.533))):
        l,P,B,R=s.edge(a,b)
        n=max(1,round(l/1.872))
        for i in range(n):
            c=l*(i+.5)/n
            g=s.grade(*P(c,0,0).xy)
            B(patio,c,0,g+.237,l/n,.123,.619,cast)
            B(guard,c,0,(g+91.482)*.5,l/n,.023,91.482-g,s.clear)
            B(patio,c-.5*l/n,0,(g+91.462)*.5,.101,.139,91.462-g,s.dark)
        B(patio,l*.5,0,91.423,l,.196,.163,s.dark)
    for j in range(13):
        shades.box((3.323,1.211+j*.672,91.529),(5.201,.068,.127),s.dark)
    shades.box((3.348,5.398,91.616),(5.134,8.511,.026),s.clear)
    s.proxy('Covered side patio',(3.294,5.387,89.294),(4.022,8.011,4.44))
    # Restaurant terrace and umbrella fabric, seam ribs and bases.
    teal=s.paint('Cafe teal',(.027,.317,.366),.437,.274)
    def table(x,y,umbrella):
        h=s.grade(x,y)
        patio.stem((x,y,h-.08),(x,y,h+.086),.281,.263,s.zinc,12)
        patio.stem((x,y,h),(x,y,h+.774),.057,.057,s.dark)
        patio.stem((x,y,h+.763),(x,y,h+.831),.453,.453,teak,14)
        s.proxy('Terrace table',(x,y,h+.406),(.798,.798,.819))
        if umbrella:
            n=10
            patio.stem((x,y,h+.824),(x,y,h+3.12),.032,.032,s.al)
            for j in range(n):
                def u(i,z):return (x+1.361*cos(i*pi*2/n),y+1.361*sin(i*pi*2/n),h+z)
                shades.add([(x,y,h+3.071),u(j,2.673),u(j+1,2.673),u(j,2.512),u(j+1,2.512)],
                           [(0,1,2),(1,3,4,2)],s.scarlet)
                patio.stem((x,y,h+3.049),u(j,2.656),.012,.012,s.al,6)
        for side in (-1,1):
            v=y+.669*side
            z=s.grade(x,v)
            k=teal if not umbrella else s.zinc
            for dx in (-.198,.198):
                for dy in (-.193,.193):
                    patio.stem((x+dx,v+dy,z-.057),(x+dx,v+dy,z+.474),.016,.016,k)
                patio.stem((x+dx,v+.182*side,z+.421),(x+dx,v+.239*side,z+.927),.017,.017,k)
            for i in range(5):patio.box((x,v-.174+i*.087,z+.466),(.446,.073,.032),k)
            for i in range(3):patio.box((x,v+.217*side,z+.738+i*.073),(.436,.029,.059),k)
    for x in (35.049,38.622):table(x,-1.091,True)
    for x in (56.492,60.871):table(x,-1.427,False)
    # University Boulevard cycle stands, banded walks and timber seats.
    for i in range(10):
        x,y=17.383+i*.831,-4.511
        g=s.grade(x,y)
        def loop(j):return (x,y+.298*cos(j*pi/9),g+.561+.298*sin(j*pi/9))
        for j in range(9):fixtures.stem(loop(j),loop(j+1),.027,.027,s.al)
        for k in (-1,1):
            fixtures.stem((x,y+k*.298,g-.094),(x,y+k*.298,g+.567),.026,.026,s.al)
        s.proxy('Cycle hoop',(x,y,g+.429),(.067,.685,.859))
    for x,y in ((11.438,-3.38),(28.515,-3.683),(46.911,-3.629)):
        g=s.grade(x,y)
        for sign in (-1,1):fixtures.box((x+sign*.887,y,g+.178),(.367,.704,.499),cast)
        for j in range(7):fixtures.box((x,y-.299+j*.1,g+.471),(2.209,.089,.089),teak)
        s.proxy('Wood bench',(x,y,g+.247),(2.209,.702,.491))
    for x,y in ((13.488,-4.751),(30.472,-5.191),(45.484,-4.967)):
        g=s.grade(x,y)
        fixtures.stem((x,y,g-.047),(x,y,g+5.408),.091,.079,s.zinc,12)
        fixtures.box((x+.367,y,g+5.061),(.876,.173,.116),s.zinc)
        fixtures.box((x+.482,y,g+4.986),(.519,.156,.046),s.opal)
        s.proxy('Street light',(x,y,g+2.718),(.159,.159,5.436))
    s.strip(walk,.278,62.613,-5.074,-.051,101,8,pave,band)
    s.strip(walk,62.717,66.044,-4.981,10.389,6,25,pave,band)
    s.strip(walk,60.517,66.095,10.527,16.19,9,9,pave,band)
    s.strip(walk,54.113,66.095,16.263,19.266,19,5,pave,band)
    s.strip(walk,2.259,21.601,21.467,23.42,30,3,pave,band)
    s.stats['frontage_panels']=len(walk.v)//8
    for name,f in (('Commercial metalwork',trim),('Retail glazing',glass),('Glazed canopies',guard),
                   ('Shop fascia letters',signs),('Terrace tables',patio),('Overhead shades',shades),
                   ('Lights benches and hoops',fixtures),('Banded boulevard paving',walk)):
        s.put(name,f)

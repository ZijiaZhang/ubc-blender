"""Dorothy Somerset and B.C. Binning Studios, University Boulevard. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "SomersetStudio"
VIEWS = ("SomersetFront","BinningFront",)
UIDS = ("VBL10130","VBL10134",)
TAG = "STUDIOS | "
SCANS = surfaces(TAG,0.983)


def build(scene):
    m=assembly(scene,TAG,MODULE,"394 | University Boulevard · Somerset and Binning",
               "DSOM BINN, 17 door records, 2017 UBC statement of significance, 1925 truss section and HRDEM.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    forest=m.paint("Bottle green",(.079,.147,.106),.72,.019)
    moss=m.paint("Washed green",(.131,.211,.153),.775,.026)
    straw=m.paint("Render",(.584,.477,.297),.732,.016)
    slate=m.paint("Asphalt",(.107,.127,.154),.693,.043)
    olive=m.paint("Weathered olive",(.179,.212,.126),.624,.027)
    brick=m.paint("Red mullion",(.372,.067,.034),.498,.117)
    frame=m.paint("White enamel",(.728,.741,.692),.394,.148)
    cream=m.paint("Shutter",(.589,.554,.411),.671,.026)
    # Window groups use separate lower panes, transom bar and small
    # four-over-four glazing bars. The taller studio has a second high strip.
    def sash(b,u,z,w,h,n=3,nr=4):
        b(trim,u,.059,z+h*.5,w+.091,.191,h+.124,m.iron)
        for j in range(n):
            k=u+(j-(n-1)*.5)*w/n
            b(m.panes,k,.166,z+h*.5,w/n-.061,.027,h-.052,m.rng.choice(m.glass))
            b(trim,k,.206,z+h*.5,.022,.048,h,frame)
            if m.rng.random()<.161:
                b(m.panes,k,.184,z+h*.84,w/n-.048,.012,h*.289,cream)
        for j in range(n+1):
            b(trim,u+(j/n-.5)*w,.224,z+h*.5,.083,.108,h+.113,frame)
        for j in range(nr+1):
            b(trim,u,.227,z+h*j/nr,w+.118,.094,.085 if j in (0,nr,nr-1) else .028,frame)
        b(trim,u,.219,z-.083,w+.191,.33,.119,pale)
        m.count["lights"]+=n
        m.count["bays"]+=1

    def studio(x0,x1,y0,y1,eave,ridge,big,entries):
        x=(x0+x1)*.5
        w=x1-x0
        depth=y1-y0
        z=88.829 if big else 88.044
        foot=z-1.103
        stop=y1 if big else -226.406
        block(core,x0,x1,y0,stop,83.029,eave,forest)
        block(clad,x0-.061,x1+.089,y0-.064,y1+.109,85.189,foot,edge)
        for side in (-1.,1.):
            # Main pitched roofs meet at the longitudinal ridge. The
            # north extension over Binning steps up into a flat roof.
            xx=x0-.374 if side<0 else x1+.374
            pts=[(x,y0-.363,ridge),(xx,y0-.363,eave-.132),
                 (xx,stop+.395,eave-.132),(x,stop+.395,ridge)]
            faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(2,6,7,3),(1,5,6,2)]
            roof.add(pts+[(u,v,k-.197) for u,v,k in pts],faces if side>0 else [f[::-1] for f in faces],m.zinc if big else slate)
            if side>0 or not big:
                v=-209.784 if big else -238.221
                def pane(t,u):
                    return (x+t*(xx-x),v+u*(2.618 if big else .751),ridge+(eave-.132-ridge)*t+.082)
                c=[pane(.314,-1.),pane(.481,-1.),pane(.481,1.),pane(.314,1.)]
                roof.add(c,[(0,1,2,3) if side>0 else (3,2,1,0)],m.glass[1])
                for p,q in zip(c,c[1:]+c[:1]):
                    roof.stem(p,q,.073,.073,frame,5)
                if big:
                    for u in (-.5,0.,.5):
                        roof.stem(pane(.314,u),pane(.481,u),.035,.035,steel,5)
            roof.stem(pts[1],pts[2],.112,.112,frame,9)
        roof.stem((x,y0-.42,ridge),(x,stop+.431,ridge),.146,.146,slate,8)
        if not big:
            block(core,x0,x1,stop,y1,83.029,95.48,olive)
            for dx in (-3.102,2.966):
                for y in (-219.826,-206.912):
                    block(roof,x+dx-.721,x+dx+.721,y-.702,y+.702,95.617,95.982,m.iron)
                    block(roof,x+dx-.788,x+dx+.782,y-.799,y+.791,95.961,96.059,m.zinc)
            block(roof,x0-.315,x1+.304,stop-.302,y1+.318,95.409,95.685,slate)
            block(trim,x0-.196,x1+.194,stop-.195,y1+.197,95.242,95.449,pale)
        for y,a in ((y0,0.),(y1,pi)):
            b=face(x,y,a)
            if y==y0 or big:
                roof.add([(x0,y,eave-.155),(x1,y,eave-.155),(x,y,ridge-.043)],
                         [(0,1,2) if a==0 else (0,2,1)],forest)
                # Two warm triangular inset areas within the green frame.
                for s in (-1.,1.):
                    points=[b.point(s*.649,.041,eave+.31),
                            b.point(s*(w*.5-1.42),.041,eave+.31),
                            b.point(s*.649,.041,ridge-.969)]
                    trim.add(points,[(0,1,2) if s>0 else (0,2,1)],straw)
                    trim.stem(b.point(s*(w*.5+.39),.348,eave-.076),
                              b.point(0,.348,ridge+.027),.113,.113,frame,4)
                b(trim,0,.136,(ridge+eave)*.5,1.066,.292,ridge-eave-.081,forest)
                b(trim,0,.316,ridge-.914,.652,.137,.701,m.black)
                for j in range(6):
                    b(trim,0,.403,ridge-1.165+j*.109,.623,.124,.055,moss)
            if y==y0:
                uu=(-194.507 if big else -221.905)-x
                h=g(x+uu,y-.014)+.088
                b(m.doors,uu,.13,h+1.53,2.751,.248,3.192,cream)
                for side in (-1.,1.):
                    b(trim,uu+side*1.389,.297,h+1.626,.104,.182,3.354,frame)
                    b(trim,uu+side*.155,.283,h+1.179,.053,.087,.391,steel)
                b(trim,uu,.271,h+1.531,.038,.074,3.044,forest)
                sash(b,uu,h+3.214,2.697,.726,4,1)
                for t in ([-6.664,-3.389,.034] if big else [-5.187,-2.689,3.343,5.886]):
                    sash(b,t,z+1.043,2.279,3.154,3,4)
                if big:
                    sash(b,uu,z+4.624,2.984,1.794,2,3)
                    b(trim,uu,.359,h+3.131,1.691,.078,.297,m.iron)
                b(site,uu,.416,h-.249,3.001,.978,.486,m.deck)
            else:
                for j in range(4):
                    u=(j-1.5)*(w-.524)/4
                    sash(b,u,z+.479,w*.201,3.032,3)
                    if big or abs(u)>2.5:
                        sash(b,u,z+4.621,w*.182,1.171,3,2)
                if not big:
                    portal(b,x+221.952,g(-221.952,-198.978)+.085,1.496,1)
        for s in (-1.,1.):
            xx=x0 if s<0 else x1
            wall=face(xx,(y0+y1)*.5,s*pi/2)
            pitch=(depth-.954)/12
            for j in range(12):
                t=(j-5.5)*pitch
                y=(y0+y1)*.5+s*t
                if big and s<0 and -237.35<y<-227.621:
                    continue
                if all(abs(y-v)>pitch*.555+.428 for v in entries[s]):
                    if not big and y>stop:
                        light(wall,t,z+.806,pitch*.914,2.692,4,steel)
                        wall(trim,t,.221,z+1.925,.104,.086,2.769,brick)
                    else:
                        sash(wall,t,z+.779,pitch*.816,3.287 if big else 2.731,3)
                if big or y>stop:
                    sash(wall,t,z+(4.836 if big else 4.212),pitch*.836,1.135,4,2)
                wall(trim,t+pitch*.5,.099,z+2.333,.163,.219,4.99,moss)
            for v in entries[s]:
                h=g(xx+s*.032,v)+.077
                t=s*(v-(y0+y1)*.5)
                portal(wall,t,h,1.062 if s<0 else 1.164,1)
                wall(trim,t,.309,h+2.983,1.627,.812,.139,steel)
                wall(site,t,.289,h-.228,1.505,.637,.453,m.deck)
            for v in (y0+.397,y1-.362,y0+.389*depth,y0+.652*depth):
                t=s*(v-(y0+y1)*.5)
                top=eave if big or v<stop else 95.542
                m.rail.stem(wall.point(t,.379,g(xx,v)),wall.point(t,.379,top),.063,.063,frame,9)
                for k in range(3):
                    wall(trim,t,.312,z+1.213+k*1.721,.159,.297,.059,steel)
    studio(-209.228,-189.865,-258.473,-198.047,96.238,101.946,True,
           {-1:(-210.188,-226.724,-237.872,-247.43),1:(-205.874,-213.583,-224.397,-227.148,-230.155)})
    studio(-230.503,-214.762,-256.214,-198.207,93.128,97.472,False,
           {-1:(-234.377,),1:(-208.918,-226.853,-233.009,-244.435)})
    # Preserve the full clear width of the surveyed gap either side of
    # the two small west-side projections of the theatre studio.
    for x0,y0,y1 in ((-212.207,-232.498,-228.488),(-210.716,-236.68,-232.486)):
        block(core,x0,-209.217,y0,y1,85.815,91.022,forest)
        block(roof,x0-.134,-209.215,y0-.149,y1+.151,90.951,91.159,slate)
        block(trim,x0-.156,-209.216,y0-.167,y1+.179,90.807,90.966,pale)
    for x,y in ((-189.531,-240.09),(-189.539,-217.77),(-209.581,-222.003),(-230.916,-218.18)):
        m.plant(x,y,.332,4.543,26,.284,.688)
    return m.publish(((VIEWS[0],-178.135,-248.051,(-190.733,-232.958,93.491),19.928),
                      (VIEWS[1],-224.413,-272.134,(-222.617,-255.993,92.249),19.676)))

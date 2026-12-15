"""Webber House · production pending testing."""
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import WEBH


def build(scene):
    s=House(scene,'Webber','408 | Webber Lane · Webber House','WebberMall',
            'VBL10171','UBC WEBH, 498, 4192, UBC Properties Trust, Village Gate Homes')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    brick=[s.paint('Russet '+str(i),t,.744,.023) for i,t in enumerate(
        ((.384,.102,.052),(.318,.076,.034),(.347,.086,.045),(.414,.122,.061)))]
    frost=s.paint('Etched guard',(.422,.492,.488),.374,.155)
    graphite=s.paint('Webber frame',(.021,.027,.026),.462,.455)
    floor=83.223
    cap=102.503
    pitch=3.199
    # Envelope outline at masonry faces. Set the opaque back wall in
    # from the two long elevations for genuinely inset balconies.
    ring=WEBH[0][0][0]
    core=tuple(((334.358 if j in (7,8,9,10) else 355.411 if j in (0,13,14,15) else x),y)
               for j,(x,y) in enumerate(ring))
    # The two short step returns coincide after recessing. Collapse
    # those four collinear building survey corners.
    core=tuple(pt for i,pt in enumerate(core) if i not in (7,10,13,0))
    s.shell('White upper register',core,81.282,cap,pearl,cast,pearl)
    def stack(B,c,w,d,lo,hi,k,shade=False,rail=False):
        B(s.wall,c,d-.138,(lo+hi)*.5,w,.232,hi-lo,drip if shade else pearl)
        s.window(s.lights,B,c,d,w-.316,lo+.385 if not rail else lo+.061,
                 hi-.445,2,graphite,hi-.995 if shade else None)
        if shade and k<5:
            B(s.trim,c,d+.213,hi-.074,w+.086,.894,.122,white)
            for offset in (-.331,.331):
                B(s.trim,c+offset*w,d+.184,hi-.176,.089,.724,.096,s.enamel)
    for r,j,L,P,B,R in s.fronts(WEBH[0]):
        c=L*.5
        B(s.roof,c,.492,cap-.068,L+.403,1.848,.159,cedar)
        B(s.roof,c,1.388,cap+.061,L+.623,.128,.124,graphite)
        if L<2.:continue
        if j in (8,14):
            xs=(0.,4.283,7.581,11.724,15.654,19.469,22.774,26.126,30.227)
            xs=[v*L/xs[-1] for v in xs]
            for i,(u,v) in enumerate(zip(xs,xs[1:])):
                x=(u+v)*.5
                w=v-u
                recess=i in ((0,2,7) if j==8 else (0,3,5,7))
                entry=j==8 and i==5
                for k in range(6):
                    z=floor+k*pitch
                    if entry and k==0:
                        z=s.grade(*P(x,-1.108,0.).xy)
                        # Build the glazing directly on the rear plane.
                        s.window(s.lights,B,x,-1.144,2.787,z+.021,z+3.004,3,graphite,z+2.284)
                        for offset in (-.135,.135):
                            B(s.decor,x+offset,-1.038,z+1.041,.039,.065,.669,s.al)
                        B(s.decor,x,.44,z+6.156,4.724,3.877,.264,graphite)
                        B(s.decor,x,.44,z+6.011,4.388,3.613,.094,cedar)
                        for g in range(9):B(s.trim,x,-1.146+.398*g,z+5.961,4.348,.019,.021,teak)
                        s.stats['shop_doors']+=2
                        continue
                    if recess or entry:
                        stack(B,x,w-.433,-1.174,z,z+pitch,k,False,recess)
                        if recess and k:
                            B(s.wall,x,-.527,z-.121,w-.202,1.741,.236,cast)
                            B(s.trim,x,.319,z-.121,w-.143,.089,.276,pearl)
                            if k<5:
                                B(s.rail,x,.341,z+.514,w-.248,.054,.974,frost)
                                for t in (-1.,0.,1.):
                                    B(s.trim,x+t*(w-.234)*.5,.371,z+.561,.043,.062,1.097,s.enamel)
                                B(s.trim,x,.359,z+1.062,w-.213,.065,.045,white)
                            s.stats['balconies']+=1
                    else:
                        B(s.wall,x,-.665,z+pitch*.5,w,1.296,pitch,brick[0] if k<5 else white)
                        stack(B,x,w-.421,.083,z,z+pitch,k)
                        if k<5:
                            B(s.wall,x,.124,z+pitch-.131,w,.116,.426,drip if i%3 else brick[1])
                    side=white if k==5 else brick[(k+i)%4]
                    B(s.wall,u+.047,-.546,z+1.599,.507,1.643,pitch,side)
                    if k<5 and j==8:s.brick(s.wall,P,u-.204,u+.297,.281,z+.003,z+pitch-.004,brick)
                B(s.wall,x,.127,floor+pitch*5-.147,w,.369,.283,brick[2])
            B(s.wall,L-.114,-.516,floor+7.966,.42,1.585,15.991,brick[0])
            for u,v in ((.237,7.089),(7.517,18.556),(23.527,L-.45)):
                s.hedge(P,B,R,u,v,1.472,1.029,.943,.269)
        else:
            corner=L<5.044
            count=1 if corner else max(1,round(L/3.968))
            w=L/count
            for k in range(6):
                z=floor+pitch*k
                if not corner and k<5:
                    B(s.wall,c,.084,z+1.599,L,.241,pitch,brick[(j+k)%4])
                    s.courses(P,L,.209,z,z+pitch,32,.009,band)
                for i in range(count):
                    x=(i+.5)*w
                    if corner:stack(B,x,w-.124,.243,z,z+pitch,k,True)
                    else:s.window(s.lights,B,x,.284,w-.842,z+.485,z+2.663,2,graphite)
    # Broad projecting timber eave with a dark outer line, flat cap
    # and the pale corner sunshades from the two oblique photographs.
    s.roof.box((345.084,-1956.196,cap+.058),(24.44,39.296,.134),cast)
    for x,y in ((343.047,-1950.441),(345.505,-1960.539),(346.283,-1963.779)):
        s.roof.box((x,y,cap+.469),(1.258,1.522,.753),s.zinc)
        s.roof.box((x,y,cap+.856),(1.318,1.616,.064),white)
    s.strip(s.path,327.253,334.149,-1964.156,-1960.757,10,5,pave,band)
    s.view('WebberEntry',326.797,-1965.061,(333.107,-1962.786,86.275),20)
    s.view('WebberCourt',322.631,-1984.718,(340.282,-1954.767,91.452),25)
    return s.complete()

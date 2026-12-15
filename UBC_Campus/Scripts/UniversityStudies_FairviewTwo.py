"""Fairview Crescent inner courts and common entrances. Pending testing."""
from math import pi,cos,sin
from UniversityStudies_Focal import Boulevard,SCANS
from UniversityStudies_FairviewGIS import FAR2
from UniversityStudies_Fairview import houses


def build(scene):
    from Maquette import Form
    s=Boulevard(scene,'Fairview Two','338 | Fairview Crescent · Inner courts',
                'FairviewTwoMall','VBL10198',(0.,0.),(1.,0.))
    s.col['sources']='FAR2 · UBC 693 · routes 611 3042 4634 4847 · Student Housing · Street View'
    houses(s,FAR2,((97.48,2.728),(97.463,2.727),(98.602,2.911),(98.372,2.974)),(2,40))
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    timber=s.paint('Gate paint',(.336,.34,.348),.559,.137)
    yellow=s.paint('Signal yellow',(.826,.512,.019),.512,.038)
    green=s.paint('Coffee sign',(.023,.168,.111),.446,.137)
    chalk=s.paint('Cream type',(.829,.812,.723),.332,.087)
    crimson=s.paint('Storefront',(.267,.039,.036),.413,.14)
    earth=s.paint('Apron brick',(.274,.103,.068),.739,.03)
    gates,letters,cafe,glass,bistro,paths=(Form() for _ in range(6))

    def entrance(a,b,board):
        L,P,B,R=s.edge(a,b)
        c=L*.5
        z=max(s.grade(*a),s.grade(*b))
        base=z+3.841
        peak=base+2.182
        for x in (0.,L):
            low=s.grade(*P(x,.0,0).xy)
            for d in (-.298,.298):
                B(gates,x,d,(base+low)*.5,.186,.181,base-low+.148,timber)
            B(gates,x,0.,low+.351,.424,.971,.872,cast)
            s.proxy('Gateway base',P(x,0.,low+1.777),(.444,.941,3.681),R)
        for d in (-.298,.298):
            B(gates,c,d,base,L+.682,.161,.213,timber)
            for end in (-.376,L+.376):
                gates.stem(P(end,d,base-.079),P(c,d,peak),.118,.118,timber,4)
            for j in range(1,10):
                x=j*L/10
                h=(peak-base)*(1.-abs(x-c)/(c+.376))
                if abs(x-c)>.676:B(gates,x,d,base+h*.5,.053,.065,h,timber)
            for j in range(28):
                u=j*pi/14
                v=(j+1)*pi/14
                gates.stem(P(c+.548*cos(u),d,base+1.062+.548*sin(u)),
                           P(c+.548*cos(v),d,base+1.062+.548*sin(v)),.044,.044,pearl,6)
        if board:
            B(gates,c,.426,base+.017,3.678,.111,.507,green)
            s.lettering(letters,'BEANERY',P(c,.491,base+.01),R,2.213,chalk)
        else:
            for x in (.765,L-.764):
                low=s.grade(*P(x,.522,0.).xy)
                gates.stem(P(x,.522,low-.063),P(x,.522,low+.938),.084,.084,yellow,10)
                s.proxy('Gate bollard',P(x,.522,low+.443),(.174,.174,.95),R)
            B(gates,L+.864,0.,z+1.113,.246,.263,2.351,s.blue)
            B(gates,L+.864,.147,z+1.254,.178,.047,.217,s.enamel)
    entrance((583.098,-848.928),(583.104,-855.746),True)
    entrance((702.048,-986.255),(708.922,-986.255),False)
    # The Beanery pin falls inside FAR1 adjacent to the common pass-through.
    # Add the curbside fit-out as part of the shared public frontage.
    _,P,B,R=s.edge((729.109,-849.402),(711.882,-849.416))
    z=s.grade(721.153,-849.056)+.243
    for j in range(5):
        x=1.796+2.804*j
        B(cafe,x,.358,z+1.394,2.812,.157,2.992,earth)
        lo=z+.053 if j==2 else z+.642
        s.window((cafe,glass),B,x,.469,2.518,lo,z+2.558,3,crimson,z+1.965)
        if j==2:B(cafe,x-.308,.591,z+1.141,.047,.052,.546,s.enamel)
    B(cafe,7.438,1.024,z+2.948,15.514,2.084,.182,teak)
    B(cafe,7.438,2.069,z+2.955,15.675,.124,.212,s.dark)
    for j in range(6):
        x=.379+2.804*j
        B(cafe,x,1.803,z+1.448,.157,.155,2.878,s.dark)
        s.proxy('Arcade column',P(x,1.803,z+1.451),(.171,.178,2.926),R)
    B(cafe,7.408,2.105,z+2.552,2.704,.099,.625,green)
    s.lettering(letters,'BEANERY',P(7.408,2.171,z+2.574),R,2.006,chalk)
    s.lettering(letters,'COFFEE HOUSE',P(7.408,2.173,z+2.352),R,1.019,chalk)
    for j in range(2):
        B(paths,7.451,1.161+j*.142,z-.094-j*.119,15.571,2.233+j*.288,.183,earth if not j else cast)
    for x in (1.794,4.594,10.21,13.034):
        B(bistro,x,1.202,z+.721,.729,.726,.045,cedar)
        bistro.stem(P(x,1.202,z),P(x,1.202,z+.711),.053,.042,s.dark,8)
        for sign in (-1.,1.):
            u=x+.629*sign
            B(bistro,u,1.232,z+.438,.381,.368,.051,teak)
            for v in (1.056,1.414):
                bistro.stem(P(u-.141,v,z),P(u+.141,v,z+.455),.018,.018,s.dark,6)
                bistro.stem(P(u+.141,v,z),P(u-.141,v,z+.455),.018,.018,s.dark,6)
            B(bistro,u+sign*.166,1.232,z+.719,.039,.377,.201,teak)
    s.strip(paths,698.437,705.331,-967.402,-965.743,9,2,pave,band)
    for name,f in (('Paired entrance frames',gates),('Common path lettering',letters),
                   ('Coffee house veranda',cafe),('Coffee house lights',glass),
                   ('Tables and folding chairs',bistro),('Unit paving',paths)):
        s.put(name,f)
    s.view('FairviewTwo',705.131,-971.199,(697.923,-965.64,101.51),21.)
    s.view('FairviewCourt',666.889,-922.722,(681.771,-926.659,101.977),23.)
    return s.finish()

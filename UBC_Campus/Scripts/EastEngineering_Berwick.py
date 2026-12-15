"""Berwick Centre. Street-facing roof volumes and shared timber exterior details."""
from math import ceil, cos, pi, sin

from EastEngineering_Facades import Exterior, Face, edge
from EastEngineering_Panhellenic import hip


MODULE = 'BerwickMall'
UID = 'VBL10155'
VIEWS = ('BerwickWest','BerwickCorner')
CAST = 'Architecture/concrete_wall_007_base.jpg'
WOOD = 'Architecture/fine_grained_wood_base.jpg'
PARTS = (
    ((592.9427,-1164.7697),0.550173,76.3363,59.2970,[
        (612.0336,-1139.2986),(614.1077,-1126.2749),(602.1646,-1124.3326),(597.9745,-1150.0882),
        (607.6976,-1151.7732),(606.1651,-1161.7506),(593.4389,-1170.8365),(592.5952,-1176.7665),
        (586.0118,-1181.4670),(580.6147,-1180.1750),(573.7902,-1171.0228),(574.1607,-1168.5886),
        (583.7540,-1170.0745),(585.3595,-1160.3070),(573.7374,-1158.3227),(574.2836,-1155.1064),
        (556.9865,-1152.0422),(554.6887,-1165.2630),(561.5131,-1166.6038),(564.0346,-1169.8087),
        (560.1375,-1172.9227),(564.8485,-1179.0155),(564.4689,-1181.4186),(560.2547,-1184.4772),
        (565.5767,-1191.9301),(570.8237,-1188.1839),(571.9180,-1189.7148),(568.6429,-1191.9465),
        (574.0717,-1199.5502),(578.1908,-1196.6087),(580.5407,-1196.9668),(583.8509,-1201.6024),
        (591.3142,-1195.8816),(588.8542,-1192.5271),(590.3852,-1191.3580),(595.2968,-1198.1068),
        (605.1387,-1190.9948),(600.3972,-1184.3138),(601.8628,-1183.2912),(604.1287,-1186.5402),
        (611.8066,-1181.1849),(608.6100,-1176.7830),(609.0705,-1174.5985),(613.4146,-1171.6577),
        (610.7765,-1167.8754),(619.6165,-1161.3610),(614.2610,-1153.6366),(613.7858,-1154.0703),
        (613.5076,-1154.0356),(613.6824,-1152.6438),(614.7664,-1152.8204),(616.8460,-1140.0419),
    ]),
)


def finishes(code):
    return {code+' | '+name: (source,tint) for name,source,tint in (
        ('Soft grey siding',WOOD,[1.717,1.575,1.418]),
        ('Stained cedar',WOOD,[1.403,.891,.513]),
        ('Sawn boards',WOOD,[.963,.798,.671]),
        ('Light trim',CAST,[1.819,1.808,1.757]),
        ('Concrete base',CAST,[.926,.956,.997]),
        ('Asphalt shingles',CAST,[.402,.399,.414]),
        ('Charcoal gutters',CAST,[.246,.266,.28]),
        ('Weathered siding',CAST,[.879,.934,.916]),
    )}


class StreetExterior:
    def __init__(self,e):
        self.e = e
        self.pale,self.cedar,self.dark,self.white,self.plinth,self.slate,self.gutter,self.grey = e.scans
        self.frame = e.paint('Window profile paint',(.638,.649,.623),.434,.371)
        self.green = e.paint('Low shrubs',(.049,.098,.019),.796,.022)
        self.leaf = e.paint('Sword fern',(.097,.161,.045),.787,.041)
        self.lime = e.paint('Young fronds',(.172,.216,.042),.815,.018)
        self.sill = e.form('Drip caps and sills')
        self.trim = e.form('Eaves and gutters')
        self.battens = e.form('Weatherboard joints')
        self.fern = e.form('Foundation planting')
        self.shrubs = e.form('Hedging')
        self.barge = e.form('Gable infill')
        self.wall = e.form('Shallow bays')
        self.vents = e.form('Roof caps')

    def planting(self,f,u,d,w):
        count = max(2,ceil(w/.43))
        for j in range(count):
            x = u+((j+.5)/count-.5)*w
            t = d+self.e.rng.uniform(-.158,.158)
            g = self.e.ground(*f.point(x,t,0).xy)
            if j%4:
                self.shrubs.crown(f.point(x,t,g+.237),(.488,.393,.374),
                                  self.green,self.e.rng,1)
            for k in range(8):
                r = self.e.rng.uniform(.247,.638)
                theta = self.e.rng.uniform(-.199,.199)+.785398*k
                z = g+self.e.rng.uniform(.248,.478)
                dx,dy = r*cos(theta),r*sin(theta)
                pts = []
                for s in range(5):
                    ext = sin(s*pi/4)*.041
                    ht = z-(z-g)*((s-2.8)/2.8)**2
                    for side in (-1,1):
                        pts.append(f.point(x+dx*s/4+side*ext*sin(theta),
                                           t+dy*s/4-side*ext*cos(theta),ht))
                self.fern.add(pts,[(p,p+1,p+3,p+2) for p in range(0,8,2)],
                              self.leaf if k%3 else self.lime)

    def walls(self,ring,z,top,board,window,trim,plant_edges=(),lower=None,vertical=False):
        e = self.e
        band = z+(.649 if lower else .189)
        e.prism(ring,z-1.527,band,lower or self.plinth)
        e.prism(ring,band,top,board)
        for i in range(len(ring)):
            f,L = edge(ring,i)
            if L<.141:
                continue
            for ht,wid,d,h,mat in ((band,.148,.017,.058,trim),(top-.219,.718,.291,.117,trim),
                                   (top-.104,.151,.593,.228,self.gutter)):
                f.put(self.trim,L*.5,d,ht,L+.056,wid,h,mat)
            if L<.767:
                continue
            if vertical:
                n = ceil(L/.244)
                for j in range(n):
                    f.put(self.battens,(j+.5)*L/n,.025,(band+top)*.5,.041,.047,top-band,board)
            else:
                n = ceil((top-band)/.184)
                for j in range(n):
                    f.put(self.battens,L*.5,.014,band+(top-band)*(j+.5)/n,L,.028,.025,board)
            for u in (.052,L-.055):
                f.put(self.battens,u,.061,(top+band)*.5,.123,.101,top-band,trim)
            if L>4.156:
                e.flash.stem(f.point(.226,.184,z+.125),f.point(.226,.184,top-.376),
                             .058,.058,self.gutter,9)
                e.flash.stem(f.point(.226,.184,top-.373),f.point(.226,.586,top-.124),
                             .064,.062,self.gutter,9)
            if i in plant_edges:
                self.planting(f,L*.5,.991,min(7.093,L-.426))
            if L<2.486:
                continue
            n = max(1,round(L/4.212))
            for j in range(n):
                u = (j+.5)*L/n
                wd = min(L/n*.719,3.271)
                high = (i+j)%7==5
                lo = z+(1.543 if high else .756)
                hi = min(top-.365,z+2.592)
                e.window(f,u-.5*wd,u+.5*wd,lo,hi,3 if wd>2.663 else 2,
                         d=.093,mat=window)
                f.put(self.sill,u,.17,hi+.156,wd+.319,.386,.066,self.gutter)
                for side in (-1,1):
                    f.put(self.sill,u+side*(wd*.5+.102),.107,(lo+hi)*.5,
                          .119,.189,hi-lo+.326,trim)
                if not high:
                    f.put(self.sill,u,.171,hi-.39,wd,.084,.054,window)

    def ridge(self,x,y,ang,w,d,h0,h1,roof,fascia):
        f = Face(x,y,ang)
        hip(self.e,f,w,d,h0,h1,max(.929,w*.48),roof,self.gutter,fascia,.398)
        for side in (-1,1):
            f.put(self.trim,0,side*(d*.5+.437),h0-.094,w+.913,.127,.097,fascia)
        f.put(self.vents,w*.171,d*.063,h1-.095,.613,.613,.616,self.gutter)
        f.put(self.vents,w*.171,d*.063,h1+.266,.796,.794,.143,self.e.zinc)

    def gable(self,x,y,ang,w,d,h0,h1,roof,fascia,wall):
        f = Face(x,y,ang)
        for s in (-1,1):
            pts = [f.point(u,v,h) for u,v,h in
                   ((-w*.5-.312,0,h1),(w*.5+.312,0,h1),
                    (w*.5+.312,s*(d*.5+.617),h0),(-w*.5-.312,s*(d*.5+.617),h0))]
            if s>0:
                pts.reverse()
            self.barge.add(pts,[(0,1,2,3)],roof)
            f.put(self.trim,0,s*(d*.5+.614),h0-.093,w+.677,.153,.209,fascia)
            g = Face(*f.point(s*w*.5,0,0).xy,ang+s*pi*.5)
            self.barge.add([g.point(t,0,h) for t,h in
                           ((-d*.5-.618,h0),(d*.5+.618,h0),(0,h1))],[(0,1,2)],wall)
            for sign in (-1,1):
                self.e.span(self.trim,g.point(0,.302,h1),g.point(sign*(d*.5+.646),.302,h0),
                            .169,.213,fascia)
        f.put(self.trim,0,0,h1,w+.782,.259,.121,roof)


def build(scene):
    e = Exterior(scene,'Berwick Centre',MODULE,UID,'BERW',
                 'VBL10155, HRDEM 1 m, CCA Cornelia Hahn Oberlander fonds AP075',finishes('BERW'))
    a = StreetExterior(e)
    mustard = e.paint('Ochre infill',(.581,.316,.038),.543,.094)
    walnut = e.paint('Dark walnut',(.092,.046,.024),.506,.173)
    brown = e.paint('Cedar shingles',(.174,.097,.061),.663,.031)
    ring = PARTS[0][4]
    z,top = 95.532,98.913
    a.walls(ring,z,top,a.grey,walnut,a.dark,(0,15,16,20,23,29,35,39),a.plinth,True)
    for j in range(len(ring)):
        f,L = edge(ring,j)
        if L<1.18:
            continue
        f.put(a.battens,L*.5,.091,top-.492,L,.152,.487,a.dark)
        f.put(a.sill,L*.5,.167,top-.765,L,.106,.077,walnut)
        if j in (15,16,27,35,43):
            f.put(a.sill,L*.386,.183,top-.496,min(1.496,L*.579),.096,.331,mustard)
    # Two rotated terminal bars and the repeated southeast bays have separate
    # roof shoulders. Preserve the open space in the centre of the ring.
    for x,y,angle,width,depth,ridge in (
        (565.127,-1160.023,-.162,17.977,13.511,101.913),
        (578.214,-1164.301,-.162,12.111,10.182,101.037),
        (571.732,-1173.922,-.946,20.623,13.926,101.337),
        (577.716,-1186.384,.623,23.468,13.958,101.348),
        (596.536,-1183.781,.621,25.216,14.528,102.969),
        (607.227,-1165.107,.621,22.83,11.667,101.422),
        (607.286,-1138.881,1.411,26.486,12.594,101.064)):
        a.ridge(x,y,angle,width,depth,top+.047,ridge,brown if y<-1172 else a.slate,a.dark)
    for x,y,angle,w,d,ridge in ((567.33,-1185.016,-.939,12.451,9.368,101.391),
                                (576.581,-1192.782,-.951,11.444,9.521,101.54),
                                (585.468,-1194.271,-.931,11.014,9.549,101.387),
                                (597.771,-1190.919,-.95,11.187,12.127,103.02),
                                (605.451,-1180.51,-.956,10.297,9.722,101.727)):
        a.gable(x,y,angle,w,d,top+.047,ridge,brown,a.dark,a.grey)
    # The 1 m surface rises to 104 m on a short central run of roof.
    a.ridge(587.328,-1180.519,.626,10.471,7.3,99.016,104.03,a.slate,a.cedar)
    for x,y,h in ((583.973,-1182.12,103.341),(598.341,-1189.387,103.142),
                  (565.916,-1158.984,101.746),(607.365,-1142.31,101.157)):
        a.vents.box((x,y,h-.035),(.691,.573,.749),a.plinth)
        a.vents.box((x,y,h+.379),(.841,.74,.112),a.gutter)
    f,L = edge(ring,16)
    for j in range(8):
        u = (j+.5)*L/8
        f.put(a.sill,u,.536,top-.36,.129,1.132,.129,a.dark)
    e.stats.update(grade_m=z,roof_high_m=104.03,survey_walls=len(ring))
    return e.finish(((VIEWS[0],542.05,-1165.59,(557.39,-1159.588,98.591),28),
                     (VIEWS[1],566.66,-1210.331,(578.055,-1192.792,98.471),30)))

"""University Hill Secondary. Rounded former NRC block and new eastern wings."""
from math import sin, cos, pi
from RecreationStudies_Fabric import Site, Run, Form, scan_table
from RecreationStudies_Estate import Plan

MODULE='HillSchoolMall'
VIEWS=('HillSchool','HillCourtyard')
SCANS=scan_table('UHIL')

EAST = [
    (262.553,-1813.955),(269.597,-1813.985),(269.585,-1816.675),(279.009,-1816.715),(279.022,-1813.862),
    (282.257,-1813.876),(282.228,-1820.559),(299.976,-1820.635),(299.992,-1817.124),(313.726,-1817.182),
    (313.691,-1825.192),(349.74,-1825.347),(349.782,-1815.606),(351.754,-1815.952),(349.819,-1807.008),
    (349.866,-1795.998),(334.993,-1795.935),(335.003,-1793.601),(336.667,-1793.609),(336.731,-1778.706),
    (335.252,-1778.701),(335.29,-1769.755),(327.651,-1769.722),(327.67,-1765.186),(314.493,-1765.129),
    (314.473,-1769.799),(307.171,-1769.768),(307.164,-1771.515),(305.302,-1771.506),(305.309,-1769.905),
    (297.595,-1769.872),(297.614,-1765.208),(284.622,-1765.153),(284.601,-1769.87),(277.036,-1769.837),
    (277.011,-1775.718),(276.081,-1793.788),(253.862,-1793.136),(253.546,-1798.74),(262.696,-1799.004)]

WEST = [
    (262.553,-1813.955),(262.696,-1799.004),(253.546,-1798.74),(253.862,-1793.136),(276.081,-1793.788),
    (277.011,-1775.718),(261.324,-1775.651),(261.34,-1771.968),(255.863,-1771.944),(255.847,-1775.729),
    (240.142,-1775.662),(240.133,-1770.547),(239.274,-1770.114),(237.446,-1769.424),(235.926,-1768.947),
    (234.617,-1768.731),(232.425,-1768.739),(231.046,-1768.838),(229.592,-1769.13),(227.989,-1769.695),
    (226.654,-1770.229),(225.862,-1770.49),(225.992,-1775.687),(210.39,-1775.693),(210.269,-1772.066),
    (204.644,-1772.068),(204.767,-1779.2),(202.574,-1779.147),(202.451,-1777.833),(201.861,-1775.895),
    (200.559,-1773.33),(199.281,-1771.877),(198.236,-1771.023),(197.469,-1770.54),(195.626,-1769.674),
    (194.463,-1769.221),(192.714,-1768.951),(191.237,-1768.958),(189.702,-1769.194),(188.827,-1769.421),
    (187.247,-1770),(185.659,-1770.86),(184.433,-1771.924),(183.444,-1773.014),(182.84,-1773.733),
    (182.238,-1774.842),(181.697,-1775.936),(181.423,-1776.886),(181.222,-1777.926),(181.176,-1778.822),
    (181.163,-1779.651),(181.075,-1780.969),(181.062,-1781.75),(181.07,-1783.128),(181.03,-1784.796),
    (181.059,-1787.32),(181.055,-1789.793),(181.167,-1794.092),(183.841,-1794.16),(183.961,-1800.931),
    (184.824,-1801.739),(185.699,-1802.369),(186.598,-1802.903),(187.262,-1803.242),(188.226,-1803.644),
    (189,-1803.873),(189.965,-1804.033),(191.389,-1804.164),(192.436,-1804.195),(193.59,-1804.024),
    (195.235,-1803.675),(196.271,-1803.277),(199.841,-1801.002),(199.753,-1798.936),(202.076,-1798.946),
    (202.038,-1807.775),(203.568,-1807.781),(203.561,-1809.503),(202.088,-1809.496),(202.06,-1816.138),
    (262.542,-1816.397)]


class School:
    def __init__(self,s):
        self.s=s
        self.fins,self.structure,self.cover,self.panels = (Form() for _ in range(4))
        self.light=s.basic('Alabaster metal',(.589,.58,.539),.427,.211)
        self.zinc=s.basic('Dove grey',(.243,.248,.261),.477,.316)
        self.char=s.basic('Graphite metal',(.127,.136,.157),.437,.359)
        self.amber=s.basic('Yellow accent',(.721,.593,.015),.414,.174)
        self.fir=s.basic('Glued timber',(.439,.238,.096),.729)
        self.frosted=s.basic('Tinted canopy',(.233,.449,.514),.217,.179)
        self.hot=s.basic('Warm screen',(.513,.142,.042),.586)
        self.steel=s.basic('Dark frame',(.057,.069,.079),.338,.607)
        self.s.stats.update(arc_panels=0,portal_frames=0)

    def band(self,w,base,n,low=False):
        s=self.s
        step=w.length/n
        for i in range(n):
            a,b=step*i,step*(i+1)
            s.window(w,a+.038,b-.038,base+.797,base+3.507,1,
                     (base+1.662,base+2.37,base+2.918),.086,s.rail,False)
            if not low:
                s.window(w,a+.039,b-.039,base+5.244,base+7.977,1,
                         (base+5.983,base+6.738,base+7.382),.091,s.rail,False)
            w.box(self.panels,.031,a,base+4.508,.092,.036,8.911,self.zinc)
        for z in (.659,3.594,5.129,8.052):
            w.box(self.panels,.051,w.length/2,base+z,.203,w.length,.073,s.pearl)

    def arc(self,w,i,high,opaque=False):
        s=self.s
        h=95.424 if high else 95.042
        for z in (85.679,89.935):
            if not opaque:
                s.window(w,.013,w.length-.013,z+.748,z+3.758,1,(z+2.646,),.094,s.pearl,False)
            w.box(self.panels,.045,w.length*.5,z+.271,.124,w.length+.017,.782,self.zinc)
        w.box(self.fins,.12,.032,90.27,.132,.077,8.991,s.al)
        w.box(self.cover,.617,w.length*.5,h,1.581,w.length*1.217,.245,s.al)
        w.box(self.cover,.718,w.length*.5,h-.143,1.374,w.length*1.197,.079,s.dark)
        if i%2==0:
            w.box(self.structure,.711,w.length*.5,h-.209,1.416,.143,.187,self.fir)
        s.stats['arc_panels']+=1

    def west(self):
        s=self.s
        shell=s.volume(WEST,84.32,91.483,s.tread)
        # The southern classroom plinth steps down one storey along the
        # service lane. A long strip of glazing spans its high setback.
        top_pts=WEST[1:75]
        upper=s.volume(top_pts,91.454,94.871,self.light,False)
        for j,w in enumerate(shell):
            if j in (5,9,22):
                self.band(w,85.733,9)
                w.box(self.panels,.072,w.length*.5,94.282,.168,w.length,1.038,self.light)
            elif j in (6,7,8,23,24,25):
                w.box(self.panels,.04,w.length/2,90.132,.094,w.length,8.837,self.light)
                for z in (87.209,89.935,92.613):
                    w.box(self.panels,.089,w.length/2,z,.014,w.length,.017,self.zinc)
            elif 11<=j<=20 or 27<=j<=56 or 59<=j<=71:
                self.arc(w,j,j<=20,j in (11,12,19,20,58,59,60,70,71))
            elif j==79:
                for i in range(13):
                    u=3.066+i*4.469
                    s.window(w,u-.881,u+.891,87.111,89.535,1,(88.437,),.09,self.steel)
                for z in (85.672,86.403,89.961,90.801):
                    w.box(self.fins,.051,w.length*.5,z,.173,w.length,.058,s.al)
                for j in range(28):
                    w.box(self.panels,.018,w.length*(j+.5)/28,88.339,.041,.022,6.151,self.zinc)
        w=upper[-1]
        s.window(w,.106,w.length-.153,91.548,94.109,32,(92.461,93.282),.113,s.rail)
        for z in (91.747,92.332,92.906,93.477):
            w.box(self.fins,.314,w.length/2,z,.547,w.length,.087,self.char)
        w=shell[58]
        pin=(183.41,-1798.403)
        z=s.ground(*pin)+.061
        s.door(w,pin,z,1)
        s.window(w,.243,3.492,z+.158,z+3.517,3,(z+2.305,),.118,s.al)
        s.window(w,.11,w.length-.11,90.127,94.488,4,(91.68,92.82),.116,s.al)
        w.box(self.cover,2.224,w.length/2,z+3.562,4.604,w.length+.556,.234,s.al)
        for i in range(12):
            w.box(self.cover,2.19,.295+i*.55,z+3.401,4.414,.486,.067,self.fir)
        # Exterior address wall along the arc, facing the public footway.
        q=Run((176.961,-1777.596),(176.994,-1789.523))
        g=s.ground(*q.p(0,6.1,0).xy)
        q.box(self.structure,0,5.971,g+.394,.383,11.916,.973,s.tread)
        s.solid('Address wall',q.p(0,5.971,g+.394),(.389,11.917,.987),q.r)
        for u in (.173,11.746):
            q.box(self.structure,0,u,g+.947,.623,.771,2.171,s.stone)
            s.solid('Address pier',q.p(0,u,g+.947),(.627,.779,2.171),q.r)
        for i in range(4):
            q.box(self.fins,0,5.97,g+1.033+i*.156,.052,11.409,.041,s.rail)
        s.sign(q,6.032,g+.478,.211,9.885,'UNIVERSITY HILL SECONDARY SCHOOL',s.dark)
        s.eye('HillSchool',164.215,-1790.491,(183.288,-1784.069,89.291),20.9)

    def east(self):
        s=self.s
        walls=s.volume(EAST,84.323,94.661,self.light)
        for i,w in enumerate(walls):
            length=w.length
            w.box(self.cover,.068,length/2,94.721,.26,length+.137,.144,s.al)
            if i in (6,10,14,15):
                s.window(w,.167,length-.182,85.966,88.672,max(4,round(length/1.779)),(88.133,),.106,s.pearl)
                s.window(w,.134,length-.137,93.401,94.572,max(3,round(length/1.886)),(),.105,s.al)
                w.box(self.cover,.843,length*.5,94.82,1.946,length+.592,.215,s.al)
                for k in range(round(length/1.678)):
                    w.box(self.cover,.791,.65+1.674*k,94.651,1.538,.131,.252,self.fir)
            if i in (21,25,29,33,18,20):
                w.box(self.panels,.039,length*.5,90.175,.096,length,8.997,self.char)
                for z in (86.412,90.723):
                    s.window(w,.306,length-.321,z+.112,z+2.441,max(3,round(length/1.841)),
                             (z+1.729,),.157,s.pearl)
                    w.box(self.cover,.312,length*.5,z+2.564,.711,length-.174,.103,s.pearl)
            elif i in (23,31):
                a,b=length*.32,length-.148
                s.window(w,a,b,86.123,94.531,5,(88.448,89.393,90.943,92.669),.161,s.pearl)
                w.box(self.panels,.194,(a+b)/2,90.233,.121,b-a,1.444,self.zinc)
                for j in range(7):
                    w.box(self.fins,.017,a/2,86.699+j*1.174,.052,a,.029,self.zinc)
                # Shallow folded roof at the end of a projecting bay.
                for start,end,z0,z1 in ((-.727,a,95.006,94.624),(a,length+.843,94.624,95.721)):
                    s.beam(w.p(.637,start,z0),w.p(.637,end,z1),2.133,.205,s.al,self.cover)
                    w.panel(self.fins,max(.001,start),min(length,end),94.597,z0,z1,.093,self.char)
            elif i in (2,4,8):
                s.window(w,.213,length-.221,86.2,94.097,max(2,round(length/1.778)),(88.519,90.0,92.938),.107,s.al)
        q=walls[13]
        z=s.ground(*q.p(.06,q.length/2,0).xy)+.173
        q.box(self.structure,.132,q.length/2,z+1.921,.312,q.length,4.096,self.amber)
        s.window(q,.314,q.length-.283,z+.112,z+3.588,6,(z+2.395,),.291,s.al)
        s.door(q,tuple(q.p(0,q.length*.5,0).xy),z,2,.389)
        q.box(self.cover,2.149,q.length/2,z+3.771,4.582,q.length+.681,.116,self.frosted)
        for u in (.124,q.length*.5,q.length-.127):
            if u!=q.length*.5:
                for dx in (-.122,.122):
                    q.box(self.structure,3.95,u+dx,z+1.762,.263,.121,3.783,self.fir)
                s.solid('Porch post',q.p(3.95,u,z+1.762),(.284,.412,3.798),q.r)
            q.box(self.structure,2.22,u,z+3.529,4.541,.194,.331,self.fir)
            s.stats['portal_frames']+=1
        for j in range(8):
            q.box(self.cover,2.186,j*q.length/7,z+3.801,4.532,.053,.087,s.al)
        s.eye('HillCourtyard',300.796,-1753.852,(291.562,-1765.228,90.22),20.63)

    def roofscape(self):
        s=self.s
        p=Plan((190,-1800),(260,-1800))
        walls=p.rectangle(s,16.217,58.736,5.629,15.296,94.738,99.289,self.char,False)
        for i,w in enumerate(walls):
            w.box(self.panels,.028,w.length/2,96.517,.139,w.length,1.752,self.hot)
            for j in range(round(w.length/.708)):
                w.box(self.panels,.141,j*.708,97.012,.104,.048,4.452,self.steel)
            w.box(self.cover,.048,w.length/2,99.278,.208,w.length+.102,.104,s.al)
        for x,y,a,b in ((24.571,8.251,5.386,2.654),(49.027,11.815,4.791,3.137),
                        (106.277,12.376,5.332,5.517),(127.146,7.462,3.828,7.442)):
            h=98.384 if x>90 else 99.183
            p.box(self.structure,x,y,(h+94.59)/2,a,b,h-94.59,s.stone)
            p.box(self.cover,x,y,h,a+.314,b+.214,.153,s.al)
        # Rounded translucent lantern visible above the original block.
        for i in range(14):
            def panel_point(j,y):
                t=pi*j/14
                return p.p(43.619+6.19*cos(t),y,95.014+2.256*sin(t))
            points=[panel_point(j,y) for j,y in ((i,17.686),(i,25.251),(i+1,25.251),(i+1,17.686))]
            self.cover.add(points,[(0,1,2,3)],self.frosted)
            s.beam(points[0],points[1],.098,.096,s.al,self.cover)
            for j in range(4):
                y=17.681+j*2.523
                s.beam(panel_point(i,y),panel_point(i+1,y),.112,.135,s.pearl,self.cover)
        for x in (266.389,287.861,325.116):
            for j in range(4):
                self.cover.box((x+j*1.368,-1792.048,94.967),(1.216,2.426,.376),self.char)

    def finish(self):
        self.s.put(self.fins,'Shades and trim')
        self.s.put(self.structure,'Porch frames and roof plant')
        self.s.put(self.cover,'Projecting roofs and atrium')
        self.s.put(self.panels,'Cladding and raised screens')


def build(scene):
    s=Site(scene,'UHIL','VBL10242',335,'Wesbrook · University Hill Secondary',MODULE,
           'UBC VBST10294 and VBST10632. GHMA exterior drawings and Thinkspace photographs')
    s.stats.update(roof_peak_m=99.33,west_deck_m=94.871,south_roof_m=91.483)
    c=School(s)
    c.west()
    c.east()
    c.roofscape()
    c.finish()
    return s.finish()


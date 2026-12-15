"""Green College A North and A South residences and the common kitchen."""
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Run, Site, scan_table
from RecreationStudies_Residence import Houses

MODULE = 'GreenCollegeMall'
VIEWS = ('GreenNorth','GreenSouth')
SCANS = scan_table('GRN1')


def north(c):
    s = c.s
    a = Plan((56.685,451.048),(70.298,439.738))
    b = Plan((70.370,439.117),(78.104,422.106))
    level = 71.882
    c.row(a,.008,17.731,9.065,level,80.231,4)
    c.row(b,-.257,17.568,9.046,level,80.28,5,(81.802,425.016))
    a.rectangle(s,14.181,19.613,8.914,9.879,67.166,74.514,c.rough)
    c.hip(a,13.915,19.855,6.151,10.235,74.457,76.883)
    b.rectangle(s,15.438,17.663,8.873,10.101,68.734,74.179,c.rough)
    c.hip(b,15.359,18.021,8.075,10.372,74.138,75.577)
    # Exposed stair under the gabled timber pavilion at the lawn end.
    tower = Plan((50.194,450.373),(55.023,449.557))
    c.gable(tower,-.38,5.592,-.36,6.317,74.393,77.029,c.sand)
    for x in (.16,4.782):
        for y in (.154,5.71):
            z = s.ground(*tower.xy(x,y))
            tower.box(c.post,x,y,(z+74.389)/2,.268,.288,74.442-z,c.fir[3])
            tower.box(s.site,x,y,z+.424,.544,.54,1.134,s.stone)
            s.solid('Pavilion post',tower.p(x,y,z+1.952),(.382,.394,4.369),tower.w.r)
    tower.box(c.deck,2.557,4.652,level-.145,5.146,2.307,.297,c.fir[1])
    s.solid('Stair platform',tower.p(2.557,4.652,level-.137),(2.307,5.146,.274),tower.w.r)
    g = s.ground(*tower.xy(1.249,3.477))+.057
    mid = (g+level)/2
    s.strip(tower.p(1.249,3.477,g),tower.p(1.249,.914,mid),1.876,11,rails=(1,))
    s.strip(tower.p(3.287,.914,mid),tower.p(3.287,3.477,level),1.876,11,rails=(-1,))
    tower.box(c.deck,2.277,.454,mid-.134,4.051,1.091,.273,c.fir[2])
    s.solid('Half landing',tower.p(2.277,.454,mid-.128),(1.091,4.051,.262),tower.w.r)
    c.balustrade(tower.w,0,.161,4.69,mid)
    c.balustrade(tower.edge((5.074,5.716),(.045,5.716)),0,.095,4.89,level)
    s.strip(tower.p(5.023,4.512,level),a.p(.072,.792,level),1.356,rails=(-1,1))


def kitchen(c):
    s = c.s
    f = Plan((62.187,419.153),(63.482,419.76))
    # The 20.947 m reference height falls into foliage. Match the
    # photographed tall gable and the adjacent residential gallery.
    walls = f.rectangle(s,.188,10.242,-1.513,4.496,68.808,74.273,c.sand)
    annex = f.rectangle(s,6.957,13.59,-3.776,-.317,68.839,73.624,c.rough)
    c.gable(f,-.153,10.534,-1.821,4.819,74.223,77.423,c.sand)
    c.gable(f,6.578,13.846,-4.089,.127,73.586,75.583,c.rough)
    w = walls[3]
    s.door(w,(61.596,420.86),s.ground(61.596,420.86)+.034,1)
    s.door(annex[1],(75.798,423.445),s.ground(75.798,423.445)+.045,1)
    for x in (1.093,4.965):
        c.window(w,x,70.935,1.514,2.884,2,True,c.green)
    c.window(w,w.length/2,72.832,2.487,1.173,3,False,c.green)
    c.peaked(w,w.length/2,74.018,2.487,1.376,3)
    c.window(walls[2],5.011,70.952,8.629,2.868,10,True,c.green)
    for w in (walls[2],annex[0]):
        c.downpipe(w,.137,69.911,73.553)
    # Cross the small inter-building gap at gallery elevation.
    s.strip((75.313,423.517,71.882),(80.732,424.123,71.882),1.431,rails=(-1,1))


def south(c):
    s = c.s
    a = Plan((100.865,400.598),(63.788,408.188))
    b = Plan((86.619,426.071),(96.627,402.201))
    c.row(a,-.006,39.132,9.353,74.518,82.68,10,(61.478,403.316))
    c.row(b,-.021,25.875,9.532,74.192,82.43,7)
    for x in (2.621,20.711):
        w = a.rectangle(s,x-2.326,x+2.326,9.157,10.314,70.807,77.351,c.sand)
        c.window(w[2],2.31,72.706,2.718,1.854,3,True,c.green)
        c.window(w[2],2.31,75.094,2.135,1.721,3,True,c.green)
        c.hip(a,x-2.682,x+2.682,7.239,10.682,77.314,79.111)
        a.box(c.tall,x,7.489,80.782,1.129,.971,3.127,c.rough)
        for dx in (-.252,.252):
            s.line(a.p(x+dx,7.489,82.232),a.p(x+dx,7.489,82.664),.142,c.zinc)
    a.rectangle(s,-2.638,.163,.957,7.302,70.784,77.339,c.rough)
    c.hip(a,-2.933,3.114,.634,7.631,77.305,80.175)
    b.rectangle(s,20.912,26.153,9.183,10.62,70.837,76.851,c.sand)
    c.hip(b,20.596,26.439,7.152,10.941,76.818,79.211)
    s.strip(a.p(1.731,.873,74.518),b.p(25.811,.867,74.192),1.639,rails=(-1,1))


def build(scene):
    s = Site(scene,'GRN1','VBL10194',235,'Green College · North and south residences',MODULE,
             'VBL10194 VBL10434 VBL10415. UBC Green College exterior archive and residential grounds')
    s.stats.update(roof_peak_m=80.28,kitchen_uid='VBL10434',south_uid='VBL10415',
                   kitchen_roof_m=77.423,reported_kitchen_m=90.345,south_roofs_m=[82.68,82.43])
    c = Houses(s)
    north(c)
    kitchen(c)
    south(c)
    c.finish()
    s.eye('GreenNorth',52.887,437.778,(66.439,445.194,72.423),22.3)
    s.eye('GreenSouth',80.612,413.663,(82.423,402.195,75.387),19.8)
    return s.finish()

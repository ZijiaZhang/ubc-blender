"""Dialogue Centre threshold and Ladner Clock Tower base. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "GardenThreshold"
VIEWS = ("DialogueApproach","ClockApproach",)
UIDS = ("VBL10109","VBL10376",)
TAG = "GRDTH | "
SCANS = surfaces(TAG,1.012)


def build(scene):
    m=assembly(scene,TAG,MODULE,"484 | Library Garden · two thresholds",
               "IRSC and CLCK existing frames, address 1985, Bush Bohlman design photos and UBC July 2019.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    gilt=m.paint("Satin brass",(.523,.368,.176),.381,.624)
    ox=m.paint("Oxide",(.183,.152,.107),.653,.259)
    steelgrey=m.paint("Satin steel",(.27,.281,.28),.369,.59)
    sage=m.paint("Green insert",(.073,.281,.136),.487,.107)
    # Apply the published entrance photograph to the recessed door frame,
    # keeping the already modelled roof cantilever, timber and offset pulls.
    for x,y,a,h,w in ((-13.45,-29.578,pi*.5,84.5,2.108),
                      (-33.473,-27.47,pi,80.6,2.673),
                      (-36.47,-36.003,-pi*.5,84.5,3.166),
                      (-35.875,-39.17,0.,84.5,1.19)):
        b=face(x,y,a)
        b(trim,0.,.148,h+2.321,w+.137,.098,.103,m.iron)
        b(trim,0.,.143,h+.124,w-.088,.066,.099,steelgrey)
        for u in (-w*.5+.103,w*.5-.103):
            b(trim,u,.168,h+2.226,.166,.116,.129,m.black)
            for z in (.31,1.98):
                trim.stem(b.point(u,.178,h+z),b.point(u,.178,h+z+.106),.019,.019,steelgrey,7)
        for j in range(5):
            b(trim,0.,.145+.046*j,h+.031,w+.124,.022,.021,steel)
        for j in range(7):
            b(trim,(j-3)*w*.136,.149,h+1.097,.056,.019,.051,m.panel)
    b=face(-13.45,-29.578,pi/2)
    b(trim,.053,.167,86.89,.812,.083,.213,m.black)
    lettering(trim,b,.054,.223,86.897,"1985",.142,m.white)
    # Free-standing accessible door control, on the left of the paired
    # leaves. Independent floor height for the sloping exterior approach.
    x,y=-11.317,-30.669
    z=g(x,y)
    block(core,x-.074,x+.079,y-.081,y+.083,z-.123,z+1.043,m.iron)
    block(trim,x-.108,x+.111,y-.114,y+.117,z-.011,z+.054,steel)
    block(trim,x-.074,x+.081,y-.085,y+.086,z+1.042,z+1.068,m.black)
    for side in (-1.,1.):
        trim.stem((x+.073*side,y,z+.824),(x+.099*side,y,z+.824),.059,.059,steelgrey,12)
        trim.stem((x+.099*side,y,z+.824),(x+.109*side,y,z+.824),.042,.042,m.white,12)
    # Edge-mounted step lighting on the seven short garden-side flights.
    # Existing Real_IRSC supplies all 28 risers and their broad landings.
    for flight in range(7):
        for i in range(4):
            t=flight*4+i
            x=-31.+2.1*flight+.302*i
            h=80.6+(t+1)*3.9/28
            block(trim,x-.024,x+.011,-27.332,-25.039,h-.011,h+.005,edge)
        x=-31.+2.1*flight+1.213
        h=80.6+(flight+1)*4*3.9/28
        block(trim,x-.109,x+.111,-27.383,-27.319,h+.115,h+.227,m.black)
        block(trim,x-.074,x+.074,-27.321,-27.301,h+.143,h+.197,m.white)
    # Thin end caps on the low concrete return, tucked behind the west
    # door. The inclined glulam legs stay visible on both corners.
    for y in (-37.924,-33.531):
        x0,x1=-38.979,-36.882
        block(trim,x0,x1,y-.063,y+.064,84.493,84.548,edge)
        for x in (x0+.197,x1-.223):
            trim.stem((x,y,84.523),(x,y,85.458),.022,.022,steelgrey,8)
        trim.stem((x0+.097,y,85.45),(x1-.099,y,85.45),.027,.027,steelgrey,9)

    # Thin plaque on the south-facing concrete blade. Do not invent a
    # memorial inscription. Keep the clock, hands and colour slots intact.
    h=86.7231
    b=face(0.,-2.021,0.)
    b(trim,.806,.019,h+1.598,.442,.042,1.071,ox)
    b(trim,.806,.047,h+1.598,.416,.022,1.044,gilt)
    for s in (-1.,1.):
        for t in (-1.,1.):
            trim.stem(b.point(.806+s*.171,.049,h+1.598+t*.485),
                      b.point(.806+s*.171,.073,h+1.598+t*.485),.014,.014,ox,7)
    for i in range(4):
        a=i*pi*.5
        b=face(2.021*sin(a),-2.021*cos(a),a)
        for s in (-1.,1.):
            b(trim,1.612*s,.009,h+1.453,.032,.021,2.481,steelgrey)
            for k in range(5):
                b(trim,1.573*s,.016,h+.286+.586*k,.063,.029,.031,steel)
        for j in range(6):
            b(trim,(j-2.5)*.674,.104,h+.071,.017,.213,.044,edge)
    b=face(2.063,0.,pi*.5)
    b(trim,0.,.022,h+2.467,1.202,.142,.067,steelgrey)
    b(trim,.445,.025,h+1.269,.118,.11,.229,m.iron)
    trim.stem(b.point(.445,.079,h+1.287),b.point(.445,.107,h+1.287),.037,.037,gilt,9)
    for j in range(4):
        b(trim,0.,.082+.03*j,h+.113,1.139,.016,.019,steel)
    # Three perforated containers east of the approach. Keep the trace
    # of the old stair and the direct sightline from TowerTurn clear.
    for j,key in enumerate((sage,steelgrey,m.iron)):
        x,y=6.841+.709*j,-2.767
        z=g(x,y)
        b=face(x,y,0.)
        b(core,0.,0.,z+.524,.651,.583,.997,steelgrey)
        b(trim,0.,0.,z+.092,.681,.614,.099,m.black)
        b(trim,0.,0.,z+1.041,.691,.629,.084,steel)
        b(trim,0.,.313,z+.861,.616,.057,.303,key)
        b(trim,0.,.343,z+.861,.397,.048,.121,m.black)
        for i in range(8):
            for k in range(9):
                u=(i-3.5)*.067
                h0=z+.213+k*.052
                trim.stem(b.point(u,.288,h0),b.point(u,.303,h0),.014,.014,m.iron,6)
    return m.publish(((VIEWS[0],-3.202,-29.179,(-13.501,-29.581,86.384),22.161),
                      (VIEWS[1],8.981,-10.247,(1.089,-1.817,89.057),20.759)))

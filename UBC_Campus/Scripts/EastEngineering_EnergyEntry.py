"""The northeast reveal at 6130 Agronomy Road.

Leave the earlier screen, glazed doors, outer mullions, plaza surfaces,
and the survey endpoint intact. The completed entrance photograph, CWC
figure 3.7, governs the added hardware and returns.
"""
from math import cos, pi, sin, tau

from mathutils import Vector

from EastEngineering_Facades import Exterior, Face


MODULE = 'EnergyEntry'
VIEWS = ('EnergyApproach',)
UID = 'VBL10339'
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'CECN | Pale board': (CAST,[1.656,1.611,1.514]),
    'CECN | Shadow': (CAST,[.806,.795,.752]),
    'CECN | Fine aggregate': (CAST,[1.143,1.114,1.059]),
}


def build(scene):
    e = Exterior(scene,'Campus Energy Centre entrance return',MODULE,UID,'CECN',
                 'VBL10339, routes 6291-92, CWC Figs. 3.2 and 3.7, P+A L1.0, 2018 Canadian Green Building Awards',SCANS)
    board,shadow,aggregate = e.scans
    black = e.paint('Charcoal mullion caps',(.031,.034,.043),.327,.379)
    ivory = e.paint('Powder coated doors',(.724,.732,.712),.34,.342)
    grey = e.paint('Brushed steel',(.459,.473,.499),.396,.536)
    rust = e.paint('Iron drain castings',(.216,.119,.073),.57,.325)
    brass = e.paint('Warm threshold',(.463,.301,.147),.382,.477)
    returnwall = e.form('Glass corner and perimeter seals')
    shade = e.form('Zinc underfold and soffit trim')
    metal = e.form('Vestibule hardware')
    paving = e.form('Recessed drain covers')
    rails = e.form('Rounded cycle stands',True)
    profiles = e.form('Stainless feet and fasteners')
    f = Face(260.481,-834.811,pi)
    z = e.ground(260.481,-834.811)+.019
    e.stats['lobby_centre_m'] = [260.481,-834.811,round(z,4)]
    e.stats['shared_gis_anchor_m'] = [245.6733,-831.3105]
    # The north glazing ends at x266.608 and turns through ninety
    # degrees. A 0.32 m dark-framed light bridges the side to the
    # previous east curtain, which ends near y -835.03.
    corner = Face(266.817,-834.722,pi/2)
    e.window(corner,-.343,.0,z+.086,99.964,1,2,.062,black,True)
    e.window(f,-6.421,-6.156,z+.086,99.964,1,2,.077,black,True)
    high = 99.986
    depth = high-z
    for a,b,n in ((-6.127,-1.142,4),(1.134,6.57,5)):
        # Retain the previous aluminium pressure plates behind much
        # thinner, dark face caps. A continuous sill projects below.
        for i in range(n+1):
            u = a+(b-a)*i/n
            f.put(returnwall,u,.189,z+depth*.5,.035,.021,depth-.013,black)
            for k in range(6):
                h = z+.302+k*.587
                metal.stem(f.point(u,.198,h),f.point(u,.207,h),.007,.007,grey,6)
        f.put(returnwall,(a+b)/2,.194,(z+.094+99.977)/2,b-a,.017,.042,black)
        f.put(returnwall,(a+b)/2,.211,z+.081,b-a+.034,.132,.146,ivory)
        f.put(returnwall,(a+b)/2,.278,z+.126,b-a+.032,.012,.015,grey)
    # Corner at the west end of the recess. This is a side light in
    # a shallow jamb, separated from the racks by the original wall.
    west = Face(253.583,-834.874,pi/2)
    for u in (.06,1.385,2.71):
        west.put(returnwall,u,.168,98.247,.039,.031,3.485,black)
    west.put(returnwall,1.385,.176,98.247,2.65,.028,.039,black)
    west.put(returnwall,1.385,.192,96.482,2.651,.142,.127,ivory)
    # The pale cast return terminates at the shelter corner in the
    # north photograph. Form seams stop at the edge of the glazing.
    side = Face(253.511,-832.011,pi)
    for i in range(23):
        h = 96.428+i*.151
        side.put(returnwall,.796,.031,h,1.557,.091,.144,board)
        side.put(returnwall,.511+.497*(i%2),.078,h,.008,.011,.144,shadow)
    side.put(returnwall,.033,.087,98.124,.063,.132,3.778,grey)
    # Metal returns below the outer perforated shroud. The soffit
    # remains behind the suspended trim and existing recessed lamps.
    x0,x1,y = 253.632,268.038,-831.187
    W = x1-x0
    for i in range(12):
        x = x0+(i+.5)*W/12
        shade.box((x,y-.061,100.047),(W/12-.009,.169,.112),black)
        shade.box((x,y-.157,99.999),(W/12-.009,.186,.029),ivory)
        shade.box((x-W/24,y-1.863,100.012),(.012,3.532,.014),grey)
    for d in (.664,2.068,3.278):
        shade.box(((x0+x1)*.5,y-d,100.009),(W-.202,.014,.015),grey)
    for i in range(4):
        y = -831.625-i*.934
        shade.box((267.907,y,100.047),(.174,.921,.112),black)
        shade.box((267.796,y,99.999),(.159,.921,.029),ivory)
    for i in range(5):
        u = -5.314+i*2.78
        for side_sign in (-1,1):
            f.put(shade,u+.107*side_sign,2.391,99.998,.027,.247,.043,grey)
            f.put(shade,u,2.391+.115*side_sign,99.998,.237,.019,.043,grey)
    # The horizontal light in the lobby glass is represented on the
    # outer head, with an aluminium channel and a recessed opal strip.
    for a,b in ((-6.43,-1.198),(1.181,6.681)):
        f.put(shade,(a+b)/2,.187,99.756,b-a,.093,.061,grey)
        f.put(shade,(a+b)/2,.239,99.741,b-a-.052,.013,.026,e.opal)
    for sign in (-1,1):
        u = sign*1.056
        f.put(metal,u,.22,z+1.252,.098,.118,2.497,ivory)
        f.put(metal,sign*.497,.214,z+.137,.918,.051,.186,ivory)
        f.put(metal,sign*.054,.184,z+1.197,.042,.056,2.311,ivory)
        f.put(metal,sign*.817,.189,z+2.252,.218,.113,.092,grey)
        # Existing straight vertical pulls acquire rounded end fittings.
        u = sign*.133
        for h in (z+.816,z+1.319):
            metal.stem(f.point(u,.232,h),f.point(u,.258,h),.043,.043,ivory,10)
            metal.stem(f.point(u,.281,h),f.point(u,.316,h),.025,.025,grey,9)
    f.put(metal,0.,.258,z+2.424,2.21,.104,.121,ivory)
    f.put(metal,0.,.294,z+.049,2.116,.413,.064,brass)
    for j in range(6):
        f.put(metal,0.,.198+.048*j,z+.083,2.078,.012,.011,grey)
    for h in (z+2.538,z+2.924):
        f.put(metal,0.,.259,h,1.973,.054,.028,ivory)
    # Concrete and round covers in front of the threshold. Independent
    # height samples retain the slight crossfall of the sidewalk.
    for x,y,r in ((261.916,-833.43,.229),(259.957,-830.618,.281)):
        h = e.ground(x,y)
        for rad,d,mat in ((1.09,.031,aggregate),(1.,.039,rust),(.883,.044,shadow)):
            paving.stem((x,y,h-.023),(x,y,h+d),rad*r,rad*r,mat,24)
        for k in range(-5,6):
            v = k*.144*r
            width = 2*((r*.848)**2-v*v)**.5
            paving.box((x,y+v,h+.052),(width,.012,.014),rust)
        for k in range(6):
            a = k*pi/3
            u,v = x+cos(a)*r*.944,y+sin(a)*r*.944
            paving.stem((u,v,h+.038),(u,v,h+.047),.012,.012,grey,6)
    # Across the alcove, the front rail of each earlier rack is
    # extended back into the rounded end visible in figure 3.7.
    for i in range(5):
        x,y = 254.4085+i*.683,-833.402
        h = e.ground(x,y)
        def q(t):
            return Vector((x,y-.334+.334*cos(t),h+.627+.316*sin(t)))
        for j in range(12):
            rails.stem(q(pi*j/12),q(pi*(j+1)/12),.027,.027,e.alloy,8)
        rails.stem(q(pi),(x,y-.668,h-.035),.027,.027,e.alloy,8)
        profiles.stem((x,y,h+.609),(x,y,h+.68),.038,.038,grey,9)
        for a,b in ((x-.2455,y),(x+.2455,y),(x,y-.668)):
            t = e.ground(a,b)
            profiles.stem((a,b,t-.02),(a,b,t+.043),.077,.076,e.zinc,10)
            for sign in (-1,1):
                profiles.stem((a+sign*.051,b,t+.038),(a+sign*.051,b,t+.066),.012,.012,grey,6)
    # The two existing sign stanchions end in broad silver disks.
    mark = Face(258.627,-830.807,pi)
    h = e.ground(258.627,-830.807)
    for sign in (-1,1):
        u = sign*.931
        mark.put(profiles,u,0.,h+.741,.106,.099,1.409,grey)
        for z0,r0,r1 in ((.027,.177,.177),(.058,.176,.114),(.092,.083,.077)):
            profiles.stem(mark.point(u,0.,h+z0-.033),mark.point(u,0.,h+z0),r0,r1,grey,14)
    mark.put(profiles,0.,.052,h+.934,1.789,.017,.012,ivory)
    return e.finish(((VIEWS[0],265.437,-829.394,(260.125,-834.384,98.277),21.473),))

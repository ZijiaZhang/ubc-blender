"""Student Recreation Centre arcade, entrance lights and stepped walk."""
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Run, scan_table
from RecreationStudies_Lamps import Lamps


MODULE='SrcArrivalMall'
VIEWS=('SrcCourt','SrcTerrace')
SCANS=scan_table('SRC gallery')


def arcade(s,light):
    # The deeply projecting top beam has dark irregular runoff and partly
    # exposed board lines along the shaded return.
    l,r=325.33,380.291
    coats=[s.basic('Runoff '+str(i),(.116*t,.117*t,.113*t),.867) for i,t in
           enumerate((.593,.776,.91,1.188))]
    for i in range(12):
        a,b=l+(r-l)*i/12,l+(r-l)*(i+1)/12
        x=(a+b)/2
        top=95.591
        s.trim.box((x,-48.088,top+.004),(b-a-.007,.103,.041),s.rail)
        for j in range(10):
            u=a+.192+j*(b-a-.356)/10
            s.trim.box((u,-49.883,95.784),(.015,1.973,.042),s.stain)
        for j in range(13):
            u=s.rng.uniform(a+.057,b-.057)
            w=s.rng.uniform(.024,.117)
            h=s.rng.uniform(.094,.487)
            s.trim.add([(u,-48.074,96.139),(u-w*.117,-48.074,96.139-h),
                        (u-w,-48.074,96.139)],[(0,1,2)],s.rng.choice(coats))
        for z in (88.876,91.713,94.483):
            for k in (-1,1):
                s.line((a+k*.123,-48.357,z),(a+k*.123,-48.338,z),.022,s.stain)
        light.disc(x,-49.841,95.726,.138)
    # Gallery edge. There is a break at the upper walk to the east.
    for i in range(8):
        x=335.421+i*2.687
        s.trim.box((x+1.338,-48.437,90.679),(2.667,.121,.244),s.stone)
        s.trim.box((x+1.338,-48.375,90.822),(2.667,.073,.042),s.rail)
        s.trim.box((x+1.338,-48.548,90.522),(2.678,.181,.064),s.dark)
    for i in range(15):
        x=335.32+(357.222-335.32)*i/14
        s.trim.box((x,-48.447,90.961),(.151,.144,.063),s.rail)
        for t in (-.049,.049):
            s.trim.stem((x+t,-48.447,90.989),(x+t,-48.447,91.008),.013,.013,s.dark,6)
    for x in (350.647,355.403,358.772,373.887):
        y=-52.778 if x>370 else -50.992
        for t in (-1,1):
            light.disc(x+t*.716,y+.864,93.199,.074)
            s.beam((x+t*1.277,y+.129,94.004),(x+t*1.277,y+1.264,93.347),.033,.032,s.al)
    # Regular brackets are mounted against the existing stair, without
    # changing its collision incline.
    for i in range(26):
        x=326.686+(335.32-326.686)*(i+.5)/26
        z=86.588+(90.944-86.588)*(i+1)/26
        for q in (-1,1):
            y=-49.824+q*.977
            s.trim.box((x,y,z-.101),(.339,.127,.216),s.stain)
            if i%4==0:
                s.trim.box((x,y,z+.033),(.154,.171,.059),s.rail)
                light.box(Run((x+.18,y),(x-.18,y)),.086,.18,z-.095,.173)


def entrance(s,light):
    # The broad silver return and suspended sign retain their v020 lettering.
    for x in (320.769,326.481):
        s.trim.box((x,-51.609,89.841),(.128,6.372,.297),s.al)
        for y in (-48.507,-51.318,-54.599):
            s.trim.box((x,y,89.761),(.18,.172,.379),s.rail)
    for j in range(15):
        x=320.963+j*.378
        s.trim.box((x,-51.614,89.716),(.019,6.273,.036),s.rail)
    for x in (321.13,323.61,326.11):
        s.lights.box((x,-47.982,91.363),(.332,.222,.012),light.lens)
        s.stats['additional_lenses']+=1
    for y in (-49.162,-51.572,-53.781):
        s.lights.box((323.771,y,89.679),(1.708,.245,.017),light.lens)
        s.stats['additional_lenses']+=1
    for x in (321.786,325.273):
        s.trim.box((x,-51.367,86.708),(.401,.463,.361),s.stain)
        for k in range(8):
            s.trim.box((x,-51.367,87.029+.942*k),(.372,.417,.021),s.stain)
    # Rough paver joints and recessed lights on the two low wing walls.
    for side,x in ((-1,321.651),(1,325.786)):
        for i in range(8):
            y=-41.404-i*.738
            s.trim.box((x,y,86.841),(.324,.728,.041),s.tread)
            if i in (1,4,6):
                s.lights.box((x-side*.141,y,86.735),(.046,.204,.084),s.dark)
                s.lights.box((x-side*.163,y,86.722),(.027,.154,.043),light.lens)
                s.stats['additional_lenses']+=1
        for i in range(11):
            y=-41.125-i*1.193
            z=86.565-.027*(-y-40.67)/14.041
            s.trim.box((323.729+side*1.789,y,z+.007),(.186,1.182,.011),s.stain)
    for z,y in ((86.565,-40.806),(87.299,-38.289)):
        for i in range(39):
            for j in range(3):
                x=321.924+i*.095
                v=y+.067*j
                s.trim.stem((x,v,z+.003),(x,v,z+.009),.021,.016,s.rail,7)


def build(scene):
    s=Addition(scene,'SRC gallery','VBL10125',495,'Student Recreation · Arrival court',MODULE,
               'UBC Sport Facilities srcu-01 and UBC Studios 2026 north view. SrcMall arcade profile',
               (339.973,-48.817,89.617))
    light=Lamps(s)
    arcade(s,light)
    entrance(s,light)
    s.stats.update(arcade_bays=12,stud_rows=6)
    s.eye('SrcCourt',321.682,-36.173,(323.688,-51.459,89.441),25.335,z=87.304)
    s.eye('SrcTerrace',360.719,-49.957,(345.316,-49.561,92.861),20.696,z=90.946)
    return s.finish()


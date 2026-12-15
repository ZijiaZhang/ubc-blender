"""North service court, laboratory approaches and TEF3 public frontage."""
from math import ceil, pi

from EastEngineering_Facades import Exterior, Face, edge
from EastEngineering_Streetside import Streetside
from EastEngineering_CampusLink import _mesh
from EastEngineering_Dempster import Approach
from EastEngineering_Technology import P as TECH


MODULE = 'LabStreet'
VIEWS = ('ChemicalYard','TechnologyWalk')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'CEHX | Panel joints': (CAST,[.74,.751,.774]),
    'CEHX | Pale lab block': (CAST,[1.371,1.385,1.466]),
    'CEHX | Access flags': (CAST,[1.191,1.159,1.112]),
    'CEHX | Lower brick': (CAST,[.94,.421,.248]),
    'CEHX | Brick reveals': (CAST,[.823,.317,.169]),
}


def _roller(e,s,f,u,w,z,h):
    r = e.form('Ribbed lab shutters',True)
    f.put(r,u,.102,z+h*.5,w,.149,h,e.steel)
    n = ceil(h/.121)
    for j in range(n):
        f.put(e.frames,u,.191,z+(j+.5)*h/n,w-.056,.059,h/n-.008,s.pewter)
    for side in (-1.,1.):
        f.put(e.frames,u+side*(w/2+.016),.172,z+h*.5,.091,.233,h+.053,e.zinc)
    f.put(e.frames,u,.268,z+h+.064,w+.239,.476,.334,e.alloy)
    f.put(e.flash,u,.23,z+.032,w+.114,.069,.049,e.black)
    for j in (-1,0,1):
        f.put(s.metal,u+.304*j*w,.294,z+.132,.073,.071,.051,e.steel)


def _court(e,s):
    joint,block,walk,_,_ = e.scans
    # A011 places the garbage row on the west side of the loading lane.
    # Its south limit stays clear of the storage building at -678.3.
    gate = e.form('Screened recycling stand')
    f = Face(166.156,-676.406,pi)
    z = e.ground(163.242,-676.406)
    for u in (.019,1.953,3.851,5.744):
        f.put(gate,u,.035,z+1.441,.127,.129,3.056,e.zinc)
        f.put(gate,u,.054,z+2.969,.162,.169,.098,e.alloy)
    for i in range(3):
        u = i*1.904+.971
        face = Face(166.156-u+.879,-676.291,pi)
        _mesh(e,face,1.759,2.543,z+.172,.019,e.steel,.115,1.121)
        for t in (.14,1.181,2.736):
            f.put(gate,u,.126,z+t,1.86,.088,.067,e.zinc)
        for side in (-1,1):
            f.put(gate,u+.878*side,.129,z+1.436,.052,.091,2.626,s.pewter)
    e.box('Recycling screen',f.point(2.897,.133,z+1.361),(5.899,.179,2.878))
    # Low grey block returns with individual mortar lines.
    for x,d in ((160.375,-1),(166.247,1)):
        wall = Face(x,-677.204,d*pi/2)
        wall.put(e.body,0.,0.,z+1.368,1.674,.187,2.996,joint)
        for j in range(14):
            for k in range(5):
                a = max(-.837,-.837+(k-j%2*.5)*.419)
                b = min(.837,-.837+(k+1-j%2*.5)*.419)
                if b-a>.04:
                    wall.put(s.edges,(a+b)*.5,.103,z+.096+j*.2,b-a-.009,.052,.19,block)
        wall.put(e.flash,0.,0.,z+2.843,1.732,.277,.065,e.zinc)
    # Blue sloping-lid recycling containers. Dimensions derive from the
    # row on A011. Keep both existing north lab doors and the loading gap.
    for i in range(4):
        x,y = 167.414+i*1.754,-677.207
        h = e.ground(x,y)
        gate.box((x,y,h+.718),(1.531,1.364,1.232),s.blue)
        for side in (-1,1):
            gate.box((x+.684*side,y,h+.747),(.084,1.413,1.246),s.blue)
            gate.box((x+.69*side,y,h+.923),(.172,1.492,.121),e.zinc)
            for q in (-1,1):
                gate.stem((x+.614*side,y+.524*q,h+.013),(x+.614*side,y+.524*q,h+.174),
                          .076,.064,e.black,9)
        for j in range(2):
            u = x+(j-.5)*.776
            e.span(gate,(u,y-.741,h+1.663),(u,y+.722,h+1.378),.769,.117,s.blue)
            for k in range(4):
                a = u+(k-1.5)*.171
                e.span(gate,(a,y-.674,h+1.722),(a,y+.681,h+1.458),.049,.034,s.blue)
        for q in (-1,1):
            gate.box((x,y+.648*q,h+1.399+.09*(-q)),(1.48,.074,.347-.181*q),s.blue)
        gate.box((x,y+.702,h+.841),(.473,.046,.298),e.white)
        gate.box((x,y+.731,h+.888),(.386,.02,.048),s.blue)
        e.box('Sloping lid',(x,y,h+.798),(1.552,1.474,1.647))
    # The west gate and blue stand leave the 4.369 m lane at x174..178.
    for i in range(4):
        x = 166.075+i*2.70
        y0,y1 = -676.263,-670.842
        e.span(s.edges,(x,y0,e.ground(x,y0)+.022),(x,y1,e.ground(x,y1)+.022),.079,.021,e.white)
    e.pavement(155.552,161.786,-687.111,-683.176,walk,1.972)
    e.pavement(155.594,181.016,-697.141,-694.27,walk,1.741)
    s.channel((159.144,-694.439),(175.514,-694.439))
    s.channel((174.321,-676.801),(178.767,-676.801))
    # The large western skipped panel at the west service door leaves a
    # smaller shutter to the north and the wider shutter to the south.
    f = Face(130.497,-681.311,-pi/2)
    z = e.ground(130.219,-681.311)+.019
    _roller(e,s,f,-1.637,1.471,z,2.873)
    _roller(e,s,f,2.186,2.657,z,3.122)
    for u in (-.595,.585):
        f.put(e.flash,u,.207,z+1.178,.071,.142,2.372,e.steel)
    s.wall_light(f,.041,.246,z+2.788)
    f = Face(155.477,-671.084,pi)
    _roller(e,s,f,4.337,2.576,e.ground(151.14,-670.83)+.017,3.317)
    s.wall_light(f,2.589,.156,99.441)
    s.wall_light(Face(182.926,-671.091,pi),-.954,.148,99.527)
    f = Face(202.737,-671.079,pi)
    for j in range(3):
        f.put(e.flash,3.856+j*6.957,.264,100.671,.217,.19,.094,e.opal)
    # Entry 403 overlooks five stands at the east end of the north wall.
    # Complete the remaining two in the pitch of the original three.
    for i in (3,4):
        x,y = 199.421+.752*i,-708.541
        z = e.ground(x,y)
        for t in (y,y+.607):
            s.metal.stem((x,t,z-.057),(x,t,z+.859),.031,.031,e.steel,10)
            s.metal.stem((x,t,z-.003),(x,t,z+.048),.106,.106,e.zinc,10)
        s.metal.stem((x,y,z+.859),(x,y+.607,z+.859),.031,.031,e.steel,10)
        e.box('East bike rack',(x,y+.304,z+.411),(.097,.676,.891))
    e.pavement(198.786,205.615,-713.191,-707.513,walk)
    e.pavement(202.973,205.615,-707.489,-699.322,walk)
    e.pavement(129.585,130.402,-688.631,-677.422,walk)
    e.pavement(132.498,137.551,-713.541,-707.438,walk)
    a = Approach(e)
    a.bed(Face(131.126,-707.491,-pi/2),.113,2.307,0.)
    a.bed(Face(131.126,-707.491,-pi/2),4.542,5.92,0.)
    a.directory(Face(131.174,-710.913,-pi/2),('Chemical and','Biological Engineering'),'2360 East Mall',1.781)
    e.stats['additional_bike_stands'] = 2



def _technology(e,s):
    joint,block,walk,brick,old = e.scans
    # Doors 979 and 980 occupied gaps in the north glazing. Complete
    # the heads and side panes under the existing hung plane.
    f,L = edge(TECH,3)
    for x,a,b in ((139.307,138.546,144.291),(154.271,150.813,156.573)):
        u = 163.036-x
        z = e.ground(x,-831.842)+.016
        for left,right in ((163.036-b,u-.611),(u+.611,163.036-a)):
            if right-left>.193:
                e.window(f,left,right,z+.274,99.874,max(1,round((right-left)/1.121)),3,
                         .118,e.alloy,True)
        e.window(f,u-.58,u+.58,z+2.527,99.874,1,d=.142,mat=e.alloy,clear=True)
    for i in range(7):
        u = (i+.5)*L/7
        f.put(s.metal,u,1.549,100.003,.299,.309,.076,e.zinc)
        f.put(s.metal,u,1.549,99.964,.235,.227,.027,e.opal)
    # The older coffee frontage faces East Mall at the north-west corner,
    # separate from the red and cream shop sign facing Agronomy Road.
    green = e.paint('Corner fascia',(.016,.107,.074),.461,.173)
    f,L = edge(TECH,10)
    f.put(e.signs,4.403,2.036,100.161,5.552,.111,.549,green)
    e.letters(f,'STARBUCKS COFFEE',4.403,2.117,100.157,4.881)
    for i in range(4):
        f.put(s.metal,1.167+i*2.134,1.433,100.048,.131,.594,.062,e.zinc)
        f.put(s.metal,1.167+i*2.134,1.433,100.007,.099,.537,.029,e.opal)
    # Sidewalk wrap and two doors where the two street grids meet.
    e.pavement(127.391,130.727,-840.721,-835.316,walk,1.117)
    e.pavement(127.383,131.107,-835.298,-828.686,walk,1.204)
    e.pavement(127.387,128.995,-842.934,-840.739,walk,1.02)
    s.channel((128.226,-841.997),(128.226,-833.851))
    e.pavement(159.032,164.262,-886.645,-883.174,walk,1.551)
    e.pavement(149.116,156.809,-895.129,-894.521,walk,.946)
    e.pavement(157.014,158.99,-894.208,-886.855,walk)
    s.channel((157.385,-893.743),(157.385,-887.217))
    # Low parking annex on the south side. Jointed brick, dark vent
    # bank and the painted parking direction board in the street image.
    f,L = edge(TECH,17)
    red = e.paint('Parking scarlet',(.554,.024,.019),.397,.248)
    brickwork = e.form('Parking annex bond')
    def facing(a,b,z0,z1):
        rows = ceil((z1-z0)/.093)
        for j in range(rows):
            z = z0+(z1-z0)*j/rows
            for k in range(ceil((b-a)/.281)+1):
                left = max(a,a+(k-j%2*.5)*.281)
                right = min(b,a+(k+1-j%2*.5)*.281)
                if right-left<.032:
                    continue
                points = [f.point(v,.13,h) for v,h in (
                    (left+.005,z+.005),(right-.005,z+.005),
                    (right-.005,z+(z1-z0)/rows-.005),(left+.005,z+(z1-z0)/rows-.005))]
                brickwork.add(points,[(0,1,2,3)],brick if e.rng.random()<.736 else old)
    f.put(e.frames,L/2,.071,101.139,L,.097,8.903,joint)
    facing(0.,L,96.685,100.011)
    facing(.0,.479,100.011,104.829)
    facing(L-.539,L,100.011,104.829)
    facing(.0,L,104.829,105.539)
    for j in range(4):
        pitch = (L-1.27)/4
        e.grille(f,.633+(j+.5)*pitch,102.403,pitch-.05,4.711,36,.182)
    f.put(e.frames,L*.5,.082,105.69,L+.115,.264,.138,e.alloy)
    f.put(e.signs,2.116,.217,99.099,3.245,.123,.82,red)
    e.letters(f,'PARK',1.68,.297,99.111,1.797)
    f.put(e.signs,3.116,.296,99.11,.741,.037,.096,e.white)
    for dz in (-.201,.201):
        e.span(e.signs,f.point(3.313,.294,99.11+dz),f.point(3.535,.294,99.11),.037,.089,e.white)
    for u in (.591,6.934):
        s.wall_light(f,u,.278,99.811)
    # Brise-soleil projecting from the eastern faces across the lane.
    for i in (22,26,30,34,38):
        f,L = edge(TECH,i)
        level = 107.765
        for j in range(8):
            f.put(s.metal,L*.5,.263+.128*j,level,L-.061,.091,.043,s.pewter)
        for side in (-1,1):
            u = L*.5+side*(L/2-.189)
            f.put(e.frames,u,.703,level-.059,.106,1.412,.126,e.zinc)
            s.metal.stem(f.point(u,.168,level+.996),f.point(u,1.27,level+.033),.019,.019,e.alloy,9)


def build(scene):
    e = Exterior(scene,'Laboratory yard and Technology street frontage',MODULE,'VBL10062','CEHX',
                 'UBCV CHBE and TEF3. SHAPE A011, north and west August 2024, TEF3 2022 and 2024 streets.',SCANS)
    e.stats['other_uids'] = ['VBL10346']
    s = Streetside(e)
    _court(e,s)
    _technology(e,s)
    return e.finish(((VIEWS[0],159.128,-669.902,(166.007,-676.884,98.368),22.),
                     (VIEWS[1],125.594,-835.713,(129.667,-844.361,99.927),24.)))

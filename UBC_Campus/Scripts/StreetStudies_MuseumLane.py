"""Memorial and Lower Mall, northern parkade approach and garden crossing."""
from math import pi, cos, sin
from mathutils import Matrix, Vector
from Campus_Access import group
from StreetStudies_Agronomy import zebra
from StreetStudies_LibraryWalkway import Avenue, grate, hydrant, SCANS
from StreetStudies_Nobel import crossing_sign

MODULE = 'MuseumLaneWalk'
VIEWS = ['MuseumLaneRoad','MuseumLaneCrossing']


def blue_tower(site,x,y,a,label=''):
    blue = site.use('Agricultural | Tower blue')
    R = Matrix.Rotation(a,3,'Z')
    p = Vector((x,y,site.z(x,y)))
    def q(u,v,t):
        return p+R@Vector((u,v,t))
    f = site.metalwork
    for t,T,r,s,k in ((-.081,.096,.183,.181,site.iron),(.096,1.032,.154,.154,blue),
                      (1.031,2.026,.149,.149,blue),(2.025,2.171,.168,.165,blue),
                      (2.17,2.299,.139,.134,site.opal),(2.298,2.364,.159,.117,site.metal),
                      (2.361,3.049,.019,.012,blue)):
        f.stem(q(0,0,t),q(0,0,T),r,s,k,18)
    for t,sz,k in ((1.126,.223,site.metal),(1.369,.133,site.navy),(1.764,.281,site.navy)):
        f.box(q(0,-.131,t),(.206,.053,sz),k,R)
    f.stem(q(0,-.162,1.09),q(0,-.177,1.09),.025,.025,site.dark,10)
    for i in range(4):
        f.box(q(0,-.161,1.147+i*.014),(.087,.009,.005),site.dark,R)
    if label:
        site.letters(label,q(0,-.164,1.365),.116,a,site.white)
    site.block('Blue tower',q(0,0,1.13),(.296,.297,2.333),a)


def build(scene):
    col = group(scene,'537 | Memorial Road · Garden and parkade',MODULE)
    col['reference'] = 'UBC 2545, 2548, 2603, 2605, 4648, 4649, 1761 and 3677'
    site = Avenue(scene,col,(-390.,50.,78.),'Lower Mall north | ',2545)
    site.orient(0.,0.,0.)
    site.kerb(((-394.454,-1.468),(-394.501,50.361)))
    site.kerb(((-394.52,53.882),(-394.524,74.742)))
    site.kerb(((-388.327,50.144),(-388.28,-1.448)))
    site.kerb(((-384.351,74.873),(-381.251,74.875)))
    site.kerb(((-378.95,68.69),(-383.41,66.47),(-385.42,64.56),(-387.88,60.2),
               (-388.35,56.99),(-388.361,54.032)))
    site.line((-391.549,-1.271),(-391.452,50.654),.095,True)
    zebra(site,(-394.414,52.096),(-388.257,52.081),5,2.171,.559)
    site.line((-365.39,68.872),(-365.396,71.802),.385)
    site.stop(-365.449,68.113,pi/2)
    crossing_sign(site,-394.977,53.878,pi)
    crossing_sign(site,-387.821,50.285,0.,-1)
    for i in range(6):
        y = 65.403+i*1.46
        for a,b in site.spans(((-384.94,y),(-385.06,y+1.26)),.163):
            if site.rng.random()>.518:
                site.strip(site.paint,a,b,.058,-.057,site.worn,.007)
    for x,y in ((-392.512,41.649),(-390.234,62.425),(-381.773,72.729)):
        site.lid(x,y,.298)
    for x,y in ((-394.231,48.712),(-388.524,46.861)):
        grate(site,x,y)
    for a,b in site.spans(((-397.219,-1.53),(-397.238,66.482),(-396.388,74.837)),1.653):
        site.strip(site.paving,a,b,.751,-.714,site.cast,.009,gap=.012)
    for a,b in site.spans(((-388.152,55.012),(-387.839,58.271),(-386.507,61.545),
                           (-385.997,62.442),(-383.322,65.441),(-380.978,66.991)),1.117):
        site.strip(site.paving,a,b,-.014,-1.047,site.patch,.008,gap=.008)
    for x,y in ((-395.312,24.773),(-395.661,48.548),(-386.193,53.913),(-395.334,70.427)):
        site.globe(site.metalwork,site.glass,x,y)
    blue_tower(site,-385.992,48.742,-pi/2,'24')
    hydrant(site,-395.144,56.225)
    # Arc-sealed cracks along Memorial end before the previous study.
    for x,y in ((-388.392,70.299),(-390.325,66.941),(-387.449,71.511)):
        p = Vector((x,y))
        for j in range(19):
            q = p+Vector((.327,site.rng.uniform(-.114,.157)))
            site.strip(site.repairs,p,q,.014,-.017,site.tar,.004)
            p = q
    site.finish_work()
    return site.finish([('MuseumLaneRoad',(-397.107,31.117),(-391.16,54.12),1.31,25.52),
                        ('MuseumLaneCrossing',(-385.451,52.261),(-392.912,50.72),1.488,23.444)])

"""Museum of Anthropology, south arrival edge and pond bank. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "MuseumReturn"
VIEWS = ("MuseumCourt","MuseumCreek",)
UIDS = ("VBL10235",)
TAG = "MOAS | "
SCANS = surfaces(TAG,1.012)


def build(scene):
    m=assembly(scene,TAG,MODULE,"514 | Northwest Marine · gallery entrance and lower bank",
               "MOA VBL10235, VWF10041, hardscape 749, visitor map, Destination Vancouver and 2012 entrance photographs.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    from NorthArts_Museum import POND
    theta=40*pi/180
    def at(x,y):
        return (-268.7804+x*cos(theta)-y*sin(theta),366.1884+x*sin(theta)+y*cos(theta))
    def plane(x,y,a=0.):
        return face(*at(x,y),theta+a)
    dark=m.paint("Dark metal",(.059,.061,.063),.392,.457)
    bronze=m.paint("Dark bronze",(.157,.099,.058),.381,.341)
    enamel=m.paint("Enamel",(.087,.184,.201),.406,.176)
    moss=m.paint("Waterline",(.114,.132,.091),.716,.033)
    leaf=m.paint("Reed blade",(.196,.231,.098),.746,.026)
    # Southern entry. Existing beams end on the outward side at y=-2.99
    # and sit on piers at y=-2.45. Carry their spacing to the apron edge.
    for y in (-4.004,-5.018,-6.032):
        b=plane(2.786,y)
        b(roof,0.,0.,77.089,7.577,.326,.611,cast)
        b(roof,0.,-.511,76.944,7.117,.743,.059,m.glass[3])
        b(trim,0.,.173,76.794,7.328,.044,.063,edge)
        b(trim,0.,-.171,77.421,7.584,.064,.059,steel)
        for u in (-3.091,-1.51,0.,1.51,3.091):
            b(trim,u,-.51,76.948,.076,1.016,.149,steel)
    for x in (-.608,6.013):
        b=plane(x,-5.031)
        b(roof,0.,0.,76.932,.358,4.423,.51,pale)
        for y in (-4.011,-6.041):
            h=g(*at(x,y))
            b=plane(x,y)
            b(core,0.,0.,(76.892+h)*.5,.438,.562,76.892-h+.163,pale)
            b(trim,0.,0.,h+.142,.462,.593,.322,edge)
            for k in range(4):
                b(trim,0.,0.,h+.888+k*.979,.444,.569,.019,edge)
                for s in (-1.,1.):
                    trim.stem(b.point(.116*s,.279,h+.763+k*.979),
                              b.point(.116*s,.293,h+.763+k*.979),.019,.019,edge,7)
            for j in range(8):
                l=m.rng.uniform(.179,.809)
                b(trim,m.rng.uniform(-.193,.193),.289,76.738-l*.5,.021,.022,l,edge)
    b=plane(1.979,1.331)
    h=g(*at(1.979,1.331))+.013
    for side in (-1.,1.):
        b(trim,side*.579,.385,h+.116,.994,.042,.049,steel)
        b(trim,side*1.136,.411,h+1.389,.032,.058,2.524,dark)
        for z in (.311,2.233):
            trim.stem(b.point(side*1.118,.405,h+z),b.point(side*1.118,.405,h+z+.132),.019,.019,bronze,8)
    for j in range(9):
        b(trim,0.,.406+j*.036,h+.023,2.349,.016,.014,steel)
    # Information blade and discreet brackets. The changing exhibition
    # banners and cultural works are outside this building detail pass.
    b=plane(6.671,-5.823)
    h=g(*at(6.671,-5.823))
    b(core,0.,0.,h+.743,.374,.163,1.568,dark)
    b(trim,0.,.09,h+1.249,.361,.031,.299,enamel)
    lettering(trim,b,0.,.123,h+1.248,"MOA",.119,m.white)
    for x in (-.824,6.207):
        b=plane(x,-6.116)
        b(trim,0.,.094,76.669,.237,.236,.114,dark)
        b(trim,0.,.122,76.59,.172,.167,.044,m.white)

    # Only the downstream bend west of the v033 sedges. Alternate
    # exposed pebbles, low rushes and moss cushions, leaving open water.
    for j in range(8,29):
        a,c=POND[j],POND[j+1]
        dx,dy=c[0]-a[0],c[1]-a[1]
        length=hypot(dx,dy)
        n=round(length*2.2)
        for k in range(n):
            t=(k+m.rng.random())/n
            d=m.rng.uniform(.36,.97)
            xx,yy=a[0]+dx*t+dy*d/length,a[1]+dy*t-dx*d/length
            if xx> -1.31:
                continue
            x,y=at(xx,yy)
            z=g(x,y)
            if z<69.89 or z>71.22:
                continue
            radius=m.rng.uniform(.071,.199)
            m.plants.crown((x,y,z+.008),(radius*1.37,radius,radius*.547),m.rng.choice((moss,moss,m.grit)),m.rng,1)
            for i in range(14):
                v=m.rng.uniform(0.,2*pi)
                r=m.rng.uniform(.084,.301)
                h=m.rng.uniform(.167,.461)
                def pt(u,q,z1):
                    return (x+r*u*cos(v)-q*sin(v),y+r*u*sin(v)+q*cos(v),z+z1)
                m.plants.add([pt(0.,-.011,-.026),pt(0.,.011,-.026),pt(.314,.009,h*.711),
                              pt(.314,-.009,h*.711),pt(1.,0.,h)],
                             [(0,1,2,3),(3,2,4)],m.rng.choice((leaf,*m.foliage)))
    return m.publish(((VIEWS[0],*at(2.261,-13.471),(*at(2.228,-4.071),75.245),20.748),
                      (VIEWS[1],*at(-27.175,92.813),(*at(-15.659,99.732),70.657),23.261)))

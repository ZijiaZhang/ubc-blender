"""Iona Green swings and the small St Andrew's play terrace. Pending user testing."""
from math import pi,tau,sin
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,rail,park_bench,CEDAR
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,ZINC,SLAB,EDGE
from LandscapeStudies_Lower import trail
from LandscapeStudies_Nest import radial
from LandscapeStudies_Nobel import ground
from LandscapeStudies_Promenades import play_materials,BLUE,YELLOW,RED,CHIP,ROPE
from LandscapeStudies_Smith import swings,ENAMEL,RUBBER
from LandscapeStudies_Terraces import tower,rider
from Maquette import Form
import Garden_Materials as gm
import bpy


MODULE="IonaGardens"
VIEWS=("IonaGreen","AndrewsPark")
IONA=((401.86,215.23),(391.24,215.09),(391.23,201.97),(392.72,200.07),(396.53,199.39),
      (397.23,203.22),(401.99,203.15))
ANDREWS=((264.03,197.29),(249.4,191.16),(248.67,186.44),(258.52,186.42),(264.11,189.62))


def climbing(site):
    p=site.pt(393.858,205.49)
    f=Form()
    top=p+UP*2.344
    f.stem(p-UP*.154,top,.071,.055,ZINC,11)
    f.stem(top,top+UP*.085,.106,.088,RED,12)
    for j in range(7):
        d=radial(j*tau/7)
        base=site.pt(*(p+d*1.982).xy,.163)
        f.stem(base-UP*.262,base+UP*.045,.081,.081,CEDAR,9)
        path=[base.lerp(top,t/12.)-UP*(.151*sin(pi*t/12)) for t in range(13)]
        rail(f,path,.024,ROPE,8)
        next_point=site.pt(*(p+radial((j+1)*tau/7)*1.982).xy,.163)
        for k in (1,3,5,7,9):
            a=path[k]
            b=next_point.lerp(top,k/12.)-UP*(.151*sin(pi*k/12.))
            f.stem(a,b,.018,.018,BLUE,7)
            f.stem(a-UP*.023,a+UP*.024,.034,.034,YELLOW,7)
    return f


def steps(site):
    f=Form()
    for j in range(12):
        x=251.023+.792*j
        y=189.657+.248*j+.414*sin(.823*j)
        p=site.pt(x,y)
        h=.134+.157*(.5+.5*sin(j*.872))
        f.stem(p-UP*.16,p+UP*h,.167,.159,CEDAR,11)
        f.stem(p+UP*h,p+UP*(h+.018),.163,.161,EDGE,11)
    return f


def build(scene):
    site=Garden(scene,"548 | Crossings · Iona Green",MODULE,"Chancellor play",
                "UBCV surfaces 841 and 842. Retain registered trees and routes 3446 and 3662.")
    play_materials()
    for name in (ENAMEL,RUBBER):
        gm.materials[name]=bpy.data.materials[name]
        gm.meters[name]=1.41
    site.put("Iona play bed",ground(site,(IONA,),CHIP,.033))
    site.put("Swing set",swings(site,396.325,212.469,.013,2))
    site.put("Iona slide",tower(site,397.985,206.588,1.173,YELLOW))
    site.put("Climbing ropes",climbing(site))
    site.put("East promenade",trail(site,((405.138,197.649),(405.,221.848)),2.094,SLAB,EDGE))
    site.put("Iona bench",park_bench(site.pt,403.112,213.419,1.561),True)
    site.put("Andrews play bed",ground(site,(ANDREWS,),CHIP,.033))
    site.put("Timber stepping course",steps(site))
    site.put("Low spring seat",rider(site,257.556,188.258,.201))
    site.put("Andrews approach",trail(site,((268.99,199.72),(248.66,192.35)),1.48,SLAB,EDGE))
    site.put("Andrews bench",park_bench(site.pt,261.408,188.886,.316),True)
    site.view(VIEWS[0],(405.127,210.417),(397.258,208.882,1.144),24.883)
    site.view(VIEWS[1],(253.38,194.088),(256.926,189.723,.429),27.213)
    return dict(cameras=list(VIEWS),surfaces=[841,842])

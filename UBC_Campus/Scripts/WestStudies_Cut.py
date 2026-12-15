"""Xwi7xwa Library terrain relief in Garden metres. No Blender dependency.

The SEC_004_012 TIN interpolates through the upper plaza and across the
public passage. Clip these convex, counterclockwise rings from the TIN.
The XwiApproach module covers the cuts and provides the new contact meshes.
"""
from math import cos, sin, tau


CENTRE = (-284.361,-86.562)
COURT = 78.172
ROOF = 82.681
STAIR_TOP = 82.483
START = (-275.834,-95.519)
END = (-281.338,-89.238)
FIRST = 53.322
LAST = 71.816


def local(x,y):
    """Same origin as WestStudies_Longhouse.xy, true east and north in metres."""
    return (-354.095+.88294755*x+.46947164*y,-59.507-.46947164*x+.88294755*y)


def circle(j,r,n=56):
    return (CENTRE[0]+r*cos(j*tau/n),CENTRE[1]+r*sin(j*tau/n))


def passage(x,side):
    # The outside wall of the longitudinal hall is 20.369 to 20.781.
    t = (x-FIRST)/(LAST-FIRST)
    return local(x,(16.387+.528*t) if side<0 else (20.386+.496*t))


def flight(s,d):
    """s is the fraction down route 6771, d the lateral offset in metres."""
    x,y = END[0]-START[0],END[1]-START[1]
    L = (x*x+y*y)**.5
    return (START[0]+x*s-y*d/L,START[1]+y*s+x*d/L)


def cuts():
    return [
        [circle(j,11.922,24) for j in range(24)],
        [passage(x,side) for x,side in ((FIRST,-1),(LAST,-1),(LAST,1),(FIRST,1))],
        [flight(s,d) for s,d in ((-.186,-1.163),(.23,-1.163),(.23,1.163),(-.186,1.163))]
    ]


CUTS = cuts()

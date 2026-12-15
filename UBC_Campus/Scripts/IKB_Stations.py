"""Generate the two station sets from the local survey table.
The optional second set is a composition guide, not a geodetic correction.
"""
from pathlib import Path
import csv, math
from Campus_Access import camera
from IKB_North import east,west

def add(col,frame,ground,doc):
    with (doc/'IKB_Projection.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    assert len(rows)==19 and rows[0]['id']=='A'
    log=[]
    for r in rows:
        ident=r['id']
        x,y,b=(float(r[k]) for k in ['garden_x','garden_y','garden_heading_deg'])
        # Retain along-track distance except at the hard landmarks. Shoulder
        # clearance is set by the two surveyed edges, not by a panorama GPS fix.
        if ident=='A': fit=(35.05,-17.06,90.)
        elif ident=='B': fit=(30.90,-17.18,269.6)
        elif ident=='S1': fit=(24.36,-16.52,179.55)
        elif ident=='S2': fit=(24.41,-21.45,179.55)
        elif ident=='S3': fit=(27.55,-25.69,179.55)
        elif ident.startswith('S'):fit=(29.08,y,180.)
        else:fit=(.5*(east(y)+west(y)),y,359.38)
        def shot(name,u,v,bearing):
            # Correct for steps that sit above the bare digital terrain model.
            z=ground(u,v)
            if 25.75<=u<38.92 and abs(v+17.08)<6.0:
                z=86.40+1.6*min(9,1+int((u-25.75)/.5))/9.
            z+=1.62
            a=math.radians(bearing)
            pitch=15.9 if ident=='A' else 2.21 if ident.startswith('S') else 0.
            lens=18 if ident=='A' else 18/math.tan(math.radians(37.5))
            cam=camera(col,name,(u,v,z),(u+math.sin(a),v+math.cos(a),z+math.tan(math.radians(pitch))),lens)
            cam.parent=frame;cam['reference']=r['url'];cam['xy_basis']=name.split('_')[0]
            return round(z,4)
        raw=shot('GPS_'+ident,x,y,b)
        final=shot('Frame_'+ident,*fit)
        log.append(dict(id=ident,raw_xy=[x,y],model_xy=list(fit[:2]),dx_m=round(fit[0]-x,4),
            dy_m=round(fit[1]-y,4),shift_m=round(math.hypot(fit[0]-x,fit[1]-y),4),
            raw_bearing=b,model_bearing=fit[2],eye_height=[raw,final]))
    return log

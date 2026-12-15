"""Animate the existing Cycles surface and the separate Buck Fountain spray mesh."""
import bpy,numpy as np
from math import tau
from Mall_Film import linear

def animate(s,frames):
    # Slowly varying surface normals. Use the existing metre-space UVs.
    t=bpy.data.materials['Garden | Pond'].node_tree
    n=next(node for node in t.nodes if node.type=='TEX_NOISE')
    n.noise_dimensions='4D'
    phase=n.inputs['W']
    for frame,value in [(1,.15),(frames,2.35)]:
        phase.default_value=value
        phase.keyframe_insert(data_path='default_value',frame=frame)
    linear(t)
    # A separate, seeded stream of droplets per jet. Advect each drop along its
    # ballistic path. The base splash remains at the waterline as it expands.
    o=s.objects['Buck Fountain | spray']
    o.data=o.data.copy()
    vertices=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',vertices.ravel())
    pts=vertices.reshape(-1,10,3)
    centres=pts.mean(1)
    relative=pts-centres[:,None]
    rng=np.random.default_rng(504)
    n=len(centres)
    ys=np.array([-20.55,-17.97,-15.37])
    jet=np.abs(centres[:,1,None]-ys).argmin(1)
    splash=centres[:,2]<86.66
    start=rng.uniform(0,1,n)
    a=rng.random(n)*tau
    height=np.array([.48,.62,.52])[jet]*rng.uniform(.74,1.09,n)
    speed=np.sqrt(2*9.81*height)
    T=(speed+np.sqrt(speed**2+2*9.81*.059))/9.81
    radius=rng.uniform(.065,.33,n)
    o.shape_key_add(name='Basis')
    for j in range(frames):
        key=o.shape_key_add(name='Drop %03d'%(j+1),from_mix=False)
        phase=(start+(j/24.)/T)%1.
        tm=phase*T
        h=86.696+speed*tm-4.905*tm**2
        r=phase*radius
        h[splash]=86.64+.017*np.sin(np.pi*phase[splash])
        r[splash]+=.083
        pos=np.column_stack((12.18+r*np.cos(a),ys[jet]+r*np.sin(a),h))
        stretched=relative.copy()
        stretched[:,:,2]*=np.where(splash,.8,1.1+.63*np.abs(speed-9.81*tm))[:,None]
        key.data.foreach_set('co',np.asarray(pos[:,None]+stretched,dtype='f').ravel())
        for f,val in [(j,0.),(j+1,1.),(j+2,0.)]:
            key.value=val
            key.keyframe_insert(data_path='value',frame=f)
    linear(o.data.shape_keys)
    s.frame_set(1)
    print('Ballistic spray',n,'droplets',flush=True)

"""Linear masks for a ray-box exterior window shader. Purely optical, no floor plan.
One 4 x 4 layout shared by Cycles and Godot. No third party material.
"""
from pathlib import Path
import bpy
import numpy as np

OUTPUT=Path(__file__).resolve().parents[1]/'Textures/Architecture/WindowDepth.png'

def atlas():
    size=384
    y,x=np.mgrid[:size,:size].astype('f')
    x=(x+.5)/size-.5
    y=(y+.5)/size-.5
    ax,ay=np.abs(x),np.abs(y)
    out=np.ones((4*size,4*size,4),dtype='f')
    def sat(value):return np.clip(value,0,1)
    def stroke(distance,width=.003):return sat((width-np.abs(distance))*350+.5)
    def between(x,a,b):return sat((x-a)*350+.5)*sat((b-x)*350+.5)
    # Back plane reads the central 40%. Adjacent wedges are exactly the
    # four other faces hit by the ray, and share their lines in perspective.
    radius=np.maximum(ax,ay)
    depth=sat((.5-radius)/.30)
    lateral=x/np.maximum(.2,radius)*.5
    vertical=y/np.maximum(.2,radius)*.5
    ceiling=(y>ax)&(y>.2)
    ground=(-y>ax)&(-y>.2)
    side=(ax>ay)&(ax>.2)
    rear=radius<=.2
    for i in range(16):
        home=i>=8
        rng=np.random.default_rng(86412+i)
        ambient=.10+.18*rng.random()
        # A shaded return, fascia, soffit and recessed back wall.
        back=(.31+ambient+.16*y-.16*x)*rear
        back+=side*(.31+.18*depth+.13*vertical+.084*np.sign(x))
        back+=ground*(.15+.09*depth)
        back+=ceiling*(.57+.23*depth)
        back*=.57+.43*sat(np.abs(radius-.2)*62.)
        back*=.71+.29*sat(np.abs(ax-ay)*55.+rear*.9)
        back*=.68+.32*sat((.493-radius)*24.)
        back*=1.-.38*side*stroke(vertical+.435,.018)
        # Doorway at the far partition, architrave and lintel.
        u=rng.uniform(-.115,.115)
        bay=between(x,u-.062,u+.062)*between(y,-.193,.102)
        back*=1.-(.74 if home else .54)*bay
        back+=.17*stroke(np.abs(x-u)-.065,.003)*between(y,-.191,.108)
        back+=.21*stroke(y-.106,.003)*between(x,u-.066,u+.066)
        if not home:
            # Commercial glazing, acoustic grid and suspended luminaires.
            for w in [-.37,-.12,.12,.37]:
                back*=1.-.32*ceiling*stroke(lateral-w,.006)
            for d in [.18,.42,.66,.9]:
                back*=1.-.25*ceiling*stroke(depth-d,.009)
            strip=ceiling*between(depth,.45,.61)*between(lateral,-.27,.27)
            strip+=ceiling*between(depth,.83,.94)*between(lateral,-.29,.29)
            for w in [-.154,-.076,.012,.115]:
                back*=1.-.52*rear*stroke(x-w,.0025)*between(y,-.184,.168)
            for z in [.06,.15]:
                back*=1.-.41*rear*stroke(y-z,.003)
            back*=1.-.53*side*between(depth,.38,.65)*between(vertical,-.36,.24)
        else:
            # Warmer diffuse ceiling patches and a separate wall panel.
            strip=ceiling*sat((.031-((lateral-.058)**2+(depth-.65)**2))*170)
            back+=.23*sat(1.-(x-u)**2*12.-(y-.2)**2*7.)
            back*=1.-.55*side*between(depth,.49,.86)*between(vertical,-.11,.28)
            back+=.065*side*between(depth,.52,.83)*between(vertical,-.08,.24)
        back+=.32*strip
        back+=.115*ceiling*sat(1.-np.abs(depth-.58)*4.)
        # Middle plane has its own parallax. A deep sill, storage silhouettes,
        # staggered dividers and framed side panels interrupt the light.
        cutoff=rng.uniform(-.31,-.175)
        shelf=between(y,cutoff-.024,cutoff)*between(x,-.47,.39)
        middle=np.maximum(.65*shelf,.42*between(y,cutoff-.12,cutoff-.022)*between(x,-.45,.33))
        sign=(-1 if i%2 else 1)
        xpos=sign*x
        a=rng.uniform(.18,.315)
        middle=np.maximum(middle,.9*between(xpos,a,a+.028)*between(y,-.47,.42))
        middle=np.maximum(middle,.39*between(xpos,a+.032,.484)*between(y,-.39,.29))
        if i%4!=1:
            middle=np.maximum(middle,.87*between(y,cutoff,cutoff+.14)*between(xpos,-.173,.012))
            middle=np.maximum(middle,.73*between(y,cutoff-.009,cutoff+.054)*between(xpos,-.09,-.055))
        start=.058
        for j in range(9):
            w=rng.uniform(.009,.029)
            middle=np.maximum(middle,rng.uniform(.28,.86)*between(xpos,start,start+w)*between(y,cutoff,cutoff+rng.uniform(.054,.124)))
            start+=w+.003
        if i%3==0:
            middle=np.maximum(middle,.82*stroke(y-.20,.009)*between(x,-.48,.48))
        mask=sat((.49-radius)*70.)
        tile=out[i//4*size:(i//4+1)*size,i%4*size:(i%4+1)*size]
        tile[:,:,0]=np.clip(back+rng.normal(0,.008,(size,size)),0.,1.)
        tile[:,:,1]=middle*mask
        tile[:,:,2]=strip
    image=bpy.data.images.new('Window depth | structural light masks',4*size,4*size,alpha=False,float_buffer=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(out.ravel())
    image.update()
    image.filepath_raw=str(OUTPUT)
    image.file_format='PNG'
    image.save()
    image.pack()
    return image


def project(img,coord,tile,slope,size,tools,background=None):
    """Closest of four side planes or the 2.70 m back plane, in metres."""
    node,wire,scalar,vec=tools
    def split(q,i,x):
        n=node('SeparateXYZ',x)
        wire(q,n.inputs[0])
        return n.outputs[i]
    def times(a,b,x):return vec('MULTIPLY',a,b,x)
    def add(a,b,x):return vec('ADD',a,b,x)
    scale=vec('DIVIDE',size,add(size,(1.18,.87,0.),0),1)
    origin=times(times(add(coord,(-.5,-.5,0),0),scale,2),(256/232,256/232,0.),3)
    direction=times(times(slope,scale,2),(-1.,-1.,0.),3)
    distance=vec('SUBTRACT',(.5,.5,0.),times(vec('SIGN',direction,x=4),origin,5),6)
    magnitude=vec('MAXIMUM',vec('ABSOLUTE',direction,x=4),(.0001,.0001,1.),5)
    t=vec('DIVIDE',distance,magnitude,7)
    depth=scalar('MINIMUM',scalar('MINIMUM',split(t,0,8),split(t,1,8),9),2.70,10)
    wall=add(origin,times(direction,depth,11),12)
    shrink=scalar('SUBTRACT',1.,scalar('MULTIPLY',depth,.60/2.70,11),12)
    def lookup(delta,offset,caption):
        uv=add(delta,(.5,.5,0),offset)
        uv=vec('MINIMUM',vec('MAXIMUM',uv,(.007,.007,0),offset+1),(.993,.993,0),offset+2)
        st=times(add(tile,uv,offset+3),(.25,.25,0),offset+4)
        tex=node('TexImage',offset+5,caption)
        tex.image=img
        tex.extension='EXTEND'
        wire(st,tex.inputs['Vector'])
        return tex.outputs[0]
    base=lookup(times(wall,shrink,13),14,'Ceiling, returns and partition')
    front=lookup(add(origin,times(direction,(1.04,1.04,0.),4),5),6,'Silhouette plane • 104 cm')
    cover=scalar('MULTIPLY',split(front,1,12),scalar('GREATER_THAN',depth,1.04,12),13)
    if background:
        cover=scalar('MINIMUM',.985,scalar('MULTIPLY',cover,2.9,13),14)
    visible=scalar('SUBTRACT',1.,cover,14)
    shade=scalar('MULTIPLY',split(base,0,20),visible,21)
    light=scalar('MULTIPLY',split(base,2,20),visible,21)
    if background is None:return shade,light,None,None
    # The generated image only covers the back plane. Sample inside each
    # cell to avoid edge seams and fade into the procedural corner shadow.
    detail=lookup(times(wall,(.94,.90,0.),13),19,'Far wall, 270 cm')
    detail.node.image=background
    extent=vec('ABSOLUTE',wall,x=15)
    radius=scalar('MAXIMUM',split(extent,0,16),split(extent,1,16),17)
    edge=scalar('MAXIMUM',scalar('SUBTRACT',.5,radius,18),0.,19)
    weight=scalar('MINIMUM',scalar('MULTIPLY',edge,48.,20),1.,21)
    transmission=visible
    return shade,light,times(detail,transmission,25),weight


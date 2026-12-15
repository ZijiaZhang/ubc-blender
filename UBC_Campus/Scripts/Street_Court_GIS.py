"""Build only the new Plaza in its own cache. Preserve v004 and v005."""
import Plaza_Paving_GIS as p
import numpy as np

if __name__=='__main__':
    out=p.ROOT/'Build'/'StreetCourt'
    out.mkdir(exist_ok=True)
    data=np.load(p.DATA)
    zone=(*p.COURTS[1][:3],.116,.232,.416)
    p.make(zone,data['xyz'][data['tri'][data['mat']==17]].astype('d'),running=True,folder=out)

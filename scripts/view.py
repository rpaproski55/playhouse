# opening camera + scene bounds, in the leveled frame (+Y up, floor 0)
import pycolmap,numpy as np,json
from pathlib import Path
r=pycolmap.Reconstruction(str(Path.home()/'work/ds/sparse/0'))
I=sorted(r.images.values(),key=lambda i:i.name); C=np.array([i.projection_center() for i in I])
P=np.array([p.xyz for p in r.points3D.values() if p.error<1.2 and p.track.length()>=5])
print('cams y',C[:,1].min(),C[:,1].max(),'x',C[:,0].min(),C[:,0].max(),'z',C[:,2].min(),C[:,2].max())
print('pts pct x',np.percentile(P[:,0],[2,50,98]),'y',np.percentile(P[:,1],[1,50,99]),'z',np.percentile(P[:,2],[2,50,98]))
v=[]
for k in ('0204','0114','0168'):
    i=next(i for i in I if i.name.startswith(k)); f=i.cam_from_world().rotation.matrix()[2]; c=i.projection_center()
    v.append(dict(pos=c.round(3).tolist(),dir=f.round(3).tolist()))
print(json.dumps(v))

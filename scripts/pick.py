import pycolmap,numpy as np,sys
from pathlib import Path
w=Path.home()/'work';r=pycolmap.Reconstruction(str(w/'ds/sparse/0'));R=np.load(w/'R.npy')
I={int(i.name[:4]):i for i in r.images.values()}
def ray(f,u,v):   # u,v in half-res pixels
    i=I[f];c=i.camera.params if hasattr(i,'camera') and i.camera else list(r.cameras.values())[0].params
    fx,fy,cx,cy=c[:4];d=np.array([(2*u-cx)/fx,(2*v-cy)/fy,1.]);M=i.cam_from_world().rotation.matrix()
    return R@i.projection_center(),R@(M.T@d)
def P(f,u,v,y=None,x=None,z=None):
    o,d=ray(f,u,v);ax,val=(1,y) if y is not None else (0,x) if x is not None else (2,z);t=(val-o[ax])/d[ax];return (o+t*d).round(2)
def tri(*q):
    A=np.zeros((3,3));b=np.zeros(3)
    for f,u,v in q:
        o,d=ray(f,u,v);d/=np.linalg.norm(d);m=np.eye(3)-np.outer(d,d);A+=m;b+=m@o
    X=np.linalg.solve(A,b);e=max(np.linalg.norm(np.cross(X-ray(*k)[0],ray(*k)[1]/np.linalg.norm(ray(*k)[1]))) for k in q);return X.round(2),round(e,2)

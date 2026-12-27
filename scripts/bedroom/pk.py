import pycolmap,numpy as np
r=pycolmap.Reconstruction('/root/work/bed/und/sparse');I={int(i.name[:4]):i for i in r.images.values()};cam=list(r.cameras.values())[0].params
def ray(f,u,v):
    i=I[f];fx,fy,cx,cy=cam[:4];d=np.array([(2*u-cx)/fx,(2*v-cy)/fy,1.]);return i.projection_center(),i.cam_from_world().rotation.matrix().T@d
def P(f,u,v,y=None,x=None,z=None):
    o,d=ray(f,u,v);ax,val=(1,y) if y is not None else (0,x) if x is not None else (2,z);return (o+(val-o[ax])/d[ax]*d).round(2)
def tri(*q):
    A=np.zeros((3,3));b=np.zeros(3)
    for k in q:
        o,d=ray(*k);d/=np.linalg.norm(d);m=np.eye(3)-np.outer(d,d);A+=m;b+=m@o
    X=np.linalg.solve(A,b);e=max(np.linalg.norm(np.cross(X-ray(*k)[0],ray(*k)[1]/np.linalg.norm(ray(*k)[1]))) for k in q);return X.round(2),round(e,2)

import pycolmap,numpy as np,sys
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w=Path.home()/'work'; tot=len(list((w/'frames').iterdir()))
ds=sorted(p for p in (w/'sparse').iterdir()); fig,ax=plt.subplots(1,max(2,len(ds)),figsize=(16,8))
for a,d in zip(ax,ds):
    r=pycolmap.Reconstruction(str(d)); print(d.name,r.summary())
    for c in r.cameras.values(): f=c.params; print('cam',f.round(3),'hfov',2*np.degrees(np.arctan(c.width/2/f[0])))
    ims=sorted((i for i in r.images.values() if i.has_pose),key=lambda i:i.name)
    idx=np.array([int(i.name[:4]) for i in ims]); print('placed',len(idx),'of',tot,'missing',sorted(set(range(tot))-set(idx)))
    C=np.array([i.projection_center() for i in ims]); R=np.array([i.cam_from_world().rotation.matrix() for i in ims])
    st=np.linalg.norm(np.diff(C,axis=0),axis=1); print('step med',np.median(st),'max',st.max(),'at',idx[st.argmax()])
    up=-R[:,1].mean(0); up/=np.linalg.norm(up)
    a1=np.cross(up,[1,0,0]); a1/=np.linalg.norm(a1); a2=np.cross(up,a1)
    P=np.array([p.xyz for p in r.points3D.values() if p.error<1.5 and p.track.length()>=4]); med=np.median(C,0)
    ext=np.linalg.norm(C-med,axis=1).max(); P=P[np.linalg.norm(P-med,axis=1)<4*ext]
    np.savez(w/f'm{d.name}.npz',P=P,C=C,idx=idx,up=up)
    a.scatter(P@a1,P@a2,s=.4,c=P@up,cmap='viridis'); s=a.scatter(C@a1,C@a2,s=12,c=idx,cmap='autumn'); a.set_aspect('equal'); a.set_title(f'{d.name}: {len(idx)} cams'); print('cam extent',np.ptp(C@a1),np.ptp(C@a2),np.ptp(C@up))
fig.savefig(w/'sheet/map.jpg',dpi=80)

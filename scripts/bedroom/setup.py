import pycolmap,numpy as np,cv2,glob
from pathlib import Path
w=Path('/root/work');q=np.load('sim.npz')
r=pycolmap.Reconstruction(str(w/'sparse/1'));r.transform(pycolmap.Sim3d(float(q['s']),pycolmap.Rotation3d(q['R']),q['t']))
Path('lv').mkdir(exist_ok=True);r.write('lv');pycolmap.undistort_images('und','lv',str(w/'frames'),image_names=sorted(i.name for i in r.images.values())) if not Path('und/images').exists() else 0
pp=[p for p in r.points3D.values() if p.error<1.2 and p.track.length()>=4];A=np.array([p.xyz for p in pp]);K=np.array([p.color for p in pp])
f=A[(A[:,1]<1)&(A[:,1]>-1)&(A[:,2]>7)];
# floor fit
M=np.c_[f[:,0],f[:,2],np.ones(len(f))];ok=np.ones(len(f),bool)
for _ in range(20):
    c=np.linalg.lstsq(M[ok],f[ok,1],rcond=None)[0];ok=abs(M@c-f[:,1])<.12
print('floor y=ax+bz+c',c.round(4),ok.sum(),len(f))
np.savez('pts.npz',A=A,K=K)
S=45;x0,z0,x1,z1=-2,4,16,24
for lo,hi,nm in((-.3,1.2,'a'),(1.2,14,'b')):
    im=np.full(((z1-z0)*S,(x1-x0)*S,3),255,np.uint8)
    for g in range(x0,x1,2):cv2.line(im,((g-x0)*S,0),((g-x0)*S,im.shape[0]),(220,)*3,1);cv2.putText(im,str(g),((g-x0)*S,12),0,.4,(0,0,0),1)
    for g in range(z0,z1,2):cv2.line(im,(0,(g-z0)*S),(im.shape[1],(g-z0)*S),(220,)*3,1);cv2.putText(im,str(g),(0,(g-z0)*S+12),0,.4,(0,0,0),1)
    for a,k in zip(A,K):
        if lo<a[1]<hi:cv2.circle(im,(int((a[0]-x0)*S),int((a[2]-z0)*S)),2,k[::-1].tolist(),-1)
    cv2.imwrite(f'sheet/p{nm}.jpg',im)
cv2.imwrite('sheet/plan.jpg',np.hstack([cv2.imread('sheet/pa.jpg'),cv2.imread('sheet/pb.jpg')]))

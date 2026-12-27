import pycolmap,numpy as np,cv2
from pathlib import Path
w=Path.home()/'work'; r=pycolmap.Reconstruction(str(w/'ds/sparse/0'))
pp=[p for p in r.points3D.values() if p.error<1.0 and p.track.length()>=5]
P=np.array([p.xyz for p in pp]);K=np.array([p.color for p in pp])
I=sorted(r.images.values(),key=lambda i:i.name);C=np.array([i.projection_center() for i in I])
m=(np.abs(P[:,0])<16)&(np.abs(P[:,2])<16)&(P[:,1]>.3)&(P[:,1]<11);Q=P[m]
best=None
for a in np.arange(0,90,.5):
    t=np.radians(a);u=Q[:,0]*np.cos(t)+Q[:,2]*np.sin(t);v=-Q[:,0]*np.sin(t)+Q[:,2]*np.cos(t)
    s=sum((np.histogram(x,np.arange(-24,24,.08))[0].astype(float)**2).sum() for x in(u,v))
    if best is None or s>best[0]:best=(s,a)
print('axis angle',best[1]);t=np.radians(best[1]);R=np.array([[np.cos(t),0,np.sin(t)],[0,1,0],[-np.sin(t),0,np.cos(t)]])
np.save(w/'R.npy',R);A=P@R.T;D=C@R.T
S=50;x0,z0,x1,z1=-16,-16,16,16
def pl(lo,hi,name):
    im=np.full(((z1-z0)*S,(x1-x0)*S,3),255,np.uint8);o=np.argsort(A[:,1])
    for i in o:
        if lo<A[i,1]<hi:
            x,z=int((A[i,0]-x0)*S),int((A[i,2]-z0)*S)
            if 0<=x<im.shape[1] and 0<=z<im.shape[0]:cv2.circle(im,(x,z),2,K[i][::-1].tolist(),-1)
    for k,c in enumerate(D):
        cv2.circle(im,(int((c[0]-x0)*S),int((c[2]-z0)*S)),2,(0,0,255),-1)
        if k%20==0:cv2.putText(im,str(k),(int((c[0]-x0)*S),int((c[2]-z0)*S)),0,.6,(255,0,0),2)
    for g in range(-16,16,2):
        cv2.line(im,((g-x0)*S,0),((g-x0)*S,im.shape[0]),(225,225,225),1);cv2.line(im,(0,(g-z0)*S),(im.shape[1],(g-z0)*S),(225,225,225),1)
        cv2.putText(im,str(g),((g-x0)*S+2,14),0,.5,(0,0,0),1);cv2.putText(im,str(g),(2,(g-z0)*S-2),0,.5,(0,0,0),1)
    cv2.imwrite(str(w/'sheet'/name),im)
pl(-.3,12,'plan.jpg')
for ax,n in((0,'x'),(2,'z')):
    h,e=np.histogram(A[(A[:,1]>.5)&(A[:,1]<11),ax],np.arange(-16,16,.1));k=np.argsort(-h)[:14];print(n,sorted((round(e[i],1),int(h[i])) for i in k))

# place the photos in the bedroom using SIFT matches against the video frames
import cv2,numpy as np,pycolmap,glob
class cKDTree:
    def __init__(s,p):s.p=p
    def query(s,q):
        d=np.hypot(*(s.p-q).T);j=int(d.argmin());return d[j],j
r=pycolmap.Reconstruction('und/sparse');sf=cv2.SIFT_create(6000,contrastThreshold=.02);bf=cv2.BFMatcher()
fr=[i for i in sorted(r.images.values(),key=lambda i:i.name)][20::6];D={}
for i in fr:
    g=cv2.imread('und/images/'+i.name,0);k,d=sf.detectAndCompute(g,None);pts=np.array([p.xy for p in i.points2D if p.has_point3D()]);ids=[p.point3D_id for p in i.points2D if p.has_point3D()];D[i.name]=(np.array([x.pt for x in k]),d,cKDTree(pts),ids)
for n in range(3):
    g=cv2.imread(f'ph{n}.jpg',0);k,d=sf.detectAndCompute(g,None);X=[];x=[]
    for nm,(kp,dd,T,ids) in D.items():
        for a,b in bf.knnMatch(d,dd,k=2):
            if a.distance<.75*b.distance:
                e,j=T.query(kp[a.trainIdx])
                if e<3:X.append(r.points3D[ids[j]].xyz);x.append(k[a.queryIdx].pt)
    X,x=np.array(X),np.array(x);print(n,g.shape,'corr',len(X));H,W=g.shape
    if len(X)<8:continue
    best=None
    for f in np.arange(380,1000,20):
        K=np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]]);ok,rv,tv,inl=cv2.solvePnPRansac(X,x,K,None,reprojectionError=6,iterationsCount=3000,confidence=.999)
        if ok and inl is not None and (best is None or len(inl)>best[0]):best=(len(inl),f,rv,tv,inl)
    if best is None:continue
    R=cv2.Rodrigues(best[2])[0];print(' inliers',best[0],'f',best[1],'cam',(-R.T@best[3]).ravel().round(1));np.savez(f'cam{n}.npz',R=R,t=best[3],f=best[1],W=W,H=H)

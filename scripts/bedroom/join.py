import pycolmap,numpy as np,time
from pathlib import Path
w=Path('/root/work');t=time.time()
r0=pycolmap.Reconstruction(str(w/'sparse/0'));r1=pycolmap.Reconstruction(str(w/'sparse/1'));rd=pycolmap.Reconstruction(str(w/'ds/sparse/0'))
n0={i.name:i for i in r0.images.values()};n1={i.name:i for i in r1.images.values()}
nd={i.name[:4]:i.projection_center() for i in rd.images.values()}
def sim(A,B):
    a,b=A.mean(0),B.mean(0);U,D,V=np.linalg.svd((B-b).T@(A-a)/len(A));S=np.diag([1,1,np.sign(np.linalg.det(U@V))]);R=U@S@V;s=np.trace(np.diag(D)@S)/((A-a)**2).sum(1).mean();return s,R,b-s*R@a
k=list(n0);s,R,T=sim(np.array([n0[x].projection_center() for x in k]),np.array([nd[x[:4]] for x in k]))
Rw=np.load(w/'R.npy')
db=pycolmap.Database.open(str(w/'bed/j.db')) if hasattr(pycolmap.Database,'open') else pycolmap.Database(str(w/'bed/j.db'))
ids={i.name:i.image_id for i in db.read_all_images()}
late=[x for x in sorted(n0) if int(x[:4])<=24 or int(x[:4])>=196];early=[x for x in sorted(n1) if int(x[:4])<268]
A=[];B=[];F=[]
for a in late:
    for b in early:
        try:m=db.read_two_view_geometry(ids[a],ids[b]).inlier_matches
        except Exception:continue
        for p,q in m:
            u,v=n0[a].points2D[int(p)],n1[b].points2D[int(q)]
            if u.has_point3D() and v.has_point3D():A.append(r1.points3D[v.point3D_id].xyz);B.append(r0.points3D[u.point3D_id].xyz);F.append((int(a[:4]),int(b[:4])))
A,B=np.array(A),np.array(B);B=s*(B@R.T)@Rw.T+ (Rw@T);print('3D pairs',len(A),time.time()-t)
u=np.unique(np.round(np.hstack([A,B]),4),axis=0);print('unique',len(u));A,B=u[:,:3],u[:,3:];np.savez('pairs3d.npz',A=A,B=B)
rng=np.random.default_rng(0);best=(0,)
for _ in range(20000):
    i=rng.choice(len(A),3,False)
    if np.linalg.norm(np.cross(A[i[1]]-A[i[0]],A[i[2]]-A[i[0]]))<1e-3:continue
    q=sim(A[i],B[i]);e=np.linalg.norm(q[0]*A@q[1].T+q[2]-B,axis=1);c=(e<.25).sum()
    if c>best[0]:best=(c,e<.25)
print('inliers',best[0]);
for _ in range(5):
    q=sim(A[best[1]],B[best[1]]);e=np.linalg.norm(q[0]*A@q[1].T+q[2]-B,axis=1);best=(0,e<.25)
print('refined',best[1].sum(),'median err',np.median(e[best[1]]),'scale',q[0]);X=B[best[1]];print('spread lo/hi',np.percentile(X,[2,50,98],axis=0).round(1).tolist())
np.savez('sim.npz',s=q[0],R=q[1],t=q[2])
P=np.array([p.xyz for p in r1.points3D.values() if p.error<1 and p.track.length()>=5]);P=q[0]*P@q[1].T+q[2]
print('bed cams',(q[0]*np.array([n1[x].projection_center() for x in sorted(n1)[::12]])@q[1].T+q[2]).round(1).tolist())

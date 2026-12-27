import pycolmap,numpy as np,cv2,shutil,time
from pathlib import Path
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
w=Path.home()/'work'; o=w/'living'; shutil.rmtree(o,ignore_errors=True)
r=pycolmap.Reconstruction(str(w/'sparse/0'))
# level: RANSAC floor plane, normal near mean camera up
ims=[i for i in r.images.values() if i.has_pose]; C=np.array([i.projection_center() for i in ims])
up=-np.array([i.cam_from_world().rotation.matrix()[1] for i in ims]).mean(0); up/=np.linalg.norm(up)
fw=np.array([i.cam_from_world().rotation.matrix()[2] for i in ims]).mean(0)
P=np.array([p.xyz for p in r.points3D.values() if p.error<1.2 and p.track.length()>=5]); P=P[np.linalg.norm(P-np.median(C,0),axis=1)<15]
rng=np.random.default_rng(0); best=(0,)
for _ in range(6000):
    a,b,c=P[rng.choice(len(P),3,False)]; n=np.cross(b-a,c-a); l=np.linalg.norm(n)
    if l<1e-6: continue
    n/=l; n=n if n@up>0 else -n
    if n@up<.7: continue
    d=n@a
    if np.mean(C@n>d+1)<.99: continue
    k=(abs(P@n-d)<.06).sum()
    if k>best[0]: best=(k,n,d)
k,n,d=best; q=P[abs(P@n-d)<.06]; c=q.mean(0); n2=np.linalg.svd(q-c)[2][2]; n=n2 if n2@n>0 else -n2; d=n@c
h=C@n-d; print('floor inliers',k,'of',len(P),'tilt from cam up',np.degrees(np.arccos(n@up)),'cam height min/med/max',h.min(),np.median(h),h.max(),'pts below floor',np.mean(P@n<d-.15))
# world: +Y down for floor-level convention? keep +Y up, floor y=0
x=np.cross(n,[0,0,1.]); x/=np.linalg.norm(x); z=np.cross(x,n); R=np.array([x,n,z]); t=-R@(c); 
r.transform(pycolmap.Sim3d(1.0,pycolmap.Rotation3d(R),t))
r.write(str(w/'lv') ) if (w/'lv').mkdir(exist_ok=True) is None else 0
pycolmap.undistort_images(o,w/'lv',w/'frames')
print([p.name for p in o.iterdir()],len(list((o/'images').iterdir())))
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=str(w/'mdl/deeplab.tflite')),output_category_mask=True))
(o/'masks').mkdir(); prev=[];cnt=0;t0=time.time()
for f in sorted((o/'images').iterdir()):
    im=cv2.imread(str(f)); H,W=im.shape[:2]; m=np.zeros((H,W),np.uint8)
    for x0 in (0,(W-H)//2,W-H):   # square tiles
        t_=cv2.cvtColor(im[:,x0:x0+H],cv2.COLOR_BGR2RGB); s=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(t_))).category_mask.numpy_view()
        s=cv2.resize((s.squeeze()==15).astype(np.uint8),(H,H),interpolation=cv2.INTER_NEAREST); m[:,x0:x0+H]|=s
    nc,lab,st,_=cv2.connectedComponentsWithStats(m); 
    for j in range(1,nc):
        if st[j,4]<2500: m[lab==j]=0
    m=cv2.dilate(m,np.ones((31,31),np.uint8)); cnt+=m.any()
    cv2.imwrite(str(o/'masks'/(f.stem+'.png')),(1-m)*255)
    if int(f.name[:4])%8==0: prev.append(cv2.resize(np.where(m[...,None]>0,(im*.4+np.array([0,0,150])).astype(np.uint8),im),(320,180)))
print('masked frames',cnt,time.time()-t0)
while len(prev)%6: prev.append(np.zeros((180,320,3),np.uint8))
cv2.imwrite(str(w/'sheet/mask.jpg'),np.vstack([np.hstack(prev[i:i+6]) for i in range(0,len(prev),6)]))

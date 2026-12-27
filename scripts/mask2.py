import cv2,numpy as np,mediapipe as mp,time
from pathlib import Path
from mediapipe.tasks.python import vision,BaseOptions as B
w=Path.home()/'work';o=w/'living'; I=lambda a:mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(a))
det=vision.ObjectDetector.create_from_options(vision.ObjectDetectorOptions(base_options=B(model_asset_path=str(w/'mdl/det.tflite')),score_threshold=.25,category_allowlist=['person']))
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=B(model_asset_path=str(w/'mdl/multi.tflite')),output_category_mask=True))
fs=sorted((o/'images').iterdir()); bx=[];t=time.time()
for f in fs:
    im=cv2.cvtColor(cv2.imread(str(f)),cv2.COLOR_BGR2RGB);H,W=im.shape[:2];b=[]
    for x0 in (0,W-H,(W-H)//2):
        for d in det.detect(I(im[:,x0:x0+H])).detections:
            q=d.bounding_box; b.append((q.origin_x+x0,q.origin_y,q.origin_x+x0+q.width,q.origin_y+q.height,d.categories[0].score))
    bx.append(b)
print('det',time.time()-t); print({int(f.name[:4]):[tuple(int(v) for v in b[:4])+(round(b[4],2),) for b in bb] for f,bb in zip(fs,bx) if bb})
prev=[];n=[]
for f,b in zip(fs,bx):
    im=cv2.imread(str(f));H,W=im.shape[:2];m=np.zeros((H,W),np.uint8)
    for x0,y0,x1,y1,s in b:
        if s<.35 or (x1-x0)*(y1-y0)>.45*H*W: continue
        p=int(.12*max(x1-x0,y1-y0))+15; X0,Y0,X1,Y1=max(0,int(x0)-p),max(0,int(y0)-p),min(W,int(x1)+p),min(H,int(y1)+p)
        c=cv2.cvtColor(im[Y0:Y1,X0:X1],cv2.COLOR_BGR2RGB); s_=seg.segment(I(c)).category_mask.numpy_view().squeeze()
        k=((s_>0)&(s_<5)).astype(np.uint8); k=cv2.resize(k,(X1-X0,Y1-Y0),interpolation=cv2.INTER_NEAREST); m[Y0:Y1,X0:X1]|=k
    m=cv2.dilate(m,np.ones((25,25),np.uint8)); 
    if m.any(): n.append(int(f.name[:4]))
    cv2.imwrite(str(o/'masks'/(f.stem+'.png')),(1-m)*255)
    i=int(f.name[:4])
    if 18<=i<=165 and i%4==2: 
        v=cv2.resize(np.where(m[...,None]>0,(im*.4+np.array([0,0,150])).astype(np.uint8),im),(320,180)); cv2.putText(v,str(i),(5,20),0,.6,(0,255,0),2); prev.append(v)
print('masked',len(n),n)
while len(prev)%6: prev.append(np.zeros((180,320,3),np.uint8))
cv2.imwrite(str(w/'sheet/mask2.jpg'),np.vstack([np.hstack(prev[i:i+6]) for i in range(0,len(prev),6)]))

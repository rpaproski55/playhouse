import pycolmap,sys,os,time
from pathlib import Path
w=Path.home()/'work'; img=w/'frames'; db=w/'sfm.db'; db.unlink(missing_ok=True)
t=time.time()
r=pycolmap.ImageReaderOptions(); r.camera_model='OPENCV'
e=pycolmap.FeatureExtractionOptions(); e.max_image_size=1600; e.sift.max_num_features=4096
pycolmap.extract_features(db,img,camera_mode=pycolmap.CameraMode.SINGLE,reader_options=r,extraction_options=e)
print('feat',time.time()-t,flush=True)
n=sorted(p.name for p in img.iterdir()); pairs=set()
for i in range(len(n)):
    for d in list(range(1,11))+[14,20,28]:
        if i+d<len(n): pairs.add((n[i],n[i+d]))
k=n[::5]
for i in range(len(k)):
    for j in range(i+1,len(k)): pairs.add((k[i],k[j]))
(w/'pairs.txt').write_text('\n'.join(' '.join(p) for p in sorted(pairs)))
po=pycolmap.ImportedPairingOptions(); po.match_list_path=str(w/'pairs.txt')
pycolmap.match_image_pairs(db,pairing_options=po)
print('match',len(pairs),time.time()-t,flush=True)
out=w/'sparse'; out.mkdir(exist_ok=True)
m=pycolmap.incremental_mapping(db,img,out)
for i,x in m.items(): print(i,x.summary(),[c.params.tolist() for c in x.cameras.values()])
print('done',time.time()-t,flush=True)

import cv2,shutil
from pathlib import Path
w=Path.home()/'work';o=w/'pkg/apartment-living'
for d in('images','masks','sparse/0'):(o/d).mkdir(parents=True,exist_ok=True)
for f in (w/'ds/images').iterdir(): cv2.imwrite(str(o/'images'/f.name),cv2.imread(str(f)),[1,90])
for d in('masks','sparse/0'):
    for f in (w/'ds'/d).iterdir(): shutil.copy(f,o/d/f.name)

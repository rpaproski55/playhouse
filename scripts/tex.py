import sys;sys.path.insert(0,'/root/work/scripts')
from pick import *
from ortho import ortho
import cv2
ortho('win1',(11.9,12,-6.3),(0,0,9.9),(0,-9.5,0),792,760,(4,))
ortho('win2',(11.9,12,-6.3),(0,0,9.9),(0,-9.5,0),792,760,(216,))
ortho('cal',(-10.3,11.4,13.3),(-2.6,0,0),(0,-3.6,0),520,720,(182,184,186,188,190))
ortho('back',(12,14,-11),(-22,0,0),(0,-14,0),1100,700,(216,220,224,228,2))
a=[cv2.resize(cv2.imread(f'/root/work/sheet/o_{n}.jpg'),(480,480)) for n in('win1','win2','cal','back')]
cv2.imwrite('/root/work/sheet/tex.jpg',np.hstack(a))

import sys;sys.path.insert(0,'/root/work/scripts')
from pick import *
import cv2,glob
FN=sorted(glob.glob('/root/work/ds/images/*'));MN=sorted(glob.glob('/root/work/ds/masks/*'))
def ortho(name,org,U,V,W,H,frames,mode='best'):
    org,U,V=map(np.float32,(org,U,V));uu,vv=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H)
    X=org+uu[...,None]*U+vv[...,None]*V;st=[];wt=[]
    for f in frames:
        i=I[f];M=i.cam_from_world().rotation.matrix()@R.T;o=R@i.projection_center();c=(X-o)@M.T
        fx,fy,cx,cy=list(r.cameras.values())[0].params[:4];z=c[...,2];x=(fx*c[...,0]/z+cx).astype(np.float32);y=(fy*c[...,1]/z+cy).astype(np.float32)
        im=cv2.remap(cv2.imread(FN[f]),x,y,cv2.INTER_AREA if 0 else cv2.INTER_LINEAR);mk=cv2.remap(cv2.imread(MN[f],0),x,y,cv2.INTER_NEAREST)
        ok=(z>.1)&(x>5)&(x<1914)&(y>5)&(y<1074)&(mk>0);im=im.astype(np.float32);im[~ok]=np.nan;st.append(im)
    s=np.stack(st);
    with np.errstate(all='ignore'):
        import warnings;warnings.simplefilter('ignore');out=np.nanmedian(s,0)
    cov=np.isfinite(out[...,0]).mean();cv2.imwrite(f'/root/work/sheet/o_{name}.jpg',np.nan_to_num(out,nan=255).astype(np.uint8),[1,92]);print(name,round(float(cov),2))
if __name__=='__main__':
    ortho('rug',(-4.4,0,-6),(14,0,0),(0,0,8.4),1120,672,range(20,104,6))
    ortho('stand',(5.4,3,4.2),(-7.6,0,0),(0,-3,0),1140,450,range(26,62,4))
    ortho('win',(11.9,12,-8),(0,0,16),(0,-12,0),1280,960,(0,2,4,6,8,10,12,14,212,216,220,228))
    ortho('kitchen',(-19.2,12,14),(0,0,-26),(0,-12,0),1560,720,(104,108,112,116,120,124,128,146,150,154,158))
    ortho('desk',(-3.6,12,13.3),(-14,0,0),(0,-12,0),1120,960,(170,176,182,186,190,195))

# pose photo 0 (daytime) and photo 1/2 by hand-picked correspondences against measured points
import cv2,numpy as np
z0,z1=14.55,23.5
W3={'hbTR':(-2.75,4.25,z0),'hbTL':(-2.75,4.3,z1),'baseNear':(-3.3,.1,10.76)}
def solve(n,X,x,f0=None):
    im=cv2.imread(f'ph{n}.jpg');H,W=im.shape[:2];X=np.float32(X);x=np.float32(x);best=None
    for f in ([f0] if f0 else range(340,640,5)):
        K=np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]]);ok,rv,tv=cv2.solvePnP(X,x,K,None,flags=cv2.SOLVEPNP_SQPNP)
        if not ok:continue
        rv,tv=cv2.solvePnPRefineLM(X,x,K,None,rv,tv);e=np.linalg.norm(cv2.projectPoints(X,rv,tv,K,None)[0][:,0]-x,axis=1)
        if best is None or e.mean()<best[0]:best=(e.mean(),f,rv,tv,e)
    e,f,rv,tv,E=best;R=cv2.Rodrigues(rv)[0];print(n,'err',round(e,1),'f',f,'cam',(-R.T@tv).ravel().round(2),E.round(0));np.savez(f'cam{n}.npz',R=R,t=tv,f=f,W=W,H=H)
# photo 0: headboard corners, floor corners, mullion transom crossing etc.
solve(0,[(-2.75,4.25,14.55),(-3.4,3.5,26.8),(-3.3,0,10.9),(11.7,0,26.8),(11.9,6.05,24.9),(12.1,2.7,26.3)],[(836,460),(560,437),(1040,662),(183,655),(100,470),(135,592)])
def P(n,u,v,y=None,x=None,z=None):
    c=np.load(f'cam{n}.npz');R,t,f=c['R'],c['t'].ravel(),float(c['f']);o=-R.T@t;d=R.T@np.array([(u-c['W']/2)/f,(v-c['H']/2)/f,1]);ax,val=(1,y) if y is not None else (0,x) if x is not None else (2,z);return (o+(val-o[ax])/d[ax]*d).round(2)
if __name__=='__main__':
    print('ceiling corner ph0',P(0,545,182,z=26.8),P(0,545,182,x=-3.4),'corner lower',P(0,558,400,z=26.8))
    print('ceiling/window corner',P(0,48,68,z=26.8));print('brackets',[P(0,*q,x=-3.4).tolist() for q in((636,300),(658,360),(692,291),(711,358))])
    print('pics',[P(0,*q,z=26.6).tolist() for q in((337,517),(441,487),(446,485),(526,464),(346,557))]);print('notes',[P(0,*q,z=26.8).tolist() for q in((520,368),(537,440))])
    print('ph2 ceiling (76 inl)',P(2,410,73,z=26.8),P(2,410,73,x=-3.4),'hb',P(2,457,452,x=-2.75),P(2,783,498,x=-2.75))
    print('Rtable',P(0,820,520,y=3),P(0,929,540,y=3),'Ltable',P(0,535,458,y=3.2),P(0,582,458,y=3.2));print('light',[P(0,*q,y=14.4).tolist() for q in((508,5),(442,62))])

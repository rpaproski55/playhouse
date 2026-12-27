"""Levels a reconstruction and squares it to the walls, using straight edges in the pictures.

python3 square.py <undistorted images folder> <sparse model folder> <output model folder>

Afterwards +y is up and the walls run along x and z. Which wall faces which way, and where the floor is, stay for you to set.
It replaces the floor fit in prep.py and the rotation from plan.py. It assumes mostly right-angled walls and a camera held roughly upright.
"""
import sys
import cv2,numpy as np,pycolmap
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro

images,model,out=map(Path,sys.argv[1:4])
rec=pycolmap.Reconstruction(str(model));cv2.setNumThreads(1)
shots=sorted(rec.images.values(),key=lambda i:i.name)

def edges(shot):
    """Each long edge and the camera centre span a plane. Returns the planes' normals in world axes, and the edge lengths."""
    cam=rec.cameras[shot.camera_id];K=cam.calibration_matrix()
    lines=cv2.createLineSegmentDetector().detect(cv2.imread(str(images/shot.name),0))[0]
    if lines is None:return np.empty((0,3)),np.empty(0)
    lines=lines.reshape(-1,4);length=np.hypot(lines[:,2]-lines[:,0],lines[:,3]-lines[:,1])
    keep=length>.057*cam.width;lines,length=lines[keep],length[keep]
    ray=lambda x,y:np.c_[(x-K[0,2])/K[0,0],(y-K[1,2])/K[1,1],np.ones(len(x))]
    n=np.cross(ray(lines[:,0],lines[:,1]),ray(lines[:,2],lines[:,3]))
    n/=np.linalg.norm(n,axis=1)[:,None]
    return n@shot.cam_from_world().rotation.matrix(),length

def solve(N,L,axes,limits):
    """Turns the axes until as many edges as possible run along one of them. An edge along an axis has its normal square to it."""
    for limit in limits:
        off=np.abs(N@axes.T);nearest=off.argmin(1);ok=off.min(1)<np.sin(np.radians(limit))
        cost=lambda r:np.sqrt(L[ok])*np.einsum('ij,ij->i',N[ok],(axes@Ro.from_rotvec(r).as_matrix().T)[nearest[ok]])
        axes=axes@Ro.from_rotvec(least_squares(cost,np.zeros(3),loss='soft_l1',f_scale=.05).x).as_matrix().T
    return axes,ok

with ThreadPoolExecutor() as pool:found=list(pool.map(edges,shots[::3]))
N=np.vstack([f[0] for f in found]);L=np.concatenate([f[1] for f in found])
which=np.repeat(np.arange(len(found)),[len(f[1]) for f in found])

# Start from the average camera: its up is roughly the room's up. Then try every heading, since walls repeat every 90 degrees.
turns=[i.cam_from_world().rotation.matrix() for i in shots]
up=-np.mean([t[1] for t in turns],0);up/=np.linalg.norm(up)
side=np.cross(up,turns[0][2]);side/=np.linalg.norm(side)
start=np.array([side,up,np.cross(side,up)])
best=None
for heading in range(0,90,10):
    for tilt in (-8,0,8):
        for roll in (-8,0,8):
            axes,ok=solve(N,L,Ro.from_euler('yxz',[heading,tilt,roll],degrees=True).as_matrix()@start,(8,4,2))
            if best is None or L[ok].sum()>best[0]:best=(L[ok].sum(),axes)
support,axes=best
print(f'{support/L.sum():.0%} of edge length runs along the room axes (83% in the room this was written for)')
print('bend along the video, in degrees (large values with few edges mean little):')
for a in range(0,len(found),10):
    m=(which>=a)&(which<a+10)
    if m.sum()<15:continue
    local,ok=solve(N[m],L[m],axes,(8,4,2.5))
    print('  from',shots[a*3].name,int(ok.sum()),'edges',np.degrees(Ro.from_matrix(local.T@axes).magnitude()).round(1))
rec.transform(pycolmap.Sim3d(1.,pycolmap.Rotation3d(axes),np.zeros(3)))
out.mkdir(parents=True,exist_ok=True);rec.write(str(out));print('wrote',out)

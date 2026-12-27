import cv2,sys,numpy as np
# choose the sharpest frame in each window of 5 (6 fps), at native res, tonemapped to SDR by ffmpeg beforehand
src,out=sys.argv[1:3]
c=cv2.VideoCapture(src);i=0;buf=[];n=0;S=[]
def flush():
    global n
    s,j,f=max(buf,key=lambda t:t[0]); cv2.imwrite(f"{out}/{n:04d}_f{j:04d}.jpg",f,[1,95]); n+=1
while True:
    ok,f=c.read()
    if not ok:break
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); s=cv2.Laplacian(cv2.resize(g,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.CV_64F).var();S.append(s)
    buf.append((s,i,f)); i+=1
    if len(buf)==5: flush(); buf=[]
if buf: flush()
S=np.array(S);print(i,n,"sharp pct",np.percentile(S,[5,25,50,75,95]).round(1)); print("per 2s",[round(float(x.mean())) for x in np.array_split(S,28)])

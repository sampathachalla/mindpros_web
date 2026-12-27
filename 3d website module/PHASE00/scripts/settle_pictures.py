"""Phase 00: pictures between the last scroll pictures into the PC, for a camera that stops slowly (DeskZoom.jsx).

Computed from the published pictures, nothing is rendered. Run again when those pictures or the
length of the move (FLY, `fly` in DeskZoom.jsx) change; then copy OUT/settle to
app/public/cinematic/phase00/settle_v### (a 1280 x 720 copy for phones) and settle.json to
"settle" > "at" in the manifest. Needs opencv-python-headless, numpy and Pillow.
Usage: python settle_pictures.py OUT check        compares with pictures that exist
       python settle_pictures.py OUT make 0-20    makes these pictures
"""
import json, math, os, sys
import cv2
import numpy as np
from PIL import Image
sd=sys.argv[1]; P=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","..","app","public","cinematic","phase00"); r=os.path.join(P,"v012","desktop","frames")
out=sd+r"\settle"; os.makedirs(out,exist_ok=True)
L=lambda i:np.array(Image.open(rf"{r}\frame_{i:04}.webp").convert("RGB")).astype(np.float32)
G=lambda a:cv2.createCLAHE(4,(8,8)).apply(cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2GRAY))
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0)
H,W=1080,1920; Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def guess(a,b):
    pts=cv2.goodFeaturesToTrack(a,800,0.01,12); q,st,_=cv2.calcOpticalFlowPyrLK(a,b,pts,None,winSize=(41,41),maxLevel=5); ok=st[:,0]==1
    M,_=cv2.estimateAffine2D(pts[ok],q[ok],ransacReprojThreshold=6)
    return np.dstack([M[0,0]*X+M[0,1]*Y+M[0,2]-X, M[1,0]*X+M[1,1]*Y+M[1,2]-Y]).astype(np.float32)
R=lambda im,mx,my,b=cv2.BORDER_REPLICATE:cv2.remap(im,mx,my,cv2.INTER_CUBIC if im.ndim==3 else cv2.INTER_LINEAR,borderMode=b)
Q=json.load(open(os.path.join(P,"pc-screen","v001","desk.json")))["scroll"]
quad=lambda i:np.array(Q[str(i)]["pc"],np.float32).reshape(4,2)*[W,H]
def plate(f,i,j):
    # the PC's screen and its frame: known from its corners
    M=cv2.getPerspectiveTransform(quad(i).astype(np.float32),quad(j).astype(np.float32)); d=M[2,0]*X+M[2,1]*Y+M[2,2]
    h=np.dstack([(M[0,0]*X+M[0,1]*Y+M[0,2])/d-X,(M[1,0]*X+M[1,1]*Y+M[1,2])/d-Y]).astype(np.float32)
    m=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(m,quad(i).astype(np.int32),255); m=cv2.dilate(m,np.ones((1,151),np.uint8))
    m=cv2.GaussianBlur(m,(0,0),3).astype(np.float32)[...,None]/255; return (f*(1-m)+h*m).astype(np.float32)
def pair(a,b,i,j):
    ga,gb=G(a),G(b); f,g=dis.calc(ga,gb,guess(ga,gb)),dis.calc(gb,ga,guess(gb,ga))
    return plate(f,i,j),plate(g,j,i)
def mid(a,b,fab,fba,t):
    # flow at the in-between moment, found by a few fixed-point steps from each side
    def back(f,s):
        u=np.zeros_like(f)
        for _ in range(6): u=R(f,X-s*u[...,0],Y-s*u[...,1])
        return u
    ua,ub=back(fab,t),back(fba,1-t)
    pa=(X-t*ua[...,0],Y-t*ua[...,1]); pb=(X-(1-t)*ub[...,0],Y-(1-t)*ub[...,1])
    ia,ib=R(a,*pa),R(b,*pb)
    # trust the side whose two flows agree, and which lies inside its picture
    def bad(f,g,p):
        fx=R(f,*p); q=R(g,p[0]+fx[...,0],p[1]+fx[...,1]); e=np.hypot(*(fx+q).transpose(2,0,1))
        o=(p[0]<0)|(p[0]>W-1)|(p[1]<0)|(p[1]>H-1); return cv2.GaussianBlur(e+o*50,(0,0),2)
    wa=(1-t)/(0.3+bad(fab,fba,pa)); wb=t/(0.3+bad(fba,fab,pb)); w=(wa/(wa+wb))[...,None]
    return ia*w+ib*(1-w)
# check: rebuild a picture that exists from its two neighbours
if sys.argv[2]=="check":
    for i in (86,95):
        a,m,b=L(i-1),L(i),L(i+1); f=pair(a,b,i-1,i+1); o=np.clip(mid(a,b,*f,.5),0,255)
        print(i,"error",np.abs(o-m).mean().round(2),"plain blend",np.abs((a+b)/2-m).mean().round(2),"neighbour",np.abs(a-m).mean().round(2))
        Image.fromarray(np.hstack([m[:,960:],o[:,960:]]).astype(np.uint8)).save(rf"{sd}\chk{i}.png")
else:
    N,FLY,FROM=22,3.2,84
    t0=FLY*math.asin(FROM/96)/(math.pi/2); at=[96*math.sin(math.pi/2*(t0+(FLY-t0)*k/N)/FLY) for k in range(1,N)]
    cache={}
    lo,hi=map(int,sys.argv[3].split('-'))
    for k,p in enumerate(at):
        if not lo<=k<=hi: continue
        i=int(p)
        if i not in cache: a,b=L(i),L(i+1); cache={i:(a,b,*pair(a,b,i,i+1))}
        a,b,f,g=cache[i]; Image.fromarray(np.clip(mid(a,b,f,g,p-i),0,255).astype(np.uint8)).save(rf"{out}\settle_{k:02}.webp",quality=88,method=5)
    json.dump([round(p,4) for p in at],open(sd+r"\settle.json","w")); print([round(p,2) for p in at],sum(os.path.getsize(out+"\\"+f) for f in os.listdir(out))//1024,"KB")

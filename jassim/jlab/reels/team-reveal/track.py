import cv2,numpy as np,json
N=240
sift=cv2.SIFT_create(4000,contrastThreshold=0.01)
def feats(i):
    g=cv2.imread(f'f/{i:04d}.png',0); g=cv2.createCLAHE(3,(8,8)).apply(g)
    m=np.zeros_like(g); m[:900]=255
    return sift.detectAndCompute(g,m)
F=[feats(i) for i in range(1,N+1)]
bf=cv2.BFMatcher()
def match(a,b):
    p=bf.knnMatch(a[1],b[1],k=2); g=[x[0] for x in p if len(x)==2 and x[0].distance<.75*x[1].distance]
    if len(g)<8: return None,0
    A=np.float32([a[0][m.queryIdx].pt for m in g]);C=np.float32([b[0][m.trainIdx].pt for m in g])
    M,inl=cv2.estimateAffinePartial2D(A,C,method=cv2.RANSAC,ransacReprojThreshold=2.5,maxIters=5000)
    return M,int(inl.sum()) if inl is not None else 0
out=[]
for i in range(N):
    M,n=match(F[0],F[i]); M2,n2=match(F[-1],F[i])
    out.append(dict(i=i+1,s=float(np.hypot(M[0,0],M[1,0])) if M is not None else 0,t=[float(M[0,2]),float(M[1,2])] if M is not None else 0,n=n,M=M.tolist() if M is not None else None,s2=float(np.hypot(M2[0,0],M2[1,0])) if M2 is not None else 0,n2=n2,M2=M2.tolist() if M2 is not None else None))
json.dump(out,open('track.json','w'))
for o in out[::8]: print(o['i'],round(o['s'],3),[round(x) for x in o['t']] if o['t'] else 0,o['n'],'|',round(o['s2'],3),o['n2'])

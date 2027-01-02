import cv2,numpy as np,json,subprocess,sys
V=json.load(open('vo.json'));N=V['N']
def rd(f):
  c=cv2.VideoCapture(f);o=[]
  while 1:
    k,x=c.read()
    if not k:return o
    o.append(x)
A,B,C,D=[rd(x+'.mp4') for x in 'ABCD']
lc=cv2.VideoCapture('/home/user/jassim-almuhanna/jassim/jlab/brand/jlab-logo-anim-3s.mp4');LG=[]
while 1:
  k,x=lc.read()
  if not k:break
  LG.append(cv2.resize(x,(720,720),interpolation=cv2.INTER_AREA))
def zoom(x,s,cx=540,cy=1100):
  return cv2.warpAffine(x,np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]),(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
yy,xx=np.mgrid[:1920,:1080];vg=np.clip(1.25-np.hypot((xx-540)/900,(yy-1000)/1500),.45,1)[...,None].astype('f4')
yy,xx=np.mgrid[:720,:720];lm=np.clip((340-np.hypot(xx-360,yy-360))/14,0,1)[...,None].astype('f4')
def base(i):
  if i<108:return A[i]
  if i<237:return B[min(i-108,len(B)-1)]
  if i<252:
    k=min((i-236)/5,1);x=zoom(B[-1],1+.05*(1-(1-(i-236)/15)**2)).astype('f4');g=x.mean(2,keepdims=True)
    return (x*(1-.35*k)+g*.35*k)*(1-k+k*vg)
  if i<305:
    x=C[min(i-252,len(C)-1)]
    if i>=298: k=(i-297)/8;return x*(1-k)+D[0]*k
    return x
  return D[min(i-305,len(D)-1)]
def fr(i):
  b=np.asarray(base(i)).astype('f4');o=cv2.imread(f'ov/{i:04d}.png',-1).astype('f4')
  if o.shape[2]==3:o=np.dstack([o,np.full(o.shape[:2],255,'f4')])
  a=o[...,3:]/255;x=b*(1-a)+o[...,:3]*a
  t=i/24-15.72
  if t>0:
    l=LG[min(int(t*30),len(LG)-1)].astype('f4')*lm*min(t/.2,1);r=x[140:860,180:900];m=lm*min(t/.2,1);x[140:860,180:900]=r*(1-m)+LG[min(int(t*30),len(LG)-1)]*m
  return np.clip(x,0,255).astype('u1')
if len(sys.argv)>1:
  L=[int(x) for x in sys.argv[1].split(',')]
  T=[cv2.resize(fr(i),(300,533),interpolation=cv2.INTER_AREA) for i in L]
  while len(T)%7:T.append(T[0]*0)
  cv2.imwrite('sheet.png',np.vstack([np.hstack(T[j:j+7]) for j in range(0,len(T),7)]))
else:
  p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p vid.mp4'.split(),stdin=subprocess.PIPE)
  for i in range(N):p.stdin.write(fr(i).tobytes())
  p.stdin.close();p.wait()

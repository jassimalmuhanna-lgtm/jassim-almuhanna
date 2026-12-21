import onnxruntime as ort, numpy as np, subprocess
from PIL import Image, ImageFilter
W,H=1080,1920
s=ort.InferenceSession('/tmp/claude-0/s/409152755040/scratchpad/u2netp.onnx'); nm=s.get_inputs()[0].name
p=subprocess.Popen(['ffmpeg','-v','quiet','-i','seg/H.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
frames=[]; ALPHAS=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    frames.append(np.frombuffer(b,np.uint8).reshape(H,W,3))
print(len(frames))
def mask(fr):
    x=np.asarray(Image.fromarray(fr).resize((320,320)),np.float32)/255
    x=(x-[0.485,0.456,0.406])/[0.229,0.224,0.225]
    o=s.run(None,{nm:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]
    o=(o-o.min())/(o.max()-o.min()+1e-6)
    m=Image.fromarray((np.clip((o-0.35)/0.3,0,1)*255).astype(np.uint8)).resize((W,H),Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
    return np.asarray(m,np.float32)[...,None]/255
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','seg/H_crazy3.mp4'],stdin=subprocess.PIPE)
N=len(frames)
for i,fr in enumerate(frames):
    m=mask(fr); f=fr.astype(np.float32)
    # background: street (top part) blown up, with time-lapse trails of 5 frames
    acc=np.zeros_like(f)
    j=(i//3)*3
    for k in range(1): acc+=frames[min(N-1,j)].astype(np.float32)
    bg=Image.fromarray(np.clip(acc/1,0,255).astype(np.uint8))
    bl=np.asarray(bg.filter(ImageFilter.GaussianBlur(14)),np.float32)
    bg=np.asarray(bg,np.float32)
    yy=np.arange(H)[:,None,None]/H
    band=np.clip(np.abs(yy-0.24)/0.16-1,0,1)**0.8
    bg=bg*(1-band)+bl*band
    gr=bg.mean(2,keepdims=True); bg=np.clip(gr+(bg-gr)*1.55,0,255)
    bg=np.clip((bg-128)*1.12+132,0,255)
    # cake cut-out, grows into a giant
    t=i/(N-1); sc=1.0+0.9*(1-(1-min(1,t*2.2))**3)
    ys,xs=np.where(m[...,0]>0.5); cx,cy=xs.mean(),ys.max()
    cut=np.dstack([f,m[...,0]*255]).astype(np.uint8)
    im=Image.fromarray(cut,'RGBA'); nw,nh=int(W*sc),int(H*sc); im=im.resize((nw,nh),Image.BILINEAR)
    tx,ty=int(cx-cx*sc),int(cy-cy*sc)
    if i>=38:
        w=min(1,(i-38)/22); ph=(i-38)*0.55
        tx+=int(230*(w*w*(3-2*w))); ty-=int(abs(np.sin(ph))*40)
        im=im.rotate(4*np.sin(ph),resample=Image.BILINEAR,center=(cx*sc,cy*sc))
    layer=Image.new('RGBA',(W,H)); layer.paste(im,(tx,ty))
    L=np.asarray(layer,np.float32); a=L[...,3:4]/255
    ALPHAS.append(np.asarray(layer.split()[3].resize((540,960)),np.uint8))
    sh=np.asarray(layer.split()[3].filter(ImageFilter.GaussianBlur(30)),np.float32)[...,None]/255
    sh=np.roll(sh,25,0)
    out=bg*(1-0.55*sh)
    out=out*(1-a)+L[...,:3]*a
    enc.stdin.write(np.clip(out,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); np.savez_compressed('crz/cake_alpha.npz',a=np.stack(ALPHAS))

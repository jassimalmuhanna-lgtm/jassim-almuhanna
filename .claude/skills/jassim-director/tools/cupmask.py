import numpy as np
from PIL import Image, ImageFilter
def cup_mask(rgb):
    im=rgb.astype(float); r,g,b=im[...,0],im[...,1],im[...,2]
    m=((r>120)&(g<0.42*r)&(b<0.45*r)).astype(np.uint8)*255
    M=Image.fromarray(m).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    a=np.asarray(M)>128
    out=np.zeros_like(a)
    rows=np.where(a.sum(1)>40)[0]
    for y in rows:
        xs=np.where(a[y])[0]; out[y,xs.min():xs.max()+1]=True
    M=Image.fromarray(out.astype(np.uint8)*255).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3))
    return np.asarray(M,np.float32)/255
if __name__=='__main__':
    rgb=np.asarray(Image.open('i_last.png').convert('RGB'))
    m=cup_mask(rgb); ys,xs=np.where(m>0.5); print(xs.min(),xs.max(),ys.min(),ys.max(),(m>0.5).mean())
    Image.fromarray((m*255).astype(np.uint8)).resize((270,480)).save('cupmask.png')

from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
im=Image.open('img/msj8.jpg').convert('RGB'); a=np.asarray(im).astype(float)
out=a.copy(); mask=np.zeros(a.shape[:2])
for (x0,y0,x1,y1) in [(434,506,551,556),(582,503,684,570)]:
    reg=a[y0:y1,x0:x1]; lum=reg.mean(2)
    for r in range(y1-y0):
        row=reg[r]; dark=row[lum[r]<np.percentile(lum[r],45)]
        out[y0+r,x0:x1]=np.median(dark,0)
    mask[y0:y1,x0:x1]=1
m=Image.fromarray((mask*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.5))
m=np.asarray(m)[...,None]/255.
im=Image.fromarray((a*(1-m)+out*m).clip(0,255).astype('uint8'))
txt=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(txt)
f1=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',6)
fa=ImageFont.truetype('BalooBhaijaan2.ttf',24); fa.set_variation_by_axes([800]) if hasattr(fa,'set_variation_by_axes') else None
d.text((492,525),"SABAR AYOOB",font=f1,fill=(250,228,150,255),anchor='mm')
d.text((492,541),"RESTAURANT AND GRILLS",font=f2,fill=(235,235,235,255),anchor='mm')
d.text((633,532),"صبر ايوب",font=fa,fill=(252,252,252,255),anchor='mm',direction='rtl',language='ar',stroke_width=0)
glow=txt.filter(ImageFilter.GaussianBlur(3)); 
im=im.convert('RGBA'); im.alpha_composite(Image.fromarray((np.asarray(glow).astype(float)*[1,1,1,.8]).astype('uint8'))); im.alpha_composite(txt.filter(ImageFilter.GaussianBlur(.4)))
im=im.convert('RGB'); im.save('img/msj8_fix.jpg',quality=95)
im.crop((380,440,768,640)).resize((776,400)).save('img/sign2.jpg')

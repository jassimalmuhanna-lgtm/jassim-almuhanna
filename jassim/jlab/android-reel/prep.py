from PIL import Image,ImageDraw,ImageFilter
import numpy as np,io
def up(im): return im.resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,90,2))
a=Image.open('img/a2.png').convert('RGB'); A=up(a); A.save('as/photo.jpg',quality=93)
b=a.resize((100,178),Image.BILINEAR); f=io.BytesIO(); b.save(f,'JPEG',quality=12); b=Image.open(f).convert('RGB').resize((1080,1920),Image.BICUBIC)
Image.blend(b,b.convert('L').convert('RGB'),.35).save('as/blur.jpg',quality=90)
def crop(im): return up(im.crop((6,0,762,1344)))
crop(Image.open('img/sad.png')).save('as/sad.jpg',quality=93)
j=Image.open('img/j1.jpg').convert('RGB'); S=10; bx=(245,572,300,630); c=j.crop(bx).resize((550,580),Image.LANCZOS)
cov=Image.new('L',c.size,0); ImageDraw.Draw(cov).rounded_rectangle([222,34,408,285],25,fill=255); c.paste((47,37,28),(0,0),cov.filter(ImageFilter.GaussianBlur(7))); d=ImageDraw.Draw(c)
for x,y in((140,75),(136,140),(132,205)):
    for q,col in((29,(96,84,70)),(24,(7,7,10)),(13,(24,30,50))): d.ellipse([x-q,y-q,x+q,y+q],fill=col)
    d.ellipse([x-13,y-13,x-5,y-5],fill=(200,210,230))
d.ellipse([184,66,198,80],fill=(235,225,200)); j.paste(c.resize((55,58),Image.LANCZOS),bx[:2])
crop(j).save('as/joy.jpg',quality=93)
m=np.asarray(Image.open('img/m.jpg').convert('RGB')).astype(float); r,g,bl=m[...,0],m[...,1],m[...,2]
al=1-np.clip((g-np.maximum(r,bl)-6)/14,0,1); g2=np.minimum(g,np.maximum(r,bl)); o=np.dstack([r,g2,bl,al*255]).astype(np.uint8)
o=Image.fromarray(o); L=o.split()[3].filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7)); o.putalpha(L); o=o.crop(L.point(lambda v:255*(v>60)).getbbox()); o.save('as/mini.png'); print(o.size)
s=Image.open('../mr-j/mr-j-sheet.jpg').convert('RGB'); s.crop((0,0,908,1136)).resize((1080,1351),Image.LANCZOS).save('as/mrj.jpg',quality=93)
bg=Image.new('RGB',o.size,(200,60,60)); bg.paste(o,(0,0),o); bg.resize((300,int(300*o.size[1]/o.size[0]))).save('/tmp/m.png')

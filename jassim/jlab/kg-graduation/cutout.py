import cv2,numpy as np,sys
D=sys.argv[1]
im=cv2.imread('/home/user/jassim-almuhanna/jassim/jlab/abu-khalaf/abu-khalaf-sheet.jpg')
outs=[]
for name,(x0,x1) in dict(arms=(105,712),wave=(690,1385)).items():
    c=im[195:1330,x0:x1].copy(); h,w=c.shape[:2]
    # neighbour's tail / limbs outside main blob are removed by component filter
    m=np.full((h,w),cv2.GC_PR_BGD,np.uint8)
    b,g,r=[c[...,i].astype(int) for i in range(3)]
    warm=(r>b+8)|((r+g+b)>200)
    m[warm]=cv2.GC_PR_FGD
    bg=(b>r+14)&((r+g+b)<150); m[bg]=cv2.GC_PR_BGD
    m[:8]=0; m[:,:4]=0; m[:,-4:]=0; m[-6:]=0
    s=cv2.erode(warm.astype(np.uint8),np.ones((5,5)));m[s>0]=1
    r_=dict(arms=(100,470,395,760),wave=(195,490,470,760))[name]; m[r_[1]:r_[3],r_[0]:r_[2]]=1
    cv2.grabCut(c,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    a=((m==1)|(m==3)).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(a); a=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
    inv=1-a; n,l,st,_=cv2.connectedComponentsWithStats(inv)
    for i in range(1,n):
        if st[i,4]<9000 and c[l==i].sum(1).mean()>165: a[l==i]=1
    a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((5,5)))
    al=cv2.GaussianBlur(cv2.erode(a,np.ones((3,3)))*255,(0,0),1.3)
    o=np.dstack([c,al]); cv2.imwrite(f'{D}/cat-{name}.png',o[:745].astype(np.uint8))
    p=(c*(al[...,None]/255.)+np.array([90,200,120])*(1-al[...,None]/255.)); outs.append(p)
cv2.imwrite('cut.jpg',np.hstack(outs))

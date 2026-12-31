from PIL import Image,ImageFilter,ImageDraw
import numpy as np
from collections import deque
im=Image.open('logo/yt.jpg').convert('RGB');a=np.asarray(im).astype(int);h,w=a.shape[:2]
y,x=np.mgrid[0:h,0:w];ic=np.hypot(x-w/2,y-h/2)<w*.425
r,g,b=a[...,0],a[...,1],a[...,2];red=(r-np.maximum(g,b)>45)&(np.minimum(g,b)<95)
seen=np.zeros((h,w),bool);q=deque([(h//2+int(w*.36),w//2),(h//2-int(w*.36),w//2)])
for p in q: seen[p]=True
while q:
    i,j=q.popleft()
    for di,dj in((1,0),(-1,0),(0,1),(0,-1)):
        u,v=i+di,j+dj
        if 0<=u<h and 0<=v<w and not seen[u,v] and (red[u,v] and ic[u,v]): seen[u,v]=True;q.append((u,v))
m=(ic&~seen)
import cv2
n,L,st,_=cv2.connectedComponentsWithStats(m.astype('u1'));m=np.isin(L,[i for i in range(1,n) if st[i,4]>900 and st[i,1]>h*.1])
M=Image.fromarray((m*255).astype('u1')).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1))
o=im.convert('RGBA');o.putalpha(M);o=o.crop(M.point(lambda v:255 if v>128 else 0).getbbox());print(o.size);o.save('uv/logo.png')
t=Image.new('RGB',(o.width+40,o.height+40),(60,140,90));t.paste(o,(20,20),o);t.save('uv/logo_t.png')
import subprocess

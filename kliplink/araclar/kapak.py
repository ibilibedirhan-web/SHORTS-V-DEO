import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
FT=open('font.txt').read().strip();F=lambda z:ImageFont.truetype(FT,z)
W,H=1280,720
def P(n,j,h):
    B={'th_ser':.86}.get(n,1.05)
    a=np.load(f'seg/k_{n}.npy');a=a[min(j,len(a)-1)];im=Image.fromarray(a,'RGBA');im.putalpha(im.getchannel('A').point(lambda v:max(0,min(255,int((v-70)*1.7)))));im=im.crop(im.getchannel('A').point(lambda v:255 if v>100 else 0).getbbox());s=h/im.height;im=im.resize((int(im.width*s),h),Image.LANCZOS)
    r=ImageEnhance.Contrast(im.convert('RGB')).enhance(1.03);r=ImageEnhance.Color(r).enhance(1.1);r=ImageEnhance.Brightness(r).enhance(B);r=r.filter(ImageFilter.UnsharpMask(2,30,2));r.putalpha(im.getchannel('A'))
    p=16;o=Image.new('RGBA',(r.width+2*p,r.height+p),(0,0,0,0));m=Image.new('L',o.size,0);m.paste(r.getchannel('A'),(p,p));o.paste((255,255,255,255),(0,0),m.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(1.5)));o.paste(r,(p,p),r);return o
y,x=np.mgrid[0:H,0:W];an=np.arctan2(y-400,x-640);r=(np.sin(an*14)>0)[...,None];d=np.clip(np.hypot(x-640,y-400)/820,0,1)[...,None]
im=Image.fromarray(np.clip((np.array([255,205,40])*(1-d)+np.array([240,60,30])*d)*(1-.10*r),0,255).astype('u1'))
def yap(n,cx,h,j,dy=0):
    q=P(n,j,h);sh=Image.new('RGBA',q.size,(0,0,0,0));sh.putalpha(q.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*.5)));p=(int(cx-q.width/2),H-q.height+dy);im.paste(Image.new('RGB',q.size,'black'),(p[0]+10,p[1]+8),sh);im.paste(q,p,q)
yap('th_ser',235,520,6,20);yap('th_rra',1065,490,8,14);yap('th_eray',610,525,3,20)
def t(s,cx,cy,z,f,rot):
    l=Image.new('RGBA',(1500,320),(0,0,0,0));d=ImageDraw.Draw(l);d.text((756,168),s,font=F(z),fill='black',anchor='mm',stroke_width=20);d.text((750,160),s,font=F(z),fill='black',anchor='mm',stroke_width=17);d.text((750,160),s,font=F(z),fill=f,anchor='mm');l=l.rotate(rot,Image.BICUBIC);im.paste(l,(int(cx-750),int(cy-160)),l)
t('KICK KOMİK ANLAR',640,100,118,'white',2)
d=ImageDraw.Draw(im);d.rounded_rectangle((6,6,W-7,H-7),20,outline='#53FC18',width=14)
im.save('/tmp/claude-0/s/421726882826/scratchpad/klipler/uzun-video-kapak.jpg',quality=93)

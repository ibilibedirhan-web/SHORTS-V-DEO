import numpy as np,subprocess,wave,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FT=open('font.txt').read().strip();F=lambda z:ImageFont.truetype(FT,z)
W,H,FPS=1080,1920,30;SD=2.4;N=int(SD*FPS);FIN=5.0;SR=48000
def glow(txt,z,col,gl,blur=26,size=None):
    f=F(z);b=f.getbbox(txt,anchor='mm');w=b[2]-b[0]+160;h=b[3]-b[1]+160
    g=Image.new('RGBA',(w,h),(*gl,0));d=ImageDraw.Draw(g);d.text((w/2-(b[0]+b[2])/2,h/2-(b[1]+b[3])/2),txt,font=f,fill=(*gl,255),anchor='mm');g=g.filter(ImageFilter.GaussianBlur(blur))
    # gold gradient
    m=Image.new('L',(w,h),0);ImageDraw.Draw(m).text((w/2-(b[0]+b[2])/2,h/2-(b[1]+b[3])/2),txt,font=f,fill=255,anchor='mm')
    t=np.linspace(0,1,h)[:,None,None];c=(np.array([255,244,190])*(1-t)+np.array(col)*t)*np.ones((h,w,1))
    e=ImageDraw.Draw(g);e.text((w/2-(b[0]+b[2])/2,h/2-(b[1]+b[3])/2),txt,font=f,fill=(0,0,0,255),anchor='mm',stroke_width=9,stroke_fill=(20,10,0,255))
    g.paste(Image.fromarray(c.astype('uint8')),(0,0),m);return g
nums=[glow(str(k),420,(255,150,20),(255,140,0)) for k in (5,4,3,2,1)]
lab=glow("2027'YE KALAN SON SANİYELER",52,(255,190,60),(0,0,0),12)
wm=Image.new('RGBA',(460,60));ImageDraw.Draw(wm).text((230,30),'@raynaxclips',font=F(38),fill=(255,255,255,190),stroke_width=2,stroke_fill=(0,0,0,120),anchor='mm')
def kick(c):
    b=Image.new('RGBA',(620,64),(0,0,0,205));d=ImageDraw.Draw(b);d.text((24,32),'KICK',font=F(38),fill='#53FC18',anchor='lm');d.text((150,32),'KICK.COM/'+c,font=F(30),fill='white',anchor='lm');return b
ks=[kick(c) for c in('ERAY','RRAENEE','ERAY','EBONIVON','AHMETTURKU')]
o='out/yilbasi-2027-geri-sayim.mp4'
P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','seg/ny.mp4'],stdin=subprocess.PIPE)
def put(im,s,cx,cy,sc=1,al=1):
    if sc!=1: s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR)
    if al<1: s=s.copy();s.putalpha(s.getchannel('A').point(lambda v:int(v*al)))
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def shake(a,n): return a
for k in range(5):
    R=subprocess.run(['ffmpeg','-v','error','-i',f'seg/mt{k+1}.mov','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    A=np.frombuffer(R,np.uint8).reshape(-1,H,W,3)
    for i in range(N):
        im=Image.fromarray(A[min(i,len(A)-1)]); t=i/FPS
        z=1+.10*math.exp(-t*7)+.012*t
        if z>1.003: im=im.resize((int(W*z),int(H*z)),Image.BILINEAR);x=(im.width-W)//2;y=(im.height-H)//2;im=im.crop((x,y,x+W,y+H))
        put(im,lab,W/2,150);put(im,wm,W/2+20*math.sin((k*SD+t)*1.3),232)
        s=1+1.6*math.exp(-t*11);put(im,nums[k],W/2,800,s*(1-.12*min(1,t/SD)),min(1,.25+t*8)*(1 if t<SD-.5 else max(0,(SD-t)/.5)))
        put(im,ks[k],W/2,1800)
        if i<3: im=Image.blend(im,Image.new('RGB',(W,H),'white'),.65*(1-i/3))
        P.stdin.write(im.tobytes())
rng=np.random.default_rng(7)
# fireworks at half res additive
hw,hh=W//2,H//2;parts=[]
bursts=[(0,.5,.24)]+[(x,rng.uniform(.12,.88),rng.uniform(.08,.36)) for x in np.arange(.25,3.9,.24)]
cols=np.array([[255,200,60],[255,70,110],[90,190,255],[130,255,120],[255,140,40],[220,120,255]])
B=[]
for b in bursts:
    n=170;a=rng.uniform(0,2*np.pi,n);r=rng.uniform(.25,1,n)**.5*rng.uniform(300,460);B.append((b[0],b[1]*hw,b[2]*hh,np.cos(a)*r,np.sin(a)*r,cols[rng.integers(6)]*.75+64,rng.uniform(1.0,1.9)))
big=glow('2027',380,(255,150,20),(255,140,0),40);my=glow('MUTLU YILLAR',112,(255,190,70),(255,120,0),24);ask=Image.new('RGBA',(1000,80));ImageDraw.Draw(ask).text((500,40),'Yeni yıldan dileğin ne? Yorumlara yaz',font=F(42),fill='white',anchor='mm',stroke_width=3,stroke_fill='black')
grad=(np.linspace(0,1,hh)[:,None,None]*np.array([40,18,60])+np.array([6,5,20])).repeat(hw,1)
last=np.asarray(Image.fromarray(A[-1]).resize((hw,hh)).filter(ImageFilter.GaussianBlur(9))).astype(float)
buf=np.zeros((hh,hw,3))
for i in range(int(FIN*FPS)):
    t=i/FPS;buf*=.86
    for t0,x,y,vx,vy,c,l in B:
        a=t-t0
        if 0<=a<l:
            for sub in (0,.011,.022):
                q=a+sub;d=(1-math.exp(-2.6*q))/2.6;px=(x+vx*d).astype(int);py=(y+vy*d+55*q*q).astype(int);f=(1-a/l)**1.3
                for dx,dy,g in((0,0,1),(1,0,.6),(0,1,.6),(1,1,.4)):
                    m=(px+dx>=0)&(px+dx<hw)&(py+dy>=0)&(py+dy<hh);np.add.at(buf,(py[m]+dy,px[m]+dx),c*f*g*.8)
    fr=grad+last*.16*max(0,1-t/3)+np.minimum(buf,400)
    im=Image.fromarray(np.clip(fr,0,255).astype('uint8')).resize((W,H),Image.BICUBIC)
    s=1+1.8*math.exp(-t*9)+.02*math.sin(t*4);put(im,big,W/2,930,s*.98)
    if t>.35: put(im,my,W/2,1180,1+.7*math.exp(-(t-.35)*10),min(1,(t-.35)*6))
    if t>1.6: put(im,ask,W/2,1420,1,min(1,(t-1.6)*3))
    put(im,wm,W/2,1520)
    if i<6: im=Image.blend(im,Image.new('RGB',(W,H),'white'),1-i/6)
    P.stdin.write(im.tobytes())
P.stdin.close();P.wait()
T=5*SD+FIN;n=int(T*SR);mix=np.zeros((n,2));mus=np.zeros(n)
def rd(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).reshape(-1,2).astype(float)
for k in range(5):
    a=rd(f'seg/mt{k+1}.mov')[:int(SD*SR)];a=a/(np.sqrt((a**2).mean())+1e-6)*.11;a=np.tanh(a);e=np.ones(len(a));e[:500]=np.linspace(0,1,500);e[-1500:]=np.linspace(1,0,1500);s=int(k*SD*SR);mix[s:s+len(a)]+=a*e[:,None]
def add(s,at,g):
    j=int(at*SR);s=s[:max(0,n-j)];mus[j:j+len(s)]+=s*g
def tt(d): return np.arange(int(d*SR))/SR
def boom(d=1.2,f=48): t=tt(d);return np.sin(2*np.pi*(f*t+9*(1-np.exp(-t*18))))*np.exp(-t*4.5)
def tick(): t=tt(.12);return np.sin(2*np.pi*1500*t)*np.exp(-t*60)
def pad(fs,d): t=tt(d);e=np.minimum(1,t/.15)*np.minimum(1,(d-t)/.4);return sum(np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t+.3)+.3*np.sin(2*np.pi*f*1.004*t) for f in fs)*e/len(fs)
C=[[130.8,196,261.6],[110,164.8,261.6],[87.3,174.6,261.6],[98,196,246.9],[98,196,293.7]]
for k in range(5):
    add(boom(),k*SD,.5);add(pad(C[k],SD),k*SD,.05+.012*k)
    for j in range(4): add(tick(),k*SD+j*SD/4,.05+.012*k)
t=tt(1.8);add(rng.normal(0,1,len(t))*(t/1.8)**3,5*SD-1.8,.09)
S=5*SD;add(boom(2.2,40),S,.8);add(pad([130.8,196,261.6,329.6,392,523.3],FIN),S,.13)
for i,f in enumerate([523.3,659.3,784,1046.5,784,1046.5,1318.5,1568]):
    t=tt(1.2);add(np.sin(2*np.pi*f*t)*np.exp(-t*4),S+.2+i*.22,.07)
for b in bursts:
    t=tt(.7);x=rng.normal(0,1,len(t));x=np.convolve(x,np.ones(24)/24,'same');add(x*np.exp(-t*8),S+b[0],.45);t=tt(.6);add(rng.normal(0,1,len(t))*(rng.random(len(t))>.995)*np.exp(-t*4),S+b[0]+.25,.18)
mix+=mus[:,None]
v=rd('seg/mutlu.wav');v=v/np.abs(v).max()*.75;j=int((S+.55)*SR);v=v[:n-j];mix[j:j+len(v)]+=v
fd=int(.4*SR);mix[-fd:]*=np.linspace(1,0,fd)[:,None];mix=np.tanh(mix)
w=wave.open('seg/ny.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32000).astype('<i2').tobytes());w.close()
subprocess.run(['ffmpeg','-v','error','-y','-i','seg/ny.mp4','-i','seg/ny.wav','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o])
subprocess.run(['ffmpeg','-v','error','-y','-i',o,'-vf','fps=10/17,scale=300:-1,tile=6x2','-frames:v','1','f/o_ny.jpg'])

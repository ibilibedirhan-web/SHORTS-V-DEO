import numpy as np,subprocess,wave,math,sys
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FT=open('font.txt').read().strip();F=lambda z:ImageFont.truetype(FT,z)
W,H,FPS,B=1080,1920,30,14
# ad, satirlar, renk1, renk2, kick, donme
SC=[('eray',['ERAY'],'#FF2E63','#FFD400','ERAY'),('bocek',['HAMAM','BÖCEĞİ'],'#FFD400','#101010',''),('rra',['RRAENEE'],'#5B2EFF','#19E3FF','RRAENEE'),
('kf',['KF'],'#00C853','#FFFFFF','ERAY'),('ebo',['EBONIVON'],'#FF6A00','#7A00FF','EBONIVON'),('ahm',['AHMET','TÜRKÜ'],'#0091FF','#FF2E63','AHMETTURKU')]
IN=[("2026'DA",'eray','#FF2E63'),('BİZİ EN ÇOK','ebo','#5B2EFF'),('KİM','ahm','#FFD400'),('GÜLDÜRDÜ?','bocek','#00C853')]
def rgb(c): return tuple(int(c[i:i+2],16) for i in(1,3,5))
def lum(c): r,g,b=rgb(c);return .3*r+.59*g+.11*b
def text(t,w,h,fill,outline=None):
    f=F(300);b=f.getbbox(t);im=Image.new('L',(b[2]-b[0]+20,b[3]-b[1]+20),0);ImageDraw.Draw(im).text((10-b[0],10-b[1]),t,font=f,fill=255)
    im=im.resize((w,h),Image.LANCZOS);o=Image.new('RGBA',(w,h),(*rgb(fill),0));o.putalpha(im)
    return o
def load(n,cnt):
    A=np.load(f'seg/k_{n}.npy',mmap_mode='r')[:cnt];a=np.clip((A[...,3].astype(float)-110)/90,0,1)
    if n=='ekip': a=np.clip((A[...,3].astype(float)-215)/35,0,1)
    if n=='bocek': a[:,:,:int(960*.2)]=0
    c=a.mean(0);xs=np.where(c.max(0)>.5)[0];ys=np.where(c.max(1)>.5)[0];x0,x1,y0=xs[0],xs[-1],ys[0]
    x0=max(0,x0-30);x1=min(960,x1+30);y0=max(0,y0-40);return A,a,(x0,y0,x1)
def person(A,a,bb,i,w):
    x0,y0,x1=bb;f=A[i][y0:,x0:x1,:3];m=Image.fromarray((a[i][y0:,x0:x1]*255).astype('u1'));s=w/(x1-x0);sz=(w,int(m.height*s))
    pad=30;P=Image.new('RGBA',(sz[0]+2*pad,sz[1]+pad),(0,0,0,0));m=m.resize(sz,Image.BICUBIC);M=Image.new('L',P.size,0);M.paste(m,(pad,pad))
    q=M.resize((P.width//4,P.height//4)).point(lambda v:255 if v>110 else 0).filter(ImageFilter.MaxFilter(7)).resize(P.size,Image.BICUBIC).point(lambda v:max(0,min(255,(v-90)*3)))
    # tabana kadar uzat
    P.paste((255,255,255,255),(0,0),q);P.paste(Image.fromarray(f).resize(sz,Image.LANCZOS),(pad,pad),m);return P
yy,xx=np.mgrid[0:H//4,0:W//4]
def bg(c,t,cx=.5,cy=.62):
    an=np.arctan2(yy-H/4*cy,xx-W/4*cx)+t*.35;r=(np.sin(an*12)>0)*1.;d=np.hypot(yy-H/4*cy,xx-W/4*cx)/(H/4);k=np.array(rgb(c),float)
    im=k*(.92+.16*r[...,None])*(1.12-.45*d[...,None]);return Image.fromarray(np.clip(im,0,255).astype('u1')).resize((W,H),Image.BICUBIC)
yf,xf=np.mgrid[0:H,0:W];DOT=np.clip((np.hypot((xf%24)-12,(yf%24)-12)<(1.5+7.5*np.clip((yf-900)/1000,0,1)))*1.,0,1)
DOTI=Image.fromarray((DOT*46).astype('u1'))
def paste(im,s,cx,by,sc=1,rot=0):
    if rot: s=s.rotate(rot,Image.BICUBIC,expand=True)
    if sc!=1: s=s.resize((int(s.width*sc),int(s.height*sc)),Image.BILINEAR)
    im.paste(s,(int(cx-s.width/2),int(by-s.height)),s)
def tag(c):
    b=Image.new('RGBA',(620,76),(0,0,0,255));d=ImageDraw.Draw(b);w=0
    d.text((26,38),'KICK',font=F(42),fill='#53FC18',anchor='lm');d.text((160,38),'KICK.COM/'+c,font=F(32),fill='white',anchor='lm');return b.crop((0,0,int(190+d.textlength('KICK.COM/'+c,font=F(32))),76))
WM=Image.new('RGBA',(460,60));ImageDraw.Draw(WM).text((230,30),'@raynaxclips',font=F(36),fill=(255,255,255,215),stroke_width=3,stroke_fill=(0,0,0,150),anchor='mm')
def post(im,j,n,T):
    a=None
    if j<2: a=(130,50)[j]
    elif j>=n-2: a=(40,110)[j-(n-2)]
    if a:
        x=np.asarray(im.resize((W//2,H//2))).astype(np.float32);k=a//2;c=np.cumsum(np.concatenate([x[:,:1].repeat(k,1),x,x[:,-1:].repeat(k,1)],1),1);x=(c[:,k*1:k+W//2+0]-0*c[:,:W//2]);x=(c[:,k:k+W//2]-c[:,:W//2])/k;im=Image.fromarray(np.clip(x,0,255).astype('u1')).resize((W,H),Image.BILINEAR)
    if j<3:
        x=np.asarray(im).copy();s=(18,12,6)[j];x[:,:,0]=np.roll(x[:,:,0],s,1);x[:,:,2]=np.roll(x[:,:,2],-s,1);im=Image.fromarray(x)
    im.paste(WM,(int(W/2-230+22*math.sin(T/16)),60),WM);return im
def writer(o): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-crf','16','-preset','veryfast','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
ease=lambda t:1-math.exp(-t*.55)*math.cos(t*.55)
def scene(k):
    P=writer(f'seg/e{k}.mp4')
    if k==0:
        for q,(w,n,c) in enumerate(IN):
            A,a,bb=load(n,B);t=text(w,1000,380 if len(w)>4 else 560,'#101010' if lum(c)>150 else '#FFFFFF')
            for j in range(B):
                T=q*B+j;im=bg(c,T/30);im.paste((0,0,0),(0,0),DOTI);e=ease(j+1) if (q or j) else 1
                sc=1+(.35 if q else 0)*math.exp(-j*.6);s=t.resize((int(t.width*sc),int(t.height*sc)));im.paste(s,(int(W/2-s.width/2),int(520-s.height/2)),s)
                paste(im,person(A,a,bb,j,1000),W/2,H+30+(1-e)*500,1,(-3,3)[q%2]);P.stdin.write(post(im,j if T else 9,B,T).tobytes())
    elif k<=6:
        n,L,c1,c2,kc=SC[k-1];N=4*B;A,a,bb=load(n,N);pw={'eray':1120,'bocek':1120,'rra':1500,'kf':1330,'ebo':1420,'ahm':1420}[n];tg=tag(kc) if kc else None
        for j in range(N):
            T=k*N+j;b,p=divmod(j,B);c=(c1,c2)[(b//2)%2] if b<4 else c1;c=(c1,c1,c2,c2)[b];tc='#101010' if lum(c)>150 else '#FFFFFF'
            im=bg(c,T/30);im.paste((0,0,0),(0,0),DOTI);h=760//len(L) if len(L)>1 else (720 if len(L[0])<5 else 560)
            pl=math.exp(-p*.35);ph=pl*.07+(.5*math.exp(-j*.5))
            hh=person(A,a,bb,j,pw);top=H-hh.height;y=max(150,min(230,top-200))
            for r,l in enumerate(L):
                s=text(l,1020,h-20,tc);s=s.resize((int(s.width*(1+ph)),int(s.height*(1+ph))));im.paste(s,(int(W/2-s.width/2+(1-ease(j+1))*(-900 if r%2 else 900)),int(y+r*h+h/2-s.height/2)),s)
            y2=y+len(L)*h;g=text(' '.join(L),1020,170,tc);g.putalpha(g.getchannel('A').point(lambda v:v*95//255))
            r=0
            while y2+r*185<H: im.paste(g,(int(30+(20 if r%2 else -20)*math.sin(T/9)),y2+r*185),g);r+=1
            e=ease(j+1);paste(im,hh,W/2,H+30+(1-e)*900,1+.05*pl+.0012*j,(-2.5,2.5)[k%2]*(1-2*((b//2)%2)))
            if tg: im.paste(tg,(int(W/2-tg.width/2),1700),tg)
            P.stdin.write(post(im,j,N,T).tobytes())
    else:
        N=9*B;A,a,bb=load('ekip',75);g=np.random.default_rng(3);cf=[(g.uniform(0,W),g.uniform(-1900,-20),g.uniform(12,24),g.uniform(-3,3),g.uniform(16,34),['#FFD400','#FF2E63','#19E3FF','#FFFFFF','#53FC18'][g.integers(5)],g.uniform(0,6)) for _ in range(190)]
        t=text('2027',1040,800,'#FFD400');sh=text('2027',1040,800,'#FF2E63');my=text('MUTLU YILLAR',960,190,'#FFFFFF');mb=Image.new('RGBA',(1020,250),(255,46,99,255));mb.paste(my,(30,30),my)
        ask=Image.new('RGBA',(900,84),(0,0,0,255));ImageDraw.Draw(ask).text((450,42),'En çok kim güldürdü? Yoruma yaz',font=F(44),fill='white',anchor='mm')
        for j in range(N):
            T=7*4*B+j;p=j%B;pl=math.exp(-p*.35);im=bg('#1B0B4B',T/30);im.paste((0,0,0),(0,0),DOTI);sc=1+1.2*math.exp(-j*.45)+.05*pl
            for s0,o in((sh,16),(t,0)): s=s0.resize((int(s0.width*sc),int(s0.height*sc)));im.paste(s,(int(W/2-s.width/2+o),int(620-s.height/2+o)),s)
            i=j%148;i=i if i<74 else 147-i
            paste(im,person(A,a,bb,i,1120),W/2,1560+(1-ease(max(0,j-3)+1))*900,1+.03*pl)
            if j>B-1: q=j-B;paste(im,mb,W/2,1720,1+.8*math.exp(-q*.6)+.02*pl,-3)
            if j>4*B: paste(im,ask,W/2,1845,1+.5*math.exp(-(j-4*B)*.6))
            d=ImageDraw.Draw(im)
            for x,y,v,vx,z,c,f in cf:
                Y=y+v*(j+8)*1.6;X=(x+vx*j+20*math.sin(j/8+f))%W;w=z*abs(math.cos(j/5+f))+3
                if -40<Y<H: d.rectangle((X-w/2,Y-z/3,X+w/2,Y+z/3),fill=c)
            P.stdin.write(post(im,j,N+9,T).tobytes())
    P.stdin.close();P.wait()
def audio():
    SR=48000;bt=B/FPS;TT=(28*B+9*B)/FPS;n=int(TT*SR);mus=np.zeros(n);lau=np.zeros(n);rg=np.random.default_rng(1)
    tt=lambda d:np.arange(int(d*SR))/SR
    def add(b,s,at,g):
        j=int(round(at*SR));s=s[:max(0,n-j)];b[j:j+len(s)]+=s*g
    def kick():t=tt(.4);return np.tanh(3*np.sin(2*np.pi*(46*t+7*(1-np.exp(-t*32))))*np.exp(-t*8))
    def clap():t=tt(.22);x=rg.normal(0,1,len(t));x=x-np.convolve(x,np.ones(12)/12,'same');return x*np.exp(-t*22)
    def hat():t=tt(.05);return np.diff(rg.normal(0,1,len(t)+1))*np.exp(-t*80)
    def bass(f,d):t=tt(d);x=np.sin(2*np.pi*f*t+.8*np.exp(-t*20));return np.tanh(3.2*x)*np.minimum(1,(d-t)/.03)*np.exp(-t*1.2)
    def bell(f):
        t=tt(.34);sq=lambda f:sum(np.sin(2*np.pi*f*k*t)/k for k in(1,3,5,7));return np.tanh(1.6*(sq(f)+.8*sq(f*1.482)))*np.exp(-t*11)
    N0=dict(a=440,c=523.3,d=587.3,e=659.3,g=784,A=880,G=392);mel='a.a.c.a.e.d.c.G.a.a.c.e.g.e.d.c.';bs=[55,55,65.4,49]
    for bar in range(9):
        t0=bar*4*bt;L=4
        for b in range(L):
            if t0+b*bt>=TT-.8: break
            add(mus,kick(),t0+b*bt,.62);
            if b%2: add(mus,clap(),t0+b*bt,.2)
            for h in range(4): add(mus,hat(),t0+(b+h/4)*bt,.035 if h%2 else .055)
            if bar: add(mus,bass(bs[bar%4],bt*.5),t0+(b+.5)*bt,.3)
        for i in range(16):
            c=mel[(bar%2)*16+i]
            if c!='.' and t0+i*bt/4<TT-.8: add(mus,bell(N0[c]),t0+i*bt/4,.085 if bar else .06)
    t=tt(1.4);add(mus,rg.normal(0,1,len(t))*(t/1.4)**3,28*bt-1.4,.12);t=tt(1.6);add(mus,rg.normal(0,1,len(t))*np.exp(-t*3),28*bt,.13);add(mus,rg.normal(0,1,len(t))*np.exp(-t*4),4*bt,.09)
    import glob
    K=glob.glob('m/*DEQV3HQ0.mp4')[0]
    def rd(p,ss,d): r=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(d),'-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(r,np.float32).astype(float)
    for k,(p,ss) in enumerate([(K,14.4),('v_hb2.mp4',36.4),('v_rra_veda.mp4',81.4),(K,17.6),('v_hb2.mp4',38),('v_ahmk.mp4',19.5)]):
        x=rd(p,ss,4*bt);x=np.tanh(x/(np.sqrt((x**2).mean())+1e-6)*.16);x[:400]*=np.linspace(0,1,400);x[-1500:]*=np.linspace(1,0,1500);add(lau,x,(k+1)*4*bt,1)
    v=rd('seg/mutlu.wav',0,3.2);v=v/np.abs(v).max()*.8;add(lau,v,28*bt+.5,1)
    e=np.convolve(np.abs(lau),np.ones(4800)/4800,'same');x=np.tanh(mus*(1-.45*np.minimum(1,e*6))*.9+lau);f=int(.35*SR);x[-f:]*=np.linspace(1,0,f)
    w=wave.open('seg/e.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*31000).astype('<i2').tobytes());w.close()
if __name__=='__main__':
    ks=[int(x) for x in sys.argv[1:]] or list(range(8))
    with Pool(4) as p: r=p.apply_async(audio);p.map(scene,sorted(ks,reverse=True),1);r.get()
    open('seg/e.txt','w').write(''.join(f"file 'e{k}.mp4'\n" for k in range(8)))
    subprocess.run('ffmpeg -v error -y -f concat -safe 0 -i seg/e.txt -i seg/e.wav -c:v copy -af loudnorm=I=-13:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -movflags +faststart out/yilbasi-2027-edit.mp4',shell=True)

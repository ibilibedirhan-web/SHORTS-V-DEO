import numpy as np,subprocess,wave,math,sys,random
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FT=open('font.txt').read().strip();F=lambda z:ImageFont.truetype(FT,z)
W,H,FPS=1080,1920,30;CW,CH,CX,CY=980,1078,50,390
# ad, kick, dosya, bas, sure, kirpma(w,h), [(t,x,y)]
S=[('ERAY','ERAY','nyv/eray.mp4',25.5,9.9,(227,250),[(0,138,1)]),
('NARU','NARU','nyv/naru.mp4',13.1,4.2,(269,296),[(0,112,783)]),
('KILLAYDA','KILLAYDA','nyv/kil.mp4',15.4,4.7,(800,880),[(0,240,120)]),
('EBONIVON','EBONIVON','nyv/ebo.mp4',16.3,7.4,(620,682),[(0,763,300)]),
('HOLYTHOTH','HOLYTHOTH','nyv/holy.mp4',21.8,5.2,(214,235),[(0,1580,845)]),
('ÇİĞDEM','CIGDEMT','nyv/cig.mp4',21.1,10.0,(800,880),[(0,700,130)]),
('HYPE','HYPE','nyv/hype.mp4',14.2,4.2,(232,255),[(0,100,1)]),
('RRAENEE','RRAENEE','v_rra_veda.mp4',51.9,6.1,(249,274),[(0,120,213)]),
('BONESAURES','BONESAURES','nyv/bon.mp4',21.15,2.95,(818,900),[(0,440,180)]),
('BATUHAN FURKAN','BATUHANFURKAN5','nyv/bat2.mp4',7.9,2.6,(232,255),[(0,1565,362)]),
('UMURAFANN','UMURAFANN','nyv/umu.mp4',38.1,4.4,(727,800),[(0,850,280)]),
('CAVS','CAVS','nyv/cavs2.mp4',16.3,1.85,(727,800),[(0,745,280)]),
('ERAY','ERAY','nyv/eray.mp4',41.25,3.0,(227,250),[(0,138,1)])]
OUT=5.2;N=[round(s[4]*FPS) for s in S];ST=np.cumsum([0]+N);TOT=ST[-1]/FPS+OUT
rnd=random.Random(4)
def bgmake():
    y,x=np.mgrid[0:H,0:W];d=np.clip(np.hypot((x-W/2)/900,(y-900)/1300),0,1)[...,None]
    return Image.fromarray((np.array([196,28,46])*(1-d)+np.array([88,4,20])*d).astype('u1'))
BG=bgmake()
LC=['#FFD54A','#3BFF7A','#FFFFFF','#FF5A4E','#58C6FF']
def lights(im,ph,x0,y0,x1,y1,n):
    d=ImageDraw.Draw(im,'RGBA');P=[]
    per=2*(x1-x0+y1-y0);k=0
    for i in range(n):
        s=i*per/n
        if s<x1-x0: p=(x0+s,y0)
        elif s<x1-x0+y1-y0: p=(x1,y0+s-(x1-x0))
        elif s<2*(x1-x0)+y1-y0: p=(x1-(s-(x1-x0)-(y1-y0)),y1)
        else: p=(x0,y1-(s-2*(x1-x0)-(y1-y0)))
        P.append(p)
    d.line(P+[P[0]],fill='#0E5A2C',width=16);d.line(P+[P[0]],fill='#1F8A45',width=7)
    for i,(x,y) in enumerate(P):
        c=tuple(int(LC[i%5][j:j+2],16) for j in(1,3,5));on=(i+ph)%3!=0
        if on: d.ellipse((x-24,y-24,x+24,y+24),fill=c+(60,));d.ellipse((x-17,y-17,x+17,y+17),fill=c+(90,))
        r=10;d.ellipse((x-r,y-r,x+r,y+r),fill=(c if on else tuple(int(v*.45) for v in c))+(255,))
def ttext(im,t,cx,cy,z,fill,st=0,sf='#000',mw=960):
    d=ImageDraw.Draw(im)
    while d.textlength(t,font=F(z))>mw: z-=4
    d.text((cx,cy+6),t,font=F(z),fill=(0,0,0),anchor='mm',stroke_width=st);d.text((cx,cy),t,font=F(z),fill=fill,anchor='mm',stroke_width=st,stroke_fill=sf)
def base(ph):
    im=BG.copy();ttext(im,'YAYINCILARDAN',W/2,190,62,'#FFFFFF',4);ttext(im,'YENİ YIL DİLEKLERİ',W/2,276,92,'#FFD54A',5)
    lights(im,ph,CX-8,CY-8,CX+CW+8,CY+CH+8,46);return im
SN=[(rnd.random()*W,rnd.random()*H,rnd.choice([3,4,5,7,9]),rnd.uniform(60,170),rnd.random()*6) for _ in range(90)]
def snow(im,T,OUTF=0):
    d=ImageDraw.Draw(im,'RGBA')
    for x,y,r,v,p in SN:
        X=(x+30*math.sin(T*.8+p))%W;Y=(y+v*T)%(H+40)-20
        if CX<X<CX+CW and CY<Y<CY+CH or 50<X<1030 and 130<Y<345 or 180<X<900 and 1490<Y<1810 or OUTF and 100<X<980 and 150<Y<1810: continue
        d.ellipse((X-r,Y-r,X+r,Y+r),fill=(255,255,255,190))
MASK=Image.new('L',(CW,CH),0);ImageDraw.Draw(MASK).rounded_rectangle((0,0,CW-1,CH-1),34,fill=255)
WM='@raynaxclips'
def pill(n,k):
    f=F(74);b=Image.new('RGBA',(1000,190),(0,0,0,0));d=ImageDraw.Draw(b);w=max(d.textlength(n,font=f),d.textlength('KICK.COM/'+k,font=F(34)))+90;x=500-w/2
    d.rounded_rectangle((x,4,x+w,186),30,fill='#FFFFFF');d.text((500,72),n,font=f,fill='#B80F2A',anchor='mm');d.rounded_rectangle((x+16,124,x+w-16,176),18,fill='#101010');d.text((500,150),'KICK.COM/'+k,font=F(34),fill='#53FC18',anchor='mm');return b
def wr(o): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
ease=lambda t:1-math.exp(-t*.45)*math.cos(t*.5)
def seg(k):
    n,ki,f,ss,du,(cw,ch),K=S[k];B=[base(p) for p in range(3)];pl=pill(n,ki);o=wr(f'nyv/o{k}.mp4')
    if len(K)==1: vf=f'fps=30,crop={cw}:{ch}:{K[0][1]}:{K[0][2]},scale={CW}:{CH}:flags=lanczos,unsharp=5:5:0.6';sz=(CW,CH)
    else: vf='fps=30';sz=(1920,1080)
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',str(ss),'-i',f,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE);last=None
    for j in range(N[k]):
        r=p.stdout.read(sz[0]*sz[1]*3)
        if len(r)==sz[0]*sz[1]*3: last=Image.frombytes('RGB',sz,r)
        fr=last;t=j/30
        if len(K)>1:
            x=np.interp(t,[a[0] for a in K],[a[1] for a in K]);y=np.interp(t,[a[0] for a in K],[a[2] for a in K]);fr=last.resize((CW,CH),Image.LANCZOS,box=(x,y,x+cw,y+ch))
        T=(ST[k]+j)/30;im=B[int(T*2.5)%3].copy()
        z=1+.10*math.exp(-j*.35)+.03*t/du;a,b=CW/z,CH/z;fr=fr.resize((CW,CH),Image.BILINEAR,box=((CW-a)/2,(CH-b)/2,(CW+a)/2,(CH+b)/2))
        if j<4: fr=Image.blend(fr,Image.new('RGB',fr.size,'white'),(.75,.45,.22,.08)[j])
        im.paste(fr,(CX,CY),MASK);e=ease(j);s=max(.05,e);q=pl.resize((int(1000*s),int(190*s)),Image.BILINEAR);im.paste(q,(int(W/2-q.width/2),int(1500+95-q.height/2)),q)
        snow(im,T);d=ImageDraw.Draw(im);d.text((W/2,1735),WM,font=F(38),fill='white',anchor='mm',stroke_width=3,stroke_fill='#5a0414');o.stdin.write(im.tobytes())
    p.kill();o.stdin.close();o.wait()
def outro(_):
    L=Image.open('logo/yt.jpg').convert('RGB').resize((980,980),Image.LANCZOS);M=Image.new('L',(980,980),0);ImageDraw.Draw(M).ellipse((6,6,973,973),fill=255);M=M.filter(ImageFilter.GaussianBlur(3))
    o=wr('nyv/o99.mp4');C=[(rnd.uniform(-1,1),rnd.uniform(-1.6,-.4),rnd.choice(LC),rnd.uniform(0,6),rnd.uniform(9,20)) for _ in range(170)]
    for j in range(int(OUT*30)):
        t=j/30;im=BG.copy();s=max(.05,ease(j*.8))*(1+.012*math.sin(t*4));q=(int(980*s),)*2;im.paste(L.resize(q,Image.BILINEAR),(int(W/2-q[0]/2),int(640-q[0]/2)),M.resize(q))
        if j>=12:
            s=max(.05,ease(j-12));c=Image.new('RGBA',(1080,560),(0,0,0,0));ttext(c,'HOŞ GELDİN',540,110,120,'#FFFFFF',8);ttext(c,'2027',540,350,330,'#FFD54A',12);c=c.resize((int(1080*s),int(560*s)),Image.BILINEAR);im.paste(c,(int(540-c.width/2),int(1450-c.height/2)),c)
            d=ImageDraw.Draw(im);u=(j-12)/30
            for vx,vy,co,p,r in C:
                x=540+vx*900*u;y=1000+vy*1150*u+620*u*u;a=p+u*7;w=r*abs(math.cos(a))+2
                if -30<y<H+30: d.rectangle((x-w,y-r/1.6,x+w,y+r/1.6),fill=co)
        snow(im,ST[-1]/30+t,1);d=ImageDraw.Draw(im);d.text((W/2,1775),WM,font=F(44),fill='white',anchor='mm',stroke_width=3,stroke_fill='#5a0414');o.stdin.write(im.tobytes())
    o.stdin.close();o.wait()
SR=48000
def bell(f,d=1.4,a=1):
    t=np.arange(int(SR*d))/SR;return a*sum(np.sin(2*np.pi*f*m*t)*w*np.exp(-t*k) for m,w,k in((1,1,3.2),(2,.5,5),(3.01,.28,7),(5.4,.12,11)))
def audio():
    n=int(TOT*SR);v=np.zeros(n);mu=np.zeros(n)
    for k,s in enumerate(S):
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(s[3]),'-t',str(N[k]/30),'-i',s[2],'-af','highpass=f=80,loudnorm=I=-15:TP=-2:LRA=7','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
        m=int(SR*.03);a[:m]*=np.linspace(0,1,m);a[-m*2:]*=np.linspace(1,0,m*2);i=int(ST[k]/30*SR);a=a[:n-i];v[i:i+len(a)]+=a
    E,D,C_,G,FF=659.3,587.3,523.3,784,698.5;q=.30
    song=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(C_,1.5),(D,.5),(E,4),(FF,1),(FF,1),(FF,1.5),(FF,.5),(FF,1),(E,1),(E,1),(E,.5),(E,.5),(E,1),(D,1),(D,1),(E,1),(D,2),(G,2)]
    def put(x,t,b):
        i=int(t*SR);b=b[:max(0,n-i)];x[i:i+len(b)]+=b
    t=0;oT=ST[-1]/30
    while t<oT-.3:
        for f,l in song:
            if t>=oT-.3: break
            put(mu,t,bell(f,1.2)*.030);t+=l*q
    x=np.zeros(n);t=oT
    for f,l in [(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(C_,1.5),(D,.5),(E,4)]:
        put(x,t,bell(f,1.8)*.17);put(x,t,bell(f/2,1.5)*.09);put(x,t,np.random.default_rng(1).normal(0,.03,4000)*np.exp(-np.arange(4000)/900));t+=l*q*.86
    b=np.arange(int(SR*.9))/SR;put(x,oT+.4,np.sin(2*np.pi*(48*b+18*(1-np.exp(-b*18))/1))*np.exp(-b*5)*.5)
    for s in ST[1:-1]:
        w=np.random.default_rng(int(s)).normal(0,1,int(SR*.22));w=np.convolve(w,np.ones(9)/9,'same')*np.sin(np.linspace(0,np.pi,len(w)))**2*.10;put(x,s/30-.12,w)
    a=np.tanh((v+mu+x)*1.02);f=int(SR*.5);a[-f:]*=np.linspace(1,0,f);st=(np.clip(a,-.97,.97)*32767).astype('<i2');w=wave.open('nyv/a.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes(st.tobytes());w.close()
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='test':
        N=[1]*len(S);ST=np.cumsum([0]+N)
    with Pool(4) as p:
        r=[p.apply_async(outro,(0,)),p.apply_async(audio)]+[p.apply_async(seg,(k,)) for k in sorted(range(len(S)),key=lambda k:-N[k])]
        [x.get() for x in r]
    open('nyv/l.txt','w').write(''.join(f"file 'o{i}.mp4'\n" for i in [*range(len(S)),99]))
    O='/tmp/claude-0/s/421726882826/scratchpad/klipler/yayincilardan-yeni-yil-dilekleri-v2.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','nyv/l.txt','-i','nyv/a.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',O]);print(TOT,'bitti',flush=True)

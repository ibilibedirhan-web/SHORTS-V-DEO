# uzun video montaji: parca parca render, sonra birlestir
import subprocess,sys,os,re,json,math,wave
import numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from uz_list import P,NM,C
FT=open('font.txt').read().strip();F=lambda z:ImageFont.truetype(FT,z);SR=48000
C=[c for c in C if c[0]!=48];C=[(i,a,35) if i==193 else (i,a,b) for i,a,b in C]
KES={345:'crop=960:540:0:0,',112:'crop=960:540:0:0,'}
KISA=[(192,10.2,2.2),(155,None,2.4),(237,17.4,2.6),(111,None,2.6),(209,None,2.4)]
def rn(i): return NM[P[i][0]]
def pngs():
    for i in {c[0] for c in C}:
        n,k=rn(i),'KICK.COM/'+P[i][0].upper();im=Image.new('RGBA',(900,150),(0,0,0,0));d=ImageDraw.Draw(im);w=int(max(d.textlength(n,font=F(58)),d.textlength(k,font=F(27)))+80)
        d.rounded_rectangle((0,0,w,146),20,fill=(12,12,14,235));d.rounded_rectangle((0,0,16,146),8,fill='#E3162F');d.text((44,46),n,font=F(58),fill='white',anchor='lm');d.text((44,112),k,font=F(27),fill='#53FC18',anchor='lm');im.crop((0,0,w+2,150)).save(f'uv/t_{i}.png')
    im=Image.new('RGBA',(520,90),(0,0,0,0));d=ImageDraw.Draw(im);d.text((260,45),'@raynaxclips',font=F(38),fill='#FF2A44',anchor='mm',stroke_width=5);g=im.filter(ImageFilter.GaussianBlur(7));d=ImageDraw.Draw(g);d.text((260,45),'@raynaxclips',font=F(38),fill='white',anchor='mm',stroke_width=2,stroke_fill='#7A0616');g.putalpha(g.getchannel('A').point(lambda v:int(v*.8)));g.save('uv/wm.png')
    L=Image.open('logo/yt.jpg').convert('RGB').resize((620,620));M=Image.new('L',(620,620),0);ImageDraw.Draw(M).ellipse((6,6,613,613),fill=255);M=M.filter(ImageFilter.GaussianBlur(2))
    W=2700;im=Image.new('RGBA',(W,1080),(0,0,0,0));d=ImageDraw.Draw(im);s=300
    d.polygon([(s,0),(W,0),(W-s,1080),(0,1080)],fill='#5E0412');d.polygon([(s+45,0),(W-45,0),(W-s-45,1080),(45,1080)],fill='#C0142C');im.paste(L,(W//2-310,230),M);im.save('uv/wipe.png')
    return L,M
def peak(i,a,b):
    w=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',f'm/{P[i][2]}.mp4','-vn','-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(w,np.float32);n=2000;e=np.array([np.sqrt((x[j:j+n]**2).mean()) for j in range(0,len(x)-n,n)]);e=np.convolve(e,np.ones(4)/4,'same');return a+e.argmax()*.25
def gain(i,a,b):
    e=subprocess.run(['ffmpeg','-hide_banner','-ss',str(a),'-t',str(b-a),'-i',f'm/{P[i][2]}.mp4','-vn','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return max(-18,min(16,-15-float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1])))
ENC=['-r','30','-c:v','libx264','-threads','1','-preset','veryfast','-crf','23','-maxrate','4500k','-bufsize','9000k','-pix_fmt','yuv420p','-video_track_timescale','30000','-c:a','aac','-b:a','160k','-ar','48000','-ac','2']
def clip(k):
    i,a,b=C[k];o=f'uv/c{k:02d}.mp4';real=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'm/{P[i][2]}.mp4'],capture_output=True,text=True).stdout)
    b=min(b,real-.05);D=round((b-a)*30)/30;g=gain(i,a,b);p=peak(i,a,b)-a
    p=min(max(p,1.2),D-1.8);z=f"(1+0.13*min(1,max(0,(t-{p:.2f})/0.12))*min(1,max(0,({p+1.5:.2f}-t)/0.3)))"
    q=.27;fc=(f"[0:v]fps=30,setpts=PTS-STARTPTS,{KES.get(i,'')}scale=1920:1080,scale=w='2*trunc(960*{z})':h='2*trunc(540*{z})':eval=frame:flags=bilinear,crop=1920:1080[v0];"
     f"[v0][2:v]overlay=(W-w)/2:985[v1];[v1][1:v]overlay=x='if(lt(t,0.7),-w+(w+48)*(1-pow(1-max(0,(t-0.3))/0.4,3)),if(gt(t,3.9),48-(w+60)*pow(min(1,(t-3.9)/0.35),2),48))':y=880:enable='between(t,0.3,4.3)'[v2];"
     f"[v2][3:v]overlay=x='if(lt(t,{q}),-390+(2320)*t/{q},-2700+2310*(t-{D-q:.3f})/{q})':y=0:enable='lt(t,{q})+gt(t,{D-q:.3f})',format=yuv420p[v];"
     f"[0:a]asetpts=PTS-STARTPTS,aresample=48000,volume={g:.1f}dB,alimiter=limit=0.84:level=0,afade=t=in:d=0.08,afade=t=out:st={D-.18:.3f}:d=0.18[a0];[4:a]adelay=0|0,volume=0.5[w0];[w0]asplit[w1][w2];[w1]atrim=0.27,asetpts=PTS-STARTPTS[w3];[w2]atrim=0:0.27,asetpts=PTS-STARTPTS,adelay={int((D-q)*1000)}:all=1[w4];[a0][w3][w4]amix=inputs=3:normalize=0:duration=longest,apad,atrim=0:{D:.4f}[a]")
    r=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',f'{D+.2:.3f}','-i',f'm/{P[i][2]}.mp4','-i',f'uv/t_{i}.png','-i','uv/wm.png','-i','uv/wipe.png','-i','uv/w.wav','-filter_complex',fc,'-map','[v]','-map','[a]','-t',f'{D:.4f}',*ENC,o+'.p.mp4'],capture_output=True,text=True)
    if r.returncode: print('HATA',k,i,r.stderr[-600:],flush=True)
    else: os.replace(o+'.p.mp4',o);print(k,i,rn(i),D,f'kazanc {g:.0f} tepe {p:.1f}',flush=True)
def bas(j):
    i,a,d=KISA[j]
    if a is None: c=[c for c in C if c[0]==i][0];a=max(c[1],peak(*c)-1.0)
    g=gain(i,a,a+d);fc=f"[0:v]fps=30,setpts=PTS-STARTPTS,scale=1920:1080,scale=w='2*trunc(960*(1+0.05*t))':h='2*trunc(540*(1+0.05*t))':eval=frame:flags=bilinear,crop=1920:1080,fade=t=in:d=0.1:color=white[v0];[v0][1:v]overlay=(W-w)/2:985,format=yuv420p[v];[0:a]asetpts=PTS-STARTPTS,aresample=48000,volume={g:.1f}dB,alimiter=limit=0.84:level=0,afade=t=in:d=0.02,afade=t=out:st={d-.06}:d=0.06,apad,atrim=0:{d}[a]"
    r=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(d+.2),'-i',f'm/{P[i][2]}.mp4','-i','uv/wm.png','-filter_complex',fc,'-map','[v]','-map','[a]','-t',str(d),*ENC,f'uv/b{j}.mp4'],capture_output=True,text=True);print('bas',j,i,round(a,1),r.stderr[-300:],flush=True)
def put(x,t,b):
    i=int(t*SR);b=b[:max(0,len(x)-i)];x[i:i+len(b)]+=b
def ses(n,x):
    st=(np.clip(x,-.95,.95)*32767).astype('<i2');w=wave.open(n,'wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes(st.tobytes());w.close()
def muz(d,q=.30):
    x=np.zeros(int(d*SR));t=np.arange(int(SR*.5))/SR;R=np.random.default_rng(2);k=0
    B=[110,110,146.8,130.8]
    while k*q/2<d-.4:
        T=k*q/2
        if k%4==0: put(x,T,np.sin(2*np.pi*(50*t+14*(1-np.exp(-t*30))/1))*np.exp(-t*9)*.55)
        if k%4==2: put(x,T,R.normal(0,1,len(t))*np.exp(-t*22)*.13)
        put(x,T,R.normal(0,1,2400)*np.exp(-np.arange(2400)/300)*.035)
        b=B[(k//8)%4];s=b*(1 if k%3 else 2);put(x,T,np.sign(np.sin(2*np.pi*s*t))*np.exp(-t*9)*.07)
        if k%8 in(0,3,6): put(x,T,sum(np.sin(2*np.pi*b*m*t) for m in(4,5,6))*np.exp(-t*7)*.06)
        k+=1
    f=int(.4*SR);x[-f:]*=np.linspace(1,0,f);return x
def kart(ad,D,cz):
    ses(f'uv/{ad}.wav',muz(D));p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-i',f'uv/{ad}.wav',*ENC,'-t',str(D),f'uv/{ad}.mp4'],stdin=subprocess.PIPE)
    y,x=np.mgrid[0:1080,0:1920];d=np.clip(np.hypot((x-960)/1300,(y-540)/900),0,1)[...,None];bg=Image.fromarray((np.array([200,26,46])*(1-d)+np.array([70,3,16])*d).astype('u1'))
    for j in range(round(D*30)): im=bg.copy();cz(im,j/30);p.stdin.write(im.tobytes())
    p.stdin.close();p.wait();print(ad,flush=True)
el=lambda t:max(.03,1-math.exp(-t*13)*math.cos(t*15)) if t>0 else 0
def yaz(im,t,x,y,z,f,s=1,st=10):
    if s<=0: return
    l=Image.new('RGBA',(1500,z*2),(0,0,0,0));d=ImageDraw.Draw(l);d.text((750,z+8),t,font=F(z),fill='black',anchor='mm',stroke_width=st);d.text((750,z),t,font=F(z),fill=f,anchor='mm',stroke_width=st,stroke_fill='black');l=l.resize((max(1,int(1500*s)),max(1,int(z*2*s))));im.paste(l,(int(x-l.width/2),int(y-l.height/2)),l)
def kartlar(w):
    L=Image.open('logo/yt.jpg').convert('RGB');
    def logo(im,x,y,z):
        z=int(z)
        if z<4: return
        M=Image.new('L',(z,z),0);ImageDraw.Draw(M).ellipse((3,3,z-4,z-4),fill=255);im.paste(L.resize((z,z)),(int(x-z/2),int(y-z/2)),M)
    if w==0:
        def c(im,t): logo(im,470,540,680*el(t));yaz(im,'KICK',1290,300,190,'#53FC18',el(t-.25));yaz(im,'KOMİK ANLAR',1290,520,150,'white',el(t-.45));yaz(im,'ARALIK 2026',1290,720,100,'#FFD54A',el(t-.65))
        kart('intro',3.2,c)
    else:
        def c(im,t):
            logo(im,960,250,400*el(t));yaz(im,'BEĞENDİYSEN ABONE OL',960,520,80,'white',el(t-.2));d=ImageDraw.Draw(im)
            for x in(150,1050): d.rounded_rectangle((x,610,x+720,610+405),26,fill='#3A0210',outline='#FFD54A',width=6)
            yaz(im,'BUNU DA İZLE',510,812,56,'#FFD54A',el(t-.4),6);yaz(im,'SON VİDEO',1410,812,56,'#FFD54A',el(t-.5),6)
        kart('outro',10,c)
def isle(x): {'c':clip,'b':bas,'k':kartlar}[x[0]](x[1])
if __name__=='__main__':
    pngs();r=np.random.default_rng(5).normal(0,1,int(SR*.54));r=np.convolve(r,np.ones(14)/14,'same')*np.sin(np.linspace(0,np.pi,len(r)))**2;ses('uv/w.wav',r*1.1)
    J=[('c',k) for k in range(len(C)) if not os.path.exists(f'uv/c{k:02d}.mp4')] if len(sys.argv)<2 else [('c',int(x)) for x in sys.argv[1:]]
    if len(sys.argv)<2: J=[('b',j) for j in range(5)]+[('k',0),('k',1)]+J
    with Pool(4) as p: p.map(isle,J,chunksize=1)
    print('BITTI',flush=True)

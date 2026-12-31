import subprocess,numpy as np,wave,json
from uz_yap import C,rn
from uz_list import P
from concurrent.futures import ThreadPoolExecutor as T
S=[105,22,64,155,192,345,17,82,54,258,111,145,209,107,305,126,222,61,242,200,34,106,237,93,5,351,294,315,67,51,266,306,101,185,344,150,112,161,189,225,83]
import re
src=open('uz2.py').read();import os
ns={'json':json,'os':os};exec(re.search(r"^Z=.*?^HOLD=[^\n]*",src,re.S|re.M).group(0),ns);Z,TZ=ns['Z'],ns['TZ']
from uz_yap import gain
ts=np.arange(int(48000*.32))/48000;rg=np.random.default_rng(3)
VUR=(np.sin(2*np.pi*(48*ts+5*(1-np.exp(-ts*28))))*np.exp(-ts*13)*.50+rg.normal(0,1,len(ts))*np.exp(-ts*60)*.10)*32767
def vur(a,t):
    j=int(t*48000);n=min(len(VUR),len(a)-j);x=a.astype(np.float32)
    if n>0: x[j:j+n]+=VUR[:n,None]*.8
    return np.clip(x,-31000,31000).astype('<i2')
K={c[0]:k for k,c in enumerate(C)};L=[f'uv/vb{j}.mp4' for j in range(5)]+['uv/intro.mp4']+[f'uv/v{K[i]:02d}.mp4' for i in S]+['uv/outro.mp4']
def g(f):
    n=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','));m=n*1600;A=['-i',f];T0=[]
    if f[3:5]=='vb':
        k,o,d=TZ[int(f[5])];i,a0,b0=C[k];A=['-ss',str(a0+o),'-t',str(d),'-i',f'm/{P[i][2]}.mp4','-af',f'volume={gain(i,a0+o,a0+o+d):.1f}dB,alimiter=limit=0.84:level=0,afade=t=in:d=0.02,afade=t=out:st={d-.06}:d=0.06'];T0=[z[0]-o for z in Z[k] if o<=z[0]<o+d-.4]
    elif f[3]=='v': k=int(f[4:6]);A=['-i',f'uv/c{k:02d}.mp4'];T0=[z[0] for z in Z.get(k,[]) if z[0]+.5<n/30-.3]
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error',*A,'-vn','-ac','2','-ar','48000','-f','s16le','-'],capture_output=True).stdout,'<i2').reshape(-1,2)[:m]
    a=np.concatenate([a,np.zeros((m-len(a),2),'<i2')])
    # vurus sesi yok (istek)
    return n,a
with T(4) as e: R=list(e.map(g,L))
w=wave.open('uv/ses.wav','wb');w.setparams((2,2,48000,0,'NONE',''));[w.writeframes(a.tobytes()) for _,a in R];w.close()
open('uv/l.txt','w').write(''.join(f"file '{f[3:]}'\n" for f in L));t=0;B=[]
[subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-an','-c','copy',f[:-4]+'.v.mp4']) for f in L];open('uv/l.txt','w').write(''.join(f"file '{f[3:-4]}.v.mp4'\n" for f in L))
for f,(n,_) in zip(L,R):
    if f=='uv/vb0.mp4': B.append((0,'Açılış'))
    if f[3]=='v' and f[4]!='b': i=C[int(f[4:6])][0];B.append((t,rn(i),i))
    t+=n/30
json.dump(B,open('uv/bolum.json','w'));O='/tmp/claude-0/s/421726882826/scratchpad/klipler/kick-komik-anlar-aralik-2026-v3.mp4'
print(subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','uv/l.txt','-i','uv/ses.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',O],capture_output=True,text=True).stderr[-500:]);print('sure',t,t/60)
for b in B: print(f'{int(b[0])//60:02d}:{int(b[0])%60:02d}',*b[1:])

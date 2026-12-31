import subprocess,numpy as np,wave,json
from uz_yap import C,rn
from uz_list import P
from concurrent.futures import ThreadPoolExecutor as T
S=[105,22,64,155,192,345,17,82,54,258,111,145,209,107,305,126,222,61,242,200,34,106,237,93,5,351,294,315,67,51,266,306,101,185,344,150,112,161,189,225,83]
K={c[0]:k for k,c in enumerate(C)};L=[f'uv/b{j}.mp4' for j in range(5)]+['uv/intro.mp4']+[f'uv/c{K[i]:02d}.mp4' for i in S]+['uv/outro.mp4']
def g(f):
    n=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','));m=n*1600
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','2','-ar','48000','-f','s16le','-'],capture_output=True).stdout,'<i2').reshape(-1,2)[:m]
    return n,np.concatenate([a,np.zeros((m-len(a),2),'<i2')])
with T(4) as e: R=list(e.map(g,L))
w=wave.open('uv/ses.wav','wb');w.setparams((2,2,48000,0,'NONE',''));[w.writeframes(a.tobytes()) for _,a in R];w.close()
open('uv/l.txt','w').write(''.join(f"file '{f[3:]}'\n" for f in L));t=0;B=[]
[subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-an','-c','copy',f[:-4]+'.v.mp4']) for f in L];open('uv/l.txt','w').write(''.join(f"file '{f[3:-4]}.v.mp4'\n" for f in L))
for f,(n,_) in zip(L,R):
    if f=='uv/b0.mp4': B.append((0,'Açılış'))
    if f[3]=='c': i=C[int(f[4:6])][0];B.append((t,rn(i),i))
    t+=n/30
json.dump(B,open('uv/bolum.json','w'));O='/tmp/claude-0/s/421726882826/scratchpad/klipler/kick-komik-anlar-aralik-2026.mp4'
print(subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','uv/l.txt','-i','uv/ses.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',O],capture_output=True,text=True).stderr[-500:]);print('sure',t,t/60)
for b in B: print(f'{int(b[0])//60:02d}:{int(b[0])%60:02d}',*b[1:])

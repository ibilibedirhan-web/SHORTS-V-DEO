import json,re,subprocess,numpy as np,os
from multiprocessing import Pool
import uz2
from uz2 import C,Z,izle,rn
from uz_list import P
S=[105,22,64,155,192,345,17,82,54,258,111,145,209,107,305,126,222,61,242,200,34,106,237,93,5,351,294,315,67,51,266,306,101,185,344,150,112,161,189,225,83]
K={c[0]:k for k,c in enumerate(C)}
T=[l.split(' - ',1)[1] for l in open('/tmp/claude-0/s/421726882826/scratchpad/klipler/uzun-video-baslik-aciklama-v2.txt') if re.match(r'\d\d:\d\d .* - ',l)]
def dal(f):
    x=np.abs(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,np.float32));n=2000
    return ''.join(str(int(min(9,x[j:j+n].max()*10))) for j in range(0,len(x)-n//2,n))
def g(q):
    s,i=q;k=K[i];_,a,b=C[k];D=float(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',f'uv/v{k:02d}.mp4'],capture_output=True,text=True).stdout.strip().strip(','))
    z=[]
    zs=[z for z in Z.get(k,[]) if z[0]+.5<D-.3]
    for (t,x,y),r in zip(zs,izle(k,zs,a)):
        if r is None: continue
        X,Y,h=r;z.append({'t':t,'h':round(h),'p':[[round(float(u)),round(float(v))] for u,v in zip(X,Y)]})
    r={'id':f'k{k:02d}','sira':s*10,'ad':rn(i),'baslik':T[s-1],'dur':round(D,3),'src':f'v/p{k:02d}.mp4','kapak':f'v/k{k:02d}.jpg','dal':dal(f'uv/c{k:02d}.mp4'),'z':z}
    if k in(6,36): r['taban']=[0,0,960,540]
    return r
if __name__=='__main__':
    assert len(T)==41
    with Pool(4) as p: R=p.map(g,list(enumerate(S,1)),chunksize=1)
    json.dump(R,open('uv/pj.json','w'),ensure_ascii=False);print(len(R),sum(len(r['z']) for r in R),R[0])

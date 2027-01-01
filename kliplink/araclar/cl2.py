import sys,os,glob,time,numpy as np
import cl
from PIL import Image
k,n=int(sys.argv[1]),int(sys.argv[2])
S=['e28','eb31','eray','ebon','jahrein_01a2cd','jahrein_01a2ce','rr','jah','erl','hype_01','ser']
def sira(d):
    b=os.path.basename(d);return next((i for i,s in enumerate(S) if b.startswith(s)),9),b
bos=0
while bos<60:
    yap=None
    for d in sorted([x for x in glob.glob('kk/*') if os.path.isdir(x)],key=sira):
        if os.path.exists(d+'/k.npz') or os.path.exists(d+'/kilit'): continue
        if d=='kk/eb31' or os.path.exists(d+'/log') and 'BITTI' in open(d+'/log').read(): yap=d;break
    if not yap: bos+=1;time.sleep(5);continue
    try: os.close(os.open(yap+'/kilit',os.O_CREAT|os.O_EXCL))
    except FileExistsError: continue
    F=sorted(glob.glob(yap+'/k/*.jpg'));G=[];son=None
    for f in F:
        try: t=np.asarray(Image.open(f).convert('L').crop((60,0,180,135)).resize((24,27)),'f4')
        except Exception: continue
        if son is None or np.abs(t-son).mean()>5: G.append(f);son=t
    t0=time.time();e=cl.emb(G);np.savez(yap+'/k.npz',e=e.astype('f2'),f=np.array([os.path.basename(f)[:-4] for f in G]));print(yap,len(F),len(G),round(time.time()-t0),flush=True)

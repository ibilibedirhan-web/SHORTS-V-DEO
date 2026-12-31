# python3 ny_get.py uuid8 ss dur out  -> 1080p parca
import json,subprocess,sys,os,concurrent.futures as cf
def cu(u): return subprocess.run(['curl','-s','--max-time','90',u,'-A','Mozilla/5.0'],capture_output=True).stdout
def get(u,ss,du,o):
    r=[r for r in json.load(open('vods2.json')) if r[3].startswith(u)][0]
    v=[l for l in cu(r[6]).decode().splitlines() if l and l[0]!='#'];q=([l for l in v if '1080p' in l] or v[:1])[0]
    b=r[6].rsplit('/',1)[0]+'/'+q.rsplit('/',1)[0]+'/';t=0;d=0;S=[]
    for l in cu(b+q.rsplit('/',1)[1]).decode().splitlines():
        if l.startswith('#EXTINF'): d=float(l[8:].split(',')[0])
        elif l and l[0]!='#':
            if ss-d<t<ss+du: S.append((t,l))
            t+=d
    with cf.ThreadPoolExecutor(6) as e: D=list(e.map(lambda x:cu(b+x[1]),S))
    open(o+'.ts','wb').write(b''.join(D));subprocess.run(['ffmpeg','-v','error','-y','-i',o+'.ts','-c','copy',o]);os.remove(o+'.ts')
    open(o[:-4]+'.t0','w').write(str(S[0][0]));print(o,S[0][0],q)
if __name__=='__main__': get(sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4])

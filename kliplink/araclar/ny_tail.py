import json,subprocess,os,sys,concurrent.futures as cf
def cu(u): return subprocess.run(['curl','-s','--max-time','40',u,'-A','Mozilla/5.0'],capture_output=True).stdout
R=json.load(open('vods2.json'))
def get(r,ss,du,o):
    if os.path.exists(o): return
    m=cu(r[6]).decode();v=[l for l in m.splitlines() if l and l[0]!='#'];q=[l for l in v if '160p' in l] or v[-1:]
    b=r[6].rsplit('/',1)[0]+'/'+q[0].rsplit('/',1)[0]+'/';t=0;J=[];d=0
    L=[]
    for l in cu(b+q[0].rsplit('/',1)[1]).decode().splitlines():
        if l.startswith('#EXTINF'): d=float(l[8:].split(',')[0])
        elif l and l[0]!='#': L.append((t,l));t+=d
    if ss<0: ss=max(0,t+ss)
    S=[x for x in L if ss-8<x[0]<ss+du]
    if not S: return
    with cf.ThreadPoolExecutor(6) as e: D=list(e.map(lambda x:cu(b+x[1]),S))
    open(o+'.ts','wb').write(b''.join(D));subprocess.run(['ffmpeg','-v','error','-y','-i',o+'.ts','-ac','1','-ar','16000',o]);os.remove(o+'.ts')
    open(o[:-4]+'.t0','w').write(str(S[0][0]))
J=[]
for r in R:
    if not r[6] or r[5]: continue
    J.append((r,-230,230,f'ny/{r[0]}_{r[3][:8]}_son.wav'))
H={'01a2c632':[4000],'01a2c854':[270,375,1165,18385],'01a2c261':[11470],'01a2c5cc':[12480],'01a2c840':[2630,21235],'01a2c801':[11360,18910],'01a2c66c':[14140],'01a2c305':[16070]}
for r in R:
    for s in H.get(r[3][:8],[]): J.append((r,s-15,75,f'ny/{r[0]}_{r[3][:8]}_{s}.wav'))
with cf.ThreadPoolExecutor(8) as e: list(e.map(lambda a:get(*a),J))
print(len(J),len(os.listdir('ny')))

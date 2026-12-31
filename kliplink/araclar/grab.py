import io,av,urllib.request,json,subprocess,sys,os,concurrent.futures as cf,re
rows=[r for r in json.load(open('vods.json')) if r[0] in('eray','ebonivon') and r[1]>'2026-12-19']
def cu(u,o=None,rng=None):
    a=['curl','-s','--max-time','40',u,'-A','Mozilla/5.0']+(['-r',rng] if rng else [])+(['-o',o] if o else [])
    return subprocess.run(a,capture_output=True).stdout
def one(a):
    b,s,o=a
    if os.path.exists(o): return
    d=cu(b+s,rng='0-140000')
    try:
        c=av.open(io.BytesIO(d),format='mpegts'); st=c.streams.video[0]; st.thread_count=1
        next(c.decode(st)).to_image().save(o,quality=85)
    except Exception: pass
for r in rows:
    m=cu(r[5]).decode(); v=[l for l in m.splitlines() if l and not l.startswith('#')]
    q=[l for l in v if '160p' in l][0]; b=r[5].rsplit('/',1)[0]+'/'+q.rsplit('/',1)[0]+'/'
    pl=cu(b+q.rsplit('/',1)[1]).decode(); t=0;J=[];d=0
    for l in pl.splitlines():
        if l.startswith('#EXTINF'): d=float(l[8:].split(',')[0])
        elif l and l[0]!='#': J.append((b,l,f'fr/{r[0]}_{r[3][:8]}_{int(t):06d}.jpg')); t+=d
    with cf.ThreadPoolExecutor(16) as e: list(e.map(one,J))
    print(r[0],r[1],len(J),int(t),flush=True)

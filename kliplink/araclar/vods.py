import subprocess,json,re,concurrent.futures as cf
def cu(u): return subprocess.run(['curl','-s','--max-time','60',u,'-A','Mozilla/5.0','-H','Accept: application/json, text/html'],capture_output=True,text=True).stdout
chs='eray sercanzurna ahmetturku rraenee hype wtcn jahrein ebonivon'.split()
rows=[]
for c in chs:
    for v in json.loads(cu(f'https://kick.com/api/v2/channels/{c}/videos')):
        if v['start_time']>='2026-12-18 12': rows.append([c,v['start_time'],v['duration']//1000,v['video']['uuid'],v['session_title']])
def m(r):
    for _ in range(3):
        h=cu(f'https://kick.com/{r[0]}/videos/{r[3]}').replace('\\"','"')
        x=re.search(r'https://stream\.kick\.com[^"\\]*master\.m3u8',h)
        if x: break
    r.append(x.group(0) if x else '')
    n=0
    if x:
        b=x.group(0).rsplit('/',1)[0]+'/subtitles/tr/'
        segs=[l for l in cu(b+'playlist.m3u8').splitlines() if l and not l.startswith(('#','<'))]
        with cf.ThreadPoolExecutor(12) as e: t=list(e.map(lambda s:cu(b+s),segs))
        n=len(segs); open(f'sub/{r[0]}_{r[1][5:10]}_{r[3][:8]}.vtt','w').write('\n'.join(t))
    r.append(n); return r
with cf.ThreadPoolExecutor(5) as e: rows=list(e.map(m,rows))
json.dump(rows,open('vods.json','w'))
for r in rows: print(r[0],r[1],round(r[2]/3600,1),r[3][:8],bool(r[5]),r[6])

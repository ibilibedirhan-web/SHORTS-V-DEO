import subprocess,json,re,os,concurrent.futures as cf
def cu(u): return subprocess.run(['curl','-s','--max-time','40',u,'-A','Mozilla/5.0','-H','Accept: application/json, text/html'],capture_output=True,text=True).stdout
chs=sorted({r[0] for r in json.load(open('pool.json'))}|set('elraenn mithrain grimnax levo ferit purplebixi pelinpaynir raufbaba kendine pintipanda pqueen videoyun nanoless rammus53 zeon fanatick enesbatur efeuygac trolzade kemalcanparlak ogedaygenc lin​a doshin deepturkishwebtv sinankurt silvanka batuflex tugkangonultas berkriptepe mitchrain contrajax unlostv erenuzun wtcntv holythoth eastergamerstv emrecantr kofteci theoathrazer kaanflix sesegel burakoyunda'.replace('\u200b','').split()))
rows=[]
def ls(c):
    o=[]
    try:
        for v in json.loads(cu(f'https://kick.com/api/v2/channels/{c}/videos')):
            if v['start_time']>='2026-12-29 10': o.append([c,v['start_time'],v['duration']//1000,v['video']['uuid'],v['session_title'],v.get('is_live')])
    except Exception as e: pass
    return o
with cf.ThreadPoolExecutor(8) as e:
    for r in e.map(ls,chs): rows+=r
def m(r):
    x=None
    for _ in range(3):
        h=cu(f'https://kick.com/{r[0]}/videos/{r[3]}').replace('\\"','"');x=re.search(r'https://stream\.kick\.com[^"\\]*master\.m3u8',h)
        if x: break
    r.append(x.group(0) if x else '');n=0
    if x:
        n=1
    r.append(n);print(r[0],r[1],round(r[2]/3600,1),r[3][:8],r[5],bool(r[6]),n,flush=True);return r
with cf.ThreadPoolExecutor(10) as e: rows=list(e.map(m,rows))
json.dump(rows,open('vods2.json','w'));print('BITTI')

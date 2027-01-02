"""radar.py: unlu yayincilarin ekranini surekli tarar, hamam bocegi videosu gorunce o bolumu 1080p kaydedip panele kestirir."""
import json,os,re,subprocess,threading,time,glob,collections,datetime as dt
from concurrent.futures import ThreadPoolExecutor
os.nice(10)
import cl,bul
KAN='eray ebonivon jahrein wtcn hype elraenn rraenee sercanzurna ahmetturku mithrain cavs kendinemuzisyen hobbitemo apokalipser'.split()
def cek(u,o=None,t=10):
    a=['curl','-s','-L','--fail','--max-time',str(t),'-A','Mozilla/5.0',u]
    if o: return subprocess.run(a+['-o',o]).returncode==0
    return subprocess.run(a,capture_output=True,text=True,errors='ignore').stdout
iso=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
D={k:dict(canli=False,hls={},ad=k,puan=collections.deque(maxlen=4),kayit=False,son=0) for k in KAN}
os.makedirs('radark/k',exist_ok=True)
def olay(*a): open('radark/olay.log','a').write(time.strftime('%H:%M:%S ',time.gmtime(time.time()+10800))+' '.join(map(str,a))+'\n')
def durum():
    while True:
        for k in KAN:
            try:
                d=json.loads(cek(f'https://kick.com/api/v2/channels/{k}'));x=D[k];x['ad']=(d.get('user') or {}).get('username') or k
                l=bool((d.get('livestream') or {}).get('is_live'))
                if l: x['hls']={int(h):u for h,u in re.findall(r'RESOLUTION=\d+x(\d+).*?\n(https?://\S+)',cek(d['playback_url']))}
                x['canli']=l and bool(x['hls'])
            except Exception: pass
            time.sleep(3)
def liste(u):
    "[(epoch,sure,url)]"
    R=[];t=None;s=0
    for l in cek(u).splitlines():
        if l.startswith('#EXT-X-PROGRAM-DATE-TIME:'): t=iso(l[25:])
        elif l.startswith('#EXTINF:'): s=float(l[8:].split(',')[0])
        elif l.startswith('http') and t: R.append((t,s,l));t+=s
    return R
def kare(k):
    x=D[k]
    try:
        h=min((h for h in x['hls'] if h>=360),default=None);L=liste(x['hls'][h]) if h else []
        if not L: return None
        f=f'radark/k/{k}';return (k,f+'.jpg') if cek(L[-1][2],f+'.ts') and subprocess.run(['ffmpeg','-v','error','-y','-i',f+'.ts','-frames:v','1','-vf','scale=640:-2',f+'.jpg'],stderr=subprocess.DEVNULL).returncode==0 else None
    except Exception: return None
def al(k):
    "bocek gorundu: biraz geriden baslayip bitene kadar 1080p kaydet, sonra kes"
    x=D[k];bas=time.time();d=f'canli/{k}/ts';os.makedirs(d,exist_ok=True);var=set();ilk=x['son'];T=[]
    olay('BOCEK',k,int(ilk))
    while time.time()-x['son']<22 and time.time()-bas<110:
        if k!='eray':
            try:
                for t,s,u in liste(x['hls'][max(x['hls'])]):
                    n=f'{d}/{int(t*1000)}_{int(s*1000)}.ts'
                    if n not in var and cek(u,n+'.p',15): os.replace(n+'.p',n);var.add(n);T.append((t,t+s))
            except Exception: pass
        time.sleep(3)
    b=x['son']-8;a=max(ilk-24,min(t[0] for t in T) if T else 0)
    json.dump(dict(tur='kes',kanal=k,bas=a,son=b,kimden='bocek',bocek=True,sebep=f"hamam böceği · {x['ad']}"),open(f'panel/is/r{int(bas)}.json.p','w'));os.replace(f'panel/is/r{int(bas)}.json.p',f'panel/is/r{int(bas)}.json')
    olay('KESTIM',k,int(a),int(b));time.sleep(60);x['kayit']=False
def main():
    threading.Thread(target=durum,daemon=True).start()
    with ThreadPoolExecutor(3) as e:
        while True:
            t0=time.time();C=[k for k in KAN if D[k]['canli']]
            R=[r for r in e.map(kare,C) if r]
            if R:
                for (k,f),p in zip(R,bul.puan(cl.emb([f for _,f in R]))):
                    x=D[k];x['puan'].append(float(p))
                    if p>.005: x['son']=time.time()-4
                    if not x['kayit'] and (p>.02 or sum(q>.005 for q in x['puan'])>=2): x['kayit']=True;x['puan'].clear();threading.Thread(target=al,args=(k,),daemon=True).start()
            json.dump(dict(t=time.time(),kanallar=[dict(k=k,ad=D[k]['ad'],canli=D[k]['canli'],goruldu=D[k]['kayit']) for k in KAN]),open('panel/radar.json.p','w'));os.replace('panel/radar.json.p','panel/radar.json')
            time.sleep(max(1,10-(time.time()-t0)))
if __name__=='__main__': main()

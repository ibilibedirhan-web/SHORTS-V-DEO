"""canli.py <kanal> [--bekle] : yayini bekler, 1080p60 parcalari zaman damgali kaydeder, sohbeti okur, gulme/olay anini bulur.
olaylar: canli/<kanal>/olay.log  (ACILDI / ADAY <epoch> <puan> <sebep> / KAPANDI / HATA)"""
import sys,os,json,time,re,subprocess,threading,collections,datetime as dt,glob
from concurrent.futures import ThreadPoolExecutor
K=sys.argv[1];D=f'canli/{K}';os.makedirs(D+'/ts',exist_ok=True)
SAKLA=int(os.environ.get('SAKLA','9000')) # sn
def olay(*a):
    s=time.strftime('%H:%M:%S ',time.gmtime(time.time()+10800))+' '.join(map(str,a));open(D+'/olay.log','a').write(s+'\n');print(s,flush=True)
def cek(u,o=None,t=12):
    a=['curl','-s','-L','--fail','--max-time',str(t),'-A','Mozilla/5.0',u]
    if o: return subprocess.run(a+['-o',o]).returncode==0
    return subprocess.run(a,capture_output=True,text=True,errors='ignore').stdout
def kanal():
    try: return json.loads(cek(f'https://kick.com/api/v2/channels/{K}'))
    except Exception: return None
iso=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
M=[];gor=set();kilit=threading.Lock();bitti=False
GUL=re.compile(r'KEKW|KEKL|LUL|haha|hahs|ahsh|asda|sdas|sjsj|sksk|random|[bcdfghjklmnpqrstvyzşğç]{6,}',re.I)
SOK=re.compile(r'\b(oha+|noluyo|ne oldu|yok art[ıi]k|hassiktir|ohaa+|clip|klip|kesit)\b',re.I)
BOC=re.compile(r'b[öo]ce[kğ]|hamam',re.I)
def sohbet(cid):
    t=time.time()-8
    with ThreadPoolExecutor(2) as e:
        while not bitti:
            if time.time()-t<7: time.sleep(.5);continue
            u=f'https://kick.com/api/v2/channels/{cid}/messages?start_time='+dt.datetime.utcfromtimestamp(t).strftime('%Y-%m-%dT%H:%M:%S.000Z')
            try: L=json.loads(cek(u))['data']['messages']
            except Exception: time.sleep(1);t+=0 if time.time()-t<30 else 5;continue
            with kilit:
                for m in L:
                    if m['id'] in gor: continue
                    gor.add(m['id']);x=(iso(m['created_at']),m['content'],(m.get('sender') or {}).get('username',''));M.append(x);open(D+'/sohbet.jsonl','a').write(json.dumps(x,ensure_ascii=False)+'\n')
            t+=5
def kaydet():
    var=set();pl=None;hata=0
    while not bitti:
        if not pl:
            d=kanal();m=cek(d['playback_url']) if d and d.get('playback_url') else ''
            L=re.findall(r'RESOLUTION=(\d+)x(\d+).*?\n(https?://\S+)',m)
            if not L: hata+=1;time.sleep(5);continue
            pl=max(L,key=lambda x:int(x[1]))[2];olay('KALITE',max(int(x[1]) for x in L))
        r=cek(pl)
        if '#EXTINF' not in r: pl=None;hata+=1;time.sleep(2);continue
        z=None;son=None
        for l in r.splitlines():
            if l.startswith('#EXT-X-PROGRAM-DATE-TIME:'): z=iso(l.split(':',1)[1])
            elif l.startswith('#EXTINF:'): son=float(l[8:].split(',')[0])
            elif l and l[0]!='#' and z and son:
                f=f'{D}/ts/{int(z*1000)}_{int(son*1000)}.ts'
                if f not in var:
                    if cek(l,f+'.p',20): os.rename(f+'.p',f);var.add(f)
                z+=son
        time.sleep(1.5)
def temizle():
    while not bitti:
        s=time.time()-SAKLA
        for f in glob.glob(D+'/ts/*'):
            if int(os.path.basename(f).split('_')[0])/1000<s: os.remove(f)
        time.sleep(60)
def bul():
    bas=time.time();son=0
    while not bitti:
        time.sleep(3);n=time.time()-8
        with kilit: R=[x for x in M if n-420<x[0]<=n]
        if n-bas<60: continue
        w=lambda a,b,r:sum(1 for x in R if a<x[0]<=b and r.search(x[1]))
        sy=[w(n-15*(i+1),n-15*i,GUL)+.7*w(n-15*(i+1),n-15*i,SOK) for i in range(min(26,int((n-bas)/15)))]
        if len(sy)<4: continue
        orta=sorted(sy[1:])[len(sy[1:])//2];p=sy[0];bo=w(n-15,n,BOC)
        esik=max(7,3*orta+3)
        if (p>=esik or bo>=3) and n-son>35:
            time.sleep(9);son=time.time();s=[x for x in M if n-15<x[0]<=son]
            H=collections.Counter(int(x[0])//3 for x in s if GUL.search(x[1]) or SOK.search(x[1]) or BOC.search(x[1]))
            tp=(H.most_common(1)[0][0]*3 if H else int(n))-5
            olay('ADAY',tp,round(p/max(1,orta),1),f'{p:.0f}/{orta:.0f}','BOCEK' if bo>=3 else '','| '+' / '.join(x[1][:40] for x in s if '[emote' not in x[1])[:220])
acik=None
while True:
    d=kanal();l=d and d.get('livestream')
    if l: break
    if '--bekle' not in sys.argv: olay('KAPALI');sys.exit()
    time.sleep(12)
olay('ACILDI',l.get('created_at'),l.get('viewer_count'),l.get('session_title'));json.dump(dict(ad=l.get('session_title'),bas=l.get('created_at')),open(D+'/yayin.json','w'),ensure_ascii=False)
for f,a in((sohbet,(d['id'],)),(kaydet,()),(temizle,()),(bul,())):
    def g(f=f,a=a):
        while not bitti:
            try: f(*a);return
            except Exception as e: olay('HATA',f.__name__,repr(e)[:150]);time.sleep(3)
    threading.Thread(target=g,daemon=True).start()
yok=0
while yok<8:
    time.sleep(20);d=kanal()
    if d is None: continue
    l=d.get('livestream');yok=0 if l else yok+1
    if l: json.dump(dict(ad=l.get('session_title'),bas=l.get('created_at'),izleyen=l.get('viewer_count'),z=time.time(),parca=len(glob.glob(D+'/ts/*.ts')),mesaj=len(M)),open(D+'/yayin.json','w'),ensure_ascii=False)
bitti=True;olay('KAPANDI')

import json,time,collections,re,os,sys
sys.path.insert(0,'.')
W=re.compile(r'KEKW|KEKL|LUL|haha|ICANT|asda|sjsj|sksk|[bcdfghjklmnpqrstvyzşğç]{6,}',re.I);son=time.time()-60;mo=os.path.getsize('motor.out');ol=os.path.getsize('canli/eray/olay.log');t0=time.time()
while True:
    time.sleep(3)
    for ad,re_ in(('motor.out',r'ISTEK|KURAL|HATA|ISARET|KESIT \S+ (sen|bocek)'),('canli/eray/olay.log',r'KAPANDI|HATA|ACILDI')):
        p=mo if ad=='motor.out' else ol;b=os.path.getsize(ad)
        if b<p: p=0
        with open(ad) as f: f.seek(p);L=f.read()
        if ad=='motor.out': mo=b
        else: ol=b
        for l in L.splitlines():
            if re.search(re_,l): print('PANEL' if ad=='motor.out' else 'YAYIN',l[:600],flush=True)
    if time.time()-t0>300:
        t0=time.time();G=collections.Counter()
        for l in open('canli/eray/sohbet.jsonl'):
            t,c,_=json.loads(l)
            if t>son-5 and W.search(c): G[int(t//10)]+=1
        o='';e=son
        for l in open('canli/eray/dokum.txt'):
            t,_,c=l.partition(' ');t=int(t)
            if t>son:
                e=max(e,t)
                if max(G[t//10],G[t//10+1],G[t//10+2])<34: continue
                o+=f"[{t%100000}{'*'*min(6,max(G[t//10],G[t//10+1])//12)}] {c.strip()} "
        son=e;o=re.sub(r'(\b\S+\b)( \1){3,}',r'\1',o)
        for i in range(0,len(o),900): print(('DOKUM ' if not i else '')+o[i:i+900],flush=True)

import json,subprocess,re,sys,os,time,datetime as dt,urllib.request
from concurrent.futures import ThreadPoolExecutor as T
V=[x for x in json.load(open('dun.json')) if x[0] in('ebonivon','jahrein','hype','grimnax','erlizzy','gokhanoner','bonesaures','cigdemt','swaggybark','videoyun')]
def c(u):
    for _ in(0,1,2):
        r=subprocess.run(['curl','-s','--max-time','12','-A','Mozilla/5.0',u],capture_output=True,text=True).stdout
        if r[:1]=='{': return json.loads(r)
        time.sleep(1)
    return {}
for x in sorted(V,key=lambda x:('ebonivon jahrein hype grimnax erlizzy'.split().index(x[0]) if x[0] in 'ebonivon jahrein hype grimnax erlizzy' else 9)):
    s,st,h,_,u,_2=x;f=f'soh/{s}_{u[:13]}.json'
    if os.path.exists(f) or h<.2: continue
    i=c(f'https://kick.com/api/v2/channels/{s}').get('id');t0=dt.datetime.fromisoformat(st);M={};bos=0
    def g(k):
        t=t0+dt.timedelta(seconds=k*15);r=c(f'https://kick.com/api/v2/channels/{i}/messages?start_time={t.strftime("%Y-%m-%dT%H:%M:%S.000Z")}');return (r.get('data') or {}).get('messages') if r else None
    with T(12) as e: R=list(e.map(g,range(int(h*240))))
    for m in R:
        if m is None: bos+=1;continue
        for y in m or []: M[y['id']]=[round((dt.datetime.fromisoformat(y['created_at'].replace('Z','+00:00'))-t0.replace(tzinfo=dt.timezone.utc)).total_seconds()),y['content']]
    json.dump(sorted(M.values()),open(f,'w'),ensure_ascii=False);print(s,u,h,len(M),'hata',bos,flush=True)
print('BITTI')

import json,subprocess
from concurrent.futures import ThreadPoolExecutor as T
S='eray rraenee wtcn hype elraenn sercanzurna ahmetturku ebonivon jahrein mithrain cavs cavskarahanli bonesaures burhi unlost zeusidiouss sinco miafitz limonify imorr naru saamtwo muratabi muratabigf cordiseps caca batuhanfurkan umurafann husam gokhanoner cigdemt cigdem pqueen kendinemuzisyen purplebixi grimnax videoyun holythoth jekeyy levo swaggybark eekremimamoglu nesrin enisakirazoglu erlizzy rip roux mertabi tanem purplebixi testo taylan levzen'.split()
def g(s):
    try: return s,json.loads(subprocess.run(['curl','-s','--max-time','15','-A','Mozilla/5.0',f'https://kick.com/api/v2/channels/{s}/videos'],capture_output=True,text=True).stdout)
    except Exception: return s,None
with T(6) as e: R=list(e.map(g,dict.fromkeys(S)))
o=[]
for s,v in R:
    if not isinstance(v,list): print(s,'-');continue
    for x in v:
        if x['start_time']>='2026-12-30 12:00': o.append((s,x['start_time'],round(x['duration']/3.6e6,1),x['session_title'],x['video']['uuid'],[c['name'] for c in x.get('categories',[])]))
json.dump(o,open('dun.json','w'));[print(*x) for x in sorted(o,key=lambda x:x[1])]

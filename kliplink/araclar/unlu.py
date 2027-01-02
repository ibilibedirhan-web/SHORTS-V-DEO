import subprocess,re,json,sys
from concurrent.futures import ThreadPoolExecutor as T
S='eray rraenee wtcn hype elraenn sercanzurna ebonivon jahrein ahmetturku mithrain cavs kendinemuzisyen purplebixi pqueen deuxhatin burhi levo zeon holythoth videoyun raufbaba jrokez thomasfbaskan rammus53 ferittv solaryfortnite efeuygac mertabi enesbatur reynmen berkcan kemre atabey unlostv imkaisar bishopirl bf5 batuhanfurkan5 mrsavage twitchlotr askinnur danla gamergizem zehrn deryacan akademikbakis logitechtr barisytb kafalar pintipanda erlizzy'.split()
rg=sys.argv[1];S=[x for x in S if x in 'eray rraenee wtcn hype elraenn sercanzurna ebonivon jahrein ahmetturku mithrain cavs kendinemuzisyen purplebixi pqueen burhi levo zeon holythoth videoyun rammus53 berkcan bishopirl batuhanfurkan5 erlizzy caca cigdemt grimnax gokhanoner'.split()]
def g(s):
    for _ in range(2):
        h=subprocess.run(['curl','-s','-L','--max-time','18','-A','Mozilla/5.0',f'https://kick.com/{s}/clips?sort=view&range={rg}'],capture_output=True,text=True,errors='ignore').stdout.replace('\\"','"').replace('\\\\','\\')
        if len(h)>300000: break
    R={}
    for m in re.finditer(r'"duration":(\d+),"id":"(clip_\w+)".{0,200}?"playback_url":"(.*?)","started_at":"(.*?)".*?"title":"(.*?)","views_count":(\d+)',h):
        if m[4]>='2026-12-30T10': R[m[2]]=(int(m[6]),int(m[1]),m[4][5:16],m[5][:70],s,m[3])
    return s,len(h),R
A={}
with T(8) as e:
    for s,n,R in e.map(g,S):
        print(s,n//1000,len(R),end=' | ');A.update(R)
json.dump(A,open(f'unlu_{rg}.json','w'));print()
for k,x in sorted(A.items(),key=lambda x:-x[1][0])[:60]: print(k[5:],*x[:5])

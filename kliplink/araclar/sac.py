import subprocess,json,sys
from concurrent.futures import ThreadPoolExecutor as T
G=('558:310:985:545','459:340:495:548')
P=('446:248:2:18','1100:815:455:150')
S=json.load(open('sac.json')) if len(sys.argv)>1 else [
 (3065,3099.2,3.0,'540:300:690:708','300:222:850:150'),
 (7160,7194.8,3.1,*P),
 (7160,7201.6,4.2,*P),
 (7640,7787.1,3.1,'1600:890:200:60','680:503:920:470'),
 (7640,7798.2,4.4,*G),
 (7640,7803.5,3.1,'1500:834:160:120','720:533:740:310'),
 (7840,7851.4,5.6,'1700:945:60:40','1060:785:60:190'),
 (7840,7861.9,1.8,G[0],'450:333:800:188'),
 (7840,7867.55,2.2,G[0],'450:333:800:188')]
def r(i):
    b,t,d,c,k=S[i]
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t-b:.3f}','-i',f'sac/h{b}.mp4','-t',str(d),'-filter_complex',f"[0:v]fps=60,split[a][b];[a]crop={c},scale=1080:600:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:600[A];[b]crop={k},scale=1080:800:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:800[B];[A][B]vstack,setsar=1[v]",'-map','[v]','-map','0:a','-c:v','libx264','-preset','superfast','-crf','14','-threads','2','-c:a','pcm_s16le','-ar','48000',f'sac/p{i}.mov'],check=True)
with T(2) as e: list(e.map(r,range(len(S))))
json.dump({"out":"sac","ch":"eray","title":"[Eray] parayı bastı, ekip saçı kazıttı","segs":[[f"sac/p{i}.mov",0,s[2]] for i,s in enumerate(S)],"cam":"1080:600:0:0","content":"1080:800:0:600","cw":1080},open('sac_rn.json','w'))

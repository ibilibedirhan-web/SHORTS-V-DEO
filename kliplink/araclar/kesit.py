"""kesit.py <kanal> <epoch> [once=35] [sonra=12] : canli kayittan 1080p kaynak + kare tablosu + konusma dokumu -> aday/<id>/"""
import sys,os,glob,subprocess,time,json
K,tp=sys.argv[1],float(sys.argv[2]);a=float(sys.argv[3]) if len(sys.argv)>3 else 35;b=float(sys.argv[4]) if len(sys.argv)>4 else 12
i=f'{K[:4]}{int(tp)}';o=f'aday/{i}';os.makedirs(o,exist_ok=True);N=lambda f:[int(x)/1000 for x in os.path.basename(f)[:-3].split('_')]
for _ in range(40):
    F=sorted(glob.glob(f'canli/{K}/ts/*.ts'));
    if F and sum(N(F[-1]))>=tp+b: break
    time.sleep(1)
S=[f for f in F if N(f)[0]+N(f)[1]>tp-a and N(f)[0]<tp+b]
if not S: sys.exit('kayit yok')
open(o+'/l.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in S))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',o+'/l.txt','-c','copy','-bsf:a','aac_adtstoasc',o+'/k.mp4'])
json.dump(dict(id=i,bas=N(S[0])[0],tp=tp-N(S[0])[0]),open(o+'/b.json','w'))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-i',o+'/k.mp4','-vf',"fps=1/3,scale=480:-1,drawtext=text='%{eif\\:t\\:d}':fontsize=34:fontcolor=yellow:box=1:boxcolor=black,tile=5x4",'-frames:v','1',o+'/s.jpg'])
subprocess.run(['ffmpeg','-v','error','-y','-i',o+'/k.mp4','-ac','1','-ar','16000','-af','highpass=f=100',o+'/a.wav']);p.wait()
print(i,'sure',round(sum(N(f)[1] for f in S),1),'an',round(tp-N(S[0])[0],1),flush=True)
import wave,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3);x=np.frombuffer(wave.open(o+'/a.wav').readframes(10**9),'i2').astype('f4')/32768
T=[]
for s in m.transcribe(x,language='tr',beam_size=2,word_timestamps=True,condition_on_previous_text=False,vad_filter=True)[0]:
    T.append([round(s.start,1),round(s.end,1),s.text.strip()]);print(*T[-1],flush=True)
json.dump(T,open(o+'/t.json','w'),ensure_ascii=False)

"""dinle.py <kanal>: canli kaydi surekli yaziya doker -> canli/<kanal>/dokum.txt"""
import sys,os,json,glob,time,subprocess,wave,numpy as np
from faster_whisper import WhisperModel
K=sys.argv[1];os.nice(5);m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
N=lambda f:[int(x)/1000 for x in os.path.basename(f)[:-3].split('_')]
t=time.time()-float(sys.argv[2] if len(sys.argv)>2 else 60)
while True:
    L=sorted(glob.glob(f'canli/{K}/ts/*.ts'));S=[f for f in L if N(f)[0]>=t]
    if sum(N(f)[1] for f in S)<30: time.sleep(4);continue
    if len(S)>30 and sum(N(f)[1] for f in S)>240: S=S[-20:]   # geride kaldiysa yetis
    S=S[:25];z=N(S[0])[0];t=N(S[-1])[0]+.01
    open(f'canli/{K}/d.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in S))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'canli/{K}/d.txt','-vn','-ac','1','-ar','16000',f'canli/{K}/d.wav'],stderr=subprocess.DEVNULL)
    x=np.frombuffer(wave.open(f'canli/{K}/d.wav').readframes(10**9),'i2').astype('f4')/32768
    with open(f'canli/{K}/dokum.txt','a') as o,open(f'canli/{K}/sozler.jsonl','a') as q:
        for s in m.transcribe(x,language='tr',beam_size=1,word_timestamps=True,condition_on_previous_text=False,vad_filter=True,initial_prompt='Eray yayında sohbetle konuşuyor.')[0]:
            o.write(f'{int(z+s.start)} {s.text.strip()}\n');o.flush()
            for w in s.words: q.write(json.dumps([round(z+w.start,2),round(z+w.end,2),w.word.strip()],ensure_ascii=False)+'\n')
    open(f'canli/{K}/dokuldu','w').write(str(t))

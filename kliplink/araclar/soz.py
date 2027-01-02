import sys,wave,numpy as np
from faster_whisper import WhisperModel
import glob,os,subprocess
a,b=float(sys.argv[1]),float(sys.argv[2]);N=lambda f:[int(x)/1000 for x in os.path.basename(f)[:-3].split('_')]
S=[f for f in sorted(glob.glob('canli/eray/ts/*.ts')) if sum(N(f))>a and N(f)[0]<b];z=N(S[0])[0];i=sys.argv[1]
open(f'uv/o{i}.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in S))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'uv/o{i}.txt','-map','0:a','-ac','1','-ar','16000',f'uv/o{i}.wav'])
x=np.frombuffer(wave.open(f'uv/o{i}.wav').readframes(10**9),'i2').astype('f4')/32768
for s in WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2).transcribe(x,language='tr',beam_size=3,word_timestamps=True,condition_on_previous_text=False,initial_prompt=sys.argv[3])[0]:
    print(' '.join(f"{z+w.start-1798906000:.1f}|{w.word.strip()}" for w in s.words)+f" <{z+s.words[-1].end-1798906000:.1f}",flush=True)

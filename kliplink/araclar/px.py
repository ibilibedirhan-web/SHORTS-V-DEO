# tarayici icin hafif, zoomsuz ve logosuz kopyalar
import subprocess,sys,json
from multiprocessing import Pool
from uz_yap import C
from uz_list import P
def g(k):
    i,a,b=C[k];n=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f'uv/v{k:02d}.mp4'],capture_output=True,text=True).stdout.strip().strip(','));D=n/30
    cr='crop=960:540:0:0,' if k in(6,36) else ''
    r=subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',f'{a:.3f}','-i',f'm/{P[i][2]}.mp4','-i',f'uv/c{k:02d}.mp4','-map','0:v','-map','1:a','-t',f'{D:.4f}','-vf',f'fps=30,{cr}scale=960:540','-c:v','libx264','-threads','1','-preset','veryfast','-crf','30','-maxrate','800k','-bufsize','1600k','-g','30','-pix_fmt','yuv420p','-c:a','aac','-b:a','64k','-ac','1','-movflags','+faststart',f'uv/px/p{k:02d}.mp4'],capture_output=True,text=True)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(D*.4),'-i',f'uv/px/p{k:02d}.mp4','-frames:v','1','-vf','scale=160:-1','-q:v','6',f'uv/px/k{k:02d}.jpg'])
    print(k,D,r.stderr[-200:],flush=True)
if __name__=='__main__':
    with Pool(4) as p: p.map(g,[k for k in range(len(C)) if C[k][0] not in(72,193)],chunksize=1)
    print('BITTI')

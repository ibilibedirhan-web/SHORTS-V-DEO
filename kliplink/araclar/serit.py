import os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor as T
a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];N=int(sys.argv[4]) if len(sys.argv)>4 else 30
L=sorted((int(f.split('_')[0])/1000-1798900000,f) for f in os.listdir('canli/eray/ts') if f.endswith('.ts'));b=min(b,L[-1][0])
J=[a+(b-a)*i/(N-1) for i in range(N)];os.makedirs('uv/se',exist_ok=True)
def g(x):
    i,p=x;t,f=min(L,key=lambda x:abs(x[0]-p));subprocess.run(['ffmpeg','-v','error','-y','-i','canli/eray/ts/'+f,'-frames:v','1','-vf',f"scale=480:-2,drawtext=text='{int(t)}':fontsize=26:fontcolor=yellow:box=1:boxcolor=black:x=200:y=4",f'uv/se/{i:02d}.jpg'])
with T(3) as e: list(e.map(g,enumerate(J)))
subprocess.run(['ffmpeg','-v','error','-y','-i','uv/se/%02d.jpg','-vf',f'tile=5x{-(-N//5)}','-frames:v','1',o])

import subprocess,re,json,os
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image,ImageDraw,ImageFont
ns={'json':json,'os':os};exec(re.search(r"^Z=.*?^HOLD=[^\n]*",open('uz2.py').read(),re.S|re.M).group(0),ns)
f=ImageFont.truetype(open('font.txt').read().strip(),22)
L=[(k,z[0]) for k in sorted(ns['Z']) for z in ns['Z'][k]]
def g(x):
    k,t=x;R=[]
    for d in(.3,1.2):
        o=f'uv/zk_{k}_{t}_{d}.png';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t+d),'-i',f'uv/v{k:02d}.mp4','-frames:v','1','-vf','scale=320:-1',o]);R.append(o)
    return R
with T(4) as e: R=list(e.map(g,L))
c=3;S=Image.new('RGB',(640*c+20,184*((len(L)+c-1)//c)));d=ImageDraw.Draw(S)
for n,(x,r) in enumerate(zip(L,R)):
    X,Y=n%c*650,n//c*184
    for j,o in enumerate(r):
        if os.path.exists(o): S.paste(Image.open(o),(X+j*320,Y))
    d.text((X+4,Y+2),f'k{x[0]} {x[1]}',font=f,fill='yellow',stroke_width=2,stroke_fill='black')
S.save('uv/ZK.jpg');print(len(L),S.size)

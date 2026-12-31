import subprocess,sys,glob,os
from uz_yap import C,rn
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor as T
a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
def g(k):
    f=f'uv/c{k:02d}.mp4';D=C[k][2]-C[k][1];r=[]
    for q in(.06,.22,.38,.54,.7,.82,.94):
        x=subprocess.run(['ffmpeg','-v','error','-ss',f'{D*q:.2f}','-i',f,'-frames:v','1','-vf','scale=340:-2','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout;r.append(x)
    return r
ks=[k for k in range(a,b) if os.path.exists(f'uv/c{k:02d}.mp4')]
S=Image.new('RGB',(340*7,214*len(ks)));d=ImageDraw.Draw(S);f=ImageFont.truetype(open('font.txt').read().strip(),17)
with T(2) as e:
    for y,(k,r) in enumerate(zip(ks,e.map(g,ks))):
        for i,x in enumerate(r):
            if len(x)==340*192*3: S.paste(Image.frombytes('RGB',(340,192),x),(i*340,y*214+22))
        d.text((4,y*214+2),f'{k} idx{C[k][0]} {rn(C[k][0])} {C[k][1]}-{C[k][2]}',font=f,fill='yellow')
S.save(o)

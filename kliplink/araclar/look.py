import json,sys,subprocess,numpy as np,wave
from PIL import Image,ImageDraw,ImageFont
from multiprocessing import Pool
P=json.load(open('pool.json'));F=ImageFont.truetype(open('font.txt').read().strip(),19)
def one(i):
    r=P[i];id=r[2];w=wave.open(f'm/a_{id}.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768;D=len(a)/16000
    im=Image.new('RGB',(1980,450),'#111');d=ImageDraw.Draw(im);d.text((4,2),f'{i} {r[0]} {id[-5:]} {D:.1f}s {r[6][:60]}',font=F,fill='yellow')
    for k in range(12):
        t=D*(k+.4)/12;p=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{t:.2f}','-i',f'm/{id}.mp4','-frames:v','1','-vf','scale=330:186','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        x,y=(k%6)*330,26+(k//6)*188
        if len(p)==330*186*3: im.paste(Image.frombytes('RGB',(330,186),p),(x,y))
        d.rectangle((x,y,x+46,y+20),fill='black');d.text((x+2,y),f'{t:.0f}',font=F,fill='white')
    n=int(D*4);e=[np.sqrt((a[j*4000:(j+1)*4000]**2).mean()) for j in range(n)];mx=max(e)+1e-6
    for j,v in enumerate(e): x=j*1980/n;d.rectangle((x,448-40*v/mx,x+1980/n-1,448),fill='#53FC18')
    for s in range(0,int(D),5): d.text((s/D*1980,406),str(s),font=F,fill='#f66')
    return im
if __name__=='__main__':
    ids=list(map(int,sys.argv[2:]))
    with Pool(3) as p: R=p.map(one,ids)
    for g in range(0,len(R),4):
        S=Image.new('RGB',(1980,450*len(R[g:g+4])))
        for q,x in enumerate(R[g:g+4]): S.paste(x,(0,450*q))
        S.save(f'uz/{sys.argv[1]}{g//4}.jpg',quality=82)

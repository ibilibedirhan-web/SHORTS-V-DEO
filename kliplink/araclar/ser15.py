import sys,subprocess
sys.path.insert(0,'/home/user/SHORTS-V-DEO/.claude/skills/stream-clips/scripts')
from sc import titlecard
from PIL import Image,ImageDraw,ImageFont
F=lambda z:ImageFont.truetype(open('font.txt').read().strip(),z)
B=13860; S=[(13951.1,6.8),(13965.4,8.4),(13979.9,11.5)]
off=[0,S[0][1],S[0][1]+S[1][1]];D=sum(s[1] for s in S)
U=[(0,13951.2,13953.3,'Bak ne diyeceğim',0),(0,13953.6,13955.4,'Hesabını ver bana',0),(0,13955.4,13957.85,'Sana 150 dolar atacağım,\ncanlı yayındayım',0),
(1,13965.5,13968.0,'Chate bir selam verir misin?',0),(1,13968.1,13971.6,'Bak, 250 dolar kazandın',0),(1,13971.7,13972.5,'Gerçekten mi?',1),(1,13972.5,13973.75,'Evet, hesabın var mı?',0),
(2,13980.7,13982.6,'Var var, tamam!',1)]
b=Image.new('RGB',(1080,70),'black');d=ImageDraw.Draw(b);k,u='KICK','KICK.COM/SERCANZURNA';w1=d.textlength(k,font=F(44));w2=d.textlength(u,font=F(34));x=(1080-w1-24-w2)/2
d.text((x,35),k,font=F(44),fill='#53FC18',anchor='lm');d.text((x+w1+24,35),u,font=F(34),fill='white',anchor='lm');b.save('seg/z_bar.png')
w=Image.new('RGBA',(420,56),(0,0,0,0));ImageDraw.Draw(w).text((210,28),'@raynaxclips',font=F(34),fill=(255,255,255,150),stroke_width=2,stroke_fill=(0,0,0,110),anchor='mm');w.save('seg/z_wm.png')
titlecard.render('[Sercan] para sözü verdi, kız sevinince kapattı',{"title_size":56,"title_bg":"FFFFFF","title_fg":"111111","width":1080,"title_font_file":None,"title_accent":"E5004F"},'seg/z_t.png')
for i,q in enumerate(U):
    im=Image.new('RGBA',(1080,200),(0,0,0,0));ImageDraw.Draw(im).multiline_text((540,190),q[3],font=F(60),fill='#FFE14D' if q[4] else 'white',stroke_width=7,stroke_fill='black',anchor='md',align='center',spacing=8);im.save(f'seg/z_s{i}.png')
a=['ffmpeg','-v','error','-y']
for s,t in S:a+=['-ss',f'{s-B:.2f}','-t',str(t),'-i','src/u1.mp4']
for p in ['bar','wm','t']+[f's{i}' for i in range(len(U))]:a+=['-loop','1','-i',f'seg/z_{p}.png']
f=''.join(f'[{i}:v]fps=60,setpts=PTS-STARTPTS,format=yuv420p[v{i}];[{i}:a]aresample=48000,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={t-.03}:d=0.03[a{i}];' for i,(s,t) in enumerate(S))
f+='[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a];[v]split[p][q];[p]crop=836:697:100:215,scale=1080:900:flags=lanczos[P];[q]crop=850:590:962:330,scale=170:118,gblur=sigma=5,scale=1080:750:flags=bicubic[Q];color=black:1080x1920:r=60[K];[K][P]overlay=0:0:shortest=1[x];[x][Q]overlay=0:1170[x0];'
f+="[Q2]" if 0 else ''
f+="[x0]drawbox=0:900:1080:270:0x15151a:fill[y];[y][3:v]overlay=0:900[y1];[y1][4:v]overlay=x='(W-w)/2+26*sin(t*1.3)':y='972+4*sin(t*2.1)'[y2];[y2][5:v]overlay=(W-w)/2:1030[z0];"
for i,q in enumerate(U):
    o=off[q[0]]-S[q[0]][0];f+=f"[z{i}][{6+i}:v]overlay=0:680:enable='between(t,{q[1]+o:.2f},{q[2]+o:.2f})'[z{i+1}];"
f+=f"[z{len(U)}]fade=t=out:st={D-.15}:d=0.15[V];[a]loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={D-.15}:d=0.15[A]"
subprocess.run(a+['-filter_complex',f,'-map','[V]','-map','[A]','-t',str(D),'-r','60','-c:v','libx264','-crf','18','-preset','superfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','out/ser15.mp4'],check=True,stdin=subprocess.DEVNULL);print('OK',D,Image.open('seg/z_t.png').size)

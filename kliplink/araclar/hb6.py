import subprocess,sys,json
from PIL import Image,ImageDraw,ImageFont
S=json.load(open(sys.argv[1]));n=S['out'];A,K,E=S['bas'],S['kes'],S['son'];src=S['src']
FT=open('font.txt').read().strip();F=lambda z:ImageFont.truetype(FT,z)
b=Image.new('RGB',(1080,70),'black');d=ImageDraw.Draw(b);k,u='KICK','KICK.COM/'+S['ch'].upper()
w1=d.textlength(k,font=F(44));w2=d.textlength(u,font=F(34));x=(1080-w1-24-w2)/2
d.text((x,35),k,font=F(44),fill='#53FC18',anchor='lm');d.text((x+w1+24,35),u,font=F(34),fill='white',anchor='lm');b.save(f'seg/{n}_bar.png')
w=Image.new('RGBA',(420,56),(0,0,0,0));d=ImageDraw.Draw(w);d.text((210,28),'@raynaxclips',font=F(34),fill=(255,255,255,150),stroke_width=2,stroke_fill=(0,0,0,110),anchor='mm');w.save(f'seg/{n}_wm.png')
L=E-A;q=K-A
bg='scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=12,eq=brightness=-0.12,scale=1080:1920:flags=bilinear'
fc=(f"[0:v]fps=60,setpts=PTS-STARTPTS,format=yuv420p,split=7[a][b][c][d][e][f][g];"
f"[a]crop={S['cam']},scale=270:150:force_original_aspect_ratio=increase,crop=270:150,gblur=sigma=10,scale=1080:600[K];[b]crop={S['cam']},scale=1080:600:force_original_aspect_ratio=decrease:flags=lanczos[L];[K][L]overlay=(W-w)/2:(H-h)/2[T];"
f"[c]crop={S['ust']},{bg}[B1];[d]crop={S['ust']},scale=1080:-2:flags=lanczos[U];[e]crop={S['alt']},scale=1080:-2:flags=lanczos[M];"
f"[f]crop={S['bocek']},{bg}[B2];[g]crop={S['bocek']},scale=-2:1188:flags=lanczos[H];"
f"[B1][U]overlay=0:732[p];[p][M]overlay=0:H-h[P1];[B2][H]overlay=(W-w)/2:732[P2];[P1][P2]overlay=0:0:enable='gte(t,{q:.3f})'[Z];[Z][T]overlay=0:0[x0];"
f"[x0][1:v]overlay=0:600[x1];[x1][2:v]overlay=x='(W-w)/2+26*sin(t*1.3)':y='673+4*sin(t*2.1)',fade=t=out:st={L-.15}:d=0.15[V];"
f"[0:a]aresample=48000,asetpts=PTS-STARTPTS,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.02,afade=t=out:st={L-.15}:d=0.15[A]")
o=f'out/{n}.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(A),'-t',str(L),'-i',src,'-loop','1','-i',f'seg/{n}_bar.png','-loop','1','-i',f'seg/{n}_wm.png','-filter_complex',fc,'-map','[V]','-map','[A]','-t',str(L),'-r','60','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',o],check=True,stdin=subprocess.DEVNULL)
print(o,L)

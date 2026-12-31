"""rn.py spec.json : {out,ch,title,segs:[[src,ss,dur]],cam:"w:h:x:y"|null,content:"w:h:x:y",cw,accent}"""
import json,sys,subprocess
sys.path.insert(0,'/home/user/SHORTS-V-DEO/.claude/skills/stream-clips/scripts')
from sc import titlecard
from PIL import Image,ImageDraw,ImageFont
import glob
S=json.load(open(sys.argv[1])); n=S['out']
FT=S.get('font') or open('font.txt').read().strip()
F=lambda z:ImageFont.truetype(FT,z)
b=Image.new('RGB',(1080,70),'black');d=ImageDraw.Draw(b);k,u='KICK','KICK.COM/'+S['ch'].upper()
w1=d.textlength(k,font=F(44));w2=d.textlength(u,font=F(34));x=(1080-w1-24-w2)/2
d.text((x,35),k,font=F(44),fill='#53FC18',anchor='lm');d.text((x+w1+24,35),u,font=F(34),fill='white',anchor='lm');b.save(f'seg/{n}_bar.png')
w=Image.new('RGBA',(420,56),(0,0,0,0));d=ImageDraw.Draw(w);d.text((210,28),'@raynaxclips',font=F(34),fill=(255,255,255,150),stroke_width=2,stroke_fill=(0,0,0,110),anchor='mm');w.save(f'seg/{n}_wm.png')
if S.get('title'): titlecard.render(S['title'],{"title_size":S.get('ts',56),"title_bg":"FFFFFF","title_fg":"111111","width":1080,"title_font_file":None,"title_accent":"E5004F"},f'seg/{n}_t.png')
cam=S.get('cam');by=600 if cam else S.get('by',330);cw=S['cw'];c=S['content'].split(':')
ch=round(cw*int(c[1])/int(c[0])/2)*2
top=by+70+62; 
if S.get('title'):
    th=Image.open(f'seg/{n}_t.png').height; ty=by+70+62; top=ty+th+14
cy=S.get('cy') or max(top,min(top+(1920-top-ch)//2,1920-ch))
if ch>1920-top: cy=top
a=['ffmpeg','-v','error','-y']
for s in S['segs']: a+=['-ss',str(s[1]),'-t',str(s[2]),'-i',s[0]]
m=len(S['segs']); a+=['-loop','1','-i',f'seg/{n}_bar.png','-loop','1','-i',f'seg/{n}_wm.png']
if S.get('title'): a+=['-loop','1','-i',f'seg/{n}_t.png']
D=sum(s[2] for s in S['segs'])
fc=''.join(f'[{i}:v]fps=60,setpts=PTS-STARTPTS,format=yuv420p[v{i}];[{i}:a]aresample=48000,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={s[2]-.03}:d=0.03[a{i}];' for i,s in enumerate(S['segs']))
fc+=''.join(f'[v{i}][a{i}]' for i in range(m))+f'concat=n={m}:v=1:a=1[v][a];'
bg='scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=12,eq=brightness=-0.12,scale=1080:1920:flags=bilinear'
if cam:
    fc+=f"[v]split=4[p][q][r][s];[p]crop={S['content']},{bg}[B];[q]crop={S['content']},scale={cw}:{ch}:flags=lanczos[C];[r]crop={cam},scale=270:150:force_original_aspect_ratio=increase,crop=270:150,gblur=sigma=10,scale=1080:600[K];[s]crop={cam},scale=1080:600:force_original_aspect_ratio=decrease:flags=lanczos[L];[K][L]overlay=(W-w)/2:(H-h)/2[T];[B][T]overlay=0:0[x0];[x0][C]overlay=(W-w)/2:{cy}[x1];"
else:
    fc+=f"[v]split=2[p][q];[p]crop={S['content']},{bg}[B];[q]crop={S['content']},scale={cw}:{ch}:flags=lanczos[C];[B][C]overlay=(W-w)/2:{cy}[x1];"
fc+=f"[x1][{m}:v]overlay=0:{by}[x2];[x2][{m+1}:v]overlay=x='(W-w)/2+26*sin(t*1.3)':y='{by+73}+4*sin(t*2.1)'[x3];"
if S.get('title'): fc+=f"[x3][{m+2}:v]overlay=(W-w)/2:{ty}[x4];"
fc+=f"[{'x4' if S.get('title') else 'x3'}]fade=t=out:st={D-.15}:d=0.15[V];[a]loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={D-.15}:d=0.15[A]"
o=f'out/{n}.mp4'
a+=['-filter_complex',fc,'-map','[V]','-map','[A]','-t',str(D),'-r','60','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',o]
subprocess.run(a,check=True,stdin=subprocess.DEVNULL)
subprocess.run(['ffmpeg','-v','error','-y','-i',o,'-vf',f'fps={6/D},scale=360:-1,tile=6x1','-frames:v','1',f'f/o_{n}.jpg'],stdin=subprocess.DEVNULL)
print(n,D,'cy',cy,'ch',ch)

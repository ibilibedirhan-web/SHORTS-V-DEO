import subprocess,sys,json
AS='/tmp/claude-0/gk2/as/'
def run(c):
    r=subprocess.run(c,capture_output=True,text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit(1)
VO=['-c:v','libx264','-crf','19','-preset','veryfast','-r','60','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-ac','2']
def base(crop):
    c=f'crop={crop},' if crop else ''
    return f'{c}scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,fps=60'
def seg(o,src,ss,du,ch,crop=None,P=None,zc=(960,540),z=1.25,zl=1.3,zb=None):
    """main segment with hard punch-in at P (relative) for zl seconds"""
    b=base(crop)
    if P is None:
        fv=f'[0:v]{b}[b];[b][1:v]overlay=0:0[v]'
    else:
        w,h=int(1920/z),int(1080/z); x=min(max(zc[0]-w//2,0),1920-w); y=min(max(zc[1]-h//2,0),1080-h)
        if zb: w,h,x,y=zb
        e=min(P+zl,du)
        fv=(f'[0:v]{b},split=3[a][m][c];[a]trim=0:{P},setpts=PTS-STARTPTS[a1];'
            f'[m]trim={P}:{e},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1920:1080,setsar=1[m1];'
            f'[c]trim={e}:{du},setpts=PTS-STARTPTS[c1];[a1][m1][c1]concat=n=3:v=1:a=0[b];[b][1:v]overlay=0:0[v]')
    run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(du),'-i',src,'-i',AS+f'k_{ch}.png','-filter_complex',
         fv+';[0:a]loudnorm=I=-15:TP=-1.5,aresample=48000[a]','-map','[v]','-map','[a]','-t',str(du)]+VO+[o])
def replay(o,src,ss,P,ch,crop=None,zc=(960,540),z=1.45,pre=0.7,post=1.5,rw=1.6,zb=None):
    """rewind (reverse, 4x) then slow-mo zoomed replay of the punch. ss = segment start in src, P relative"""
    t0=ss+P-pre; d=pre+post; b=base(crop)
    w,h=int(1920/z),int(1080/z); x=min(max(zc[0]-w//2,0),1920-w); y=min(max(zc[1]-h//2,0),1080-h)
    if zb: w,h,x,y=zb
    sp=0.6
    fc=(f'[0:v]{b},split[r][s];'
        f'[r]trim=0:{d},setpts=PTS-STARTPTS,reverse,setpts=PTS/4,hue=s=0.2,noise=alls=40:allf=t,eq=contrast=1.2,setsar=1[rv];'
        f'[s]trim=0:{d},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1920:1080,setsar=1,setpts=PTS/{sp},fps=60[sv];'
        f'[rv][sv]concat=n=2:v=1:a=0,fps=60[vv];[vv][1:v]overlay=0:0[v];'
        f'[0:a]atrim=0:{d},asetpts=PTS-STARTPTS,asplit[ra][sa];'
        f'[ra]areverse,atempo=2,atempo=2,volume=0.6[ra1];'
        f'[sa]asetrate=48000*{sp},aresample=48000,loudnorm=I=-15:TP=-1.5,aresample=48000[sa1];[ra1][sa1]concat=n=2:v=0:a=1,aresample=48000[a]')
    run(['ffmpeg','-v','error','-y','-ss',str(t0),'-t',str(d),'-i',src,'-i',AS+f'k_{ch}.png','-filter_complex',fc,'-map','[v]','-map','[a]']+VO+[o])

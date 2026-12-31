# Kurgu ekranindaki duzeni gercek videoya cevirir. Sadece degisen parcalari yeniden isler.
# kullanim: uz3.py <db klasoru veya duzen.json> <cikti.mp4>
import json,sys,os,hashlib,subprocess,wave,numpy as np,cv2,math,glob
from multiprocessing import Pool
import uz2
from uz2 import C,W,H,kir,yapis,oku,bas,rgba,izle,TZ,Z,BAZ
from uz_yap import gain,rn
from uz_list import P
os.makedirs('uv/e',exist_ok=True)
sin=lambda v,a,b:max(a,min(b,v))
def zoom(k,a,z,tak=True):
    s=z.get('s',1.5);p=z['p']
    if z.get('el') and tak:
        uz2.HOLD=s;r=izle(k,[(z['t'],*p[0])],a)[0]
        if r: 
            p=[[float(x),float(y)] for x,y in zip(r[0],r[1])]
            d0=np.array(z['p'][0])-np.array(p[0]);p=[[x+d0[0],y+d0[1]] for x,y in p]
    return dict(t=z['t'],s=s,h=z['h'],p=p)
def video(k,a,D,zs,o,tag,wipe,lg):
    flas=wipe is None;wipe=wipe or 0
    n=round(D*30);base=BAZ.get(k,(0,0,W,H));L=rgba('uv/logo.png',int(lg['w']));lx=int((W-L.shape[1])*lg['x']/100);ly=int((H-L.shape[0])*lg['y']/100);p=oku(k,a,D);e=bas(o);im=None
    if tag: TG=rgba(f'uv/t_{C[k][0]}.png')
    if wipe: WP=rgba('uv/wipe.png')
    for j in range(n):
        b=p.stdout.read(W*H*3)
        if len(b)==W*H*3: im=np.frombuffer(b,np.uint8).reshape(H,W,3)
        t=j/30;r=base;zm=False
        for z in zs:
            u=j-round(z['t']*30);N=max(1,round(z['s']*30))
            if 0<=u<N:
                y=z['p'];q=min(len(y)-1,u/3);i=int(q);f=q-i;i2=min(i+1,len(y)-1);cx=y[i][0]*(1-f)+y[i2][0]*f;cy=y[i][1]*(1-f)+y[i2][1]*f
                h=min(z['h']*(1-.10*u/N),base[3]);w=h*16/9;x=sin(cx-w/2,base[0],base[0]+base[2]-w);yy=sin(cy-h/2,base[1],base[1]+base[3]-h);g=(.45,.85,1.0)[u] if u<3 else 1;sx=sy=0
                if 3<=u<9: s=(9-u)*h*.0045;sx,sy=s*(1 if u%2 else -1),s*(1 if u%4<2 else -1)
                r=(base[0]+(x-base[0])*g+sx,base[1]+(yy-base[1])*g+sy,base[2]+(w-base[2])*g,base[3]+(h-base[3])*g);r=(min(max(r[0],0),W-r[2]),min(max(r[1],0),H-r[3]),r[2],r[3]);zm=True;break
        c=kir(im,r);yapis(c,L,lx,ly,lg['a']/100)
        if tag and .3<=t<4.3 and not zm:
            s=1-(1-min(1,(t-.3)/.4))**3;X=-TG.shape[1]+(TG.shape[1]+48)*s
            if t>3.9: X=48-(TG.shape[1]+60)*min(1,(t-3.9)/.35)**2
            yapis(c,TG,int(X),880)
        if wipe&1 and t<.27: yapis(c,WP,int(-390+2320*t/.27),0)
        if wipe&2 and t>D-.27: yapis(c,WP,int(-2700+2310*(t-D+.27)/.27),0)
        if flas and j<3: c=cv2.addWeighted(c,1-(.7,.4,.15)[j],np.full_like(c,255),(.7,.4,.15)[j],0)
        e.stdin.write(c.tobytes())
    p.kill();e.stdin.close();e.wait()
def ses(k,a,D,o,vol,wipe):
    i,a0,b0=C[k];g=gain(i,a0,b0) if wipe is not None else gain(i,a,a+D)
    f=f"[0:a]asetpts=PTS-STARTPTS,aresample=48000,volume={g:.1f}dB,alimiter=limit=0.84:level=0,volume={vol/100:.2f},alimiter=limit=0.84:level=0,afade=t=in:d={.08 if wipe is not None else .02},afade=t=out:st={D-.18:.3f}:d=0.18,aformat=channel_layouts=stereo[a0]";inp=['-ss',f'{a:.3f}','-t',f'{D+.2:.3f}','-i',f'm/{P[i][2]}.mp4'];mix=['[a0]']
    for bit,seg,dl in((1,'atrim=0.27',0),(2,'atrim=0:0.27',D-.27)):
        if wipe and wipe&bit: inp+=['-i','uv/w.wav'];n=len(mix);f+=f";[{n}:a]aresample=48000,volume=0.5,{seg},asetpts=PTS-STARTPTS,adelay={int(dl*1000)}:all=1,aformat=channel_layouts=stereo[w{n}]";mix.append(f'[w{n}]')
    f+=f";{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,apad,atrim=0:{D:.4f}[a]"
    r=subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',f,'-map','[a]','-ar','48000','-ac','2',o],capture_output=True,text=True)
    if r.returncode: raise Exception(r.stderr[-400:])
def parca(q):
    ad,k,a,D,zs,vol,tag,wipe,lg,h=q;o=f'uv/e/{h}'
    try:
        if not os.path.exists(o+'.mp4'):
            video(k,a,D,[zoom(k,a,z) for z in zs],o+'.p.mp4',tag,wipe,lg);os.replace(o+'.p.mp4',o+'.mp4');yeni=1
        else: yeni=0
        if not os.path.exists(f'{o}_{vol}.wav'): ses(k,a,D,f'{o}_{vol}.wav',vol,wipe)
        print('PARCA',ad,'islendi' if yeni else 'ayni',flush=True);return o
    except Exception as x: print('HATA',ad,repr(x),flush=True);return None
def duzen(src):
    J={r['id']:r for r in json.load(open('uv/pj.json'))};O={};lg=dict(w=190,a=34,x=50,y=3)
    if os.path.isdir(src):
        for f in [f for f in glob.glob(src+'/**/*',recursive=True) if f.endswith(('.json','.jsonl','.txt'))]:
            for s in ([json.loads(l) for l in open(f) if l.strip()] if f.endswith(('l','.txt')) else [json.load(open(f))]):
                d=s.get('data',s);i=s.get('id') or os.path.basename(f).split('.')[0]
                if i=='logo': lg.update({x:d[x] for x in lg if x in d})
                elif i[0]=='k' and i[1:3].isdigit(): O[i]=d
    else: d=json.load(open(src));O=d.get('klip',{});lg.update(d.get('logo',{}))
    R=[]
    for i in set(J)|set(O):
        d=O.get(i,{});b=J.get(d.get('kaynak') or i)
        if not b or d.get('yok') or d.get('on') is False: continue
        R.append(dict(id=i,b=b,sira=d.get('sira',b['sira']),bas=sin(float(d.get('bas',0)),0,b['dur']-.5),son=sin(float(d.get('son',b['dur'])),.5,b['dur']),ses=int(d.get('ses',100)),z=d.get('z',b['z']),parca=bool(d.get('kaynak'))))
    R.sort(key=lambda r:(r['sira'],r['id']));return R,lg
def main(src,out):
    R,lg=duzen(src);Q=[]
    def ekle(ad,k,a,D,zs,vol,tag,wipe):
        D=round(D*30)/30;h=hashlib.md5(json.dumps([k,round(a,3),round(D,4),zs,tag,wipe,lg],sort_keys=True).encode()).hexdigest()[:14];Q.append((ad,k,a,D,zs,vol,tag,wipe,lg,h))
    pj={r['id']:r for r in json.load(open('uv/pj.json'))}
    for j,(k,s,D) in enumerate(TZ): ekle(f'b{j}',k,C[k][1]+s,D,[dict(z,t=round(z['t']-s,3)) for z in pj[f'k{k:02d}']['z'] if s<=z['t']<s+D-.4],100,0,None)
    for n,r in enumerate(R):
        k=int(r['b']['id'][1:]);D=r['son']-r['bas'];zs=[dict(z,t=round(z['t']-r['bas'],3)) for z in r['z'] if r['bas']-.01<=z['t']<r['son']-.1]
        ay=lambda q:q is not None and 0<=q<len(R) and R[q]['b'] is r['b'];w=(0 if ay(n-1) else 1)|(0 if ay(n+1) else 2)
        ekle(r['id'],k,C[k][1]+r['bas'],D,zs,r['ses'],0 if r['parca'] else 1,w)
    if os.environ.get('TOHUM'):  # mevcut v3 parcalarini onbellege koy
        import shutil
        for q in Q: shutil.copy(f"uv/v{q[0]}.mp4" if q[0][0]=='b' else f"uv/v{q[0][1:]}.mp4",f'uv/e/{q[-1]}.mp4')
    print('TOPLAM',len(Q),'yeni',sum(not os.path.exists(f'uv/e/{q[-1]}.mp4') for q in Q),flush=True)
    with Pool(4) as p: S=p.map(parca,sorted(Q,key=lambda q:-q[3]),chunksize=1)
    if None in S: print('HATA eksik parca');return 1
    def sab(f):
        o=f'uv/e/{os.path.basename(f)[:-4]}'
        if not os.path.exists(o+'.mp4'): subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-an','-c','copy',o+'.mp4'],check=True);subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vn','-ar','48000','-ac','2',o+'_100.wav'],check=True)
        return (o+'.mp4',o+'_100.wav')
    L=[(f'uv/e/{q[-1]}.mp4',f'uv/e/{q[-1]}_{q[5]}.wav') for q in Q];L=L[:5]+[sab('uv/intro.mp4')]+L[5:]+[sab('uv/outro.mp4')];A=[];t=0;Bz=[]
    for n,(f,s) in enumerate(L):
        m=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',s,'-f','s16le','-'],capture_output=True).stdout,'<i2').reshape(-1,2)[:m*1600];A.append(np.concatenate([x,np.zeros((m*1600-len(x),2),'<i2')]))
        if 6<=n<len(L)-1 and not R[n-6]['parca']: Bz.append((t,R[n-6]['b']))
        t+=m/30
    w=wave.open('uv/e/ses.wav','wb');w.setparams((2,2,48000,0,'NONE',''));[w.writeframes(a.tobytes()) for a in A];w.close()
    open('uv/e/l.txt','w').write(''.join(f"file '{os.path.basename(f)}'\n" for f,_ in L))
    r=subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','uv/e/l.txt','-i','uv/e/ses.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',out],capture_output=True,text=True)
    if r.returncode: print('HATA',r.stderr[-400:]);return 1
    print('SURE',round(t,2));print('00:00 Açılış')
    for t,b in Bz: s=math.ceil(t);print(f"{s//60:02d}:{s%60:02d} {b['ad']} - {b['baslik']}")
    print('BITTI')
if __name__=='__main__': cv2.setNumThreads(1);sys.exit(main(*sys.argv[1:3]))

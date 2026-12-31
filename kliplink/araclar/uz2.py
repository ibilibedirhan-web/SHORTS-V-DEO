# uzun video v2: komik anda yuze sert zoom + ortada saydam logo
import subprocess,sys,os,json,numpy as np,cv2,math
from multiprocessing import Pool
from uz_yap import C,rn,gain,ENC
from uz_list import P
cv2.setNumThreads(1);W,H=1920,1080
BAZ={6:(0,0,960,540),36:(0,0,960,540)}
Z={0:[(15.4,176,704),(19.2,1080,667)],1:[(17.6,300,166)],2:[(2.2,341,176),(7.7,331,176)],3:[(14.6,574,114)],5:[(6.7,160,367)],6:[(7,259,135),(17.7,259,135)],7:[(14.9,1407,357)],8:[(4.2,1009,486),(17.2,1009,486)],9:[(24.9,264,988)],10:[(4.2,1604,906),(15.7,1454,875)],11:[(7.9,1700,942),(22.6,1697,942)],12:[(11.4,1661,916),(17,1661,930)],13:[(2.9,1138,802),(27.6,994,802)],14:[(2.9,373,404),(22.6,1242,714)],15:[(12.2,1666,714),(20.7,1749,719)],16:[(11.6,383,942)],18:[(8.9,1071,274)],19:[(14.7,326,222),(18.4,316,222)],20:[(16.2,285,176),(26.1,295,180)],21:[(4.7,1775,647)],22:[(9.1,222,140)],23:[(10.15,166,373)],24:[(7.4,212,802),(18.4,212,802)],25:[(8.2,155,135),(26.4,259,150)],26:[(17.3,1645,170),(20.7,605,574)],27:[(9.4,233,233),(22,238,212)],28:[(7.1,166,440)],31:[(19.2,212,631)],33:[(3.6,1428,331)],34:[(9.4,171,693),(14.9,222,693)],35:[(14.3,1508,468)],36:[],38:[(23.6,1248,456)],39:[(6.6,1640,944),(20.1,1712,964)],40:[],41:[(13.9,1392,390)],42:[]}
Z.update({int(k):v for k,v in json.load(open('uv/ek.json')).items()} if os.path.exists('uv/ek.json') else {})
TZ=[(5,6.2,2.2),(3,13.9,2.4),(23,9.6,2.6),(11,21.9,2.6),(13,2.2,2.4)]
HOLD=1.5
def rgba(f,w=None):
    a=cv2.imread(f,-1)
    if w: a=cv2.resize(a,(w,int(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA)
    return a
def yapis(im,p,x,y,al=1):
    h,w=p.shape[:2];x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    s=p[y0-y:y1-y,x0-x:x1-x];a=s[...,3:].astype(np.float32)*(al/255);r=im[y0:y1,x0:x1];r[:]=(r*(1-a)+s[...,:3]*a+.5).astype(np.uint8)
def oku(k,a,D):
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',f'{a:.3f}','-i',f'm/{P[C[k][0]][2]}.mp4','-t',f'{D+.3:.3f}','-an','-vf','fps=30,scale=1920:1080','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);return p
def izle(k,zs,a):
    # her zoom icin yuz kutusu yolu (kare kare, yumusatilmis)
    D=cv2.FaceDetectorYN.create('x/yunet.onnx','',(W,H),.5,.3,60);O=[]
    for t,cx,cy in zs:
        n=int(HOLD*30)+4;p=oku(k,a+t,n/30);Q=[];c=(cx,cy);fh=None
        for j in range(n):
            b=p.stdout.read(W*H*3)
            if len(b)<W*H*3: break
            if j%3==0:
                _,F=D.detect(np.frombuffer(b,np.uint8).reshape(H,W,3));B=None
                if F is not None:
                    E=[(math.hypot(z[0]+z[2]/2-c[0],z[1]+z[3]/2-c[1]),z) for z in F];d,z=min(E,key=lambda e:e[0])
                    if d<(130 if fh is None else max(90,fh*.9)): B=(z[0]+z[2]/2,z[1]+z[3]/2,z[3]);c=B[:2];fh=B[2]
                Q.append(B)
        p.kill();G=[q for q in Q if q]
        if not G: O.append(None);print('YUZ YOK',k,t,flush=True);continue
        for i in range(len(Q)):
            if Q[i] is None: Q[i]=Q[i-1] if i and Q[i-1] else G[0]
        Q=np.array(Q,float);h=np.median(Q[:,2]);K=np.array([.25,.5,.25]);X=[np.convolve(np.pad(Q[:,i],2,'edge'),np.ones(5)/5,'valid') for i in(0,1)]
        ch=float(np.clip(h*1.95,185,780));O.append((X[0],X[1],ch))
    return O
def kir(im,r):
    x,y,w,h=r;M=np.float32([[W/w,0,-x*W/w],[0,H/h,-y*H/h]])
    if w>W-1: return im.copy()
    o=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if w<900: g=cv2.GaussianBlur(o,(0,0),3);o=cv2.addWeighted(o,1.5,g,-.5,0)
    return o
def bas(o): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','23','-maxrate','4500k','-bufsize','9000k','-pix_fmt','yuv420p','-video_track_timescale','30000',o],stdin=subprocess.PIPE)
def isle(k,a,D,zs,o,tag,wipe):
    n=round(D*30);base=BAZ.get(k,(0,0,W,H));Y=izle(k,zs,a);LG=rgba('uv/logo.png',400);p=oku(k,a,D);e=bas(o);im=None
    if tag: TG=rgba(f'uv/t_{C[k][0]}.png')
    if wipe: WP=rgba('uv/wipe.png')
    for j in range(n):
        b=p.stdout.read(W*H*3)
        if len(b)==W*H*3: im=np.frombuffer(b,np.uint8).reshape(H,W,3)
        t=j/30;r=base;sx=sy=0
        for (zt,_,_),y in zip(zs,Y):
            u=j-round(zt*30);N=int(HOLD*30)
            if y and 0<=u<N:
                q=min(len(y[0])-1,u/3);i=int(q);f=q-i;i2=min(i+1,len(y[0])-1);cx=y[0][i]*(1-f)+y[0][i2]*f;cy=y[1][i]*(1-f)+y[1][i2]*f
                h=y[2]*(1-.10*u/N);w=h*16/9;x=min(max(cx-w/2,0),W-w);yy=min(max(cy-h*.50,0),H-h);g=(.45,.85,1.0)[u] if u<3 else 1
                if 3<=u<9: s=(9-u)*h*.0045;sx,sy=s*(1 if u%2 else -1),s*(1 if u%4<2 else -1)
                r=(base[0]+(x-base[0])*g+sx,base[1]+(yy-base[1])*g+sy,base[2]+(w-base[2])*g,base[3]+(h-base[3])*g);r=(min(max(r[0],0),W-r[2]),min(max(r[1],0),H-r[3]),r[2],r[3])
        c=kir(im,r);zoom=r is not base;yapis(c,LG,W//2-200,H//2-LG.shape[0]//2,.11 if zoom else .24)
        if tag and .3<=t<4.3 and not zoom:
            s=1-(1-min(1,(t-.3)/.4))**3;X=-TG.shape[1]+(TG.shape[1]+48)*s
            if t>3.9: X=48-(TG.shape[1]+60)*min(1,(t-3.9)/.35)**2
            yapis(c,TG,int(X),880)
        if wipe:
            if t<.27: yapis(c,WP,int(-390+2320*t/.27),0)
            if t>D-.27: yapis(c,WP,int(-2700+2310*(t-D+.27)/.27),0)
        if not wipe and j<3: c=cv2.addWeighted(c,1-(.7,.4,.15)[j],np.full_like(c,255),(.7,.4,.15)[j],0)
        e.stdin.write(c.tobytes())
    p.kill();e.stdin.close();e.wait()
def git(x):
    try:
        if x[0]=='c':
            k=x[1];i,a,b=C[k];r=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'm/{P[i][2]}.mp4'],capture_output=True,text=True).stdout);D=round((min(b,r-.05)-a)*30)/30
            isle(k,a,D,[z for z in Z.get(k,[]) if z[0]+.5<D-.3],f'uv/v{k:02d}.mp4',1,1)
        else:
            j=x[1];k,s,D=TZ[j];i,a,b=C[k];isle(k,a+s,D,[(z[0]-s,*z[1:]) for z in Z[k] if s<=z[0]<s+D-.4],f'uv/vb{j}.mp4',0,0)
        print(x,'ok',flush=True)
    except Exception as ex: print('HATA',x,repr(ex),flush=True)
if __name__=='__main__':
    ALL=[('b',j) for j in range(5)]+[('c',k) for k in sorted(range(len(C)),key=lambda k:-(C[k][2]-C[k][1])) if C[k][0] not in(72,193)]
    if len(sys.argv)>1: ALL=[('c',int(v)) if v[0]!='b' else ('b',int(v[1])) for v in sys.argv[1:]]
    with Pool(4) as p: p.map(git,ALL,chunksize=1)
    print('BITTI',flush=True)

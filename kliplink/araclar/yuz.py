import subprocess,sys,json,cv2,numpy as np
from uz_yap import C,rn
from uz_list import P
k0,k1=int(sys.argv[1]),int(sys.argv[2]);D=cv2.FaceDetectorYN.create('x/yunet.onnx','',(1920,1080),.6,.3,50)
cv2.setNumThreads(1)
def fr(f,t):
    x=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(x,np.uint8).reshape(1080,1920,3).copy() if len(x)==6220800 else None
for k in range(k0,k1,int(sys.argv[3])):
    i,a,b=C[k]
    if i in(72,193): continue
    f=f'm/{P[i][2]}.mp4';x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',f,'-vn','-ac','1','-ar','8000','-af','highpass=f=200,lowpass=f=3500','-f','f32le','-'],capture_output=True).stdout,np.float32)
    n=2000;e=np.array([np.sqrt((x[j:j+n]**2).mean()) for j in range(0,len(x)-n,n)]);e=np.convolve(e,np.ones(3)/3,'same');T=[];q=e.copy();q[:6]=0;q[-7:]=0
    while len(T)<4 and q.max()>0.35*e.max():
        j=int(q.argmax());T.append(j*.25);q[max(0,j-12):j+13]=0
    R=[]
    for t in T:
        s=[]
        for d in(-.2,.3,.8):
            m=fr(f,a+t+d)
            if m is None: continue
            _,F=D.detect(m);u=[] if F is None else [[int(v) for v in z[:4]]+[round(float(z[14]),2)] for z in F]
            if d==.3: g=m.copy();[cv2.rectangle(g,(z[0],z[1]),(z[0]+z[2],z[1]+z[3]),(0,255,0),5) for z in u];[cv2.putText(g,str(c),(z[0],z[1]-6),0,1.6,(0,255,255),5) for c,z in enumerate(u)];cv2.imwrite(f'uv/y_{k:02d}_{len(R)}.jpg',cv2.resize(g,(480,270)))
            s.append(u)
        R.append([round(t,2),round(float(e[int(t*4)]/e.max()),2),s])
    json.dump(R,open(f'uv/y_{k:02d}.json','w'));print(k,i,rn(i),[(r[0],r[1],len(r[2][1]) if len(r[2])>1 else 0) for r in R],flush=True)

import onnxruntime as ort,numpy as np,subprocess,sys
from PIL import Image
so=ort.SessionOptions();so.intra_op_num_threads=1;m=ort.InferenceSession('rvm/rvm.onnx',so,providers=['CPUExecutionProvider'])
n,src,ss,crop,dur=sys.argv[1:6];w,h=map(int,crop.split(':')[:2]);s=960/w;W=960;H=int(h*s)//2*2
r=subprocess.run(['ffmpeg','-v','error','-ss',str(float(ss)-.5),'-t',str(float(dur)+.5),'-i',src,'-vf',f'crop={crop},fps=30,hqdn3d=2,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.7,eq=contrast=1.08:saturation=1.2:brightness=0.03','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
A=np.frombuffer(r,np.uint8).reshape(-1,H,W,3);rec=[np.zeros((1,1,1,1),np.float32)]*4;out=[]
for f in A:
    x=(f.transpose(2,0,1)[None]/255).astype(np.float32)
    fg,p,*rec=m.run(None,{'src':x,**{f'r{i+1}i':rec[i] for i in range(4)},'downsample_ratio':np.array([.4],np.float32)})
    out.append(np.concatenate([(fg[0].transpose(1,2,0)*255).astype('u1'),(p[0].transpose(1,2,0)*255).astype('u1')],2))
o=np.stack(out[15:]);np.save(f'seg/k_{n}.npy',o)
s=Image.new('RGB',(1200,int(400*H/W)),(255,60,120))
for i,k in enumerate((2,len(o)//2,len(o)-2)): t=Image.fromarray(o[k]).resize((400,s.height));s.paste(t,(i*400,0),t)
s.save(f'f/k_{n}.jpg');print(n,o.shape)

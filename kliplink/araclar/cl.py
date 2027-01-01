import sys,glob,os,numpy as np,onnxruntime as ort
from PIL import Image
from concurrent.futures import ThreadPoolExecutor as T
o=ort.SessionOptions();o.intra_op_num_threads=2
V=ort.InferenceSession('clip/vision_model_quantized.onnx',o)
M=np.array([.48145466,.4578275,.40821073],'f4');S=np.array([.26862954,.26130258,.27577711],'f4')
def crops(p):
    try: im=Image.open(p).convert('RGB')
    except Exception: im=Image.new('RGB',(240,135))
    w,h=im.size;R=[im,im.crop((w*.3,0,w*.7,h)),im.crop((w*.2,0,w*.8,h))]
    return [((np.asarray(r.resize((224,224),3),'f4')/255-M)/S).transpose(2,0,1) for r in R]
def emb(F):
    O=[]
    with T(2) as e:
        for i in range(0,len(F),8):
            x=np.stack([c for cs in e.map(crops,F[i:i+8]) for c in cs]);y=V.run(None,{'pixel_values':x})[0];O.append(y/np.linalg.norm(y,axis=1,keepdims=True))
    return np.concatenate(O).reshape(-1,3,512)
def txt(L):
    from tokenizers import Tokenizer
    k=Tokenizer.from_file('clip/tokenizer.json');s=ort.InferenceSession('clip/text_model_quantized.onnx');R=[]
    for l in L:
        y=s.run(None,{'input_ids':np.array([k.encode(l).ids],'i8')})[0][0];R.append(y/np.linalg.norm(y))
    return np.array(R)
if __name__=='__main__':
    for d in sys.argv[1:]:
        F=sorted(glob.glob(d+'/*.jpg'))
        if not F or os.path.exists(d+'.npz') and len(np.load(d+'.npz')['f'])==len(F): continue
        np.savez(d+'.npz',e=emb(F).astype('f2'),f=np.array([os.path.basename(f)[:-4] for f in F]));print(d,len(F),flush=True)

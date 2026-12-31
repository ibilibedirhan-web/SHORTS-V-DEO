import torch,glob,sys,os,numpy as np
from PIL import Image
from transformers import CLIPModel,CLIPProcessor
k=int(sys.argv[1]);n=int(sys.argv[2]);torch.set_num_threads(1)
M='openai/clip-vit-base-patch32';m=CLIPModel.from_pretrained(M).eval();p=CLIPProcessor.from_pretrained(M)
T=["a photo of a cockroach","a cartoon cockroach character","a person in a room","a video game","a man talking","a tiktok video of people","a dark screen","a website screenshot"]
g=lambda x:getattr(x,"pooler_output",x)
fs=sorted(glob.glob('fr/*.jpg'))[k::n]
with torch.no_grad():
    t=g(m.get_text_features(**p(text=T,return_tensors='pt',padding=True)));t=t/t.norm(dim=-1,keepdim=True)
    o=open(f'cl{k}.txt','w')
    for i in range(0,len(fs),32):
        F=[];I=[]
        for f in fs[i:i+32]:
            try:
                im=Image.open(f).convert('RGB');w,h=im.size
                I+= [im,im.crop((int(w*.25),0,w,h)).crop((0,0,int(w*.62),h))];F.append(f)
            except Exception: pass
        if not F: continue
        v=g(m.get_image_features(**p(images=I,return_tensors='pt')));v=v/v.norm(dim=-1,keepdim=True)
        s=(100*v@t.T).softmax(-1)[:,:2].sum(-1).view(-1,2).max(1).values
        for f,x in zip(F,s): o.write(f'{x:.3f} {f}\n')
        o.flush()

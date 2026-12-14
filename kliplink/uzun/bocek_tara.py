import sys,glob,torch
torch.set_num_threads(2)
from PIL import Image
from transformers import CLIPModel,CLIPProcessor
M=CLIPModel.from_pretrained("openai/clip-vit-base-patch32").eval();P=CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
T=["a photo of a cockroach","a cockroach character","a person sitting at a computer","a video game screenshot","a website screenshot","a person talking to the camera","a dark scene","cartoon duck characters","a colorful game menu"]
ids=sys.argv[1:]
for i in map(int,ids):
  fs=sorted(glob.glob(f'fr{i}/*.jpg'))
  with open(f'sc{i}.txt','w') as o:
    for k in range(0,len(fs),64):
      b=fs[k:k+64]; ims=[Image.open(p).convert('RGB') for p in b]
      with torch.no_grad():
        pr=M(**P(text=T,images=ims,return_tensors="pt",padding=True)).logits_per_image.softmax(-1)[:,:2].sum(-1)
      for p,s in zip(b,pr.tolist()):
        n=int(p.split('/')[-1][:5]); o.write(f'{1860+i*4560+(n-1)*3} {s:.3f}\n')
      o.flush()

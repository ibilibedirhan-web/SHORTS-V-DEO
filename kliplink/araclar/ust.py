import numpy as np,sys
from bul import puan
from PIL import Image,ImageDraw,ImageFont
K=int(sys.argv[2]);L=[]
for d in sys.argv[3:]:
    z=np.load(d+'/k.npz');s=puan(z['e']);L.append([(d,str(z['f'][j]),s[j]) for j in np.argsort(-s)[:K]])
R=(K+9)//10;S=Image.new('RGB',(2400,150*R*len(L)));D=ImageDraw.Draw(S);F=ImageFont.truetype(open('font.txt').read().strip(),15)
for r,l in enumerate(L):
    for i,(d,f,s) in enumerate(l):
        X,Y=i%10*240,(r*R+i//10)*150;S.paste(Image.open(f'{d}/k/{f}.jpg'),(X,Y+15));D.text((X,Y),f'{d[3:12]} {int(f)} {s:.3f}',font=F,fill='yellow')
S.save(sys.argv[1])

import glob,re,os,json
from ny_find3k import K
N={}
for f in glob.glob('sub2/*.vtt'): N[f[-12:-4]]=f[5:-13]
for d in sorted(glob.glob('sub2/_*/')):
    u=d[6:-1]
    if not os.path.exists(d+'cfg'): continue
    last=-9;o=0
    for f in sorted(glob.glob(d+'*.vtt')):
        x=re.findall(r'-->[^\n]*\n(.*?)(?=\n\n|\Z)',open(f,errors='ignore').read(),re.S)
        i=int(f[-9:-4])
        for y in x:
            y=' '.join(y.split())
            if K.search(y) and i-last>1 and o<12: last=i;o+=1;print(N.get(u,u),u,i*10,x and ' '.join(x[-1].split())[:170]);break

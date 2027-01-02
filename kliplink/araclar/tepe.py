import json,sys,re,glob,collections
M=json.load(open(glob.glob(sys.argv[1])[0]));H=collections.Counter();W=re.compile(r'KEKW|KEKL|haha|asd|sjs|LUL|sdf|dhs|random',re.I)
for t,c in M:
    if W.search(c): H[t//15]+=1
g=[]
for b,n in sorted(H.items(),key=lambda x:-x[1]):
    if all(abs(b-x)>4 for x,_ in g): g.append((b,n))
    if len(g)>=14: break
for b,n in g:
    print(b*15,f'{b*15//3600}:{b*15//60%60:02d}:{b*15%60:02d}',n,' / '.join(c[:45] for t,c in M if b*15<=t<b*15+25 and '[emote' not in c)[:260])

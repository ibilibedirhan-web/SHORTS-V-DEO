import json,glob,re,collections
K='deniz|emily|berkcan|reynmen|memati|lvbel|sevgili|yenge|zehra|telefon|aradı|konuk|utandı|kızardı|eski sevgili|barış|misafir|ekip|kavga|torpil|ağla'
W=re.compile(r'KEKW|KEKL|haha|asd|sjs|LUL|sdf|dhs|random|jsj|aha',re.I)
for f in sorted(glob.glob('soh/eray*')):
    M=json.load(open(f));print('#####',f,len(M))
    for k in K.split('|'):
        H=collections.Counter(t//120 for t,c in M if k in c.lower().replace('İ','i'))
        n=sum(H.values())
        if n>14: print('  ',k,n,[(f'{b*2//60}:{b*2%60:02d}',c) for b,c in H.most_common(5)])
    H=collections.Counter(t//15 for t,c in M if W.search(c));g=[]
    for b,n in sorted(H.items(),key=lambda x:-x[1]):
        if all(abs(b-x)>6 for x,_ in g): g.append((b,n))
        if len(g)>=12: break
    for b,n in g: print(f'{b*15//3600}:{b*15//60%60:02d}:{b*15%60:02d}',n,' / '.join(c[:40] for t,c in M if b*15<=t<b*15+25 and '[emote' not in c and not re.search(r'[A-ZĞÜŞİÖÇ]{14}',c))[:230])

"""yap.py '<json>': {sebep, segs(1798900000'e gore), baslik, aciklama, yt, saat, duzen?, cam?, ekran?, zoom?}  taslaktan bitmis kesit"""
import json,glob,sys,time
j=json.loads(sys.argv[1]);Z=1798900000
for _ in range(15):
    K=[json.load(open(f)) for f in glob.glob('panel/k_*.json')];k=next((k for k in K if k['sebep']==j['sebep']),None)
    if k and k['durum']!='hazirlaniyor' and 'bas' in k: break
    time.sleep(3)
else: sys.exit('taslak yok')
o=Z-k['bas'];n=int(time.time()*1000)
g={**k['kurgu'],'segs':[[a+o,b+o] for a,b in j['segs']],'duzen':j.get('duzen','kamera'),'cam':j.get('cam',[.03,.548,.18,.244]),'ekran':j.get('ekran',[.25,0,.75,1]),'baslik':j['baslik'],'baslikAcik':bool(j['baslik']),'zoom':[[t+o,x,y] for t,x,y in j.get('zoom',[])]}
json.dump({'tur':'yaz','kesit':k['id'],'alan':{'kimden':'claude',**{x:j.get(x,'') for x in('aciklama','yt','saat')}}},open(f'panel/is/{n}a.json','w'))
json.dump({'tur':'render','kesit':k['id'],'kurgu':g},open(f'panel/is/{n}b.json','w'));print(k['id'])

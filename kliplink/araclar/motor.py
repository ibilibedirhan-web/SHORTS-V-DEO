"""motor.py : panel sitesi ile bu makine arasindaki isci. Canli kayittan keser, kurguya gore 1080x1920 render alir, panele yukler."""
import sys,os,json,time,glob,re,subprocess,threading,queue,collections,hashlib,math
sys.path.insert(0,'/home/user/SHORTS-V-DEO/.claude/skills/stream-clips/scripts')
from sc import titlecard
from PIL import Image,ImageDraw,ImageFont
SITE=os.environ.get('SITE','https://shorts-v-deo.onrender.com');AN=open('canli/anahtar/motor').read()
K='eray';P='panel';os.makedirs(P+'/d',exist_ok=True);FT=open('font.txt').read().strip()
kilit=threading.RLock();Q=queue.PriorityQueue();say=0
def ayar(ad,v):
    try: return json.load(open(f'{P}/{ad}.json'))
    except Exception: return v
def yazj(ad,v):
    t=f'{P}/{ad}.json.p';json.dump(v,open(t,'w'),ensure_ascii=False);os.replace(t,f'{P}/{ad}.json')
def http(m,u,veri=None,dosya=None,t=25):
    a=['curl','-s','--fail','--max-time',str(t),'-X',m,'-H',f'@canli/anahtar/baslik',SITE+u]
    if dosya: a+=['--upload-file',dosya]
    elif veri is not None: a+=['-H','Content-Type: application/json','--data-binary','@-']
    r=subprocess.run(a,input=json.dumps(veri,ensure_ascii=False) if veri is not None else None,capture_output=True,text=True)
    if r.returncode: raise OSError(f'{m} {u} curl {r.returncode}')
    return json.loads(r.stdout or 'null')
open('canli/anahtar/baslik','w').write('X-Anahtar: '+AN+'\n');os.chmod('canli/anahtar/baslik',0o600)
VARS=dict(duzen='ust',cam=[0,0,.25,.25],ekran=[0,0,1,1],baslik='',baslikAcik=True,bar=True,filigran=True,ses=1,zoom=[])
def duzen(): return {**VARS,**ayar('duzen',{})}
def kes_yukle(i): return ayar('k_'+i,None)
def kesitler(): return [json.load(open(f)) for f in glob.glob(P+'/k_*.json')]
def kaydet(k):
    with kilit: k['surum']=k.get('surum',0)+1;yazj('k_'+k['id'],k)
    kirli.add(k['id']);uyan.set()
kirli=set();uyan=threading.Event();isler=[]
def sayi(x,a,b,v):
    try: x=float(x)
    except Exception: return v
    return min(b,max(a,x)) if math.isfinite(x) else v
def metin(x,n=140): return re.sub(r'[\x00-\x1f\x7f]',' ',str(x or ''))[:n].strip()
def temiz(g,sure):
    "panelden gelen kurguyu dogrular"
    v=duzen();g=g if isinstance(g,dict) else {}
    def kutu(x,d):
        if not(isinstance(x,list) and len(x)==4): x=d
        w=sayi(x[2],.05,1,d[2]);h=sayi(x[3],.05,1,d[3]);return [round(sayi(x[0],0,1-w,0),4),round(sayi(x[1],0,1-h,0),4),round(w,4),round(h,4)]
    S=[]
    for s in (g.get('segs') or [])[:30]:
        if isinstance(s,list) and len(s)==2:
            a=sayi(s[0],0,sure,0);b=sayi(s[1],0,sure,sure)
            if b-a>=.2: S.append([round(a,2),round(b,2)])
    Z=[[round(sayi(z[0],0,sure,0),2),round(sayi(z[1],0,1,.5),3),round(sayi(z[2],0,1,.5),3)] for z in (g.get('zoom') or [])[:20] if isinstance(z,list) and len(z)==3]
    return dict(segs=S or [[0,sure]],duzen=g.get('duzen') if g.get('duzen') in('ust','kamera','tam') else v['duzen'],cam=kutu(g.get('cam'),v['cam']),ekran=kutu(g.get('ekran'),v['ekran']),
      baslik=metin(g.get('baslik')),baslikAcik=bool(g.get('baslikAcik',True)),bar=bool(g.get('bar',True)),filigran=bool(g.get('filigran',True)),ses=sayi(g.get('ses'),0,2,1),zoom=Z)
F=lambda z:ImageFont.truetype(FT,z)
def render(k,g,cik):
    i=k['id'];src=k['src'];n=f'{P}/d/{i}';ch=k.get('kanal',K);SW,SH=1920,1080
    px=lambda b:[int(b[2]*SW)//2*2,int(b[3]*SH)//2*2,int(b[0]*SW)//2*2,int(b[1]*SH)//2*2]
    cam,ek=px(g['cam']),px(g['ekran']);cr=lambda b:'crop='+':'.join(map(str,b))
    b=Image.new('RGB',(1080,70),'black');d=ImageDraw.Draw(b);u='KICK.COM/'+ch.upper();w1=d.textlength('KICK',font=F(44));w2=d.textlength(u,font=F(34));x=(1080-w1-24-w2)/2
    d.text((x,35),'KICK',font=F(44),fill='#53FC18',anchor='lm');d.text((x+w1+24,35),u,font=F(34),fill='white',anchor='lm');b.save(n+'_bar.png')
    w=Image.new('RGBA',(420,56),(0,0,0,0));d=ImageDraw.Draw(w);d.text((210,28),'@raynaxclips',font=F(34),fill=(255,255,255,150),stroke_width=2,stroke_fill=(0,0,0,110),anchor='mm');w.save(n+'_wm.png')
    bas=g['baslikAcik'] and bool(re.sub(r'[\[\]\s]','',g['baslik']));th=0
    if bas: th=titlecard.render(g['baslik'],{"title_size":56,"title_bg":"FFFFFF","title_fg":"111111","width":1080,"title_font_file":None,"title_accent":"E5004F"},n+'_t.png')[2]
    S=g['segs'];m=len(S);D=sum(b-a for a,b in S);a=['ffmpeg','-v','error','-y']
    for s in S: a+=['-ss',str(s[0]),'-t',str(round(s[1]-s[0],3)),'-i',src]
    fc=''.join(f'[{j}:v]fps=60,setpts=PTS-STARTPTS,format=yuv420p[v{j}];[{j}:a]aresample=48000,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={s[1]-s[0]-.03:.3f}:d=0.03[a{j}];' for j,s in enumerate(S))
    fc+=''.join(f'[v{j}][a{j}]' for j in range(m))+f'concat=n={m}:v=1:a=1[v][a];'
    # zoom anlari cikis zamanina cevrilir
    Z=[];o=0
    for s in S:
        Z+=[(o+z[0]-s[0],z[1],z[2]) for z in g['zoom'] if s[0]<=z[0]<s[1]-.2];o+=s[1]-s[0]
    dz=g['duzen'];ana={'ust':cam,'kamera':cam,'tam':ek}[dz]
    bg='fps=20,scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=13,eq=brightness=-0.13,scale=1080:1920:flags=fast_bilinear'
    if dz=='ust': by=600;ah=600;ay=0
    else:
        ah=min(1240 if dz=='kamera' else 1080,round(1080*ana[1]/ana[0]/2)*2);ay=max(0,(1920-ah)//2);by=ay+ah if dz=='kamera' else ay-70
    nz=len(Z);fc+=f'[v]split={3+nz}[p][q]'+('[r]' if 1 else '')+''.join(f'[z{j}]' for j in range(nz))+';'
    fc+=f'[p]{cr(ek if dz=="tam" else cam)},{bg}[B];'
    kat=lambda b:f'{cr(b)},scale=1080:{ah}:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:{ah}'
    if dz=='ust':
        fc+=f'[q]split[q1][q2];[q1]{cr(cam)},scale=270:150:force_original_aspect_ratio=increase,crop=270:150,gblur=sigma=10,scale=1080:600[K];[q2]{cr(cam)},scale=1080:600:force_original_aspect_ratio=decrease:flags=lanczos[L];[K][L]overlay=(W-w)/2:(H-h)/2[T];[B][T]overlay=0:0[x];'
        ty=by+(132 if g['filigran'] else 84) if g['bar'] else 620;top=(ty+th+14) if bas else (by+(130 if g['filigran'] else 74) if g['bar'] else 600)
        eh=round(1080*ek[1]/ek[0]/2)*2;ew=1080;bos=1920-top
        if eh>bos: eh=bos//2*2;fit=f'scale=1080:{eh}:force_original_aspect_ratio=decrease:flags=lanczos'
        else: fit=f'scale=1080:{eh}:flags=lanczos'
        fc+=f'[r]{cr(ek)},{fit}[C];[x][C]overlay=(W-w)/2:{top+(bos-eh)//2}[y];'
    else:
        ty=max(60,ay-th-30-(70 if dz=="tam" and g["bar"] else 0));fc+=f'[r]nullsink;[q]{kat(ana)}[T];[B][T]overlay=0:{ay}[y];'
    for j,(t,zx,zy) in enumerate(Z):
        zw,zh=int(ana[0]/1.7)//2*2,int(ana[1]/1.7)//2*2
        # zx,zy tam karede normalize yuz noktasi
        X=min(ana[2]+ana[0]-zw,max(ana[2],int(zx*SW-zw/2)))//2*2;Y=min(ana[3]+ana[1]-zh,max(ana[3],int(zy*SH-zh*.45)))//2*2
        fc+=f"[z{j}]{kat([zw,zh,X,Y])}[w{j}];[y][w{j}]overlay=0:{ay}:enable='between(t,{t:.2f},{t+1.5:.2f})'[y{j}];";fc=fc[:-1]+';' ;fc+=f'[y{j}]null[y];' if 0 else ''
        fc=fc.replace(f'[y{j}];',f'[yy{j}];') if 0 else fc
        son=f'y{j}'
        if j+1<nz: fc=fc
    # zoom zincirini tek isimle bagla
    if nz:
        for j in range(1,nz): fc=fc.replace(f'[y][w{j}]',f'[y{j-1}][w{j}]')
    y=f'y{nz-1}' if nz else 'y';say=m
    for acik,dosya,yer in((g['bar'],'_bar.png',f'0:{by}'),(g['filigran'],'_wm.png',f"x='(W-w)/2+26*sin(t*1.3)':y='{(by+73) if g['bar'] else 1800}+4*sin(t*2.1)'"),(bas,'_t.png',f'(W-w)/2:{ty}')):
        if acik: a+=['-i',n+dosya];fc+=f'[{y}][{say}:v]overlay={yer}[o{say}];';y=f'o{say}';say+=1
    fc+=f'[{y}]null[V];[a]loudnorm=I=-14:TP=-1.5:LRA=11,volume={g["ses"]},alimiter=limit=0.89,afade=t=out:st={max(0,D-.12):.3f}:d=0.12[A]'
    a+=['-filter_complex_threads','4','-filter_complex',fc,'-map','[V]','-map','[A]','-t',f'{D:.3f}','-r','60','-c:v','libx264','-crf','19','-maxrate','14M','-bufsize','20M','-preset','superfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',cik]
    r=subprocess.run(a,stdin=subprocess.DEVNULL,capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[-300:])
    return round(D,2)
N=lambda f:[int(x)/1000 for x in os.path.basename(f)[:-3].split('_')]
def kaynak(i,a,b,K=K):
    for _ in range(45):
        L=sorted(glob.glob(f'canli/{K}/ts/*.ts'))
        if L and sum(N(L[-1]))>=b: break
        time.sleep(1)
    S=[f for f in L if sum(N(f))>a and N(f)[0]<b]
    if not S: raise RuntimeError('bu anın kaydı yok')
    o=f'{P}/d/{i}';open(o+'.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in S))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',o+'.txt','-c','copy','-bsf:a','aac_adtstoasc','-movflags','+faststart',o+'_k.mp4'],check=True)
    return o+'_k.mp4',N(S[0])[0]
def onizle(i,src,an):
    o=f'{P}/d/{i}'
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vf','scale=960:-2,fps=30','-c:v','libx264','-preset','veryfast','-crf','27','-g','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart',o+'_o.mp4'],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(an),'-i',src,'-frames:v','1','-vf','scale=640:-2',o+'_p.jpg'],check=True)
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',o+'_o.mp4'],capture_output=True,text=True).stdout)
def yukle(d):
    for _ in(0,1,2):
        try: http('PUT','/api/p/dosya/'+os.path.basename(d),dosya=d,t=120);return
        except OSError as e: h=e;time.sleep(2)
    raise h
def yap_kes(j):
    a,b=j['bas'],j['son'];i='k'+hashlib.sha1(f'{a}{b}{j.get("id","")}'.encode()).hexdigest()[:9]
    k=dict(id=i,an=b,durum='hazirlaniyor',kimden=j.get('kimden','sen'),sebep=j.get('sebep',''),kanal=j.get('kanal',K),bocek=bool(j.get('bocek')),baslik='',aciklama='',yt='',saat='');kaydet(k)
    src,z=kaynak(i,a-20,b+(10 if j.get('kanal',K)==K else 0),j.get('kanal',K));k['src']=src;sure=onizle(i,src,max(0,(a+b)/2-z));k['sure']=round(sure,2);k['bas']=z
    k['kurgu']=temiz({**duzen(),'segs':[[a-z,b-z]],'baslikAcik':not j.get('bocek')},sure);k['durum']='taslak' if k['kimden']=='oto' else 'render';yukle(f'{P}/d/{i}_o.mp4');yukle(f'{P}/d/{i}_p.jpg');kaydet(k)
    if k['kanal']==K: dok.put(i)
    if k['kimden']!='oto': yap_render(k);print('KESIT',i,k['kimden'],k['sebep'][:120],flush=True)
def yap_render(k):
    i=k['id'];k['cikis']=render(k,k['kurgu'],f'{P}/d/{i}_son.mp4');n=k.get('r',0)+1;k['r']=n
    k['dosya']=f'{i}_r{n}.mp4';os.replace(f'{P}/d/{i}_son.mp4',f"{P}/d/{k['dosya']}");yukle(f"{P}/d/{k['dosya']}");subprocess.run(['ffmpeg','-v','error','-y','-ss',str(k['cikis']*.4),'-i',f"{P}/d/{k['dosya']}",'-frames:v','1','-vf','scale=360:-2',f'{P}/d/{i}_p.jpg']);yukle(f'{P}/d/{i}_p.jpg');k['durum']='hazir';k.pop('hata',None)
    with kilit:   # render surerken yapilan isaret/aciklama kaybolmasin
        y=kes_yukle(i) or {};k.update({x:y[x] for x in('isaret','aciklama','yt','saat','kimden','sozler') if x in y});k['surum']=y.get('surum',0);kaydet(k)
dok=queue.Queue()
def doker():
    while True:
        i=dok.get()
        try:
            k=kes_yukle(i);e=k['bas']+k['sure']
            for _ in range(40):
                try:
                    if float(open(f'canli/{K}/dokuldu').read())>=e: break
                except Exception: pass
                time.sleep(3)
            T=[json.loads(l) for l in open(f'canli/{K}/sozler.jsonl')];T=sorted({(round(a-k['bas'],2),round(b-k['bas'],2),w) for a,b,w in T if a>=k['bas'] and b<=e})
            with kilit: k=kes_yukle(i);k['sozler']=T[:400];kaydet(k)
            print('DOKUM',i,' '.join(t[2] for t in T)[:700],flush=True)
        except Exception as e: print('HATA dokum',i,repr(e)[:200],flush=True)
def isci():
    while True:
        _,no,j=Q.get();t=j['tur'];h=None
        if t=='render' and sonis.get(j.get('kesit'))!=no: continue   # daha yenisi sirada
        try:
            if t=='kes':
                a,b=float(j['bas']),float(j['son'])
                if not(time.time()-9000<a<b<time.time()+30 and b-a<=180): raise RuntimeError('geçersiz zaman')
                yap_kes({**j,'bas':a,'son':b})
            elif t=='render':
                k=kes_yukle(str(j['kesit'])) if re.fullmatch(r'\w{1,20}',str(j['kesit'])) else None
                if not k: raise RuntimeError('kesit yok')
                k['kurgu']=temiz(j.get('kurgu') or k['kurgu'],k['sure']);k['durum']='render';kaydet(k);t0=time.time();yap_render(k);print('RENDER',round(time.time()-t0),'sn',k['id'],k['kurgu']['baslik'],flush=True)
                if j.get('duzenKaydet'): yazj('duzen',{x:k['kurgu'][x] for x in('duzen','cam','ekran')})
        except Exception as e:
            h=metin(e,200);print('HATA',t,repr(e)[:400],flush=True)
            for k in kesitler():
                if k['durum'] in('hazirlaniyor','render') and (k['id']==j.get('kesit') or t=='kes'): k['durum']='hata';k['hata']=h;kaydet(k)
        if j.get('id'): isler.append(dict(id=j['id'],durum='hata' if h else 'bitti',**({'not':h} if h else {})));uyan.set()
def mesaj(kim,m,kesit=''):
    with kilit:
        L=ayar('mesajlar',[]);L.append(dict(t=int(time.time()),kim=kim,m=m,kesit=metin(kesit,20)));yazj('mesajlar',L[-40:])
    uyan.set()
sonis={}
def sira(j,o=1):
    global say;say+=1;Q.put((o,say,j))
    if j['tur']=='render':
        sonis[j.get('kesit')]=say
        k=kes_yukle(str(j['kesit'])) if re.fullmatch(r'\w{1,20}',str(j.get('kesit'))) else None
        if k and k['durum']!='hazirlaniyor':
            if j.get('kurgu') and k.get('sure'): k['kurgu']=temiz(j['kurgu'],k['sure'])   # yeni baslik kartta hemen gorunsun
            k['durum']='render';kaydet(k)
def dinle():
    while True:
        try: L=http('GET','/api/p/isler')
        except OSError: time.sleep(4);continue
        for j in L:
            t=j.get('tur')
            if t=='kes': sira(dict(tur='kes',id=j['id'],bas=j.get('bas'),son=j.get('son'),kimden='sen',bocek=bool(j.get('bocek'))),0)
            elif t=='render': sira(dict(tur='render',id=j['id'],kesit=j.get('kesit'),kurgu=j.get('kurgu'),duzenKaydet=j.get('duzenKaydet')),0)
            else:
                try:
                    if t=='isaret':
                        with kilit:
                            k=kes_yukle(str(j.get('kesit'))) if re.fullmatch(r'\w{1,20}',str(j.get('kesit'))) else None
                            if k and j.get('isaret') in('paylasildi','atildi','yedek',''): k['isaret']=j['isaret'];kaydet(k);print('ISARET',k['id'],k['isaret'],metin(j.get('neden')),flush=True)
                    elif t=='kural':
                        L2=ayar('kurallar',[]);r=j.get('kural') or {}
                        if r.get('id'): L2=[{**x,'acik':bool(r.get('acik'))} if x['id']==r['id'] else x for x in L2]
                        elif metin(r.get('metin'),300): L2.append(dict(id=j['id'],metin=metin(r['metin'],300),grup='Eklediklerin',acik=True))
                        yazj('kurallar',L2);print('KURAL',json.dumps(r,ensure_ascii=False)[:350],flush=True);kural.set()
                    elif t=='istek':
                        mesaj('sen',metin(j.get('metin'),600),j.get('kesit'));print('ISTEK',metin(j.get('kesit'),20),metin(j.get('metin'),600),flush=True)
                    isler.append(dict(id=j['id'],durum='bitti'));uyan.set()
                except Exception as e: print('HATA',t,repr(e)[:200],flush=True)
kural=threading.Event();kural.set()
W=re.compile(r'KEKW|KEKL|LUL|haha|hahs|ahsh|asda|sdas|sjsj|sksk|random|[bcdfghjklmnpqrstvyzşğç]{6,}',re.I)
def radar():
    r=ayar('radar',{});return r.get('kanallar',[]) if time.time()-r.get('t',0)<60 else []
def nabiz():
    ac=None;hls={};hz=0
    while True:
        try:
            y=ayar('../canli/'+K+'/yayin',{});canli=time.time()-y.get('z',0)<90
            if canli and time.time()-hz>45:
                d=json.loads(subprocess.run(['curl','-s','--max-time','10','-A','Mozilla/5.0',f'https://kick.com/api/v2/channels/{K}'],capture_output=True,text=True).stdout)
                m=subprocess.run(['curl','-s','--max-time','10','-A','Mozilla/5.0',d['playback_url']],capture_output=True,text=True).stdout
                hls={h:u for h,u in re.findall(r'RESOLUTION=\d+x(\d+).*?\n(https?://\S+)',m)};hz=time.time()
            n=time.time();B=collections.Counter()
            try:
                with open(f'canli/{K}/sohbet.jsonl','rb') as f:
                    f.seek(0,2);f.seek(max(0,f.tell()-900000));L=f.read().decode('utf8','ignore').splitlines()[1:]
                for l in L:
                    t,c,_=json.loads(l)
                    if t>n-900 and W.search(c): B[int((t-5)//10)*10]+=1
            except Exception: pass
            v=dict(motor=dict(kanal=K,canli=canli,ad=y.get('ad','') if canli else '',bas=y.get('bas'),izleyen=y.get('izleyen'),hls={h:hls[h] for h in('360','480','720') if h in hls} if canli else {},gulme=[[t,B.get(t,0)] for t in range(int((n-900)//10)*10,int((n-12)//10)*10,10)],is_=Q.qsize(),duzen=duzen(),mesajlar=ayar('mesajlar',[]),radar=radar()))
            if kural.is_set() or ac is None: v['kurallar']=ayar('kurallar',[])
            g=isler[:];
            if g: v['isler']=g
            G=set(kirli);kl=[k for k in(kes_yukle(i) for i in G) if k];v['kesitler']=[{x:k[x] for x in k if x!='src'} for k in kl]
            r=http('POST','/api/p/motor',v);kural.clear();del isler[:len(g)]
            for i in G: kirli.discard(i)
            if r['a']!=ac:   # site yeniden baslamis: eksikleri geri yukle
                ac=r['a'];kural.set()
                for k in kesitler(): kirli.add(k['id'])
                uyan.set()
                def geri(var=set(r['dosyalar'])):
                    for k in sorted((k for k in kesitler() if k.get('isaret')!='atildi'),key=lambda k:(bool(k.get('isaret')),-k['an']))[:25]:
                        for d in(f"{k['id']}_p.jpg",f"{k['id']}_o.mp4",k.get('dosya')):
                            if d and d not in var and os.path.exists(f'{P}/d/{d}'):
                                try: yukle(f'{P}/d/{d}')
                                except OSError: pass
                        kirli.add(k['id'])
                threading.Thread(target=geri,daemon=True).start()
        except Exception as e:
            print('nabiz',repr(e)[:150],file=sys.stderr,flush=True);time.sleep(3)
        uyan.wait(5);uyan.clear()
def adaylar():
    f=open(f'canli/{K}/olay.log');f.seek(0,2)
    while True:
        l=f.readline()
        if not l: time.sleep(1);continue
        m=re.match(r'\S+ ADAY (\d+) (\S+) (\S+)\s+(BOCEK)?\s*\| ?(.*)',l)
        if m and m[4]: t=int(m[1]);sira(dict(tur='kes',bas=t-26,son=t+12,kimden='bocek',sebep='sohbet böcek diyor',bocek=True),2)
def yerel():
    "claude'un kendi isleri: panel/is/*.json"
    os.makedirs(P+'/is',exist_ok=True)
    while True:
        for f in sorted(glob.glob(P+'/is/*.json')):
            try: j=json.load(open(f))
            except Exception: continue
            os.remove(f)
            if j['tur']=='mesaj': mesaj('claude',j['m'])
            elif j['tur']=='yaz':
                with kilit:
                    k=kes_yukle(j['kesit'])
                    if k: k.update(j['alan']);kaydet(k)
                    else: print('HATA bilinmeyen kesit',j['kesit'],flush=True)
            else: sira(j,0)
        time.sleep(1)
if __name__=='__main__':
    for f in(dinle,isci,doker,adaylar,yerel): threading.Thread(target=f,daemon=True).start()
    for k in kesitler():   # yeniden acilista yarim isler
        if k.get('isaret'): continue
        if k['durum']=='render' and k.get('kurgu'): sira(dict(tur='render',kesit=k['id'],kurgu=k['kurgu']),2)
        elif k['durum']=='hazirlaniyor': k['durum']='hata';k['hata']='yarıda kaldı, tekrar kes';kaydet(k)
    print('MOTOR acildi',flush=True);nabiz()

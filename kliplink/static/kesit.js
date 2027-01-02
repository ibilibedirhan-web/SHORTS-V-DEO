{
const $=i=>document.getElementById(i),el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const ANAHTAR=(/[#&]k=([\w-]+)/.exec(location.hash)||[])[1]||(()=>{try{return localStorage.kesitAnahtar}catch{}})()||'';try{if(ANAHTAR)localStorage.kesitAnahtar=ANAHTAR}catch{}
const url=(d,x='')=>`/api/p/dosya/${encodeURIComponent(d)}?k=${ANAHTAR}${x}`;
let D={kesitler:[],kurallar:[],motor:{},isler:[]},hls=null,akis='',bas0=null,mt;
const soyle=(m,t=3200)=>{$('mesaj').textContent=m;clearTimeout(mt);mt=setTimeout(()=>$('mesaj').textContent='',t)};
const sn=t=>{t=Math.max(0,t);return Math.floor(t/60)+':'+(t%60).toFixed(1).padStart(4,'0').replace('.',',')};
const saat=e=>new Date(e*1000).toLocaleTimeString('tr-TR',{hour:'2-digit',minute:'2-digit',second:'2-digit'});
async function api(y,v){const r=await fetch('/api/p/'+y,{method:v?'POST':'GET',headers:{'X-Anahtar':ANAHTAR,...(v&&{'Content-Type':'application/json'})},body:v&&JSON.stringify(v)});if(!r.ok)throw Object.assign(new Error(r.status),{kod:r.status});return r.json()}
async function is(v,m){try{await api('is',v);if(m)soyle(m);return true}catch(e){soyle(e.kod===429?'Sırada çok iş var, biraz bekle.':'Gönderilemedi, bağlantını kontrol et.');return false}}
function sekme(s){document.body.dataset.sekme=s;if(s!=='kurgu')$('v').pause();if(s==='mesaj')setTimeout(mesajCiz,0);scrollTo(0,0)}
$('sekmeler').onclick=e=>{const b=e.target.closest('button');if(b)sekme(b.dataset.s)};

/* canlı */
const tv=$('tv');
function oynatCanli(){const H=D.motor.hls||{},u=H[$('kalite').value]||H[480]||H[720]||H[360];if(!u)return;akis=u;hls?.destroy();hls=null;
  if(window.Hls&&Hls.isSupported()){tv.disableRemotePlayback=true;hls=new Hls({backBufferLength:180,liveSyncDurationCount:3});hls.loadSource(u);hls.attachMedia(tv);hls.on(Hls.Events.ERROR,(_,d)=>{if(d.fatal){akis='';hls?.destroy();hls=null}});hls.on(Hls.Events.MANIFEST_PARSED,()=>tv.play().catch(()=>{}))}
  else{tv.src=u;tv.onerror=()=>akis='';tv.play().catch(()=>{})}}
const simdi=()=>{const d=hls?.playingDate;if(d)return d/1000;const g=tv.getStartDate?.();if(g&&!isNaN(g))return g/1000+tv.currentTime;return Date.now()/1000-14};
$('sesac').onclick=()=>{tv.muted=!tv.muted;tv.play().catch(()=>{});$('sesac').textContent=tv.muted?'Sesi aç':'Sesi kapat'};
$('geri10').onclick=()=>{const b=tv.buffered;if(b.length)tv.currentTime=Math.max(b.start(0)+.1,tv.currentTime-10)};
$('canliya').onclick=()=>{const s=tv.seekable;if(hls?.liveSyncPosition)tv.currentTime=hls.liveSyncPosition;else if(s.length)tv.currentTime=s.end(s.length-1)-4;tv.play().catch(()=>{})};
$('kalite').onchange=oynatCanli;
const kes=(a,b)=>is({tur:'kes',bas:a,son:b},`${Math.round(b-a)} saniye kesiliyor. Kesitler'e düşecek.`);
document.querySelectorAll('[data-son]').forEach(b=>b.onclick=()=>{const t=simdi();kes(t-b.dataset.son,t+1.5)});
$('bocekkes').onclick=()=>{const t=simdi();is({tur:'kes',bas:t-45,son:t+3,bocek:true},'Böcek kesiti alınıyor. Başlık koyulmayacak.')};
$('isaretle').onclick=()=>{const t=simdi(),b=$('isaretle');if(bas0==null){bas0=t;b.textContent='Bitir ve kes';b.classList.add('acik');soyle('Baş işaretlendi: '+saat(t))}else{const a=bas0;bas0=null;b.textContent='Başı işaretle';b.classList.remove('acik');if(t-a<2)soyle('Çok kısa oldu.');else kes(Math.max(a,t-170),t)}};
function radarCiz(){const R=D.motor.radar||[],c=R.filter(r=>r.canli);$('radarn').textContent=R.length?`${c.length} yayıncının ekranı taranıyor. Böcek görünürse kesit kendisi düşer.`:'Radar kapalı.';$('radar').replaceChildren(...[...R].sort((a,b)=>b.canli-a.canli).map(r=>el('li',r.goruldu?'g':r.canli?'a':'',r.ad+(r.goruldu?' böcek izliyor':''))))}
function gulmeCiz(){const G=D.motor.gulme||[],m=Math.max(8,...G.map(g=>g[1])),o=G.length?G.reduce((a,g)=>a+g[1],0)/G.length:0;$('gulme').replaceChildren(...G.map(([t,n])=>{const b=el('button',n>Math.max(5,o*2.4)?'z':''),s=el('span');s.style.height=n/m*100+'%';b.append(s);b.ariaLabel=`${saat(t)}, ${n} gülme`;b.onclick=()=>kes(t-18,t+8);return b}))}

/* kesit listesi */
const DURUM={hazirlaniyor:'Kesiliyor',render:'Yenileniyor, 1-2 dakika',hazir:'Hazır',hata:'Olmadı',taslak:'Taslak'};
const ad=k=>k.bocek?'Hamam böceği · '+(k.kanal||'eray'):k.kurgu?.baslik?.replace(/[\[\]]/g,'')||(k.sozler?.length?'“'+k.sozler.slice(0,9).map(s=>s[2]).join(' ')+'…”':'Başlıksız kesit');
async function kopya(m,n){try{await navigator.clipboard.writeText(m);soyle(n+' kopyalandı')}catch{soyle('Kopyalanamadı')}}
let suz='';const secili=f=>D.kesitler.filter(k=>f==='bocek'?k.bocek&&k.isaret!=='atildi':(k.isaret||'')===f);
function liste(){const f=suz,L=secili(f);for(const b of $('suz').children){b.setAttribute('aria-pressed',b.dataset.f===f);b.dataset.n=secili(b.dataset.f).length||''}$('say').textContent=D.kesitler.filter(k=>!k.isaret&&k.durum==='hazir').length||'';
  if(!L.length){$('liste').replaceChildren(el('p','not',f?'Burada bir şey yok.':'Henüz kesit yok. Canlı sekmesinden kes, ya da sohbet gülünce kendisi düşer.'));return}
  $('liste').replaceChildren(...L.map(k=>{const c=el('article','kart'+(k.durum==='hazir'?'':' is')),r=el('button','res'),i=el('div','ic'),g=el('div','dg'),B=(t,f,a)=>{const b=el('button',a,t);b.onclick=f;g.append(b)};
    if(k.kurgu)r.style.backgroundImage=`url("${url(k.id+'_p.jpg','&v='+(k.r||0))}")`;r.append(el('span','',k.dosya?'▶ '+Math.round(k.cikis)+' sn':'…'));r.ariaLabel='Videoyu izle';r.onclick=()=>k.dosya&&izle(k);
    i.append(el('strong','',ad(k)),el('small',k.durum==='hata'?'hata':'',`${DURUM[k.durum]||''}${k.hata?': '+k.hata:''} · yayın saati ${saat(k.an)}${k.saat?' · paylaş '+k.saat:''}`));
    if(k.claude)i.append(el('small','',k.claude));
    if(k.dosya){B('İzle',()=>izle(k),'ana')}if(k.kurgu&&k.sure&&!k.bocek)B('Başlığı değiştir',()=>baslikAc(k));if(k.kurgu&&k.sure)B('Düzenle',()=>ac(k.id));if(k.dosya)B('İndir',()=>{location.href=url(k.dosya,'&indir='+encodeURIComponent((ad(k).normalize('NFKD').replace(/ı/g,'i').replace(/[^\w ]/g,'').trim().replace(/ +/g,'-').toLowerCase().slice(0,50)||'kesit')+'.mp4'))});
    if(k.aciklama)B('Açıklamayı kopyala',()=>kopya(k.aciklama,'Açıklama'));if(k.yt)B('YouTube başlığı',()=>kopya(k.yt,'YouTube başlığı'));
    if(!k.isaret){if(k.dosya)B('Paylaştım',()=>is({tur:'isaret',kesit:k.id,isaret:'paylasildi'},'İşaretlendi'));B('Yedeğe al',()=>is({tur:'isaret',kesit:k.id,isaret:'yedek'},'Yedeğe alındı'));B('At',()=>is({tur:'isaret',kesit:k.id,isaret:'atildi'},'Atıldı'))}else B('Geri getir',()=>is({tur:'isaret',kesit:k.id,isaret:''},'Geri geldi'));
    c.append(r,i,g);return c}))}
$('suz').onclick=e=>{const b=e.target.closest('button');if(b){suz=b.dataset.f;liste()}};
function izle(k){$('pv').src=url(k.dosya);$('pen').showModal();$('pv').play().catch(()=>{})}
let BK=null;
function baslikAc(k){BK=k;$('bmetin').value=k.kurgu.baslik||'';$('bpen').showModal();$('bmetin').focus()}
$('bvaz').onclick=()=>$('bpen').close();
$('bform').onsubmit=async e=>{e.preventDefault();const k=D.kesitler.find(a=>a.id===BK.id)||BK,m=$('bmetin').value.replace(/\s+/g,' ').trim();$('btamam').disabled=true;
  if(await is({tur:'render',kesit:k.id,kurgu:{...k.kurgu,baslik:m,baslikAcik:!!m}},'Başlık değişiyor. Video 1 dakikaya yenilenir.')){try{delete localStorage['kesit_'+k.id]}catch{}$('bpen').close()}$('btamam').disabled=false};
$('kapat').onclick=()=>$('pen').close();$('pen').onclose=()=>{$('pv').pause();$('pv').removeAttribute('src');$('pv').load()};

/* kurgu */
const v=$('v'),x=$('c').getContext('2d'),xk=$('ck').getContext('2d');let K=null,G=null,gec=[],sec=0,yuz=null,dongu=false;
const kopyala=o=>JSON.parse(JSON.stringify(o)),not=()=>{gec.push(JSON.stringify(G));if(gec.length>60)gec.shift();taslak()};
const taslak=()=>setTimeout(()=>{try{localStorage['kesit_'+K.id]=JSON.stringify({...G,_r:K.r||0})}catch{}},0);
function ac(id){K=D.kesitler.find(k=>k.id===id);if(!K)return;let t=null;try{t=JSON.parse(localStorage['kesit_'+id]||'null')}catch{}G=t&&t.segs&&t._r===(K.r||0)?t:kopyala(K.kurgu);delete G._r;gec=[];sec=0;yuz=null;$('kbos').hidden=true;$('masa').hidden=false;v.src=url(id+'_o.mp4');v.currentTime=G.segs[0][0]+.05;sekme('kurgu');doldur();if(!dongu){dongu=true;requestAnimationFrame(kare)}}
const toplam=()=>G.segs.reduce((a,s)=>a+s[1]-s[0],0);
function doldur(){$('baslik').value=G.baslik;for(const i of['baslikAcik','bar','filigran'])$(i).checked=G[i];$('ses').value=G.ses;$('seso').textContent='%'+Math.round(G.ses*100);for(const b of $('duzen').children)b.setAttribute('aria-pressed',b.dataset.d===G.duzen);
  $('ic').replaceChildren(...G.segs.map((s,i)=>{const e=el('i',i===sec?'sec':'');e.style.left=s[0]/K.sure*100+'%';e.style.width=(s[1]-s[0])/K.sure*100+'%';for(const c of'ab'){const u=el('u',c);u.dataset.i=i;u.dataset.c=c;e.append(u)}return e}));
  $('sozler').replaceChildren(...(K.sozler||[]).map(w=>{const b=el('button',G.segs.some(s=>w[1]>s[0]&&w[0]<s[1])?'i':'',w[2]);b.dataset.a=w[0];b.dataset.b=w[1];b.onclick=()=>{v.currentTime=w[0]};return b}));if(!K.sozler)$('sozler').append(el('p','not','Konuşma yazıya dökülüyor…'));
  for(const e of document.querySelectorAll('.kutu')){const b=G[e.dataset.k];e.style.cssText=`left:${b[0]*100}%;top:${b[1]*100}%;width:${b[2]*100}%;height:${b[3]*100}%`}
  $('zoomlar').replaceChildren(...G.zoom.map((z,i)=>{const b=el('button','',sn(z[0])+'  sil');b.onclick=()=>{not();G.zoom.splice(i,1);doldur()};return b}));kontrol()}
function kontrol(){const t=toplam(),S=G.segs,son=S[S.length-1][1],ilk=S[0][0],w=K.sozler||[],ic=w.filter(a=>S.some(s=>a[1]>s[0]&&a[0]<s[1])),L=[];const e=(iyi,m)=>L.push(el('li',iyi?'':'u',m));
  e(t<=25,t<=25?`Süre ${t.toFixed(1)} sn`:`Süre ${t.toFixed(1)} sn, 25'in altı daha iyi`);e(Date.now()/1000-K.an<259200,Date.now()/1000-K.an<259200?'En fazla 3 günlük':'3 günden eski');
  if(ic.length){const p=son-ic[ic.length-1][1];e(p>=1.2,p>=1.2?`Sonda ${p.toFixed(1)} sn pay var`:'Son gülmeden sonra 2 sn pay bırak');const c=w.find(a=>S.some(s=>a[0]<s[1]-.05&&a[1]>s[1]+.12||a[0]<s[0]-.12&&a[1]>s[0]+.05));e(!c,c?`“${c[2]}” kelimesi ortadan kesiliyor`:'Kelime ortadan kesilmiyor');const g=ic[0][0]-ilk;e(g<2.5,g<2.5?'Olay hemen başlıyor':`Başta ${g.toFixed(1)} sn boşluk var`)}
  if(G.baslikAcik){const b=G.baslik;e(/\[.+\]/.test(b),/\[.+\]/.test(b)?'Başlıkta isim renkli':'Başlıkta [Eray] yok');e(b.replace(/[\[\]]/g,'').length<=60,b.length<=62?'Başlık kısa':'Başlık uzun')}else e(true,'Başlıksız (hamam böceği böyle olmalı)');
  e(true,'Bip, altyazı ve ağır çekim eklenmez');$('kontrol').replaceChildren(...L)}
const yuv=(c,a,b,w,h,r)=>{c.beginPath();c.roundRect?c.roundRect(a,b,w,h,r):c.rect(a,b,w,h)};
function metinKart(){const m=G.baslik.trim();if(!G.baslikAcik||!m.replace(/[\[\]\s]/g,''))return null;x.font='700 28px "DejaVu Sans",Verdana,sans-serif';const W=387,bo=x.measureText(' ').width,sat=[[]];let gw=0,vur=false;const P=m.split(/\s+/).map(w=>{const p=[];let y='';for(const c of w){if(c==='['||c===']'){if(y)p.push([y,vur]);y='';vur=c==='['}else y+=c}if(y)p.push([y,vur]);return p});
  for(const p of P){const w=p.reduce((a,q)=>a+x.measureText(q[0]).width,0);if(!w)continue;if(sat.at(-1).length&&gw+bo+w>W){sat.push([]);gw=0}gw+=w+(sat.at(-1).length?bo:0);sat.at(-1).push([p,w])}
  const gs=sat.map(s=>s.reduce((a,q)=>a+q[1],0)+bo*(s.length-1)),bw=Math.max(...gs)+33,bh=sat.length*36+21;return{bw,bh,ciz(y){const X=(540-bw)/2;x.fillStyle='#fff';yuv(x,X,y,bw,bh,9);x.fill();x.textAlign='left';x.textBaseline='alphabetic';sat.forEach((s,i)=>{let a=(540-gs[i])/2;for(const[p]of s){for(const[t,r]of p){x.fillStyle=r?'#E5004F':'#111';x.fillText(t,a,y+10+i*36+27);a+=x.measureText(t).width}a+=bo}})}}}
function kopru(c,b,dx,dy,dw,dh,tasir){const W=v.videoWidth,H=v.videoHeight;let sx=b[0]*W,sy=b[1]*H,sw=b[2]*W,sh=b[3]*H;if(tasir){const r=dw/dh;if(sw/sh>r){const n=sh*r;sx+=(sw-n)/2;sw=n}else{const n=sw/r;sy+=(sh-n)/2;sh=n}}else{const o=Math.min(dw/sw,dh/sh),nw=sw*o,nh=sh*o;dx+=(dw-nw)/2;dy+=(dh-nh)/2;dw=nw;dh=nh}c.drawImage(v,sx,sy,sw,sh,dx,dy,dw,dh)}
const kb=document.createElement('canvas');kb.width=27;kb.height=48;const xb=kb.getContext('2d');
function ciz(){if(!v.videoWidth)return;const kam=G.duzen!=='tam',ana=kam?G.cam:G.ekran,m=metinKart(),th=m?m.bh+6:0,t=v.currentTime;kopru(xb,kam?G.cam:G.ekran,0,0,27,48,true);x.imageSmoothingEnabled=true;x.drawImage(kb,0,0,540,960);x.fillStyle='#0006';x.fillRect(0,0,540,960);
  let by,ty,ay=0,ah=300;if(G.duzen==='ust'){x.fillStyle='#0009';x.fillRect(0,0,540,300);by=300;ty=G.bar?by+(G.filigran?66:42):310;const top=m?ty+th+7:G.bar?by+(G.filigran?65:37):300,bos=960-top,eh=Math.min(bos,540*G.ekran[3]*9/(G.ekran[2]*16));kopru(x,G.ekran,0,top+(bos-eh)/2,540,eh)}
  else{ah=Math.min(G.duzen==='kamera'?620:540,540*ana[3]*9/(ana[2]*16));ay=Math.max(0,(960-ah)/2);by=kam?ay+ah:ay-35;ty=Math.max(30,ay-th-15-(!kam&&G.bar?35:0))}
  const z=G.zoom.find(z=>t>=z[0]&&t<z[0]+1.5);if(z){const w=ana[2]/1.7,h=ana[3]/1.7;kopru(x,[Math.min(ana[0]+ana[2]-w,Math.max(ana[0],z[1]-w/2)),Math.min(ana[1]+ana[3]-h,Math.max(ana[1],z[2]-h*.45)),w,h],0,ay,540,ah,true)}else kopru(x,ana,0,ay,540,ah,G.duzen!=='ust');
  x.textBaseline='middle';x.textAlign='center';if(G.bar){x.fillStyle='#000';x.fillRect(0,by,540,35);x.font='900 20px Inter,system-ui,sans-serif';x.fillStyle='#53FC18';x.fillText('KICK',172,by+18);x.font='900 16px Inter,system-ui,sans-serif';x.fillStyle='#fff';x.fillText('KICK.COM/'+(K.kanal||'eray').toUpperCase(),300,by+18)}
  if(G.filigran){x.font='800 16px Inter,system-ui,sans-serif';x.fillStyle='#fffa';x.fillText('@raynaxclips',270+13*Math.sin(t*1.3),(G.bar?by+50:914)+2*Math.sin(t*2.1))}m?.ciz(ty);xk.drawImage(v,0,0,960,540)}
function kare(){if(G&&document.body.dataset.sekme==='kurgu'){const t=v.currentTime;if(!v.paused){const i=G.segs.findIndex(s=>t>=s[0]-.06&&t<s[1]);if(i<0){const n=G.segs.find(s=>s[0]>t);if(n)v.currentTime=n[0];else{v.pause();v.currentTime=G.segs[0][0]}}}v.volume=Math.min(1,G.ses);ciz();$('kafa').style.left=t/K.sure*100+'%';$('oyna').textContent=v.paused?'Oynat':'Durdur';let o=0;for(const s of G.segs)o+=Math.max(0,Math.min(t,s[1])-s[0]);$('saat').textContent=`${sn(o)} / ${sn(toplam())}`;for(const b of $('sozler').children)b.classList.toggle('o',t>=b.dataset.a&&t<b.dataset.b)}requestAnimationFrame(kare)}
$('oyna').onclick=()=>{if(v.paused){if(v.currentTime>=G.segs.at(-1)[1]-.05)v.currentTime=G.segs[0][0];v.play().catch(()=>soyle('Video henüz yüklenmedi'))}else v.pause()};
document.querySelectorAll('[data-git]').forEach(b=>b.onclick=()=>{v.pause();v.currentTime=Math.min(K.sure-.05,Math.max(0,v.currentTime+ +b.dataset.git))});
const bulSeg=t=>{let i=G.segs.findIndex(s=>t>=s[0]&&t<=s[1]);return i<0?sec:i};
$('bas').onclick=()=>{const t=v.currentTime,i=bulSeg(t);if(t<G.segs[i][1]-.2){not();G.segs[i][0]=t;if(!i)0;else G.segs[i][0]=Math.max(t,G.segs[i-1][1]);doldur()}else soyle('Baş, sondan önce olmalı')};
$('son').onclick=()=>{const t=v.currentTime,i=bulSeg(t);if(t>G.segs[i][0]+.2){not();G.segs[i][1]=G.segs[i+1]?Math.min(t,G.segs[i+1][0]):t;doldur()}else soyle('Son, baştan sonra olmalı')};
$('bol').onclick=()=>{const t=v.currentTime,i=G.segs.findIndex(s=>t>s[0]+.2&&t<s[1]-.2);if(i<0)return soyle('Çizgiyi parçanın ortasına getir');not();G.segs.splice(i,1,[G.segs[i][0],t],[t,G.segs[i][1]]);sec=i+1;doldur()};
$('sil').onclick=()=>{if(G.segs.length<2)return soyle('Tek parça kaldı. Önce bölmen lazım.');not();G.segs.splice(sec,1);sec=Math.max(0,sec-1);doldur()};
$('geri').onclick=()=>{if(!gec.length)return soyle('Geri alınacak bir şey yok');G=JSON.parse(gec.pop());sec=0;taslak();doldur()};
$('sifirla').onclick=()=>{not();G=kopyala(K.kurgu);sec=0;taslak();doldur()};
{let s=null;const r=$('serit'),t=e=>{const b=r.getBoundingClientRect();return Math.min(K.sure-.05,Math.max(0,(e.clientX-b.left)/b.width*K.sure))};
r.onpointerdown=e=>{r.setPointerCapture(e.pointerId);v.pause();const u=e.target.closest('u');if(u){not();s={i:+u.dataset.i,c:u.dataset.c};sec=s.i}else{s={};const k=t(e);v.currentTime=k;const i=G.segs.findIndex(a=>k>=a[0]&&k<=a[1]);if(i>=0)sec=i;doldur()}};
r.onpointermove=e=>{if(!s)return;const k=t(e);if(s.c){const g=G.segs[s.i];if(s.c==='a')g[0]=Math.max(G.segs[s.i-1]?.[1]??0,Math.min(k,g[1]-.2));else g[1]=Math.min(G.segs[s.i+1]?.[0]??K.sure,Math.max(k,g[0]+.2));v.currentTime=s.c==='a'?g[0]:g[1]-.03;doldur()}else v.currentTime=k};r.onpointerup=r.onpointercancel=()=>{s=null;if(G)taslak()}}
{const kd=$('kadraj');let s=null;kd.onpointerdown=e=>{const b=kd.getBoundingClientRect(),q=e.target.closest('.kutu'),px=(e.clientX-b.left)/b.width,py=(e.clientY-b.top)/b.height;yuz=[px,py];let n=$('nokta');if(!n){n=el('b');n.id='nokta';kd.append(n)}n.style.left=px*100+'%';n.style.top=py*100+'%';if(!q)return;kd.setPointerCapture(e.pointerId);s={k:q.dataset.k,u:e.target.tagName==='U',x:px,y:py,b:[...G[q.dataset.k]],ilk:true}};
kd.onpointermove=e=>{if(!s)return;const b=kd.getBoundingClientRect(),dx=(e.clientX-b.left)/b.width-s.x,dy=(e.clientY-b.top)/b.height-s.y;if(s.ilk){if(Math.hypot(dx,dy)<.008)return;not();s.ilk=false}const o=s.b;G[s.k]=s.u?[o[0],o[1],Math.min(1-o[0],Math.max(.05,o[2]+dx)),Math.min(1-o[1],Math.max(.05,o[3]+dy))]:[Math.min(1-o[2],Math.max(0,o[0]+dx)),Math.min(1-o[3],Math.max(0,o[1]+dy)),o[2],o[3]];doldur()};kd.onpointerup=kd.onpointercancel=()=>{s=null;if(G)taslak()}}
$('duzen').onclick=e=>{const b=e.target.closest('button');if(b){not();G.duzen=b.dataset.d;doldur()}};
$('baslik').onfocus=()=>not();$('baslik').oninput=e=>{G.baslik=e.target.value;taslak();kontrol()};
for(const i of['baslikAcik','bar','filigran'])$(i).onchange=e=>{not();G[i]=e.target.checked;doldur()};
$('ses').oninput=e=>{G.ses=+e.target.value;$('seso').textContent='%'+Math.round(G.ses*100);taslak()};
$('zekle').onclick=()=>{const c=G.duzen==='tam'?G.ekran:G.cam,p=yuz&&yuz[0]>=c[0]&&yuz[0]<=c[0]+c[2]&&yuz[1]>=c[1]&&yuz[1]<=c[1]+c[3]?yuz:[c[0]+c[2]/2,c[1]+c[3]*.42];not();G.zoom.push([v.currentTime,...p]);G.zoom.sort((a,b)=>a[0]-b[0]);doldur()};
$('render').onclick=async()=>{v.pause();$('render').disabled=true;if(await is({tur:'render',kesit:K.id,kurgu:G,duzenKaydet:$('duzenKaydet').checked},'Hazırlanıyor, Kesitler sekmesine düşecek')){try{delete localStorage['kesit_'+K.id]}catch{}sekme('kesit')}$('render').disabled=false};
$('yolla').onclick=async()=>{const m=$('istek').value.trim();if(m&&await is({tur:'istek',kesit:K?.id||'',metin:m},"Claude'a gitti"))$('istek').value=''};

/* kurallar */
function kuralCiz(){const g={};for(const r of D.kurallar)(g[r.grup]??=[]).push(r);$('kurallar').replaceChildren(...Object.entries(g).flatMap(([a,L])=>[el('h3','',a),...L.map(r=>{const l=el('label','kural'+(r.acik?'':' kp')),c=el('input');c.type='checkbox';c.checked=r.acik;c.onchange=()=>is({tur:'kural',kural:{id:r.id,acik:c.checked}},c.checked?'Kural açıldı':'Kural kapandı');l.append(c,el('span','',r.metin));return l})]))}
$('ekle').onclick=async()=>{const m=$('yeni').value.trim();if(m&&await is({tur:'kural',kural:{metin:m}},'Kural eklendi'))$('yeni').value=''};

/* mesajlar */
let okunan=0;try{okunan=+localStorage.kesitOkunan||0}catch{}
function mesajCiz(){const L=D.motor.mesajlar||[],son=Math.max(0,...L.filter(m=>m.kim!=='sen').map(m=>m.t));if(document.body.dataset.sekme==='mesaj'&&son){okunan=son;try{localStorage.kesitOkunan=son}catch{}}$('yenim').textContent=L.filter(m=>m.kim!=='sen'&&m.t>okunan).length||'';
  const j=JSON.stringify(L);if(j===onceki.m)return;onceki.m=j;$('mesajlar').replaceChildren(...L.map(m=>{const p=el('p',m.kim==='sen'?'sen':'',m.m);p.append(el('small','',saat(m.t).slice(0,5)));return p}))}
$('myolla').onclick=async()=>{const m=$('mmetin').value.trim();if(m&&await is({tur:'istek',metin:m},'Gitti'))$('mmetin').value=''};

/* akış */
let onceki={};function yenile(){const m=D.motor,h=$('hal'),calisiyor=m.yas!=null&&m.yas<45;h.className=calisiyor&&m.canli?'ac':'';h.lastElementChild.textContent=!calisiyor?'Kesme motoru kapalı':m.canli?`Eray yayında${m.izleyen?' · '+m.izleyen.toLocaleString('tr-TR'):''}`:'Eray kapalı, nöbetteyim';
  $('tvbos').hidden=!!(m.canli&&m.hls&&Object.keys(m.hls).length);$('tvbos').textContent=calisiyor?'Eray yayın açınca burada başlayacak':'Kesme motoru kapalı. Claude\'a yaz, açsın.';if(!$('tvbos').hidden){if(akis){hls?.destroy();hls=null;akis='';tv.removeAttribute('src')}}else if(!akis)oynatCanli();
  gulmeCiz();radarCiz();mesajCiz();const j=JSON.stringify(D.kesitler);if(j!==onceki.k){onceki.k=j;liste();if(K){const y=D.kesitler.find(k=>k.id===K.id);if(y){const ilk=!K.sozler&&y.sozler;K=y;if(ilk)doldur()}}}const r=JSON.stringify(D.kurallar);if(r!==onceki.r){onceki.r=r;kuralCiz()}
  for(const i of D.isler)if(i.durum==='hata'&&!onceki[i.id]){onceki[i.id]=1;if(onceki.acik)soyle('Olmadı: '+(i.not||'bilinmeyen hata'),5000)}onceki.acik=1}
(async()=>{if(!ANAHTAR){$('hal').lastElementChild.textContent='Anahtar yok';$('tvbos').textContent="Paneli Claude'un gönderdiği bağlantıdan aç.";return}for(;;){try{const y=await api('durum'+(D.a?`?s=${D.s}&a=${D.a}`:''));D=y;yenile()}catch(e){if(e.kod===403){$('hal').lastElementChild.textContent='Bağlantı geçersiz';$('tvbos').textContent="Bu bağlantı geçersiz. Claude'dan yenisini iste.";return}$('hal').className='';$('hal').lastElementChild.textContent='Bağlantı koptu, deniyorum';await new Promise(r=>setTimeout(r,3000))}if(document.hidden)await new Promise(r=>setTimeout(r,4000))}})();
}

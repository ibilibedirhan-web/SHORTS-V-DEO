# Gülersen Kaybedersin — haftalık uzun video araçları

- `kurgu.py`: `seg()` bir anı 1920x1080/60fps keser, espri anında yayıncının kamerasına sert zoom yapar ve köşeye KICK.COM/KANAL etiketi koyar. `replay()` geri sarma (4x, cızırtılı) + ağır çekim/kalın sesli tekrar üretir.
  Etiket PNG'leri: `as/k_<kanal>.png` (1920x1080 şeffaf, sol alt köşe hap, KICK yeşil #53FC18 + beyaz .COM/KANAL, Inter Black 34).
- `bocek_tara.py`: VOD'dan çıkarılmış karelerde (fps=1/3, 160p, içerik alanı kırpılmış) CLIP ile hamam böceği videosu arar; `sc<i>.txt` = "VOD_saniye skor". Skor >0.6 ve 2+ ardışık kare kümeleri aday.
- `static.mp4`: klipler arası 0.28 sn TV karıncası geçişi.

Birleştirme sırası: açılışta en iyi anın tekrarı + 0.5 sn siyah, sonra anlar (aralarında static, tekrarların önünde static yok), en güçlü an en sonda.
Concat: `ffmpeg -f concat -safe 0 -i list.txt -c:v libx264 -b:v 8000k -maxrate 10000k -bufsize 16000k -c:a aac -b:a 160k` (telefona gönderim sınırı 400 MB).

# Klip araçları (konteyner yenilenince yeniden yazma)
- vods.py: yayıncıların VOD master'larını (vods.json) ve altyazılarını toplar.
- grab.py + clip.py k n: VOD'lardan 12 sn'de bir kare alır, hamam böceği videolarını görüntüden bulur (CLIP, eşik 0.5; gözle doğrula).
- cuts.py: içerikteki sahne kesim saniyeleri. rn.py spec.json: kamera üstte dikey klip render'ı (font.txt = Inter-Black yolu).
- ny.py: 5-4-3-2-1 geri sayımlı yılbaşı videosu (seg/mt1..5.mov + seg/mutlu.wav ister).
- faster-whisper yeni PyAV ile dosyadan okuyamıyor: wav'ı numpy olarak ver.

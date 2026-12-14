"""Kurgu masası (artifact) kayıtlarından tam kaliteli uzun video çıkarır.

Kullanım: python3 render_edl.py <klipler_json_klasörü> <çıktı.mp4> [--as AS_KLASÖRÜ] [--dl YÜKLEME_KLASÖRÜ]
Klasördeki her <id>.json kurgu masasındaki bir klibin ayarıdır (ArtifactData list out_dir ile indirilir).
Alanlar: sira, on, src, crop, inn, out, spd, vol, zoomOn, zoom{at,x,y,w}, trans, label, kanal, ch, asset.
"""
import json, os, subprocess, sys, glob, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
VO = ['-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-r', '60', '-pix_fmt', 'yuv420p',
      '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']


def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-2000:])
        raise SystemExit(1)


def dtxt(s):
    """Metni geçici dosyaya yazar, drawtext textfile yolunu döndürür (kaçış sorunu olmasın)."""
    f = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8')
    f.write(s)
    f.close()
    return f.name


def seg(c, o, AS, DL, fade_in, fade_out):
    src = c.get('src') or os.path.join(DL, c['asset'] + '.mp4')
    ss, du0 = float(c['inn']), float(c['out']) - float(c['inn'])
    spd = float(c.get('spd') or 1)
    du = du0 / spd
    crop = c.get('crop')
    b = (f'crop={crop},' if crop else '') + 'scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1'
    z = c.get('zoom') if c.get('zoomOn') else None
    if z and ss < z['at'] < ss + du0:
        P = z['at'] - ss
        w, h = int(z['w'] * 1920) // 2 * 2, int(z['w'] * 1080) // 2 * 2
        x, y = int(z['x'] * 1920), int(z['y'] * 1080)
        x, y = min(max(x, 0), 1920 - w), min(max(y, 0), 1080 - h)
        fv = (f'[0:v]{b},split=2[a][m];[a]trim=0:{P},setpts=PTS-STARTPTS[a1];'
              f'[m]trim={P},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1920:1080,setsar=1[m1];'
              f'[a1][m1]concat=n=2:v=1:a=0')
    else:
        fv = f'[0:v]{b}'
    fv += f',setpts=PTS/{spd},fps=60'
    if fade_in:
        fv += ',fade=t=in:st=0:d=0.25'
    if fade_out:
        fv += f',fade=t=out:st={max(0, du - 0.25):.3f}:d=0.25'
    lab = (c.get('label') or '').strip()
    if lab:
        fv += (f",drawtext=fontfile={FONT}:textfile='{dtxt(lab)}':expansion=none:fontcolor=white:fontsize=58:"
               f"borderw=5:bordercolor=black:x=(w-text_w)/2:y=h-text_h-90")
    kan = (c.get('kanal') if c.get('kanal') is not None else c.get('ch') or '').strip()
    png = os.path.join(AS, f"k_{(c.get('ch') or '').lower()}.png")
    inputs = ['-ss', str(ss), '-t', str(du0), '-i', src]
    if kan and kan.lower() == (c.get('ch') or '').lower() and os.path.exists(png):
        inputs += ['-i', png]
        fv += '[b];[b][1:v]overlay=0:0[v]'
    elif kan:
        fv += (f",drawtext=fontfile={FONT}:textfile='{dtxt('KICK.COM/' + kan.upper())}':expansion=none:fontcolor=white:fontsize=34:"
               f"box=1:boxcolor=black@0.72:boxborderw=14:x=50:y=h-text_h-50[v]")
    else:
        fv += '[v]'
    at = ''
    t = spd
    while t > 2:
        at += ',atempo=2'; t /= 2
    while t < 0.5:
        at += ',atempo=0.5'; t /= 0.5
    if abs(t - 1) > 1e-3:
        at += f',atempo={t}'
    vol = float(c.get('vol', 100)) / 100
    fa = f'[0:a]loudnorm=I=-15:TP=-1.5,aresample=48000{at},volume={vol}'
    if fade_in:
        fa += ',afade=t=in:d=0.25'
    if fade_out:
        fa += f',afade=t=out:st={max(0, du - 0.25):.3f}:d=0.25'
    fa += '[a]'
    run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', fv + ';' + fa,
         '-map', '[v]', '-map', '[a]', '-t', f'{du:.3f}'] + VO + [o])


def main():
    a = sys.argv[1:]
    d, out = a[0], a[1]
    AS = a[a.index('--as') + 1] if '--as' in a else os.path.join(HERE, 'as')
    DL = a[a.index('--dl') + 1] if '--dl' in a else os.path.join(d, 'dl')
    cl = [json.load(open(f)) for f in glob.glob(os.path.join(d, '*.json'))]
    cl = sorted([c for c in cl if c.get('on', True)], key=lambda c: c.get('sira', 0))
    tmp = tempfile.mkdtemp(prefix='edl_')
    static = os.path.join(HERE, 'static.mp4')
    lst = []
    for i, c in enumerate(cl):
        prev = cl[i - 1].get('trans', 'static') if i else 'cut'
        cur = c.get('trans', 'static') if i < len(cl) - 1 else 'cut'
        o = os.path.join(tmp, f'{i:03d}.mp4')
        seg(c, o, AS, DL, prev in ('fade', 'black'), cur in ('fade', 'black') or i == len(cl) - 1)
        print('ok', i + 1, '/', len(cl), c.get('ad', ''), flush=True)
        lst.append(o)
        if cur == 'static':
            lst.append(static)
    with open(os.path.join(tmp, 'l.txt'), 'w') as f:
        f.writelines(f"file '{p}'\n" for p in lst)
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'l.txt')]
        + VO + ['-movflags', '+faststart', out])
    print('bitti', out)


if __name__ == '__main__':
    main()

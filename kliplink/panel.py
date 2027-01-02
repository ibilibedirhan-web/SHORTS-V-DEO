"""Canlı kesit paneli: kullanıcının telefonu ile render motoru (ayrı makine) arasındaki köprü.
Erişim iki uzun rastgele anahtarla; burada sadece özetleri durur."""
import hashlib
import hmac
import json
import re
import threading
import time
import uuid
from pathlib import Path

from flask import Blueprint, abort, jsonify, request, send_file, send_from_directory

HERE = Path(__file__).resolve().parent
KULLANICI = "b8e2356fd92737115777ea71642b9d944061484d685ffb09b502fbfccf81adec"
MOTOR = "17620d6d72fbb286b451ee43aa7566d5523a2ab6c50416f29f0286acb2c6ea3c"
DEPO = HERE / "data" / "panel"
DEPO.mkdir(parents=True, exist_ok=True)
AD = re.compile(r"[\w-]{1,60}\.(mp4|jpg)")
KID = re.compile(r"[\w-]{1,40}")
ACILIS = uuid.uuid4().hex[:8]
MAX_DOSYA = 80 * 1024 * 1024

bp = Blueprint("panel", __name__)
kilit = threading.Condition()
D = {"motor": {}, "kesitler": {}, "kurallar": [], "isler": [], "s": 0}


def yetki(motor=False):
    k = request.headers.get("X-Anahtar") or request.args.get("k") or ""
    o = hashlib.sha256(k.encode()).hexdigest()
    m = hmac.compare_digest(o, MOTOR)
    if not (m or (not motor and hmac.compare_digest(o, KULLANICI))):
        abort(403)


def degisti():
    D["s"] += 1
    kilit.notify_all()


@bp.get("/kesit")
def sayfa():
    r = send_from_directory(HERE / "static", "kesit.html")
    r.headers["Referrer-Policy"] = "no-referrer"
    r.headers["X-Robots-Tag"] = "noindex"
    return r


@bp.get("/api/p/durum")
def durum():
    """Değişiklik olana kadar en fazla 12 sn bekler, böylece panel anında güncellenir."""
    yetki()
    son = request.args.get("s", type=int)
    with kilit:
        if son is not None and request.args.get("a") == ACILIS and son == D["s"]:
            kilit.wait(12)
        m = dict(D["motor"])
        m["yas"] = round(time.time() - m.pop("geldi", 0)) if m else None
        return jsonify(s=D["s"], a=ACILIS, motor=m, kurallar=D["kurallar"],
                       kesitler=sorted(D["kesitler"].values(), key=lambda x: -x.get("an", 0)),
                       isler=[{k: i[k] for k in ("id", "tur", "durum", "kesit", "not") if k in i} for i in D["isler"][-20:]])


@bp.post("/api/p/is")
def is_ekle():
    yetki()
    v = request.get_json(force=True, silent=True)
    if not isinstance(v, dict) or len(json.dumps(v)) > 20000:
        abort(400)
    if v.get("tur") not in ("kes", "render", "isaret", "kural", "istek"):
        abort(400)
    with kilit:
        if sum(i["durum"] == "bekliyor" for i in D["isler"]) > 30:
            abort(429)
        i = {"id": uuid.uuid4().hex[:10], "durum": "bekliyor", "t": time.time(), **{k: v[k] for k in v if k not in ("id", "durum", "t")}}
        D["isler"].append(i)
        D["isler"] = D["isler"][-100:]
        k = D["kesitler"].get(str(v.get("kesit")))
        if k and v["tur"] == "render":
            k["durum"] = "render"
        degisti()
    return jsonify(id=i["id"])


@bp.get("/api/p/isler")
def isler():
    yetki(True)
    with kilit:
        if not any(i["durum"] == "bekliyor" for i in D["isler"]):
            kilit.wait(10)
        r = [i for i in D["isler"] if i["durum"] == "bekliyor"]
        for i in r:
            i["durum"] = "yapiliyor"
        r = [dict(i) for i in r]
        if r:
            degisti()
    return jsonify(r)


@bp.post("/api/p/motor")
def motor():
    """Motorun nabzı ve güncellemeleri. Yanıtta bu sunucuda bulunan dosyalar döner (yeniden başlayınca eksikler tekrar yüklenir)."""
    yetki(True)
    v = request.get_json(force=True)
    with kilit:
        if "motor" in v:
            D["motor"] = {**v["motor"], "geldi": time.time()}
        if "kurallar" in v:
            D["kurallar"] = v["kurallar"]
        for k in v.get("kesitler", []):
            if KID.fullmatch(str(k.get("id"))):
                D["kesitler"][k["id"]] = k
        for k in v.get("sil", []):
            D["kesitler"].pop(k, None)
        for g in v.get("isler", []):
            for i in D["isler"]:
                if i["id"] == g["id"]:
                    i.update(g)
        degisti()
        bilinen = {k: x.get("surum") for k, x in D["kesitler"].items()}
    return jsonify(a=ACILIS, dosyalar=[p.name for p in DEPO.iterdir() if AD.fullmatch(p.name)], kesitler=bilinen)


@bp.route("/api/p/dosya/<ad>", methods=["GET", "PUT"])
def dosya(ad):
    yetki(request.method == "PUT")
    if not AD.fullmatch(ad):
        abort(404)
    p = DEPO / ad
    if request.method == "GET":
        if not p.exists():
            abort(404)
        r = send_file(p, conditional=True, as_attachment="indir" in request.args,
                      download_name=re.sub(r"[^\w.-]", "", request.args.get("indir", "") or ad)[:80] or ad)
        r.headers["Cache-Control"] = "private, max-age=86400"
        return r
    if (request.content_length or 0) > MAX_DOSYA:
        abort(413)
    g = DEPO / f"{uuid.uuid4().hex}.p"
    n = 0
    with open(g, "wb") as f:
        while b := request.stream.read(1 << 16):
            n += len(b)
            if n > MAX_DOSYA:
                f.close()
                g.unlink()
                abort(413)
            f.write(b)
    g.replace(p)
    for x in sorted((x for x in DEPO.iterdir()), key=lambda x: -x.stat().st_mtime)[150:]:
        x.unlink(missing_ok=True)
    return jsonify(ok=True)

"""Depo kökünden çalıştırılır. Yalnız kaynak okur, konuğu başlatmaz."""
import argparse
from collections import Counter
import ast
from hashlib import sha256
import json
import re
from pathlib import Path
import sys

from envanter import ARM, RAMFB, arm, listele
from kalip import Sinama, oku
from tarama import tara

TABLO = Path("docs/drivers/codex158_envanter.tsv")


def kaynak(p):
    if p.hedef == "build/kem_os_x86_comb.kem":
        satir, = re.findall(r"cat (runtime/kem_heap\.kem .*) > \$\(BUILD\)/kem_os_x86_comb.kem", oku("Makefile"))
        s = "".join(oku(a) for a in satir.split())
    else:
        s = arm() if p.hedef == ARM else oku(p.hedef)
    if p.bolum == "_kem_os_x86_derle":
        from takim import kok_verisi, tarifleri_ayir
        return tarifleri_ayir(kok_verisi())[p.bolum].komut
    if p.bolum == "desen":
        return s
    if p.bolum == "tahliye":
        if "küresel değişken kem_tahliye_sayisi" not in s:
            s += oku("runtime/kem_tahliye.kem")
    elif p.bolum == "KX_SIS_KAPAT":
        s, = re.findall(r"eğer num == KX_SIS_KAPAT \{ ([^{}]+) \}", s)
    elif p.bolum in ("temel", "KOS", "RET", "PARCA"):
        s = Sinama(p.hedef).sabitler(p.satir)[p.bolum]
    elif p.bolum == "DURAK":
        s = Sinama(p.hedef).sabitler(p.satir)["DURAK"]
    elif p.bolum == "ramfb":
        # Üretim çekirdeğine sınamanın eklediği eski masaüstü.
        dal, govde = oku(RAMFB).split("// --- gövdeler ---\n")
        betik = Sinama("tests/qemu/ramfb_eski.py")
        from kalip import deger
        for _, (a, b) in betik.dongu("eski", "yeni"):
            eski, yeni = (deger(x, {"dal": dal, "govde": govde}) for x in (a, b))
            if s.count(eski) != 1 or eski == yeni:
                raise ValueError(f"ramfb_eski geçişi: {eski!r}")
            s = s.replace(eski, yeni)
    elif p.bolum == "liste":
        tablo, = (x.value for x in Sinama(p.hedef).agac.body if isinstance(x, ast.Assign)
                  and ast.unparse(x.targets[0]) == "SAYFA")
        s, = (v.value for k, v in zip(tablo.keys, tablo.values) if k.value == "/liste")
    elif p.bolum == "nc":
        bas, *ek = s.split("// --- ")
        s = dict(x.split("\n", 1) for x in ek)["nc"] + bas
    elif p.bolum == "örnek":
        s, = re.findall(r"^```kemgu\n(.*?)^```$", s, re.M | re.S)
    elif p.bolum == "FP_GERI":
        i = s.index(".macro FP_GERI")
        s = s[i:s.index(".endm", i)]
    elif p.bolum == "LRU":
        s = s[s.index(" // LRU"):]
    elif p.bolum == "tanı":
        s = s[s.index("işlev modul_govde_tanilari_tasi("):]
    elif p.bolum.startswith("yapı "):
        s, = re.findall(r"^" + re.escape(p.bolum) + r"\s*\{(.*?)^\}", s, re.M | re.S)
    elif p.bolum:
        i = s.index("işlev " + p.bolum + "(")
        s = s[i:s.index("\n}", i)]
    return s


def denetle(kaliplar):
    oku.cache_clear()
    arm.cache_clear()
    kaliplar = list(kaliplar)
    if not kaliplar:
        raise ValueError("boş liste")
    hata = []
    for p in kaliplar:
        if p.bolum in ("hazırlanmış", "aday"):
            continue
        try:
            if not p.eski or p.adet < 1:
                raise ValueError("boş kalıp veya geçersiz adet")
            if p.eski == p.yeni:
                raise ValueError("aynı metin")
            if p.bolum == "üretilen" and p.neden:
                continue
            metin = kaynak(p)
            adet = len(re.findall(p.eski, metin, re.M)) if p.bolum == "desen" else metin.count(p.eski)
            if adet != p.adet:
                raise ValueError(f"beklenen {p.adet}, bulunan {adet}")
            if p.dosya in ("tests/drivers/dalga24_sabotaj.py", "tests/drivers/dalga25_sabotaj.py"):
                # Koşucunun grep -Fc denetimi bozuk satırı da tekil bekler.
                if sum(p.yeni in satir for satir in metin.replace(p.eski, p.yeni).splitlines()) != 1:
                    raise ValueError("bozuk satır tekil değil")
        except (OSError, ValueError) as e:
            hata.append(f"{p.dosya}:{p.satir} → {p.hedef} {p.eski[:80]!r}: {e}")
    return hata


def tablo(kaliplar):
    from takim import takim
    def alan(s):
        return json.dumps(s, ensure_ascii=False)[1:-1]

    def degisiklik(s):
        # Başka bir dosyanın bütününü tek TSV hücresine kopyalama.
        if len(s) > 400:
            return alan(s[:120]) + f"… [{len(s)} karakter, sha256={sha256(s.encode()).hexdigest()}]"
        return alan(s)

    satirlar = ["sınama\tsatır\thedef\tbölüm\tkalıp\tyeni\tadet\tkapı\ttakım\tsayıyor\tçözülemedi"]
    for p in sorted(kaliplar, key=lambda x: (x.dosya, x.satir, x.hedef, x.eski)):
        if p.bolum == "aday":
            satirlar.append("\t".join([p.dosya, str(p.satir), "?", p.bolum, alan(p.eski),
                                      "?", "?", "?", "?", "?", p.neden]))
            continue
        satirlar.append("\t".join([p.dosya, str(p.satir), p.hedef, p.bolum or "-",
                                  alan(p.eski), degisiklik(p.yeni), str(p.adet), p.kapi, takim(p.kapi),
                                  "evet" if p.sayiyor else "hayır", p.neden or "-"]))
    return "\n".join(satirlar)+"\n"


def ana():
    komut = argparse.ArgumentParser(description=__doc__)
    komut.add_argument("--yaz", action="store_true", help="Envanteri güncelle")
    a = komut.parse_args()
    kayit = list(listele())
    hatalar = denetle(kayit)
    kayit.extend(tara(kayit))
    icerik = tablo(kayit)
    if a.yaz and not hatalar:
        TABLO.write_text(icerik, encoding="utf-8", newline="")
    elif not a.yaz and (not TABLO.is_file() or oku(TABLO) != icerik):
        hatalar.append(f"{TABLO} güncel değil. python3 -B tools/sabotaj/denetle.py --yaz")
        eski = oku(TABLO).splitlines() if TABLO.is_file() else []
        yeni = icerik.splitlines()
        for im, x, y in (("-", eski, set(yeni)), ("+", yeni, set(eski))):
            hatalar.extend(f"{im} {s[:300]!r}" for s in [s for s in x if s not in y][:5])
    if not a.yaz:
        from genis import dogrula
        dogrula()
    for hata in hatalar:
        print(hata, file=sys.stderr)
    nedenler = [p for p in kayit if p.neden]
    for neden, adet in Counter(p.neden for p in nedenler).items():
        print(f"Çözülemedi ({adet}) {neden}")
    print(f"Sabotaj158: {len(kayit)} kayıt, {len(nedenler)} çözülemedi, {len(hatalar)} hata")
    return int(bool(hatalar))


if __name__ == "__main__":
    sys.exit(ana())

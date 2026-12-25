"""A — Tohum 98. Seçim ve düzenleme doğrudan derleyicinin bayt konumlarıyla."""
import random
import re
import subprocess
from collections import Counter
from pathlib import Path
from statistics import median

from ortak import KEM, denetle, dizin, kaydet, olc


def adaylar(kok):
    for p in sorted(Path(kok).rglob("*.kem")):
        if p.stat().st_size <= 50000:
            yield str(p), p.read_bytes()
    if kok == "belgeler/kitap":
        for p in sorted(Path(kok).glob("*.md")):
            metin = p.read_text(encoding="utf-8")
            for i, m in enumerate(re.findall(r"<!-- kos .*? -->\n```kemgu\n(.*?)```", metin, re.S)):
                yield f"{p}#{i+1}", m.encode()


def belirtecler(veri):
    p = subprocess.run([KEM, "--token", "-"], input=veri, capture_output=True,
                       timeout=10, check=True)
    for satir in p.stdout.splitlines():
        ad, s, u, b, n = satir.decode().split("\t")
        if ad != "DOSYA_SONU":
            yield ad, int(s), int(b), int(b) + int(n)


def sec():
    rast = random.Random(98)
    gorulen = set()
    for kok, adet in [("test/cg_korpus", 150), ("belgeler/kitap", 60),
                      ("stdlib", 30), ("test/ornekler", 60)]:
        a = list(adaylar(kok))
        rast.shuffle(a)
        for ad, veri in a:
            if veri in gorulen or denetle(veri) != (0, []):
                continue
            t = list(belirtecler(veri))
            if len(t) < 6 or not {"SAG_PAREN", "SAG_SUSLU"} <= {x[0] for x in t}:
                continue
            gorulen.add(veri)
            yield ad, veri, t
            adet -= 1
            if not adet:
                break
        if adet:
            raise ValueError((kok, adet))


def duzenle(veri, t, rast):
    for islem in ("kes", "sil", "yinele", "takas", "SAG_SUSLU", "SAG_KOSELI", "SAG_PAREN"):
        if islem.startswith("SAG_"):
            uygun = [i for i, x in enumerate(t) if x[0] == islem]
            if not uygun:
                continue
            i = rast.choice(uygun)
        elif islem == "takas":
            i = rast.choice([j for j in range(len(t)-1)
                             if veri[t[j][2]:t[j][3]] != veri[t[j+1][2]:t[j+1][3]]])
        else:
            i = rast.randrange(1, len(t)-1)
        tur, satir, b, e = t[i]
        if islem == "kes":
            yeni = veri[:b]
        elif islem == "yinele":
            yeni = veri[:e] + b" " + veri[b:]
        elif islem == "takas":
            _, _, c, d = t[i+1]
            yeni = veri[:b] + veri[c:d] + veri[e:c] + veri[b:e] + veri[d:]
        else:
            yeni = veri[:b] + veri[e:]
        yield dict(islem=islem, tur=tur, satir=satir, konum=b, son=e,
                   oge=veri[b:e].decode()), yeni


def oranlar(a, b):
    return [k for k, sinir in (("us", 5), ("kib", 3)) if b[k] > sinir*a[k]]


def karsilastir(dizin98, yol, asil, veri, kaynak, degisim):
    yol.write_bytes(veri)
    sonuc = olc(yol, dizin98)
    fark = sonuc["ilk"][1] - degisim["satir"] if sonuc["ilk"] else None
    oran = oranlar(kaynak, sonuc)
    tekrar = []
    if oran:
        # Yüklü konakta ilk aşım da kayda girer. Kalıcılık için eşli medyan.
        for _ in range(3):
            yol.write_bytes(asil)
            a = olc(yol, dizin98)
            yol.write_bytes(veri)
            b = olc(yol, dizin98)
            tekrar.append({k: b[k]/a[k] for k in ("us", "kib")})
    kalici = [k for k in oran if median(x[k] for x in tekrar) > (5 if k == "us" else 3)]
    return dict(**degisim, **sonuc, fark=fark, asim=oran, tekrar=tekrar, kalici=kalici)


def tara(dizin98):
    rast = random.Random(98)
    tum = []
    yol = dizin98 / "girdi.kem"
    for ad, asil, t in sec():
        yol.write_bytes(asil)
        kaynak = olc(yol, dizin98)
        if kaynak["rc"]:
            raise ValueError(ad)
        kaydet(dizin98 / "asil.jsonl", dict(ad=ad, **kaynak))
        islemler = list(duzenle(asil, t, rast))
        if len(islemler) != 7:
            # Köşeli ayraç yoksa yalnız bu işlem için geçerli bir dizi örneği ekle.
            ek = "\nişlev dizi98() { değişken a: Dizi<tam32> = [0]; }\n".encode()
            b = len(asil) + ek.index(b"]")
            islemler.append((dict(islem="SAG_KOSELI", tur="SAG_KOSELI", ek=True, oge="]",
                                  satir=asil.count(b"\n")+2, konum=b, son=b+1),
                             (asil+ek)[:b] + (asil+ek)[b+1:]))
        for degisim, veri in islemler:
            if degisim.get("ek"):
                asil += ek
                yol.write_bytes(asil)
                kaynak = olc(yol, dizin98)
                if kaynak["rc"]:
                    raise ValueError(ad)
                kaydet(dizin98 / "ek.jsonl", dict(ad=ad, **kaynak))
            r = karsilastir(dizin98, yol, asil, veri, kaynak, degisim)
            r.update(ad=ad, no=len(tum))
            (dizin98 / f"{len(tum)}.kem").write_bytes(veri)
            kaydet(dizin98 / "duzenleme.jsonl", r)
            tum.append(r)
    return tum


def ozet(dizin98, tum):
    tek = [r for r in tum if r["islem"] not in ("kes", "takas")]
    erken = [r for r in tum if (r["fark"] or 0) < 0]
    for r in sorted(tek, key=lambda r: -r["adet"])[:20]:
        kaydet(dizin98 / "yagmur.jsonl", r)
    for ad in ("islem", "rc", "adet"):
        print(ad, Counter(r[ad] for r in (tek if ad == "adet" else tum)))
    print("Erken", Counter(r["ilk"][0] for r in erken))
    for ad in ("asim", "kalici"):
        print(ad, Counter(k for r in tum for k in r[ad]))
    for r in tum:
        if r["kalici"] or (r in erken and (r["islem"], r["tur"], r["ilk"][0]) != ("sil", "VER", "T047")):
            raise ValueError(("Yeni aykırılık", r))
    if len(tum) != 2100 or len({r["ad"] for r in tum}) != 300:
        raise ValueError("Eksik korpus")


if __name__ == "__main__":
    dizin98 = dizin("a")
    ozet(dizin98, tara(dizin98))
    from ek import ek
    ek(dizin98)

"""Hüküm değişimini tanı veya konum değişiminden ayır."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from time import monotonic

from fark import BASLIK, fark
from isaretle import kur
from yuzey import IR_KIP, Deney, donmus, esitlik, sirali, yuzey

TABLO = Path("tests/kural/noktalar.tsv")
ICI = re.compile(rb'^define internal [^@\n]*@kdl\.(al|yaz|ekle)\.\w+\([^\n]*\n(?:(?!\}).*\n)*?  br i1 %u, label %ic,', re.M)
IZ = re.compile(rb'K95=(\d+)\r?\n')
PANIK = {"SERIT": b"vektor", "YUKLE": b"vektor_dizi", "BOLME": b"sifir_bolme", "KAYDIRMA": b"kaydirma"}


def karar(d, sonuc):
    rc, cikti, hata = sonuc
    if d.kip == "--checkdump":
        return tuple(tuple(x.split(b"\t")) for x in cikti.splitlines() if x != b"OK")
    if d.kip in ("--bagimliliklar", "--arayuz"):
        return rc
    if rc:
        raise ValueError(f"{d.ad} IR üretilemedi {hata[:150]!r}")
    sayim = Counter((b"", b"dizi_" + islem + b".ici") for islem in ICI.findall(cikti))
    return sayim + Counter(re.findall(rb'call void @kdl_panik\(ptr @\.str\.(\w+)_panik\)|'
                              rb'call \w+ @kdl_(dizi_(?:al|yaz)_\w+|kod_gecerli|kod_metin)\(', cikti))


def etki(d, once, sonra, p):
    if d.kip in IR_KIP:
        # Salt IR farkı yeterli değildir. İlgili korumanın azaldığını doğrula.
        if p.kod in PANIK:
            anahtar = (PANIK[p.kod], b"")
            return "yakalandı" if once[anahtar] > sonra[anahtar] else "aynı"
        if any(k[1].startswith(p.kod.lower().encode()) and once[k] > sonra[k] for k in once):
            return "yakalandı"
    elif p.tur == "muafiyet":
        if not once and sonra:
            return "yakalandı"
    elif once and not sonra:
        return "yakalandı"
    if d.kip == "--checkdump" and once != sonra:
        silinen = Counter(once) - Counter(sonra)
        if any(a[1] == b[1] for a in silinen for b in sonra):
            return "gizli"
        return "değişti"
    return "aynı"


def tara(der, noktalar, deneyler, isci):
    def izle(d):
        rc, cikti, hata = d.kos(der, "iz")
        iz = {int(x) for x in IZ.findall(hata)}
        if iz - noktalar.keys():
            raise ValueError(f"Bilinmeyen iz {iz - noktalar.keys()}")
        # IR yolunda da tip kapısı çalışır; çift sayma.
        iz = {n for n in iz if (noktalar[n].tur == "çalışma") == (d.kip in IR_KIP)}
        if not iz and d.kip in IR_KIP:
            return None, iz
        return karar(d, (rc, cikti, IZ.sub(b"", hata))), iz

    def dene(cift):
        d, n = cift
        sonra = karar(d, d.kos(der, f",{n},"))
        return n, d, etki(d, temel[d], sonra, noktalar[n])

    temel, ates, durum = {}, defaultdict(list), defaultdict(dict)
    with ThreadPoolExecutor(isci) as havuz:
        for d, (kar, iz) in zip(deneyler, sirali(havuz, izle, deneyler)):
            temel[d] = kar
            for n in iz:
                ates[n].append(d)
        print(f"İz {len(ates)}/{len(noktalar)}", flush=True)
        isler = ((d, n) for n in noktalar for d in ates[n])
        for n, d, sonuc in sirali(havuz, dene, isler):
            durum[n][d] = sonuc
    print(f"Tekil deney {sum(map(len, durum.values()))}", flush=True)
    return temel, durum


def rapor(noktalar, durum):
    satirlar = [BASLIK]
    for n, p in noktalar.items():
        sonuclar = durum[n]
        ilk = next((d.ad for d, h in sonuclar.items() if h == "yakalandı"), "-")
        tur = next((h for h in ("yakalandı", "gizli", "değişti", "aynı")
                    if h in sonuclar.values()), "izsiz")
        satirlar.append("\t".join(map(str, [n, p.kod, p.islev, p.sira, p.tur,
                                            len(sonuclar), ilk, tur])))
    print(dict(Counter(x.split("\t")[-1] for x in satirlar[1:])), flush=True)
    return "\n".join(satirlar) + "\n"


def dogrula(beklenen, gelen):
    if beklenen != gelen:
        satirlar = set(beklenen.splitlines()) ^ set(gelen.splitlines())
        ayrinti = list(fark(beklenen, gelen)) if beklenen.startswith(BASLIK + "\n") else []
        raise ValueError(f"Tablo farkı ({len(satirlar)} farklı satır)\n"
                         + "\n".join(ayrinti + sorted(satirlar)[:20]))


def kanit(temel, durum, denemeler):
    from denemeler import GEREKCE
    izsiz = {n for n, sonuc in durum.items() if not sonuc}
    eksik = izsiz - {n for n, g in GEREKCE.items() if g.strip()}
    bayat = GEREKCE.keys() - izsiz
    if eksik or bayat:
        raise ValueError(f"İzsiz nokta gerekçeleri eksik {sorted(eksik)}, bayat {sorted(bayat)}")
    for n in izsiz:
        sekiller = {d.yol.read_bytes() for k, d in denemeler if k == n and d in temel}
        if len(sekiller) < 3:
            raise ValueError(f"{n} için üç ayrı deneme gerekli")
    print(f"İzsiz {len(izsiz)} noktanın her biri için en az üç biçim doğrulandı.")
    return "nokta\tgerekçe\n" + "".join(f"{n}\t{g}\n" for n, g in GEREKCE.items())


def aciklar(der, temel, durum):
    # Kararı değişmeyen her etkin noktanın en kısa tanı listesini göster.
    def goster(k):
        if isinstance(k, int):
            return f"çıkış={k}"
        return ",".join(":".join(v.decode() for v in a) for a in k) or "OK"

    satir = ["nokta\tgirdi\tkip\tsınıf\tasıl\ttekil"]
    for n, sonuclar in sorted(durum.items()):
        if not sonuclar or "yakalandı" in sonuclar.values():
            continue
        h = next(x for x in ("gizli", "değişti", "aynı") if x in sonuclar.values())
        d = min((d for d, s in sonuclar.items() if s == h),
                key=lambda d: (len(goster(temel[d])), d.ad, d.kip))
        sonra = karar(d, d.kos(der, f",{n},"))
        satir.append(f"{n}\t{d.ad}\t{d.kip}\t{h}\t{goster(temel[d])}\t{goster(sonra)}")
    return "\n".join(satir) + "\n"


def main():
    import argparse
    import shutil
    import sys
    from denemeler import denemeler
    sys.path.insert(0, "tests/kural")
    import boz
    import ek
    import kural_yapi
    import korpus
    import tanik

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--is", dest="isci", type=int, choices=range(1, 9), default=4)
    ap.add_argument("--rapor", type=Path, help="Ölçümü build altına da yaz")
    ap.add_argument("--yenile", action="store_true", help="Bütün kanıtlar geçerse beş ölçüm tablosunu yaz")
    a = ap.parse_args()
    if a.rapor and not a.rapor.resolve().is_relative_to(Path("build").resolve()):
        ap.error("Rapor build altında olmalı")
    bas = monotonic()
    asli = shutil.which("build/codegen")
    if not asli:
        raise ValueError("build/codegen bulunamadı")
    with TemporaryDirectory(dir="build", prefix="kural95-") as tmp:
        td = Path(tmp)
        der, noktalar = kur(td, asli)
        ciftler = list(korpus.beklentiler())
        bag = tanik.baglar(td, ciftler)
        yedek = list(tanik.yedek_dene(td))
        cagrilar = list(tanik.cagri_dene(td))
        uc = list(denemeler(td))
        deneyler = list(yuzey(td)) + list(donmus(td))
        deneyler.extend(Deney(y.as_posix(), y) for y, _, _ in ciftler)
        deneyler.extend(d for _, d in uc)
        deneyler.extend(bag.values())
        deneyler.extend(yedek)
        deneyler.extend(cagrilar)
        if len(set(deneyler)) != len(deneyler):
            raise ValueError("Aynı deney iki kez sayılmış")
        deneyler, dokumler = esitlik(asli, der, deneyler, a.isci)
        temel, durum = tara(der, noktalar, deneyler, a.isci)
        tablo = rapor(noktalar, durum)
        if a.rapor:
            a.rapor.write_text(tablo, encoding="utf-8")
        if not a.yenile:
            dogrula(TABLO.read_text(encoding="utf-8"), tablo)
        tanik.denetle(der, temel, durum, ciftler, bag)
        tanik.yedek_dogrula(der, temel, durum, yedek, cagrilar)
        tablolar = {"noktalar.tsv": tablo, "izsiz.tsv": kanit(temel, durum, uc),
                    "tekil.tsv": aciklar(der, temel, durum)}
        kural_yapi.kararlilik(noktalar)
        kural_yapi.ir_denetle(der, noktalar, durum)
        boz.sına(td, der, noktalar, durum, tablo, dogrula)
        tablolar["ciftler.tsv"] = ek.ciftler(der, temel, durum, a.isci)
        tablolar["konumlar.tsv"] = ek.konumlar(asli, der, temel, ciftler, a.isci, dokumler)
        for ad, icerik in tablolar.items():
            yol = TABLO.with_name(ad)
            if a.yenile:
                yol.write_text(icerik, encoding="utf-8", newline="")
            elif ad != TABLO.name:
                dogrula(yol.read_text(encoding="utf-8"), icerik)
    print(f"Kural sabotajı geçti. {monotonic() - bas:.1f} saniye, {a.isci} iş.")


if __name__ == "__main__":
    main()

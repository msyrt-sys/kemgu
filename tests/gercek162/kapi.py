"""Küçük komut satırı programlarının çıktı ve çıkış kodu sözleşmeleri."""

import csv
import resource
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

from ek import ornekler

KOK = Path("ornekler/gercek")
VERI = Path(__file__).with_name("ornekler.tsv")
SINIR = 2 * 1024**3
ADET = 40


class Aykirilik(Exception):
    pass


def oku(yol):
    return yol.read_text(encoding="utf-8")


def envanter(dosyalar, tablo):
    deneyler = defaultdict(list)
    with tablo.open(encoding="utf-8", newline="") as f:
        satirlar = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        if next(satirlar, None) != ["program", "tür", "girdi", "kod", "çıktı"]:
            raise Aykirilik("bozuk kâhin başlığı")
        for ad, tur, girdi, kod, cikti in satirlar:
            deneyler[ad].append((tur, girdi, int(kod), cikti))
    adlar = {p.stem for p in dosyalar}
    ana = {a for a in adlar if a != "girdi" and not a.endswith("_model")}
    if not ana:
        raise Aykirilik("sıfır program")
    if len(ana) != ADET or ana != deneyler.keys():
        raise Aykirilik(f"eksik program veya fazladan kayıt: {len(ana)}/{ADET} {ana ^ deneyler.keys()}")
    modeller = {a[:-6] for a in adlar if a.endswith("_model")}
    if len(modeller) < 10 or modeller - ana or "girdi" not in adlar:
        raise Aykirilik("eksik veya eşleşmeyen modül")
    for ad, satirlar in deneyler.items():
        turler = {(t, k) for t, _, k, _ in satirlar}
        if not {("olağan", 0), ("sınır", 0), ("bozuk", 1)} <= turler:
            raise Aykirilik(f"{ad}: eksik girdi türü")
        if len({s for _, s, _, _ in satirlar}) != len(satirlar):
            raise Aykirilik(f"{ad}: yinelenen girdi")
        yollar = [KOK / f"{ad}.kem"]
        if ad in modeller:
            yollar.insert(0, KOK / f"{ad}_model.kem")
        boy = sum(len(oku(yol).splitlines()) for yol in yollar)
        if not 100 <= boy <= 300:
            raise Aykirilik(f"{ad}: {boy} satır")
    ekler = ornekler()
    if ekler.keys() != ana:
        raise Aykirilik("ek havuz ile program kümesi farklı")
    for ad, (girdi, cikti) in ekler.items():
        if any(s[1] == girdi for s in deneyler[ad]):
            raise Aykirilik(f"{ad}: ek girdi zaten tabloda")
        deneyler[ad].append(("ek", girdi, 0, cikti))
    return deneyler, modeller


def tek_dosya(ad, gecici):
    # Ortak yardımcıları da al. İçe aktarma kalırsa deney tek dosyalı sayılmaz.
    metin = oku(KOK / "girdi.kem")
    for parca in (ad + "_model", ad):
        kaynak = oku(KOK / f"{parca}.kem")
        kaynak = kaynak.replace("kullan girdi::*;", "")
        kaynak = kaynak.replace(f"kullan {ad}_model::{{hesapla}};", "")
        if "kullan " in kaynak:
            raise Aykirilik(f"{ad}: içe aktarma kaldı")
        metin += "\n" + kaynak
    hedef = gecici / "tek.kem"
    hedef.write_text(metin, encoding="utf-8", newline="")
    return hedef


def sinirla():
    resource.setrlimit(resource.RLIMIT_AS, (SINIR, SINIR))


def calistir(komut, **ayar):
    try:
        return subprocess.run(komut, capture_output=True, timeout=10, **ayar)
    except subprocess.TimeoutExpired as e:
        raise Aykirilik(f"zaman aşımı: {komut}") from e


def derle(komut):
    sonuc = calistir(komut)
    if sonuc.returncode:
        raise Aykirilik(f"{komut}: rc={sonuc.returncode}\n{sonuc.stderr.decode()}\n{sonuc.stdout.decode()}")
    return sonuc.stdout


def dogrula(ikili, satir, dizin):
    tur, girdi, kod, cikti = satir
    sonuc = calistir([ikili.resolve(), girdi], cwd=dizin, preexec_fn=sinirla)
    gelen = (sonuc.returncode, sonuc.stdout, sonuc.stderr)
    beklenen = (kod, (cikti + "\n").encode(), b"")
    if gelen != beklenen:
        raise Aykirilik(f"çıktı uyuşmazlığı: {ikili.name} {tur} {girdi!r}\n"
                        f"beklenen {beklenen!r}\ngelen {gelen!r}")

    if ikili.name.startswith("dosya-"):
        yol = dizin / "satirlar.txt"
        if kod == 0:
            satirlar = girdi.split(",")
            veri = "".join(f"{i}:{s}\n" for i, s in enumerate(satirlar, 1))
            if not yol.is_file() or yol.read_bytes() != veri.encode():
                raise Aykirilik("dosya içeriği uyuşmadı")
        elif yol.exists():
            raise Aykirilik("bozuk girdide dosya oluştu")


def dene(ad, kaynak, satirlar, dizin):
    derle(["build/kemgu", "--check", kaynak])
    ir = dizin / "program.ll"
    ir.write_bytes(derle(["build/kemgu", "--llvm", kaynak]))
    for kip in ("-O0", "-O2"):
        ikili = dizin / (ad + kip)
        derle(["clang", kip, ir, "build/kdl_runtime.o", "-pthread", "-lm", "-o", ikili])
        for i, satir in enumerate(satirlar):
            yer = dizin / (ad + kip + str(i))
            yer.mkdir()
            dogrula(ikili, satir, yer)
    return len(satirlar) * 2


def main():
    basla = time.monotonic()
    deneyler, modeller = envanter(list(Path('ornekler/gercek').glob('*.kem')), VERI)
    toplam = 0
    with tempfile.TemporaryDirectory(dir="build", prefix="gercek162-") as klasor:
        dizin = Path(klasor)
        for ad, satirlar in deneyler.items():
            toplam += dene(ad, KOK / f"{ad}.kem", satirlar, dizin)
            if ad in modeller:
                toplam += dene(ad + "-tek", tek_dosya(ad, dizin), satirlar, dizin)
    print(f"GERCEK162 OK · {len(deneyler)} program · {len(modeller)} tek dosya eşlemesi · "
          f"{toplam} koşum · {time.monotonic() - basla:.2f} sn")


if __name__ == "__main__":
    try:
        main()
    except Aykirilik as hata:
        sys.exit(str(hata))

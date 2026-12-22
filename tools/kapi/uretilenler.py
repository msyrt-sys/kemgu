"""İzlenen türevleri karşılaştır. Yalnız --yaz ile çalışma ağacını yenile."""
import argparse
from collections import defaultdict
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import guvensiz
import yuzey_haritasi as yuzey
from kapi_haritasi import KOK, SURUCU_BASLIGI, SURUCU_TABLOSU, harita_oku, harita_metni, kaynak_grafi, surucu_kapilari

LISTE = Path(__file__).with_suffix(".tsv")


def envanter(liste=LISTE):
    gruplar = defaultdict(dict)
    gorulen = set()
    for no, satir in enumerate(liste.read_text(encoding="utf-8").splitlines(), 1):
        if satir.startswith("#") or not satir:
            continue
        hedef, komut, girdi = satir.split("\t")
        ad, arac, *ek = komut.split()
        yollar = [Path(x) for x in (hedef, arac, *girdi.split())]
        if (ad != "python3" or not girdi or not (KOK / arac).is_file()
                or any(p.is_absolute() or ".." in p.parts for p in yollar)
                or hedef in gorulen):
            raise ValueError(f"{liste}:{no} geçersiz veya çift hedef {hedef}")
        gorulen.add(hedef)
        gruplar[(arac, *ek)][Path(hedef)] = yollar[2:]
    if not gorulen:
        raise ValueError("Boş üretim listesi")
    return gruplar


def yerel_uret(dizin, komut, hedefler, oncekiler):
    # Eski üreticiler sabit göreli yollara yazar. Denetim sırasında izlenen
    # dosyalara hiç yazmamak için kaynakları ayrı bir köke kopyala.
    girdiler = {Path(komut[0])}
    for yol in set().union(*hedefler.values()):
        if "*" in yol.name:
            eslesen = {p.relative_to(KOK) for p in KOK.glob(yol.as_posix()) if p.is_file()}
            if not eslesen:
                raise ValueError(f"Üretim girdisi bulunamadı {yol}")
            girdiler.update(eslesen)
        else:
            girdiler.add(yol)
    for yol in girdiler:
        (dizin / yol).parent.mkdir(parents=True, exist_ok=True)
        # Bir türev başka bir üreticinin girdisiyse bayat kopyayı kullanma.
        if yol in oncekiler:
            (dizin / yol).write_bytes(oncekiler[yol])
        else:
            shutil.copyfile(KOK / yol, dizin / yol)
    for yol in hedefler:
        (dizin / yol).parent.mkdir(parents=True, exist_ok=True)
    (dizin / "build/codex8").mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-B", "-X", "utf8", *komut], cwd=dizin, check=True,
                   stdout=subprocess.DEVNULL)
    return {p: (dizin / p).read_bytes() for p in hedefler}


def uret(derleyici):
    beklenen = {}
    graf = kaynak_grafi(KOK)
    for komut, hedefler in envanter().items():
        arac = komut[0]
        if arac == "tools/kapi/kapi_haritasi.py":
            metin = harita_metni(surucu_kapilari(KOK, graf), SURUCU_BASLIGI + "\n")
            grup = {SURUCU_TABLOSU.relative_to(KOK): metin.partition(SURUCU_BASLIGI + "\n")[2].encode()}
        elif arac == "tools/kapi/yuzey_haritasi.py":
            yuzey.kapsami_denetle(graf)
            grup = {yuzey.BELGE.relative_to(KOK): yuzey.metin_uret(graf).encode()}
        elif arac == "tools/kapi/guvensiz.py":
            with tempfile.TemporaryDirectory(dir=KOK / "build") as td:
                taban = Path(td) / "taban.tsv"
                shutil.copyfile(guvensiz.TABAN, taban)
                if guvensiz.denetle(derleyici, yaz=True, taban=taban):
                    raise ValueError("Güvensiz blok tavanı korunuyor")
                grup = {guvensiz.TABAN.relative_to(KOK): taban.read_bytes()}
        else:
            with tempfile.TemporaryDirectory(dir=KOK / "build") as td:
                grup = yerel_uret(Path(td), komut, hedefler, beklenen)
        if grup.keys() != hedefler.keys():
            raise ValueError(f"{arac} hedefleri envanterle farklı")
        beklenen.update(grup)
    return beklenen


def uygula(kok, beklenen, yaz):
    fark = []
    for yol, veri in beklenen.items():
        p = kok / yol
        if p.suffix in (".kem", ".md", ".tsv"):
            veri = veri.replace(b"\r\n", b"\n")
        mevcut = p.read_bytes() if p.is_file() else None
        if mevcut is not None and p.suffix == ".md":
            mevcut = mevcut.replace(b"\r\n", b"\n")
        if mevcut != veri:
            fark.append(yol)
            if yaz:
                p.write_bytes(veri)
    return fark


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yaz", action="store_true")
    p.add_argument("--derleyici", type=Path, default=Path("build/kemgu"))
    a = p.parse_args()
    (KOK / "build").mkdir(exist_ok=True)
    try:
        if not a.yaz:
            harita_oku()
        beklenen = uret(KOK / a.derleyici)
        fark = uygula(KOK, beklenen, a.yaz)
        if fark and not a.yaz:
            raise ValueError("Bayat çıktı: " + ", ".join(map(str, fark)))
    except (ValueError, OSError, subprocess.CalledProcessError) as hata:
        print(hata, file=sys.stderr)
        if not a.yaz:
            print("make uretilenler_yenile", file=sys.stderr)
        return 1
    print(f"Üretilen {len(beklenen)} dosya güncel, {len(fark)} yenilendi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

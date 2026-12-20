"""Ölçümlü takımları karşılaştır ve kilit kuyruğunu zaman çizelgesine bağla."""
import argparse
import csv
from datetime import datetime
from pathlib import Path
import re
from statistics import median
import sys

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "test"))
from zaman_raporu import kayitlari_oku

OLAY = re.compile(r"(\d\d\.\d\d \d\d:\d\d:\d\d)\s+(aldı|bekliyor)\s+pid=(\d+)\s+(.+)")


def kilitler(yol, yil):
    # Günlük yıl içermiyor. Son olayın yılından geriye doğru ilerle.
    once = None
    alinan = {}
    for no, satir in reversed(list(enumerate(yol.read_text(encoding="utf-8").splitlines(), 1))):
        m = OLAY.fullmatch(satir)
        if not m:
            raise ValueError(f"{yol}:{no}: geçersiz kilit olayı")
        tarih, tur, pid, dizin = m.groups()
        if once == "01" and tarih[3:5] == "12":
            yil -= 1
        once = tarih[3:5]
        an = datetime.strptime(f"{yil} {tarih}", "%Y %d.%m %H:%M:%S").timestamp()
        anahtar = pid, Path(dizin)
        if tur == "aldı":
            alinan[anahtar] = an
        elif anahtar in alinan:
            bitis = alinan.pop(anahtar)
            if an > bitis:
                raise ValueError(f"{yol}:{no}: ters kilit aralığı")
            yield anahtar[1], an, bitis


def oku(yol):
    # Eski dört sütunlu ve sınıflandırılmış beş sütunlu biçimler.
    with yol.open(encoding="utf-8") as f:
        ilk = f.readline().rstrip().split("\t")
    if len(ilk) == 4:
        return kayitlari_oku(yol), {}
    if len(ilk) != 5:
        raise ValueError(f"{yol}: zaman.tsv bekleniyor")
    sys.path.insert(0, str(KOK / "tools/kosucu"))
    from rapor import oku as sinifli_oku
    return sinifli_oku(yol)


def farklar(taban, kosumlar):
    for ad, sure in taban.items():
        if not ad.startswith("calistir_") or sure <= 0:
            continue
        olculen = [k.sureler[ad] for k in kosumlar if ad in k.sureler and ad not in k.hatalar]
        if olculen:
            yield median(olculen) - sure, ad, sure, len(olculen)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zaman", type=Path, nargs="+", help="yük altındaki zaman.tsv dosyaları")
    p.add_argument("--taban", type=Path, help="karşılaştırılacak zaman.tsv (varsayılan yerel medyanlar)")
    p.add_argument("--gunluk", type=Path, default=Path.home() / ".kemgu_takim.gunluk")
    p.add_argument("--yil", type=int, default=datetime.now().year)
    p.add_argument("--dizin", type=Path, default=KOK)
    p.add_argument("--adet", type=int, default=20)
    a = p.parse_args()
    with (KOK / "test/kapi_butce.tsv").open(encoding="utf-8") as f:
        siniflar = {r["kapi"]: r["kategori"] for r in csv.DictReader(f, delimiter="\t")}
    if a.taban:
        temel, turler = oku(a.taban)
        siniflar.update(turler)
        taban = {k: v for k, v in temel.sureler.items() if k not in temel.hatalar}
    else:
        with (KOK / "tools/kosucu/sureler.tsv").open(encoding="utf-8") as f:
            taban = {r["kapi"]: float(r["yerel"]) for r in csv.DictReader(f, delimiter="\t")
                     if r["yerel"] != "-"}
    kilit = list(kilitler(a.gunluk, a.yil)) if a.gunluk.exists() else []
    kosumlar = []
    for yol in a.zaman:
        olcum, turler = oku(yol)
        siniflar.update(turler)
        kosumlar.append(olcum)
        # Kilit kaydı yalnız başlangıç ve beklemeyi gösterir. Başka bir
        # dizinin beklemesi o dizinde çalışan bir QEMU kanıtı sayılmaz.
        aday = [(son, son - bas) for d, bas, son in kilit if d == a.dizin.resolve()
                and 0 <= olcum.baslangic - son <= 300]
        bekleme = f"{max(aday)[1]:.0f} sn" if aday else "bilinmiyor"
        print(f"{yol}: duvar {olcum.duvar:.2f} sn, kilit bekleme {bekleme}, hata {len(olcum.hatalar)}")
    print("kapı\tsınıf\ttaban_sn\tmedyan_sn\tfark_sn\toran\tn")
    for fark, ad, sure, n in sorted(farklar(taban, kosumlar), reverse=True)[:a.adet]:
        print(f"{ad}\t{siniflar.get(ad, 'diger')}\t{sure:.3f}\t{sure+fark:.3f}\t"
              f"{fark:+.3f}\t{(sure+fark)/sure:.2f}\t{n}")


if __name__ == "__main__":
    main()

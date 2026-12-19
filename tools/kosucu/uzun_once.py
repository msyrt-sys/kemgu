#!/usr/bin/env python3
"""Yerel ölçümlü tam takımda test_tumu önkoşullarını "uzun kapı önce" sırasıyla basar.

GNU make komut satırı hedeflerini sırayla ele alır. Bu çıktı `make -k <sıra> test_tumu` biçiminde
verildiğinde uzun QEMU kapıları -j yuvalarını erken alır ve takımın sonunda tek başına koşmaz
(ölçüm: en uzun kapı 7 dk sürüp 15,7. dakikada başlıyordu, takım 22,8 dk). Sıralama kuralı bölünmüş
takımınkiyle AYNIDIR (`takim.hedefleri_sirala`); süreler yerel geçmişin medyanı, yoksa tohum tablosu.

Hedef kümesi DEĞİŞMEZ: yalnız test_tumu'nun kendi önkoşulları basılır (`--denetle` bunu ölçer).
Okuma başarısız olursa stderr'e tanı yazar ve hiçbir hedef basmaz; takım Makefile sırasıyla koşar.
Sıralama bir hız iyileştirmesidir, kapı değildir: hiçbir kapıyı atlatamaz.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kapi"))
sys.path.insert(0, str(Path(__file__).resolve().parent))


def sirali_hedefler(tarifler, gecmis_yolu):
    from sureler import gecmisi_oku, medyanlar
    from takim import hedefleri_sirala

    hedefler = tuple(dict.fromkeys(tarifler["test_tumu"].onkosullar))
    sureler = medyanlar(gecmisi_oku(gecmis_yolu), ["yerel"])[0]
    return hedefler, hedefleri_sirala(tarifler, hedefler, sureler)


def ana(argv):
    from make_tarifleri import tarifleri_oku
    from siniflar import KOK

    denetle = "--denetle" in argv
    yollar = [a for a in argv[1:] if a != "--denetle"]
    gecmis = Path(yollar[0]) if yollar else KOK / "build/kosucu/sure-gecmisi.json"
    try:
        hedefler, sirali = sirali_hedefler(tarifleri_oku(KOK), gecmis)
    except Exception as hata:  # noqa: BLE001 — sıralama takımı asla düşürmez
        print(f"uzun_once: sıralama yapılamadı, Makefile sırası kullanılacak ({hata!r})", file=sys.stderr)
        return 1 if denetle else 0
    if denetle:
        if sorted(hedefler) != sorted(sirali) or len(sirali) != len(set(sirali)):
            print("uzun_once: sıralı küme test_tumu önkoşullarından farklı", file=sys.stderr)
            return 1
        print(f"uzun_once: {len(sirali)} hedef, ilk beş: {' '.join(sirali[:5])}")
        return 0
    print(" ".join(sirali))
    return 0


if __name__ == "__main__":
    sys.exit(ana(sys.argv))

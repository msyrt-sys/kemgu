#!/usr/bin/env python3
"""Yerel ölçümlü tam takımda test_tumu önkoşullarını "uzun kapı önce" sırasıyla basar.

GNU make komut satırı hedeflerini sırayla ele alır. Bu çıktı `make -k <sıra> test_tumu` biçiminde
verildiğinde uzun QEMU kapıları -j yuvalarını erken alır ve takımın sonunda tek başına koşmaz
(ölçüm: en uzun kapı 7 dk sürüp 15,7. dakikada başlıyordu, takım 22,8 dk). Yerel medyan veya tohum
süresi CPU ve bellek payıyla ağırlıklandırılır. Tek başına koşacak ölçümler kuyruğun sonundadır.

Hedef kümesi DEĞİŞMEZ: yalnız test_tumu'nun kendi önkoşulları basılır (`--denetle` bunu ölçer).
Okuma başarısız olursa stderr'e tanı yazar ve hiçbir hedef basmaz; takım Makefile sırasıyla koşar.
Sıralama bir hız iyileştirmesidir, kapı değildir: hiçbir kapıyı atlatamaz.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kapi"))
sys.path.insert(0, str(Path(__file__).resolve().parent))


def sirali_hedefler(tarifler, gecmis_yolu, *, sure=None, yuva=None, yeni=True):
    from bellek import tablo_oku
    from kabul import (BELLEK_TAVANI, SESSIZ, TOPLAM, agirliklar, agirlikli_kapasite,
                       istek, oncelik_suresi)
    from make_tarifleri import onkosul_agaci
    from olcum import make_is_sayisi
    from sureler import gecmisi_oku, medyanlar
    from takim import hedefleri_sirala

    hedefler = tuple(dict.fromkeys(tarifler["test_tumu"].onkosullar))
    gecmis = gecmisi_oku(gecmis_yolu) if gecmis_yolu else {}
    sureler = medyanlar(gecmis, ["yerel"])[0]
    # Yeni döküm, eski tohumdan önce gelir. Ölçülmüş yerel medyanı koru.
    plan = agirliklar()
    for ad, (_, _, sn) in plan.items():
        if sn and not gecmis.get("yerel", {}).get(ad):
            sureler[ad] = sn
    if yeni:
        from sureler import takim_tohumu
        for ad, sn in takim_tohumu().items():
            if not gecmis.get("yerel", {}).get(ad):
                sureler[ad] = sn
    if sure is not None:
        sureler.update(sure)
    yuva = yuva or make_is_sayisi(os.environ.get("MAKEFLAGS", ""))
    bellek = tablo_oku()
    tavan = agirlikli_kapasite(BELLEK_TAVANI)
    def puan(ad, sn):
        kaynak = istek(ad, plan, bellek, yeni=yeni)
        agir = oncelik_suresi(sn, kaynak, yuva, tavan)
        # Tek paylı uzun bir tarifi çok işçili komşusunun ardına
        # itme. Tam paylı ölçümler ayrıca en sona ayrılır.
        return max(agir, sn * (1 + 2 * yuva / TOPLAM)) if yeni and kaynak[0] == 1 else agir

    sureler = {ad: puan(ad, sn) for ad, sn in sureler.items()}
    sira = hedefleri_sirala(tarifler, hedefler, sureler)
    # Tam pay bekleyen kabuk, başka işe verilebilecek make yuvasını
    # tutmasın. Hassas tarifi erken başlatacak üst hedefi de sona al.
    tek = {ad for ad, (pay, _, _) in plan.items() if pay == TOPLAM}

    def kuyruk(ad):
        alt = onkosul_agaci(tarifler, ad)
        if tek & alt:
            return 2
        return int(yeni and bool(SESSIZ & alt))

    return hedefler, tuple(sorted(sira, key=kuyruk))


def tarama_sirasi(tarifler, hedefler, yuva):
    """Hazır işlerin ilk taramada tüm kuyruğu doldurmasını sınırla."""
    gorulen = set()
    isler = []

    def ekle(ad):
        if ad in gorulen or ad not in tarifler:
            return
        gorulen.add(ad)
        for on in tarifler[ad].onkosullar:
            ekle(on)
        if ad.startswith("calistir_") and tarifler[ad].komut:
            isler.append(ad)

    for hedef in hedefler:
        ekle(hedef)
    # GNU Make 4.3 bir bağımlılığı tekrar taramadan önce hazır kardeşler
    # için iş yuvası bekleyebiliyor. Her grup yalnız bir önceki boş tarife
    # bağlı. Gerçek kapılar birbirini beklemez, -k hataları yalıtık kalır.
    satirlar = []
    onceki = ""
    for i in range(yuva, len(isler), yuva):
        ad = f"_kemgu_tarama_{i}"
        satirlar.extend([f".PHONY: {ad}", f"{ad}: {onceki}", "\t@true",
                         f"{' '.join(isler[i:i+yuva])}: | {ad}"])
        onceki = ad
    return "\n".join(satirlar) + "\n"


def taramalari_bol(komut, yuva, dizin):
    if yuva < 2 or "test_tumu" not in komut:
        return komut
    from make_tarifleri import tarifleri_oku
    from siniflar import KOK

    tarifler = tarifleri_oku(KOK)
    hedefler = [ad for ad in komut if ad.startswith("calistir_")]
    if set(hedefler) != set(tarifler["test_tumu"].onkosullar):
        return komut
    ek = dizin / "tarama.mk"
    ek.write_text(tarama_sirasi(tarifler, hedefler, yuva), encoding="utf-8")
    # Açılış ölçümü sessiz sona taşındığında 142 saniyelik kesinti
    # önkoşulunu da sürüklemesin. Aynı make grafında tek çağrı kalır.
    acilis = "calistir_bm_x86_acilis_suresi"
    if (acilis in hedefler and "kesinti93" in tarifler[acilis].onkosullar
            and "kesinti93" not in komut):
        indeks = komut.index(hedefler[min(yuva, len(hedefler) - 1)])
        komut = [*komut[:indeks], "kesinti93", *komut[indeks:]]
    return [komut[0], "-f", "Makefile", "-f", str(ek), *komut[1:]]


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

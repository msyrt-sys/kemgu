"""Parlaklık, zaman aşımı ve ekranın girişle dönmesini QMP piksellerinden ölç."""

import gorunum139
import argparse
from pathlib import Path
import time

from bekle import bekle, gozle
from dalga12_fat import Fat
from dalga12_kahin import boot, screendump
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_masaustu import ACILIS, KOMUT, ayar_dosyasi, ayarlar_ac, baslat, kapat
from surec_imaj import kurulu_imaj


def renk(rgb, yuzde):
    return sum((((rgb >> k) & 255) * yuzde // 100) << k for k in (0, 8, 16))


def deney(w, elf):
    nvme, veri = kurulu_imaj(w)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    veri_yukle(w, veri, {"ayarlar": {"sistem.cfg": b"ekran=1280x800\n"},
                         "": {"masaustu.elf": elf.read_bytes()}})
    aygit = {**ACILIS, "ag_aygitlari": ("-nic", "none")}
    with boot(w, nvme, nvme, sata, **aygit, gop_coz=(1280, 800)) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        ayarlar_ac(c)

        def goruntu():
            gen, yuk, pikseller = screendump(q.f, w / "bos-ekran.ppm", q.response)
            assert (gen, yuk) == (1280, 800)
            return pikseller

        def satir(no, metin, yuzde=100, olcek=1):
            r = gorunum139
            secili = olcek == 2 and no == 10
            ilk = r.ayar_ilk(2, 10, olcek)
            on, arka = (r.BEYAZ, r.SECIM) if secili else (r.ON, r.IC)
            ad = "Parlaklık" if no == 9 else "Boşta ekran"
            for deger, yazi in enumerate((ad, metin)):
                sonuc = uygulama_hucre(c, *r.ayar(2, no, olcek, deger, ilk=ilk), yazi, olcek=olcek,
                                       on=renk(on, yuzde), arka=renk(arka, yuzde))
            return sonuc

        satir(9, "%100  F5")
        satir(10, "300 sn  F6")

        def acik():
            assert any(goruntu()), "Varsayılan süre dolmadan ekran karardı"

        gozle("Varsayılan süreyle canlı GOP", 6, acik, surec=p, aralik=.5)
        tus_vur(c, "f5")
        satir(9, "%75  F5", 75)
        for sure in (60, 15, 5):
            tus_vur(c, "f6")
            satir(10, f"{sure} sn  F6", 75)
        ilk = time.monotonic()
        bekle("GOP bütünüyle siyah", goruntu, lambda px: not any(px), sure=10, surec=p, aralik=.15)
        assert 3.5 <= time.monotonic() - ilk <= 10
        tus_vur(c, "shift")
        _, ornek = satir(9, "%75  F5", 75)
        (w / "ornek.ppm").write_bytes(ornek.read_bytes())
        satir(10, "5 sn  F6", 75)
        kapat(c, konum)
        konum = len(c.output())
        c.input(KOMUT)
        # Kurulu sistem Ayarlar penceresiyle birlikte ekran kaydını geri yükler.
        satir(9, "%75  F5", 75)
        satir(10, "5 sn  F6", 75)
        tus_vur(c, "f2")
        # 2× ölçekte bu iki ayar sayfanın altında kalır.
        for _ in range(10):
            tus_vur(c, "tab")
        satir(9, "%75  F5", 75, olcek=2)
        satir(10, "5 sn  F6", 75, olcek=2)
        kapat(c, konum)
        c.shutdown()
    assert ayar_dosyasi(Fat(veri.read()), 'ekran') == bytes([75, 1])
    print("DALGA44 GOP: %75 piksel çarpanı, 5 sn tam siyah, girişle dönüş ve kalıcı ayar")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("elf", type=Path)
    a = ap.parse_args()
    deney(a.kok.resolve(), a.elf.resolve())

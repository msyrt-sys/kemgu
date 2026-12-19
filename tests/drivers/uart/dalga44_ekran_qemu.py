"""Parlaklık, zaman aşımı ve ekranın girişle dönmesini QMP piksellerinden ölç."""

import argparse
from pathlib import Path
import time

from bekle import bekle, gozle
from dalga12_kahin import boot, screendump
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, veri_yukle
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_masaustu import ACILIS, KOMUT, ayarlar_ac, baslat, kapat
from surec_imaj import usb_hazirla


def renk(rgb, yuzde):
    return sum((((rgb >> k) & 255) * yuzde // 100) << k for k in (0, 8, 16))


def deney(w, elf):
    usb, _ = usb_hazirla(w, {})
    nvme = imaj(w, "hedef.img", HEDEF_SEKTOR)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    with boot(w, usb, nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b"KUR TAMAM\n" in komut(c, "kur nvme0 --evet")
    *_, veri = bolumler(nvme.disk)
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
            return uygulama_hucre(c, 88, 100 + no * 16 * olcek, metin, olcek=olcek,
                                  on=renk(0xe6eef5, yuzde), arka=renk(0x17283b, yuzde))

        satir(11, "Parlaklık %100 F5")
        satir(12, "Boşta ekran (sn): 300 F6")

        def acik():
            assert any(goruntu()), "Varsayılan süre dolmadan ekran karardı"

        gozle("Varsayılan süreyle canlı GOP", 6, acik, surec=p, aralik=.5)
        tus_vur(c, "f5")
        satir(11, "Parlaklık %75 F5", 75)
        for sure in (60, 15, 5):
            tus_vur(c, "f6")
            satir(12, f"Boşta ekran (sn): {sure} F6", 75)
        ilk = time.monotonic()
        bekle("GOP bütünüyle siyah", goruntu, lambda px: not any(px), sure=10, surec=p, aralik=.15)
        assert 3.5 <= time.monotonic() - ilk <= 10
        tus_vur(c, "shift")
        _, ornek = satir(11, "Parlaklık %75 F5", 75)
        (w / "ornek.ppm").write_bytes(ornek.read_bytes())
        satir(12, "Boşta ekran (sn): 5 F6", 75)
        kapat(c, konum)
        konum = len(c.output())
        c.input(KOMUT)
        # Oturum geri yüklenirken Ayarlar açık ve terminalin önündedir.
        satir(11, "Parlaklık %100 F5")
        satir(12, "Boşta ekran (sn): 300 F6")
        tus_vur(c, "f2")
        satir(11, "Parlaklık %100 F5", olcek=2)
        satir(12, "Boşta ekran (sn): 300 F6", olcek=2)
        kapat(c, konum)
    print("DALGA44 GOP: %75 piksel çarpanı, 5 sn tam siyah, girişle dönüş ve oturum sıfırlama")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("elf", type=Path)
    a = ap.parse_args()
    deney(a.kok.resolve(), a.elf.resolve())

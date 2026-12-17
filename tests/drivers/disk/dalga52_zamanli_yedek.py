"""RTC takvimi, hedef USB'nin yeniden takılması ve masaüstü bildirimi."""

import argparse
from datetime import timedelta
from pathlib import Path
from struct import pack, unpack_from

from bekle import gozle
from calisma_dizini import calisma_dizini
from dalga12_kahin import boot, RTC, wait_for
from dalga12_imaj import DATA, gpt
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, imaj, veri_yukle
from dalga41_yedek_qemu import fat_oku, kur, KAPALI_AG
from dalga42_masaustu_kahin import uygulama_hucre
from dalga43_surec import CEKIRDEK, cekirdek_derle
from dalga52_yedek_qemu import basar, zip_ac
from surec_elf import derle
from surec_imaj import dosyali_fat, usb_hazirla

YOL = "/diskler/usb0p1"
SONUC = b"ZAMANLI YEDEK TAMAM"
ILK = RTC.replace(minute=43, second=0)
ILK_YAZI = ILK.isoformat(sep=" ")
DOSYA = b"zamanli dosya"
CIKTI = "Zamanlanmış yedek tamamlandı"


def usb(w, ad, seri):
    fat = w / f"{ad}.fat"
    dosyali_fat(fat, {})
    with fat.open("r+b") as f:
        for sektor in (0, 6):
            f.seek(512 * sektor + 67)
            f.write(pack("<I", seri))
    sonuc, = gpt(w / f"{ad}.img", [(fat, 0, DATA)])
    return sonuc


def kos(w, derleyici, kaynak, kip, ornek):
    cekirdek_derle(w, derleyici, kaynak)
    masaustu = w / "masaustu.elf"
    derle(derleyici, Path("test/kullanici/masaustu.kem"), masaustu)
    kurulum, _ = usb_hazirla(w, {})
    nvme = imaj(w, "hedef.img", HEDEF_SEKTOR)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    veri = kur(w, kurulum, nvme, sata)
    veri_yukle(w, veri, {
        "ayarlar": {"sistem.cfg": b"ekran=1280x800\n"},
        "sistem": {"masaustu.elf": masaustu.read_bytes()},
        "belge": {"belge.txt": DOSYA},
    })
    hedef = usb(w, "hedef-usb", 0x52010501)
    diger = usb(w, "diger-usb", 0x52010502)
    with boot(w, nvme, hedef, sata, acilis="nvme", **KAPALI_AG) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        basar(c, f"yedek_zamanla {kip} {YOL} {ILK_YAZI}", b"YEDEK TAKVIM ")
        c.expected = c.output()
        c.shutdown()
    ilk_kayit = fat_oku(veri, ("ayarlar", "yedek.cfg"))
    surum, aralik, ilk, seri = unpack_from("<BQQQ", ilk_kayit)
    assert surum == 1
    assert aralik == {"gunluk": 86400, "haftalik": 604800}[kip]
    assert seri == 0x52010501 and ilk_kayit[25:].decode() == "/"
    # Sekiz gün kapalı kalınca günlük ve haftalık kip farklı döneme düşer.
    gecen = timedelta(days=8, seconds=5)
    son_donem = ilk + (int(gecen.total_seconds()) // aralik) * aralik
    ad = f"yedek-{son_donem}.zip"

    with boot(w, nvme, diger, sata, acilis="nvme", rtc_baslangic=ILK + gecen, **KAPALI_AG) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        c.input("baslat /ev/sistem/masaustu.elf oturum")
        uygulama_hucre(c, 72, 92, "> ")
        def beklemede():
            assert SONUC not in ser.read_bytes(), "Başka USB takılıyken zamanlı yedek alındı"
        gozle("Yanlış USB ile bekleyen yedek", 2, beklemede, surec=p, aralik=.1)
        kayip = c.sayi("ks_masa_usb_kayip")
        q.call("device_del", {"id": "bellek"})
        wait_for(p, lambda: c.sayi("ks_masa_usb_kayip") != kayip, seconds=12)
        q.call("blockdev-add", {"node-name": "yedek-disk", "driver": "raw",
                                "file": {"driver": "file", "filename": str(hedef.disk)}})
        q.call("device_add", {"driver": "usb-storage", "id": "yedek-usb", "bus": "x.0", "port": "2", "drive": "yedek-disk"})
        wait_for(p, lambda: SONUC in ser.read_bytes(), seconds=20)
        _, dump = uygulama_hucre(c, 1032, 744, CIKTI, arka=0x223249)
        if ornek:
            from PIL import Image

            with Image.open(dump) as goruntu:
                goruntu.save(ornek)
        q.call("quit")
        assert p.wait(timeout=5) == 0
    with zip_ac(hedef, ad) as z:
        assert z.testzip() is None
        assert z.read("ev/BELGE/belge.txt") == DOSYA
    assert fat_oku(veri, ("ayarlar", "yedek.cfg")) == ilk_kayit
    print(f"DALGA52 TAKVIM OK {derleyici} {kip}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("derleyici")
    p.add_argument("kip", choices=("gunluk", "haftalik"))
    p.add_argument("--kaynak", type=Path, default=CEKIRDEK)
    p.add_argument("--ornek", type=Path)
    args = p.parse_args()
    with calisma_dizini(prefix="d52z-") as tmp:
        kos(Path(tmp), args.derleyici, args.kaynak, args.kip, args.ornek)

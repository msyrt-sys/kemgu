"""QMP ile eklenen USB diski için bağlama, Dosyalar ve güvenli çıkarma kâhini."""

import gorunum139
import argparse
from pathlib import Path
import socket
import struct

from dalga12_fat import Fat
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga42_masaustu_kahin import bildirim_goster, seri_komut, uygulama_hucre, tus_vur
from dalga43_masaustu import piksel_kontrol, tikla
from dalga53_ilk_acilis import sihirbazi_gec
from surec_imaj import dosyali_fat, kurulu_imaj, usb_hazirla
from usb_hub_kahin import kaldir


def temiz(parti):
    b = parti.read()
    boy, = struct.unpack_from("<H", b, 11)
    yedek, = struct.unpack_from("<H", b, 50)
    assert boy == 512 and 0 < yedek < 32
    ana, ikinci = b[65] & 1, b[boy * yedek + 65] & 1
    assert ana == ikinci, "FAT32 ana ve yedek BPB durumları farklı"
    return ana == 0


def deney(w, elf, sayac):
    nvme, veri = kurulu_imaj(w, masaustu=elf.read_bytes())
    sata = imaj(w, "kucuk.img", 32 * 2048)
    yok = ("-nic", "none")
    usb, _ = usb_hazirla(w, {}, masaustu=elf.read_bytes())
    veri_yukle(w, veri, {"ayarlar": {"sistem.cfg": b"ekran=1280x800\n", "ses": bytes([1, 0, 2])}})
    ses = ("-audiodev", "none,id=ses", "-device", "AC97,audiodev=ses")
    fat = w / "cikar.fat"
    dosyali_fat(fat, {"": {"tasma.txt": b"dalga44"}})
    parti, = gpt(w / "cikar.img", [(fat, 0, DATA)])
    with boot(w, nvme, usb, sata, acilis="nvme", klavye="ps2", ag_aygitlari=yok,
              seri_baglanti=True, gop_coz=(1280, 800), qemu_ek=ses) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        sihirbazi_gec(c)
        uygulama_hucre(c, *gorunum139.hucre(), "> ")
        ses_pikselleri = [(1190 + i * 2, 791, gorunum139.GOSTERGE) for i in range(5)]
        piksel_kontrol(c, ses_pikselleri)
        assert c.sayi("ks_masa_usb_kayip") == sayac
        tus_vur(c, "f1", "alt")
        tus_vur(c, "down")
        tus_vur(c, "ret")
        uygulama_hucre(c, *gorunum139.baslik(2), "Dosyalar", arka=gorunum139.ODAK)
        # Yeni Dosyalar penceresi disk listesini kaydırmadan gösteriyor.
        tikla(c, *gorunum139.baslik(2))
        q.call("blockdev-add", {"node-name": "masa-usb", "driver": "raw",
                               "file": {"driver": "file", "filename": str(parti.disk)}})
        q.call("device_add", {"driver": "usb-storage", "id": "masa-depo",
                             "drive": "masa-usb", "bus": "x.0", "port": "4"})
        bildirim_goster(c, "USB takıldı")
        satir, _ = uygulama_hucre(c, *gorunum139.hucre(2, satir=2), "usb1p1", arka=gorunum139.ALT, satirlar=12)
        tikla(c, gorunum139.hucre(2)[0]+8, satir + 8)
        uygulama_hucre(c, *gorunum139.dosya(satir=0), "/diskler/usb1p1", arka=gorunum139.ALT)
        with socket.socket(socket.AF_UNIX) as moni:
            moni.connect(str(w / "dalga12-uart.sock"))
            seri_komut(c, moni, "bagla --yazilabilir usb1p1", b"KABUK_HAZIR")
            seri_komut(c, moni, "yaz /diskler/usb1p1/iz.txt dalga44", b"KABUK_HAZIR")
            assert not temiz(parti)
            tus_vur(c, "f3")
            _, ekran = uygulama_hucre(c, *gorunum139.durum(), "Güvenle çıkarıldı", arka=gorunum139.ALT)
            (w / "ornek.ppm").write_bytes(ekran.read_bytes())
            assert temiz(parti)
            seri_komut(c, moni, "cat /diskler/usb1p1/iz.txt", b"usb bellek cikarildi")
            assert c.sayi("ks_masa_usb_kayip") == sayac + 1
            kaldir(c, "masa-depo")
        # Sekizinci çıkarma önceki bit alanında ses düzeyinin en düşük bitine taşardı.
        piksel_kontrol(c, ses_pikselleri)
        q.call("quit")
        assert p.wait(timeout=5) == 0
    assert Fat(parti.read()).get("/iz.txt") == b"dalga44"
    assert temiz(parti)
    print(f"DALGA44 USB: sıcak takma, temiz FAT, geçersiz eski bağ ve sayaç {sayac}→{sayac + 1}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("elf", type=Path)
    ap.add_argument("--sayac", type=int, choices=(0, 7), default=0)
    a = ap.parse_args()
    deney(a.kok.resolve(), a.elf.resolve(), a.sayac)

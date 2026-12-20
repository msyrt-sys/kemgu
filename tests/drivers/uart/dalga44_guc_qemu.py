"""Sabit ACPI güç düğmesini QMP, FAT ve yeniden açılan masaüstüyle denetle."""

import argparse
from pathlib import Path
import struct

from bekle import bekle
from dalga12_fat import Fat
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, veri_yukle
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_masaustu import ACILIS, KOMUT, ayar_dosyasi, baslat, boot, kapat, surukle
from surec_imaj import usb_hazirla


def deney(w, elf, ornek):
    usb, _ = usb_hazirla(w, {})
    nvme = imaj(w, "hedef.img", HEDEF_SEKTOR)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    with boot(w, usb, nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b"KUR TAMAM\n" in komut(c, "kur nvme0 --evet")
    *_, veri = bolumler(nvme.disk)
    veri_yukle(w, veri, {"ayarlar": {"sistem.cfg": b"ekran=1280x800\n"},
                         "": {"masaustu.elf": elf.read_bytes()}, "ikinci": {}})
    aygit = {**ACILIS, "ag_aygitlari": ("-nic", "none")}
    with boot(w, nvme, nvme, sata, **aygit, kapaninca_dur=True) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b"ACPI_GUC_SCI 9 " in ser.read_bytes()
        baslat(c)
        c.input("cd /ev/ikinci")
        c.input("pwd")
        uygulama_hucre(c, 72, 124, "/ev/ikinci", satirlar=2)
        tus_vur(c, "f1", "alt")
        tus_vur(c, "down")
        tus_vur(c, "ret")
        uygulama_hucre(c, 88, 76, "Dosyalar", arka=0x326FB2)
        surukle(c, 112, 82, 370, 260)
        uygulama_hucre(c, 346, 254, "Dosyalar", arka=0x326FB2)

        ilk = len(q.olaylar)
        q.call("system_powerdown")
        _, ekran = uygulama_hucre(c, 1032, 744, "Kapatılsın mı? E/H", arka=0x223249)
        ornek.write_bytes(ekran.read_bytes())
        assert q.call("query-status")["status"] == "running"
        q.call("send-key", {"keys": [{"type": "qcode", "data": "e"}]})
        bekle("QMP S5 shutdown", lambda: q.call("query-status")["status"],
              lambda s: s == "shutdown", sure=15, surec=p)
        sayac = c.sayi("guc_sci_sayac")
        assert sayac and int.from_bytes(c.mem(sayac, 8), "little") == 1
        assert any(o["event"] == "POWERDOWN" for o in q.olaylar[ilk:])
        assert any(o["event"] == "SHUTDOWN" and o["data"]["guest"] for o in q.olaylar[ilk:])
        assert "Sistem kapatılıyor.".encode() in ser.read_bytes()
    fat = Fat(veri.read())
    assert struct.unpack_from("<I", fat.fat, 4)[0] & (1 << 27), "FAT temiz kapanış bayrağı"
    kayit = ayar_dosyasi(fat, "masa.dat")
    assert b"/ev/ikinci\x00" in kayit
    assert struct.unpack_from("<7Q", kayit, 24 + 1080)[:3] == (2, 338, 250)

    with boot(w, nvme, nvme, sata, **aygit) as (q,p,ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = len(c.output())
        c.input(KOMUT)
        uygulama_hucre(c, 346, 254, "Dosyalar", arka=0x326FB2)
        kapat(c,konum)
        c.shutdown()
    print("DALGA44 SCI: QMP güç düğmesi, onay pikselleri, temiz FAT ve geri gelen oturum")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("elf", type=Path)
    ap.add_argument("ornek", type=Path)
    a = ap.parse_args()
    deney(a.kok.resolve(), a.elf.resolve(), a.ornek.resolve())

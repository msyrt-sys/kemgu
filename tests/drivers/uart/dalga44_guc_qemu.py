"""Sabit ACPI güç düğmesini QMP, FAT ve yeniden açılan masaüstüyle denetle."""

import gorunum139
import argparse
from pathlib import Path
import struct

from bekle import bekle
from dalga12_fat import Fat
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_masaustu import ACILIS, KOMUT, ayar_dosyasi, baslat, boot, kapat, surukle
from surec_imaj import kurulu_imaj


def deney(w, elf, ornek):
    nvme, veri = kurulu_imaj(w)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    veri_yukle(w, veri, {"ayarlar": {"sistem.cfg": b"ekran=1280x800\n"},
                         "": {"masaustu.elf": elf.read_bytes()}, "ikinci": {}})
    aygit = {**ACILIS, "ag_aygitlari": ("-nic", "none")}
    with boot(w, nvme, nvme, sata, **aygit, kapaninca_dur=True) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b"ACPI_GUC_SCI 9 " in ser.read_bytes()
        baslat(c)
        c.input("cd /ev/ikinci")
        c.input("pwd")
        uygulama_hucre(c, *gorunum139.hucre(satir=2), "/ev/ikinci", satirlar=2)
        tus_vur(c, "f1", "alt")
        tus_vur(c, "down")
        tus_vur(c, "ret")
        uygulama_hucre(c, *gorunum139.baslik(2), "Dosyalar", arka=gorunum139.ODAK)
        x, y = gorunum139.baslik(2)
        dx, dy = 258, 178
        surukle(c, x+24, y+6, x+24+dx, y+6+dy)
        # Alt kenar görev çubuğunda durur.
        dy = min(dy, 776-gorunum139.pencere(1280, 800, 2)[4]-(y-8))
        uygulama_hucre(c, x+dx, y+dy, "Dosyalar", arka=gorunum139.ODAK)

        ilk = len(q.olaylar)
        q.call("system_powerdown")
        _, ekran = uygulama_hucre(c, 1032, 744, "Kapatılsın mı? E/H", arka=gorunum139.ALT)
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
    assert struct.unpack_from("<7Q", kayit, 24 + 1080)[:3] == (2, x-8+dx, y-8+dy)

    with boot(w, nvme, nvme, sata, **aygit) as (q,p,ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = len(c.output())
        c.input(KOMUT)
        uygulama_hucre(c, x+dx, y+dy, "Dosyalar", arka=gorunum139.ODAK)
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

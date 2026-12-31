"""QMP SUSPEND/WAKEUP, yeniden kurulan PCI aygıtları ve masaüstü pikselleri."""

import gorunum139
import argparse
from pathlib import Path

from bekle import bekle
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu, imaj, veri_yukle
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga43_masaustu import surukle, tikla
from dalga53_ilk_acilis import sihirbazi_gec
from surec_imaj import imajlar, kurulu_imaj, usb_hazirla


def deney(w, elf, negatif):
    ag = ("-netdev", "user,id=ag,restrict=on", "-device", "e1000e,id=nic44,netdev=ag")
    ek = ("-global", f"ICH9-LPC.disable_s3={int(negatif)}")
    opts = dict(klavye="ps2", gop_coz=(1280, 800), ag_aygitlari=ag, qemu_ek=ek)
    if negatif:
        usb, nvme, sata = imajlar(w, {}, masaustu=elf.read_bytes())
        kaynak = usb[0]
    else:
        nvme, veri = kurulu_imaj(w, masaustu=elf.read_bytes())
        sata = imaj(w, "kucuk.img", 32 * 2048)
        usb, _ = usb_hazirla(w, {}, masaustu=elf.read_bytes())
        veri_yukle(w, veri, {"ayarlar": {"sistem.cfg": b"ekran=1280x800\n"}, "ikinci": {}})
        kaynak, nvme = nvme, usb
        opts["acilis"] = "nvme"
    with boot(w, kaynak, nvme, sata, **opts, yeniden_ac=True, kapaninca_dur=True) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        if not negatif:
            sihirbazi_gec(c)
        uygulama_hucre(c, *gorunum139.hucre(), "> ")
        if negatif:
            assert b"ACPI_S3 " not in ser.read_bytes()
            assert not c.sayi("guc_s3_vektor")
            tikla(c, 1180, 788)
            uygulama_hucre(c, *gorunum139.menu_satiri(1, 3, guc=True), "Yeniden başlat", on=gorunum139.BEYAZ, arka=gorunum139.BOLME)
            print("DALGA44 S3 yok: güç menüsü yeniden başlatmayı gösteriyor")
            return
        assert b"ACPI_S3 " in ser.read_bytes()
        bekle("Uyku öncesi DHCP", lambda: c.mem(c.sayi("ag_l5"), 4),
              lambda v: int.from_bytes(v, "little") == 3, sure=20, surec=p)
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
        tikla(c, 1180, 788)
        _, goruntu = uygulama_hucre(c, *gorunum139.menu_satiri(2, 4, guc=True), "Uyut", on=gorunum139.BEYAZ, arka=gorunum139.BOLME)
        (w / "ornek.ppm").write_bytes(goruntu.read_bytes())
        ilk = len(q.olaylar)
        seri_ilk = ser.stat().st_size
        pad = c.sayi("guc_s3_facs")
        vektor = c.sayi("guc_s3_vektor")
        assert 0 < vektor < 1048576
        tus_vur(c, "down")
        tus_vur(c, "down")
        q.call("send-key", {"keys": [{"type": "qcode", "data": "ret"}], "hold-time": 12})
        bekle("QMP ACPI S3", lambda: q.call("query-status")["status"],
              lambda s: s == "suspended", sure=15, surec=p)
        assert int.from_bytes(c.mem(pad + 12, 4), "little") == vektor
        assert b"GUC ACPI S3\n" in ser.read_bytes()[seri_ilk:]
        q.call("system_wakeup")
        bekle("Uyanıştan sonra kabuk", lambda: ser.read_bytes().count(b"KEMGU-OS UEFI\n"),
              lambda n: n == 2 and ser.read_bytes().endswith(b"KABUK_HAZIR\n"), sure=50, surec=p)
        olaylar = [o["event"] for o in q.olaylar[ilk:] if o["event"] in ("SUSPEND", "WAKEUP")]
        assert olaylar == ["SUSPEND", "WAKEUP"], q.olaylar[ilk:]
        sihirbazi_gec(c)
        uygulama_hucre(c, x+dx, y+dy, "Dosyalar", arka=gorunum139.ODAK)
        bekle("Uyanıştan sonra DHCP", lambda: c.mem(c.sayi("ag_l5"), 4),
              lambda v: int.from_bytes(v, "little") == 3, sure=20, surec=p)
        assert c.sayi("kh_bdf") != 0
        assert c.sayi("ag_bar") != 0
        tikla(c, 100, 110)
        c.input("cd /diskler/usb0p2/notlar")
        c.input("pwd")
        uygulama_hucre(c, *gorunum139.hucre(), "/diskler/usb0p2/notlar", satirlar=10)
    print("DALGA44 S3: SUSPEND/WAKEUP, FACS vektörü, GOP pencereleri, DHCP ve xHCI")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("elf", type=Path)
    ap.add_argument("--negatif", action="store_true")
    a = ap.parse_args()
    deney(a.kok.resolve(), a.elf.resolve(), a.negatif)

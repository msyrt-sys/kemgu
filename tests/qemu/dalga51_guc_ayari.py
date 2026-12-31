"""Masaüstü güç düğmesi tercihini QMP, GOP ve FAT üzerinden doğrula."""

import gorunum139
from pathlib import Path
import socket
import sys

from PIL import Image

from acilis_kaydi import icerik
from bekle import bekle
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot, fsck, screendump
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import seri_komut, tus_vur, uygulama_hucre
from dalga43_masaustu import ayarlar_ac, tikla
from dalga53_ilk_acilis import sihirbazi_gec
from surec_imaj import imajlar, kurulu_esp
from uefi_imaj import hazirla_uefi


def dene(kok):
    w = kok / "guc-ayari"
    w.mkdir()
    (w / "k.elf").symlink_to(kok / "k.elf")
    (w / "esp").symlink_to(kok / "esp", target_is_directory=True)
    usb, nvme, sata = imajlar(w, {}, ek_dizinler={"ayarlar": {"sistem.cfg": b"ekran=1280x800\n"}})
    ilk = w / "esp-tani.img"
    hazirla_uefi(ilk, w / "esp/EFI/BOOT/BOOTX64.EFI", w / "k.elf", tani=True,
                 masaustu=(kok / "masaustu.elf").read_bytes())
    esp, veri = gpt(w / "guc-ayari.img", [(ilk, 2048, ESP), (usb[1].disk, usb[1].start, DATA)])
    kurulu_esp(esp)
    sec = dict(acilis="usb", klavye="ps2", gop_coz=(1280, 800), ag_aygitlari=("-nic", "none"),
               kapaninca_dur=True)
    s3_yok = ("-global", "ICH9-LPC.disable_s3=1")
    def ayar():
        return icerik(Fat(veri.read()), "ayarlar/sistem.cfg")

    def ac(q, p, seri):
        c = acilis_konsolu(w, q, p, seri)
        sihirbazi_gec(c)
        uygulama_hucre(c, *gorunum139.hucre(), "> ")
        return c

    def satir(c, etiket, secili=True):
        renk = dict(on=gorunum139.BEYAZ, arka=gorunum139.SECIM) if secili else {}
        uygulama_hucre(c, *gorunum139.ayar(2, 15), "Güç düğmesi", **renk)
        uygulama_hucre(c, *gorunum139.ayar(2, 15, deger=True), etiket, **renk)

    with boot(w, esp, nvme, sata, **sec, qemu_ek=s3_yok, seri_baglanti=True) as (q, p, seri):
        c = ac(q, p, seri)
        assert b"ACPI_S3 " not in seri.read_bytes()
        q.call("system_powerdown")
        uygulama_hucre(c, 1032, 744, "Kapatılsın mı? E/H", arka=gorunum139.ALT)
        tus_vur(c, "esc")
        bekle("Güç onayı iptal edildi", lambda: c.mem(c.symbols["ks_guc_onay"], 1),
              lambda b: b == b"\0", sure=10, surec=p)
        assert q.call("query-status")["status"] == "running"
        once = ayar()
        with socket.socket(socket.AF_UNIX) as soket:
            soket.connect(str(w / "dalga12-uart.sock"))
            seri_komut(c, soket, "ayarlar yaz guc_dugmesi=bekle", b"guc_dugmesi sor, kapat veya uyku olmali")
        assert ayar() == once
        ayarlar_ac(c)
        satir(c, "Sor", secili=False)
        tus_vur(c, "up")
        tus_vur(c, "ret")
        satir(c, "Kapat")
        tikla(c, *gorunum139.ayar(2, 15))
        satir(c, "Uyku")
        assert b"guc_dugmesi=uyku\n" in ayar()
        q.call("system_powerdown")
        ppm = w / "guc.ppm"
        bekle("S3 yokken GOP karardı", lambda: not any(screendump(q.f, ppm, q.response)[2]),
              sure=12, surec=p)
        assert q.call("query-status")["status"] == "running"
        tus_vur(c, "shift")
        satir(c, "Uyku")
        screendump(q.f, ppm, q.response)
        with Image.open(ppm) as resim:
            resim.save(w / "guc-ayari.png")
        q.call("quit")
        assert p.wait(timeout=5) == 0

    with boot(w, esp, nvme, sata, **sec, qemu_ek=s3_yok) as (q, p, seri):
        c = ac(q, p, seri)
        ayarlar_ac(c)
        satir(c, "Uyku", secili=False)
        tikla(c, *gorunum139.ayar(2, 15))
        satir(c, "Sor")
        assert b"guc_dugmesi=" not in ayar()
        tikla(c, *gorunum139.ayar(2, 15))
        satir(c, "Kapat")
        assert b"guc_dugmesi=kapat\n" in ayar()
        tus_vur(c, "f4", "alt")
        q.call("system_powerdown")
        bekle("Kapat tercihi ile güç kesildi", lambda: q.call("query-status")["status"],
              lambda s: s == "shutdown", sure=12, surec=p)
        assert b"Sistem kapat" in seri.read_bytes()
        q.call("quit")
        assert p.wait(timeout=5) == 0
    assert b"KAPANIS TEMIZ\n" in icerik(Fat(esp.read()), "efi/kemgu/gunluk.txt")

    with boot(w, esp, nvme, sata, **sec, qemu_ek=("-global", "ICH9-LPC.disable_s3=0"),
              yeniden_ac=True) as (q, p, seri):
        c = ac(q, p, seri)
        assert b"ACPI_S3 " in seri.read_bytes()
        ayarlar_ac(c)
        satir(c, "Kapat", secili=False)
        tikla(c, *gorunum139.ayar(2, 15))
        satir(c, "Uyku")
        q.call("system_powerdown")
        bekle("Uyku tercihi ile ACPI S3", lambda: q.call("query-status")["status"],
              lambda s: s == "suspended", sure=15, surec=p)
        assert b"GUC ACPI S3\n" in seri.read_bytes()
        q.call("system_wakeup")
        bekle("S3 uyanışından sonra masaüstü", lambda: seri.read_bytes().count(b"KEMGU-OS UEFI\n"),
              lambda n: n == 2, sure=50, surec=p)
        sihirbazi_gec(c)
        satir(c, "Uyku", secili=False)
        assert [o["event"] for o in q.olaylar if o["event"] in ("SUSPEND", "WAKEUP")] == ["SUSPEND", "WAKEUP"]
    fsck(w, esp, "guc-ayari-esp")
    fsck(w, veri, "guc-ayari-veri")
    print("DALGA51 GÜÇ AYARI sor/iptal, uygunsuz değer, S3, karartma/uyanış, temiz kapanış ve kalıcılık OK", flush=True)


if __name__ == "__main__":
    dene(Path(sys.argv[1]).resolve())

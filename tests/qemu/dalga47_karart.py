"""Boşta kalınca kararan masaüstü, klavye ve fare ile geri gelir."""
import gorunum139
from pathlib import Path
import shutil
import sys

from bekle import bekle
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot, screendump
from dalga33_pencere_kahin import git
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import uygulama_hucre
from dalga43_masaustu import ayarlar_ac
from surec_elf import derle
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi


def kos(kok, derleyici):
    w = kok / "karart"
    w.mkdir(exist_ok=True)
    for ad in ("esp", "k.elf"):
        (w / ad).unlink(missing_ok=True)
        (w / ad).symlink_to(kok / ad, target_is_directory=ad == "esp")
    elf = w / "masaustu.elf"
    derle(derleyici, Path("test/kullanici/masaustu.kem"), elf)
    usb, nvme, sata = imajlar(w, {})
    ilk = w / "ilk.img"
    hazirla_uefi(ilk, w / "esp/EFI/BOOT/BOOTX64.EFI", w / "k.elf", masaustu=elf.read_bytes())
    esp, _ = gpt(w / "karart.img", [(ilk, 2048, ESP), (usb[1].disk, usb[1].start, DATA)])
    with boot(w, esp, nvme, sata, klavye="ps2", fare="usb", gop_coz=(1280, 800),
              ag_aygitlari=("-nic", "none")) as (q, p, seri):
        c = acilis_konsolu(w, q, p, seri)
        uygulama_hucre(c, *gorunum139.hucre(), "> ")
        ayarlar_ac(c)
        uygulama_hucre(c, *gorunum139.baslik(2), "Ayarlar", arka=gorunum139.ODAK)
        for _ in range(3):
            c.vurus("f6")

        def karardi():
            gen, yuk, piksel = screendump(q.f, w / "karanlik.ppm", q.response)
            return (gen, yuk) == (1280, 800) and piksel == bytes(3 * gen * yuk)

        for uyandir in (lambda: c.vurus("spc"), lambda: git(c, 600, 300)):
            bekle("Tüm GOP yüzeyi karardı", karardi, sure=15, aralik=.25, surec=p)
            uyandir()
            _, kanit = uygulama_hucre(c, *gorunum139.baslik(2), "Ayarlar", arka=gorunum139.ODAK)
            shutil.copyfile(kanit, w / "uyandi.ppm")
        q.call("quit")
        assert p.wait(timeout=5) == 0
    print("DALGA47 EKRAN kararma, klavye ve fare ile iki dönüş", flush=True)


if __name__ == "__main__":
    kos(Path(sys.argv[1]).resolve(), sys.argv[2])

"""M900 sınıfı Q35'te NVMe açılışı ve kullanılabilir disk olmadan geri düşüş."""

from pathlib import Path
import sys

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_imaj import ESP, KEMGU, gpt
from dalga12_kahin import boot, fsck
from dalga41_kur_qemu import acilis_konsolu, komut
from surec_imaj import dosyali_fat, imajlar
from uefi_imaj import hazirla_uefi


def kos(w):
    usb, _, sata = imajlar(w, {})
    ilk = w / "m900-esp.img"
    hazirla_uefi(ilk, w / "esp/EFI/BOOT/BOOTX64.EFI", w / "k.elf", tani=True)
    dosya = w / "m900-veri.img"
    dosyali_fat(dosya, {"veri": {"girdi.txt": b"M900 NVMe girdi\n"}})
    esp, veri = gpt(w / "m900-nvme.img", [(ilk, 2048, ESP), (dosya, 0, KEMGU)])
    sec = dict(klavye="ps2", fare="none", pci_topolojisi="kok", ag_aygitlari=("-nic", "none"))
    yol = "/diskler/nvme0p2/veri/"
    ilk_esp = esp.read()
    for sira in (1, 2):
        with boot(w, esp, esp, sata, acilis="nvme", xhci=False, **sec) as (q, p, seri):
            c = acilis_konsolu(w, q, p, seri)
            assert b"ACILIS_BOLUMU /diskler/nvme0p1\n" in seri.read_bytes()
            assert b"M900 NVMe girdi\n" in komut(c, "cat " + yol + "girdi.txt")
            if sira == 1:
                assert b"\nHATA " not in komut(c, "yaz " + yol + "cikti.txt M900 NVMe kalici")
            else:
                assert b"M900 NVMe kalici\n" in komut(c, "cat " + yol + "cikti.txt")
            c.expected = c.output()
            c.shutdown()
        assert icerik(Fat(veri.read()), "veri/cikti.txt").rstrip(b"\n") == b"M900 NVMe kalici"
        # İç ESP imzalı veri alanının dışında, tanı işareti yazma izni vermez.
        assert esp.read() == ilk_esp
        fsck(w, esp, f"nvme-esp-{sira}")
        fsck(w, veri, f"nvme-veri-{sira}")

    for denetleyici in (False, True):
        with boot(w, usb[0], esp, sata, nvme_takili=denetleyici, nvme_ns=False, **sec) as (q, p, seri):
            c = acilis_konsolu(w, q, p, seri)
            assert b"ACILIS_BOLUMU /diskler/usb0p1\n" in seri.read_bytes()
            assert b"M900 disk yedegi\n" in komut(c, "echo M900 disk yedegi")
            assert b"HATA " in komut(c, "cat " + yol + "girdi.txt")
            c.expected = c.output()
            c.shutdown()
    print("DALGA47 NVME iki açılış, konak FAT32 ve aygıtsız/namespace'siz geri düşüş", flush=True)


if __name__ == "__main__":
    kos(Path(sys.argv[1]).resolve())

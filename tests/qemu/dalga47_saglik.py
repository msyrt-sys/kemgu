"""NVMe sağlık çıktısını QEMU özelliği ve AHCI kimliğini imaj boyuyla ölç."""
from pathlib import Path
import re
import sys

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from dalga47_rapor import imaj_hazirla


def kos(kok, desteksiz=False):
    for uyari in ((0,) if desteksiz else (0, 1)):
        w, esp, nvme, sata = imaj_hazirla(kok, f"saglik-{uyari}", tani=True)
        qemu = ("-global", f"nvme.smart_critical_warning={uyari}")
        with boot(w, esp, nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none"), qemu_ek=qemu) as (q, p, seri):
            acilis_konsolu(w, q, p, seri).shutdown()
        rapor = icerik(Fat(esp.read()), "efi/kemgu/donanim.txt")
        es = re.search(rb"^DISK_SAGLIK nvme0 NVMe SMART uyari (\d+) sicaklik_K (\d+) "
                       rb"yedek_yuzde (\d+) asinan_yuzde (\d+)$", rapor, re.M)
        if desteksiz:
            assert b"DISK_SAGLIK nvme0 NVMe SMART yok\n" in rapor
            assert es is None
        else:
            assert es and int(es[1]) == uyari and int(es[2]) > 0 and 0 <= int(es[3]) <= 100 and int(es[4]) == 0
        sektor = sata.disk.stat().st_size // 512
        assert re.search(rb"^DISK_SAGLIK ahci0 AHCI IDENTIFY QEMU HARDDISK sektor " +
                         str(sektor).encode() + rb" sektor_bayt 512$", rapor, re.M)
    if desteksiz:
        print("DALGA47 SMART log sayfası reddedilince NVMe açılışı ve AHCI özeti korundu", flush=True)
    else:
        print("DALGA47 SATA IDENTIFY ve NVMe SMART iki uyarı değeriyle doğrulandı", flush=True)


if __name__ == "__main__":
    kos(Path(sys.argv[1]).resolve(), "--desteksiz" in sys.argv[2:])

"""OVMF ile iki deneme say ve sonucu konuğun dışında FAT üzerinden doğrula."""

import struct
import sys
import zlib
from pathlib import Path

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_kahin import Console, boot, fsck, wait_for
from dalga47_rapor import imaj_hazirla


def kayit(surum, boy, kalan, durum):
    veri = bytearray(512)
    struct.pack_into("<8sQIII", veri, 0, b"KEMAB41", surum, boy, kalan, durum)
    struct.pack_into("<I", veri, 508, zlib.crc32(veri[:508]))
    return veri


def ac(w, esp, nvme, sata, beklenen, acilis_cikti=b""):
    with boot(w, esp, nvme, sata, ag_aygitlari=("-nic", "none")) as (q, p, seri):
        c = Console(w, q, p, seri, acilis_cikti=acilis_cikti)
        wait_for(p, lambda: all(s in seri.read_bytes() for s in beklenen), seconds=12)
        c.shutdown()
    return Fat(esp.read())


def disk_denetle(fat, cekirdek, aday, kalan, durum):
    assert icerik(fat, "efi/kemgu/kern-a.elf") == cekirdek
    assert icerik(fat, "efi/kemgu/kern-b.elf") == aday
    assert icerik(fat, "efi/kemgu/yuva-a.dat") == kayit(1, len(cekirdek), 0, 2)
    assert icerik(fat, "efi/kemgu/yuva-b.dat") == kayit(2, len(aday), kalan, durum)
    gunluk = icerik(fat, "efi/kemgu/gunluk.txt")
    assert b"ACILIS_ASAMA MASAUSTU\n" in gunluk and gunluk.endswith(b"KAPANIS TEMIZ\n")


def dene(kok, saglam):
    cekirdek = (kok / "k.elf").read_bytes()
    aday = cekirdek if saglam else b"\x00" + cekirdek[1:]
    yuvalar = ((cekirdek, kayit(1, len(cekirdek), 0, 2)),
               (aday, kayit(2, len(aday), 2, 1)))
    w, esp, nvme, sata = imaj_hazirla(
        kok, "saglam" if saglam else "bozuk", tani=True, esp_yuvalar=yuvalar,
        tani_ayar=b"cekirdek_yuvasi=B\n" if saglam else b"cekirdek_yuvasi=otomatik\n")
    a = b"KEMGU EFI ESP A IMI"
    b = b"KEMGU EFI ESP B IMI"
    deneme = b"KEMGU EFI ESP B DENEME"
    onay = b"GUNCELLE ESP SAGLIKLI 2"
    if saglam:
        disk_denetle(ac(w, esp, nvme, sata, (deneme, b, onay), onay+b"\n"), cekirdek, aday, 0, 2)
        disk_denetle(ac(w, esp, nvme, sata, (b,)), cekirdek, aday, 0, 2)
        cikti = (w / "dalga12.seri").read_bytes()
        assert deneme not in cikti and onay not in cikti
    else:
        for kalan in (1, 0):
            fat = ac(w, esp, nvme, sata, (deneme, b"KEMGU EFI ESP ELF HATA", a))
            disk_denetle(fat, cekirdek, aday, kalan, 1)
        fat = ac(w, esp, nvme, sata, (b"KEMGU EFI ESP GERI DONUS", a))
        disk_denetle(fat, cekirdek, aday, 0, 3)
        assert deneme not in (w / "dalga12.seri").read_bytes()
    fsck(w, esp, "yuva")
    print(f"DALGA51 YUVA {'kalici' if saglam else 'iki deneme ve geri donus'} OK", flush=True)


if __name__ == "__main__":
    kok = Path(sys.argv[1]).resolve()
    dene(kok, saglam=False)
    dene(kok, saglam=True)

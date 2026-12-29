"""Tek hazırlıktan bağımsız OVMF turları. Yalnız aynı çağrının girdilerini paylaş."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from tempfile import mkdtemp

from dalga12_imaj import kopyala
from surec_imaj import imajlar
from uefi_imaj import esp_dogrula


def disk_kopyala(kaynak, hedef):
    # Boş blokları taşımadan yeni inode oluştur. Son GPT başlığı dahil.
    sektor, kalan = divmod(kaynak.stat().st_size, 512)
    if kalan:
        raise ValueError(f"Eksik disk sektörü: {kaynak}")
    with hedef.open("xb") as f:
        kopyala(f, kaynak, sektor=sektor)
        f.truncate()


def tur_diskleri(w, taban):
    usb, nvme, sata = taban
    for p in (usb[0], nvme, sata):
        disk_kopyala(p.disk, w / p.disk.name)

    def yerel(p):
        return replace(p, disk=w / p.disk.name)

    return [yerel(p) for p in usb], yerel(nvme), yerel(sata)


def turlari_kos(kos, w, tekrar, senaryo, ilk, isci):
    if senaryo not in {"hesap", "kaynak-cocuk", "duzenle", "v1-kesinti", "ekran-usb",
                       "gezgin", "kabuk14", "v1"}:
        raise ValueError(f"Ortak imaja uygun olmayan senaryo: {senaryo}")
    if isci not in (1, 2) or ilk < 1 or tekrar < 1:
        raise ValueError("Bir veya iki işçi ve pozitif tur aralığı gerekli")
    # Önbellek ömrü tek çağrı. Kimlik bu EFI, çekirdek ve FAT'a ekleme
    # sırasındaki (ad, ELF) baytlarının kendisi. Aynı adlı sonraki çağrı
    # bile yeniden kurulur. Değişken imaj seçenekli senaryolar buraya girmez.
    efi = (w / "esp/EFI/BOOT/BOOTX64.EFI").read_bytes()
    elf = (w / "k.elf").read_bytes()
    programlar = {p.name: p.read_bytes() for p in (w / "kullanici").glob("*.elf")}
    taban = imajlar(w, programlar)

    def tur(n):
        # Soket, VARS, seri, pmemsave, fsck ve ekran dosyaları da özel.
        hedef = Path(mkdtemp(prefix=f"{n}-", dir=w))
        (hedef / "k.elf").write_bytes(elf)
        diskler = tur_diskleri(hedef, taban)
        # İlk turda imajlar zaten okuyucuyu ve fsck'yi çalıştırdı.
        if n != ilk:
            esp = diskler[0][0].read()
            esp_dogrula(hedef, esp, efi, elf, "/EFI/BOOT/BOOTX64.EFI")
        kos(hedef, 1, senaryo, n, hazir=(programlar, diskler))

    with ThreadPoolExecutor(max_workers=isci) as havuz:
        # İkinci işçinin istisnası da çağırana ulaşmalı.
        list(havuz.map(tur, range(ilk, ilk + tekrar)))

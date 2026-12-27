"""Dalga 13 QEMU diskini bağımsız FAT32 yazıcısıyla hazırlar."""

import struct

from dalga12_imaj import DATA, ESP, KEMGU, FAT_LEN, gpt, mbr
from fat_yazici import fat_taban, seyrek_yaz
from uefi_imaj import hazirla_uefi

SEKTOR = 512
ZINCIR_SONU = 0x0FFFFFFF
GUNLUK = "Ağaç ve İş\n".encode()
BUYUK = "bir iki\nüç dört beş\n".encode() * 11000


def dosyali_fat(yol, dizinler, *, sektor=FAT_LEN, bos_taban=None):
    buf = fat_taban(toplam=sektor) if bos_taban is None else bos_taban
    ayr, = struct.unpack_from("<H", buf, 14)
    fs, = struct.unpack_from("<I", buf, 36)
    toplam, = struct.unpack_from("<I", buf, 32)
    ilk = ayr + 2 * fs
    gel, = struct.unpack_from("<I", buf, SEKTOR + 492)

    if bos_taban is not None:
        # Yeni biçimlendirilmiş Pi bölümünde tek dolu küme kök dizindir.
        if (len(buf) != toplam*SEKTOR or buf[13] != 1 or buf[16] != 2 or
                struct.unpack_from("<I", buf, 44)[0] != 2 or gel not in (2, 3)):
            raise ValueError("Beklenmeyen FAT32 tabanı")
        gel = 3

    def konum(kume):
        return (ilk + kume - 2) * SEKTOR

    def zincir(data, adet=1):
        nonlocal gel
        bas = gel
        gerekli = max(adet, (len(data) + SEKTOR - 1) // SEKTOR)
        if gel + gerekli > toplam - ilk + 2:
            raise ValueError("FAT32 test imajı doldu")
        gel += gerekli
        for kume in range(bas, gel):
            sonraki = kume + 1 if kume + 1 < gel else ZINCIR_SONU
            for kopya in (ayr, ayr + fs):
                struct.pack_into("<I", buf, kopya * SEKTOR + kume * 4, sonraki)
        buf[konum(bas):konum(bas) + len(data)] = data
        return bas

    def kisa(ad, kume, boyut, tur):
        kayit = bytearray(32)
        kayit[:11] = ad
        kayit[11] = tur
        struct.pack_into("<H", kayit, 20, kume >> 16)
        struct.pack_into("<HHI", kayit, 24, (2026 - 1980) * 512 + 33, kume & 65535, boyut)
        return kayit

    def uzun(ad, kisa_ad, kume, boyut):
        kodlar = list(struct.iter_unpack("<H", ad.encode("utf-16le"))) + [(0,)]
        kodlar += [(65535,)] * ((-len(kodlar)) % 13)
        toplam = 0
        for b in kisa_ad:
            toplam = (((toplam & 1) << 7) | (toplam >> 1)) + b & 255
        veri = bytearray()
        for i in reversed(range(len(kodlar) // 13)):
            e = bytearray(32)
            e[0] = i + 1 | (64 if i == len(kodlar) // 13 - 1 else 0)
            e[11] = 15
            e[13] = toplam
            for ofset, (kod,) in zip((1, 3, 5, 7, 9, 14, 16, 18, 20, 22, 24, 28, 30), kodlar[i * 13:(i + 1) * 13]):
                struct.pack_into("<H", e, ofset, kod)
            veri += e
        return veri + kisa(kisa_ad, kume, boyut, 32)

    kok_son = konum(2)
    while buf[kok_son]:
        kok_son += 32
    baslangic = gel
    for dizin, dosyalar in dizinler.items():
        girdiler = bytearray()
        for i, (ad, data) in enumerate(dosyalar.items()):
            alias = f"F{i + 1:07d}"
            uzanti = ad.rsplit(".", 1)[-1].upper()[:3].ljust(3)
            kume = zincir(data) if data else 0
            # Pi yazılımı config.txt ve kernel8.img için kısa ad da okuyabilir.
            if bos_taban is not None and len(ad.split(".")[0]) <= 8:
                alias = ad.split(".")[0].upper().ljust(8)
            girdiler += uzun(ad, (alias + uzanti).encode("ascii"), kume, len(data))
        if not dizin:
            if kok_son + len(girdiler) >= konum(3):
                raise ValueError("Test kök dizini doldu")
            buf[kok_son:kok_son + len(girdiler)] = girdiler
            kok_son += len(girdiler)
            continue
        bas = gel
        tumu = (kisa(b".          ", bas, 0, 16)
                + kisa(b"..         ", 0, 0, 16) + girdiler + bytes(32))
        zincir(tumu)
        if kok_son + 32 >= konum(3):
            raise ValueError("Test kök dizini doldu")
        buf[kok_son:kok_son + 32] = kisa(dizin.upper().ljust(11).encode("ascii"), bas, 0, 16)
        kok_son += 32
    for info in (1, 7):
        bos, = struct.unpack_from("<I", buf, info * SEKTOR + 488)
        struct.pack_into("<II", buf, info * SEKTOR + 488, bos - (gel - baslangic), gel)
    seyrek_yaz(yol, buf)


def usb_hazirla(w, programlar, *, ic_acilis=False, ntp_otomatik=False, hub_acilisi=False, ayar=None, dosyalar=None, ek_dizinler=None,
                guven_pem=None, yayinci_anahtari=None, guncel_indir=None, masaustu=None, masa_menu=None, duvar=None):
    kaynak = w / "surec.fat"
    dizinler = {"bin": programlar, "notlar": {"günlük.txt": GUNLUK, "buyuk.txt": BUYUK}}
    if dosyalar:
        dizinler["veri"] = dosyalar
    if ek_dizinler:
        dizinler.update(ek_dizinler)
    dosyali_fat(kaynak, dizinler)
    boot = w / "surec-boot.img"
    hazirla_uefi(boot, w / "esp/EFI/BOOT/BOOTX64.EFI", w / "k.elf", ntp_otomatik=ntp_otomatik,hub_acilisi=hub_acilisi,
                 ayar=ayar, guven_pem=guven_pem, yayinci_anahtari=yayinci_anahtari, guncel_indir=guncel_indir, masaustu=masaustu, masa_menu=masa_menu, duvar=duvar)
    return gpt(w / "kem_os_usb.img", [(boot, 2048, ESP), (kaynak, 0, KEMGU if ic_acilis else DATA)])


def kurulu_esp(esp):
    # Kurucunun yazdığı FAT OEM etiketini iki önyükleme sektöründe de hazırla.
    with esp.disk.open("r+b") as f:
        for sektor in (0, 6):
            f.seek((esp.start + sektor)*512 + 3)
            f.write(b"KEMINST ")


def kurulu_imaj(w, *, masaustu=None, guven_pem=None, veri_sektor=FAT_LEN, ad="kurulu.img"):
    """Kurulum sınamayan kâhinlere ESP ve yazılabilir KEMGU veri bölümü."""
    kaynak = w / "kurulu-veri.fat"
    dosyali_fat(kaynak, {}, sektor=veri_sektor)
    boot = w / "kurulu-boot.img"
    hazirla_uefi(boot, w / "esp/EFI/BOOT/BOOTX64.EFI", w / "k.elf",
                 masaustu=masaustu, guven_pem=guven_pem)
    esp, veri = gpt(w / ad, [(boot, 2048, ESP), (kaynak, 0, KEMGU)], kemgu_sektor=veri_sektor)
    kurulu_esp(esp)
    return esp, veri


def imajlar(w, programlar, *, ic_acilis=False, yazilacak=(), ntp_otomatik=False, hub_acilisi=False, ayar=None, dosyalar=None, ek_dizinler=None, guven_pem=None, masaustu=None, masa_menu=None, duvar=None):
    usb = usb_hazirla(w, programlar, ic_acilis=ic_acilis, ntp_otomatik=ntp_otomatik,hub_acilisi=hub_acilisi, ayar=ayar, dosyalar=dosyalar, ek_dizinler=ek_dizinler, guven_pem=guven_pem, masaustu=masaustu, masa_menu=masa_menu, duvar=duvar)
    kaynak = w / "surec.fat"
    nvme, = gpt(w / "surec-nvme.img", [(kaynak, 0, KEMGU if 'nvme' in yazilacak else DATA)])
    if 'sata' in yazilacak:
        sata, = gpt(w / "surec-sata.img", [(kaynak, 0, KEMGU)])
    else:
        sata = mbr(w / "surec-sata.img", kaynak, 0, 0x98F0D0C2)
    return usb, nvme, sata

"""Boş NVMe'ye konuk kurulumu, bağımsız GPT/FAT kâhini ve USB'siz açılış."""

import argparse
from hashlib import file_digest
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import uuid
import zlib

sys.path.insert(0, 'tests/qemu')
from dalga12_imaj import DATA, ESP, Parti, SECTOR
from dalga12_kahin import QmpKapandi, boot, wait_for
from dalga12_fat import Fat
from surec_imaj import usb_hazirla
from surec_kahin import SurecConsole


SISTEM = uuid.UUID('2b353ad2-8718-4b40-84dd-7a5ed8c43cec')


def bolumler(disk):
    with disk.open('rb') as f:
        kapasite = disk.stat().st_size // SECTOR

        def oku(lba, adet=1):
            f.seek(lba * SECTOR)
            data = f.read(adet * SECTOR)
            assert len(data) == adet * SECTOR
            return data

        mbr = oku(0)
        assert mbr[510:] == b'\x55\xaa' and mbr[450] == 0xEE
        tablolar = []
        for lba, diger in ((1, kapasite-1), (kapasite-1, 1)):
            h = bytearray(oku(lba))
            assert h[:8] == b'EFI PART'
            boy, crc = struct.unpack_from('<II', h, 12)
            assert boy == 92
            struct.pack_into('<I', h, 16, 0)
            assert zlib.crc32(h[:boy]) == crc
            assert struct.unpack_from('<QQ', h, 24) == (lba, diger)
            bas, adet, girdi_boyu, crc = struct.unpack_from('<QIII', h, 72)
            assert (adet, girdi_boyu) == (128, 128)
            tablo = oku(bas, 32)
            assert zlib.crc32(tablo) == crc
            tablolar.append(tablo)
        assert tablolar[0] == tablolar[1]
        sonuc = []
        for i, tur in enumerate((ESP, SISTEM, DATA)):
            kod, kimlik, ilk, son = struct.unpack_from('<16s16sQQ', tablolar[0], i * 128)
            assert kod == tur.bytes_le and kimlik != bytes(16)
            assert ilk % 2048 == 0 and ilk <= son < kapasite - 33
            assert not sonuc or sonuc[-1].start+sonuc[-1].count <= ilk
            sonuc.append(Parti(disk, i+1, ilk, son-ilk+1, kimlik, 2))
        assert not any(tablolar[0][3*128:])
        return sonuc


def imaj(w, ad, sektor):
    yol = w / ad
    with yol.open('xb') as f:
        f.truncate(sektor*SECTOR)
    return Parti(yol, 0, 0, sektor, b'', 0)


def komut(c, satir):
    ilk = c.ser.stat().st_size
    c.input(satir)
    return wait_for(c.p, lambda: cikti(c.ser, ilk), seconds=120)


def cikti(ser, ilk):
    veri = ser.read_bytes()[ilk:]
    return veri if veri.endswith(b'KABUK_HAZIR\n') else None


def acilis_konsolu(w, q, p, ser):
    wait_for(p, lambda: ser.exists() and ser.read_bytes().endswith(b'KABUK_HAZIR\n'), seconds=70)
    marka = b'KEMGU-OS kabuk v0\n'
    bas = ser.read_bytes().split(marka, 1)[1]
    return SurecConsole(w, q, p, ser, disk='', acilis_cikti=bas.removesuffix(b'KABUK_HAZIR\n'))


def ozet(yol):
    with yol.open('rb') as f:
        return file_digest(f, 'sha256').digest()


def kesinti(w, usb, sata):
    for asama in (b'SISTEM', b'ESP', b'VERI'):
        hedef = imaj(w, asama.decode() + '.img', 128*2048)
        with boot(w, usb, hedef, sata, klavye='ps2', ag_aygitlari=('-nic','none')) as (q,p,ser):
            c = acilis_konsolu(w,q,p,ser)
            c.input('kur nvme0')
            wait_for(p, lambda: b'KUR ASAMA '+asama+b'\n' in ser.read_bytes(), seconds=120)
            try:
                q.call('quit')
            except QmpKapandi:
                pass
            assert p.wait(timeout=10) == 0
        with hedef.disk.open('rb') as f:
            assert f.read(512) == bytes(512), asama
            f.seek(34*512)
            kayit = f.read(512)
            assert kayit[:8] == b'KEMKUR41' and zlib.crc32(kayit[:508]) == struct.unpack_from('<I',kayit,508)[0], asama
        with boot(w, usb, hedef, sata, klavye='ps2', ag_aygitlari=('-nic','none')) as (q,p,ser):
            girdi = ser.read_bytes() if ser.exists() else b''
            assert b'KUR TAMAM' not in girdi
            c = acilis_konsolu(w,q,p,ser)
            sonuc = komut(c,'kur nvme0')
            assert b'KUR TAMAM\n' in sonuc, sonuc
        esp,sistem,veri = bolumler(hedef.disk)
        assert Fat(esp.read()).get('/KEMGU/CEKIRDEK.ELF') == (w/'k.elf').read_bytes()
        assert sistem.read()[:4] == b'\x7fELF'
        Fat(veri.read()).verify_info()
        print(f'DALGA41 KESINTI OK {asama.decode()}', flush=True)


def hedef_hatalari(w,usb,sata):
    hedef = imaj(w, 'dolu.img', 128*2048)
    with hedef.disk.open('r+b') as f:
        f.seek(hedef.count*512//2)
        f.write(b'korunacak veri')
    ilk = ozet(hedef.disk)
    with boot(w, usb, hedef, sata, klavye='ps2', ag_aygitlari=('-nic','none')) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        assert b'kur: hedefte veri var' in komut(c,'kur nvme0')
        assert b'kur: dolu hedefte guvenli bos alan bulunamadi' in komut(c,'kur --onayla nvme0')
    assert ozet(hedef.disk) == ilk

    with hedef.disk.open('r+b') as f:
        f.seek(450)
        f.write(b'\xee')
        f.seek(510)
        f.write(b'\x55\xaa')
    ilk = ozet(hedef.disk)
    with boot(w, usb, hedef, sata, klavye='ps2', ag_aygitlari=('-nic','none')) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        assert b'kur: bozuk GPT' in komut(c,'kur --onayla nvme0')
    assert ozet(hedef.disk) == ilk

    hedef = imaj(w, 'salt.img', 128*2048)
    ayar = w/'salt.blkdebug'
    ayar.write_text('[inject-error]\nevent = "none"\niotype = "write"\nerrno = "30"\n', encoding='ascii')
    ilk = ozet(hedef.disk)
    with boot(w, usb, hedef, sata, klavye='ps2', disk_hatasi=('nvme',ayar), ag_aygitlari=('-nic','none')) as (q,p,ser):
        c = acilis_konsolu(w,q,p,ser)
        sonuc = komut(c,'kur nvme0')
        assert b'kur: hedefe yazilamadi (salt okunur veya G/C hatasi)' in sonuc, sonuc
    assert ozet(hedef.disk) == ilk
    print('DALGA41 HEDEF HATALARI OK', flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('kaynak', nargs='?', default='test/ornekler/kem_os_x86_kabuk.kem')
    p.add_argument('--saglamlik', action='store_true')
    a = p.parse_args()
    derleyici = a.derleyici
    with tempfile.TemporaryDirectory(prefix='d41k-', dir='build') as gecici:
        w = Path(gecici).resolve()
        subprocess.run(['bash','test/bm_x86_uefi_harness.sh'], check=True, env={
            **os.environ, 'UEFI_DERLEYICI':derleyici, 'UEFI_CALISMA_DIZINI':str(w),
            'UEFI_YALNIZ_DERLE':'1', 'UEFI_KAYNAK':a.kaynak})
        usb, _ = usb_hazirla(w, {})
        nvme = imaj(w, 'hedef.img', 128*2048)
        sata = imaj(w, 'kucuk.img', 32*2048)
        if a.saglamlik:
            kesinti(w,usb,sata)
            hedef_hatalari(w,usb,sata)
            return
        with boot(w, usb, nvme, sata, klavye='ps2', ag_aygitlari=('-nic','none')) as (q,p,ser):
            c = acilis_konsolu(w,q,p,ser)
            assert b'kur: acilis diskine kurulum reddedildi' in komut(c,'kur --onayla usb0')
            assert b'kur: hedef disk cok kucuk' in komut(c,'kur sata0')
            sonuc = komut(c,'kur nvme0')
            assert b'KUR TAMAM\n' in sonuc, sonuc
        esp,sistem,veri = bolumler(nvme.disk)
        fat = Fat(esp.read())
        assert fat.get('/EFI/BOOT/BOOTX64.EFI') == (w/'esp/EFI/BOOT/BOOTX64.EFI').read_bytes()
        elf = (w/'k.elf').read_bytes()
        assert fat.get('/KEMGU/CEKIRDEK.ELF') == elf
        assert sistem.read()[:len(elf)] == elf
        Fat(veri.read())
        with boot(w, nvme, nvme, sata, acilis='nvme', xhci=False, klavye='ps2',
                  ag_aygitlari=('-nic','none')) as (q,p,ser):
            c = acilis_konsolu(w,q,p,ser)
            assert b'DISK NVMe\n' in c.output(), c.output()
            assert b'kur: acilis diskine kurulum reddedildi' in komut(c,'kur --onayla nvme0')
        print(f'DALGA41 KURULUM OK {derleyici}')


if __name__ == '__main__':
    main()

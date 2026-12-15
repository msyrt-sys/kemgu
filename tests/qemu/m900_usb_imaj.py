"""Standart KEMGU USB imajına tanı aktarımı için ayrı bir FAT32 bölüm ekle."""

import argparse
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import zlib

from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, FAT_LEN, SECTOR, Parti, gpt
from dalga12_kahin import boot, wait_for
from fat_yazici import seyrek_yaz
from tani_esp import tani_esp
from usb14_imaj import dogrula


def bolumler(kaynak):
    with kaynak.open('rb') as f:
        f.seek(SECTOR)
        baslik = bytearray(f.read(SECTOR))
        if baslik[:8] != b'EFI PART' or struct.unpack_from('<I', baslik, 12)[0] != 92:
            raise ValueError('KEMGU USB GPT başlığı geçersiz')
        crc, = struct.unpack_from('<I', baslik, 16)
        struct.pack_into('<I', baslik, 16, 0)
        lba, adet, boy, tablo_crc = struct.unpack_from('<QIII', baslik, 72)
        if crc != zlib.crc32(baslik[:92]) or (lba, adet, boy) != (2, 128, 128):
            raise ValueError('KEMGU USB GPT başlığı veya tablo geometrisi geçersiz')
        f.seek(lba * SECTOR)
        tablo = f.read(adet * boy)
        if zlib.crc32(tablo) != tablo_crc or any(tablo[2 * boy:]):
            raise ValueError('KEMGU USB GPT iki geçerli bölüm içermeli')
        for i, tur in enumerate((ESP, DATA)):
            kimlik, ilk, son = struct.unpack_from('<16s16xQQ', tablo, i * boy)
            if kimlik != tur.bytes_le or ilk != 2048 + i * FAT_LEN or son != ilk + FAT_LEN - 1:
                raise ValueError('KEMGU USB bölüm türü veya sınırı geçersiz')
            yield kaynak, ilk, tur


def uret(kaynak, hedef):
    build = Path('build').resolve()
    kaynak, hedef = kaynak.resolve(), hedef.resolve()
    if (kaynak == hedef or not kaynak.is_relative_to(build) or not hedef.is_relative_to(build) or
            not kaynak.is_file() or (hedef.exists() and not hedef.is_file())):
        raise ValueError('build/ altında ayrı ve düzenli kaynak/hedef imajları gerekli')
    parcalar = list(bolumler(kaynak))
    with TemporaryDirectory(dir=hedef.parent, prefix='m900.') as ad:
        w = Path(ad)
        esp = w / 'esp.fat'
        kaynak_esp = Parti(kaynak, 1, 2048, FAT_LEN, b'', 2)
        seyrek_yaz(esp, tani_esp(kaynak_esp.read(), panik=True, ayar=b'acilis_menu=1\n'))
        depo = w / 'tani.fat'
        with depo.open('xb') as f:
            f.truncate(FAT_LEN * SECTOR)
        subprocess.run(['mkfs.fat', '-F', '32', '-n', 'KEMGU_TANI', str(depo)], check=True)
        imaj = w / hedef.name
        bolum = gpt(imaj, [(esp, 0, ESP), parcalar[1], (depo, 0, DATA)])
        dogrula(w, bolum, {})
        tanilar = bolum[2].read()
        assert tanilar[71:82] == b'KEMGU_TANI '
        Fat(tanilar).verify_info()
        os.replace(imaj, hedef)
    print(f'{hedef}: ESP, sistem ve KEMGU_TANI bölümleri doğrulandı')


def acilisi_dogrula(hedef):
    with TemporaryDirectory(dir=hedef.parent, prefix='m900-q.') as ad:
        w = Path(ad).resolve()
        # QEMU, beklenen çıktı imajını korumak için yalnız özel kopyayı açar.
        kopya = w / 'acilis.img'
        subprocess.run(['cp', '--sparse=always', '--reflink=auto', str(hedef), str(kopya)], check=True)
        usb = Parti(kopya, 1, 2048, FAT_LEN, b'', 2)
        with boot(w, usb, usb, usb, nvme_ns=False, sata_takili=False,
                  ag_aygitlari=('-nic', 'none')) as (q, p, ser):
            wait_for(p, lambda: ser.exists() and b'KABUK_HAZIR\n' in ser.read_bytes(), seconds=45)
            assert b'ACILIS_BOLUMU /diskler/usb0p1\n' in ser.read_bytes()
            q.call('quit')
            assert p.wait(timeout=5) == 0
    print(f'{hedef}: QEMU USB açılışı doğrulandı')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('kaynak', type=Path)
    p.add_argument('hedef', type=Path)
    p.add_argument('--qemu', action='store_true')
    a = p.parse_args()
    uret(a.kaynak, a.hedef)
    if a.qemu:
        acilisi_dogrula(a.hedef)

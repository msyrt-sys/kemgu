"""G6 boyutlarında seyrek GPT imajı. Biçimlendirme yalnız yeni build dosyasına uygulanır."""
from pathlib import Path
import shutil
import struct
import subprocess

from ag_arac_kahin import komut
from dalga12_kahin import Console, boot
from surec_imaj import imajlar


def hazirla(disk, kirli):
    assert disk.resolve().is_relative_to(Path('build').resolve())
    gib = 1 << 30
    esp = 1 << 20
    ext = esp + gib
    with disk.open('xb') as f:
        f.truncate(238*gib + 2*esp)
    subprocess.run(['sgdisk', '-o', '-n', '1:2048:+1G', '-t', '1:ef00',
                    '-n', '2:0:+237G', '-t', '2:8300', disk], check=True)
    subprocess.run(['mkfs.fat', '-F', '32', '-s', '8', '--offset=2048', disk, str(gib//1024)], check=True)
    subprocess.run(['mkfs.ext4', '-q', '-F', '-b', '4096', '-E',
                    f'offset={ext},nodiscard,lazy_itable_init=1,lazy_journal_init=1',
                    disk, str(237*gib//4096)], check=True)
    with disk.open('r+b') as f:
        for i, (bas, boy) in enumerate([(esp, gib), (ext, 237*gib)]):
            f.seek(1024+128*i+32)
            ilk, son = struct.unpack('<QQ', f.read(16))
            assert ilk*512 == bas and (son-ilk+1)*512 == boy
        f.seek(ext+1024+56)
        assert f.read(2) == bytes([83, 239])
        f.seek(esp)
        b = f.read(512)
        assert b[82:90] == b'FAT32   ' and not b[65] & 1
        if kirli == 'fat':
            # Python: FAT[1] bayt 4, temiz kapanış 1<<27. İki kopya aynı.
            ayr, = struct.unpack_from('<H', b, 14)
            boy, = struct.unpack_from('<I', b, 36)
            for i in range(b[16]):
                a = esp + 512*(ayr+i*boy) + 4
                f.seek(a)
                eski, = struct.unpack('<I', f.read(4))
                assert eski & (1 << 27)
                f.seek(a)
                f.write(struct.pack('<I', eski & ~(1 << 27)))
        elif kirli:
            f.seek(esp+65)
            f.write(bytes([b[65] | 1]))
    assert disk.stat().st_blocks*512 < gib
    return esp, ext


def buyuk(w, kirli=True):
    if not all(shutil.which(a) for a in ('sgdisk', 'mkfs.fat', 'mkfs.ext4')):
        print('ATLANDI GPT veya biçimlendirme aracı eksik')
        return
    usb, nvme, sata = imajlar(w, {})
    disk = w / 'g6.img'
    esp, ext = hazirla(disk, kirli)
    from dataclasses import replace
    nvme = replace(nvme, disk=disk)
    def oku():
        with disk.open('rb') as f:
            veri = []
            for i in (0, esp, ext, disk.stat().st_size-32768):
                f.seek(i)
                veri.append(f.read(32768))
            return veri
    once = oku()
    with boot(w, usb[0], nvme, sata, sata_takili=False, qemu_ek=('-nic', 'none')) as (q, p, ser):
        c = Console(w, q, p, ser)
        s = ser.read_bytes().splitlines()
        print([x.decode(errors='replace') for x in s if b'PANIK' in x or b'UYARI' in x], flush=True)
        cikti = komut(c, 'diskler')
        print(cikti.decode(), flush=True)
        assert b'/diskler/nvme0p1 ESP salt okunur\n' in cikti
        assert '/diskler/nvme0p2 tanınmadı\n'.encode() in cikti
        assert s.count(b'UYARI kirli FAT32 /diskler/nvme0p1') == int(bool(kirli))
        assert s.count(b'TAHSIS PANIK 1114112 32768') == 1
        ist, = [b['stats'] for b in q.call('query-blockstats') if b.get('device') == 'dnvme']
        assert ist['rd_bytes'] > 0 and ist['wr_bytes'] == 0
        c.expected += cikti
        c.shutdown()
    assert once == oku()


def durum(w):
    from ag_iki_konuk import hazir
    buyuk(hazir(w, 'temiz'), False)
    buyuk(hazir(w, 'fat'), 'fat')

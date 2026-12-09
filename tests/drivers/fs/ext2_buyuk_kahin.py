"""Tek ve çift dolaylı blok okumasını debugfs çıktısının SHA-256'sıyla sınar."""
from hashlib import sha256
from pathlib import Path
from random import Random
import re
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from ext2_meta_kahin import debugfs, derle, imaj_yap, kos


def main():
    if not all(shutil.which(x) for x in ('mke2fs', 'debugfs')):
        print('ATLANDI: ext2 kâhini için mke2fs ve debugfs gerekiyor')
        return
    with TemporaryDirectory(prefix='ext2-buyuk-', dir='build') as tmp:
        w = Path(tmp)
        veri = bytearray(Random(2027).randbytes(16 * 1024**2))
        veri[450*1024:451*1024] = bytes(1024)
        imaj = imaj_yap(w, mib=24, dosyalar={'buyuk.bin': veri})
        kayit = debugfs(imaj, 'stat /buyuk.bin')
        assert '(IND)' in kayit and '(DIND)' in kayit, kayit
        cift = int(re.search(r'\(DIND\):(\d+)', kayit)[1])
        no = re.search(r'Inode:\s+(\d+)', kayit)[1]
        referans = w / 'debugfs.bin'
        debugfs(imaj, f'dump /buyuk.bin {referans}')
        ozet = sha256(referans.read_bytes()).hexdigest()
        assert ozet == sha256(veri).hexdigest()
        ikililer = list(derle(w, 'tests/drivers/fs/ext2_buyuk_kahin.kem'))
        for ikili in ikililer:
            cikti = w / 'cikti.bin'
            kos(ikili, imaj, no, cikti, timeout=90)
            assert sha256(cikti.read_bytes()).hexdigest() == ozet, ikili
        print(f'ext2 16 MiB SHA-256 {ozet} · C/self-host/debugfs')
        with imaj.open('r+b') as f:
            f.seek(cift * 1024)
            f.write(struct.pack('<I', 0xffffffff))
        for ikili in ikililer:
            sonuc = subprocess.run([ikili, imaj, no, w/'bozuk.bin'], capture_output=True, timeout=90)
            assert (sonuc.returncode, sonuc.stdout.strip()) == (1, b'ext2 blok aralik disi'), sonuc
        print('ext2 aralık dışı çift dolaylı işaretçi reddedildi')


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as e:
        raise SystemExit(f'{e}: {e.stdout!r} {e.stderr!r}') from e

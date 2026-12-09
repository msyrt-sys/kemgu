"""Linux debugfs ve kullanıcı çağrılarıyla ext2 uid/gid ve kip kâhini."""
import os
from pathlib import Path
import re
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot
from dalga31_kullanici_kahin import parola_komut
from surec_imaj import imajlar


def kos(w):
    data = w / 'dizin'
    data.mkdir()
    (data / 'ortak').mkdir()
    (data / 'kapali').mkdir()
    for ad, metin in {'sahip': 'sahip', 'grup': 'grup', 'diger': 'diger',
                      'kapali/dosya': 'kapali', 'gizli': 'gizli'}.items():
        (data / ad).write_text(metin + '\n', encoding='utf-8')
    elf = data / 'izin.elf'
    subprocess.run([sys.executable, 'tests/qemu/surec_elf.py', str(elf),
                    '--kaynak', 'test/kullanici/izin.kem',
                    '--derleyici', os.environ['SUREC_KAHIN_DERLEYICI']], check=True)
    ext2 = w / 'ext2.img'
    with ext2.open('wb') as f:
        f.truncate(64 * 1024**2)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-d', data, ext2], check=True)
    u, _, s = imajlar(w, {elf.name: elf.read_bytes()})
    n, = gpt(w / 'izin-nvme.img', [(ext2, 0, DATA)])
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla ext2-rw nvme0p1 /mnt/a')
        c.run('sahiplik 1000:42 /mnt/a/sahip')
        c.run('kip 600 /mnt/a/sahip')
        c.run('sahiplik 0:42 /mnt/a/grup')
        c.run('kip 040 /mnt/a/grup')
        c.run('sahiplik 0:0 /mnt/a/diger')
        c.run('kip 004 /mnt/a/diger')
        c.run('sahiplik 0:0 /mnt/a/kapali')
        c.run('kip 700 /mnt/a/kapali')
        c.run('sahiplik 0:0 /mnt/a/gizli')
        c.run('kip 600 /mnt/a/gizli')
        c.run('kip 777 /mnt/a/ortak')
        c.run('sahiplik 1000:42 /mnt/a/izin.elf')
        c.run('kip 800 /mnt/a/izin.elf', b'HATA kip <000-777> <yol>\n')
        c.run('kip 100 /mnt/a/izin.elf')
        parola_komut(c, 'kullanici ekle ada 1000 42 /ev', 'yerelparola')
        parola_komut(c, 'giris ada', 'yerelparola', b'GIRIS ada\n')
        for ad in ('sahip', 'grup', 'diger'):
            c.run(f'cat /mnt/a/{ad}', ad.encode() + b'\n')
        c.run('cat /mnt/a/gizli', b'HATA EACCES\n')
        c.run('cat /mnt/a/kapali/dosya', b'HATA EACCES\n')
        c.run('cat /ev/sistem/kullanicilar', b'HATA EACCES\n')
        c.run('yaz /mnt/a/grup yeni', b'HATA EACCES\n')
        c.run('kip 777 /mnt/a/grup', b'HATA EACCES\n')
        c.run('yaz /mnt/a/ortak/yeni yeni')
        c.run('kip 640 /mnt/a/ortak/yeni')
        c.run('cat /mnt/a/ortak/yeni', b'yeni\n')
        c.run('cat /mnt/a/izin.elf', b'HATA EACCES\n')
        c.run('calistir /mnt/a/izin.elf', b'IZIN ELF\n[izin.elf pid=1 cikis=0]\n')
        c.run('calistir /ev/bin/izin.elf /mnt/a/gizli', b'-13 -13\n[izin.elf pid=2 cikis=0]\n')
        c.run('kip 400 /mnt/a/izin.elf')
        c.run('calistir /mnt/a/izin.elf', b'HATA EACCES\n')
        c.run('sync')
    ext2.write_bytes(n.read())
    for yol, uid, gid, kip in [('/sahip', 1000, 42, '0600'), ('/grup', 0, 42, '0040'),
                                ('/ortak/yeni', 1000, 42, '0640'), ('/izin.elf', 1000, 42, '0400')]:
        bilgi = subprocess.check_output(['debugfs', '-R', f'stat {yol}', ext2], text=True)
        assert f'Mode:  {kip}' in bilgi, bilgi
        assert re.search(rf'User:\s+{uid}\s+Group:\s+{gid}\b', bilgi), bilgi
    subprocess.run(['e2fsck', '-fn', ext2], check=True)
    print('Ext2 izinleri, EACCES, çalıştırma ve kalıcı nitelikler doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())

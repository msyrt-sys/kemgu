"""Linux debugfs ve kullanıcı çağrılarıyla ext2 uid/gid ve kip kâhini."""
import gorunum139
from surec_elf import CODEGEN
import os
from pathlib import Path
import re
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot
from dalga42_masaustu_kahin import uygulama_hucre, tus_vur
from dalga31_kullanici_kahin import parola_komut
from dalga33_pencere_kahin import IC, ODAK
from dalga35_gezgin_kahin import satir, tikla
from duzenle_kahin import tamam
from surec_imaj import imajlar


def kos(w):
    data = w / 'dizin'
    data.mkdir()
    (data / 'ortak').mkdir()
    (data / 'kapali').mkdir()
    (data / 'gezgin' / 'acik').mkdir(parents=True)
    (data / 'gezgin' / 'kilit').mkdir()
    for ad, metin in {'sahip': 'sahip', 'grup': 'grup', 'diger': 'diger',
                      'kapali/dosya': 'kapali', 'gizli': 'gizli'}.items():
        (data / ad).write_text(metin + '\n', encoding='utf-8')
    elf = data / 'izin.elf'
    gezgin = w / 'dosyalar.elf'
    masa = w / 'masaustu.elf'
    for program, hedef in [('izin', elf), ('dosyalar', gezgin), ('masaustu', masa)]:
        subprocess.run([sys.executable, 'tests/qemu/surec_elf.py', str(hedef),
                        '--kaynak', f'test/kullanici/{program}.kem',
                        '--derleyici', CODEGEN], check=True)
    ext2 = w / 'ext2.img'
    with ext2.open('wb') as f:
        f.truncate(64 * 1024**2)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-d', data, ext2], check=True)
    u, nvme, s = imajlar(w, {f.name: f.read_bytes() for f in (elf, gezgin, masa)})
    n, = gpt(w / 'izin-usb.img', [(ext2, 0, DATA)])
    with boot(w, u[0], nvme, s, usb2=n, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla ext2-rw usb1p1 /mnt/a')
        c.run('sahiplik 1000:42 /mnt/a/sahip')
        c.run('kip 600 /mnt/a/sahip')
        c.run('sahiplik 0:42 /mnt/a/grup')
        c.run('kip 040 /mnt/a/grup')
        c.run('sahiplik 0:0 /mnt/a/diger')
        c.run('kip 004 /mnt/a/diger')
        c.run('sahiplik 0:0 /mnt/a/kapali')
        c.run('kip 700 /mnt/a/kapali')
        c.run('sahiplik 0:0 /mnt/a/gezgin/kilit')
        c.run('kip 700 /mnt/a/gezgin/kilit')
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
        c.run('cat /mnt/a/gizli', b'HATA EACCES: izin reddedildi\n')
        c.run('cat /mnt/a/kapali/dosya', b'HATA EACCES: izin reddedildi\n')
        c.run('cat /ev/sistem/kullanicilar', b'HATA EACCES: izin reddedildi\n')
        c.run('yaz /mnt/a/grup yeni', b'HATA EACCES: izin reddedildi\n')
        c.run('kip 777 /mnt/a/grup', b'HATA EACCES: izin reddedildi\n')
        c.run('yaz /mnt/a/ortak/yeni yeni')
        c.run('kip 640 /mnt/a/ortak/yeni')
        c.run('cat /mnt/a/ortak/yeni', b'yeni\n')
        c.run('cat /mnt/a/izin.elf', b'HATA EACCES: izin reddedildi\n')
        c.run('calistir /mnt/a/izin.elf', b'IZIN ELF\n[izin.elf pid=1 cikis=0]\n')
        c.run('calistir /ev/bin/izin.elf /mnt/a/gizli', b'-13 -13\n[izin.elf pid=2 cikis=0]\n')
        c.run('kip 400 /mnt/a/izin.elf')
        c.run('calistir /mnt/a/izin.elf', b'HATA EACCES: izin reddedildi\n')
        c.input('baslat dosyalar --pencere /mnt/a/gezgin')
        satir(c, 72, 52, 'Dosyalar', ODAK)
        uygulama_hucre(c, 492, 74, 'İzin')
        uygulama_hucre(c, 492, 124, '700')
        satir(c, 72, 108, 'acik/', IC)
        satir(c, 72, 124, 'kilit/', IC)
        c.vurus('down')
        c.vurus('ret')
        satir(c, 72, 74, '/mnt/a/gezgin/acik', IC)
        c.vurus('ret')
        satir(c, 72, 74, '/mnt/a/gezgin', IC)
        c.vurus('down')
        c.vurus('down')
        c.vurus('ret')
        satir(c, 72, 288, 'İzin reddedildi', IC)
        if ornek := os.environ.get('KEMGU_IZIN_EKRAN'):
            Path(ornek + '-' + Path(CODEGEN).name
                 + '.ppm').write_bytes((w / 'gezgin.ppm').read_bytes())
        c.vurus('esc')
        tamam(c, 'dosyalar', 3)
        c.run('cd /mnt/a/gezgin')
        c.input('baslat masaustu oturum')
        uygulama_hucre(c, *gorunum139.hucre(), '> ')
        tus_vur(c, 'f1', 'alt')
        tus_vur(c, 'down')
        tus_vur(c, 'ret')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
        _, _, en, _ = gorunum139.tuval(1280, 800, 2)
        izin = en//8-5
        uygulama_hucre(c, *gorunum139.hucre(2, izin), 'İzin', arka=gorunum139.ALT)
        # Dizin izni de aynı satırdaki dosya adıyla aynı renktedir.
        y, _ = uygulama_hucre(c, *gorunum139.dosya(satir=2), 'kilit/', on=gorunum139.DIZIN)
        uygulama_hucre(c, gorunum139.hucre(2, izin)[0], y, '700', on=gorunum139.DIZIN)
        tikla(c, *gorunum139.kapat(2))
        c.input('masaustu kapat')
        tamam(c, 'masaustu', 4)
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

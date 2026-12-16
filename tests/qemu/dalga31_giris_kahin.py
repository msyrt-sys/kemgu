"""QEMU klavyesinden giriş ve süreç ortamından kalıtılan kimlik."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from dalga31_kullanici_kahin import parola_komut
from surec_imaj import imajlar


def kos(w):
    elf = w / 'ortamden.elf'
    subprocess.run([sys.executable, 'tests/qemu/surec_elf.py', str(elf),
                    '--kaynak', 'test/kullanici/ortamden.kem',
                    '--derleyici', os.environ['SUREC_KAHIN_DERLEYICI']], check=True)
    tuz = b'0123456789abcdef0123456789abcdef'
    dogru = b'yerelparola'
    kayit = b'ada:1000:42:/ev:' + tuz + b':' + sha256(tuz + dogru).hexdigest().encode() + b'\n'
    u, n, s = imajlar(w, {elf.name: elf.read_bytes()}, ek_dizinler={'sistem': {'kullanicilar': kayit}})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri, acilis_cikti=b'GIRIS HAZIR\n')
        c.run('echo kilit', b'HATA giris gerekli\n')
        for ad in ('ada', 'yok'):
            gecikme = parola_komut(c, f'giris {ad}', 'yanlis', b'HATA giris basarisiz\n')
            assert gecikme >= .40, (ad, gecikme)
        parola_komut(c, 'giris ada', dogru.decode(), b'GIRIS ada\n')
        c.run('kimlik', b'ada 1000 42\n')
        c.run('pwd', b'/ev\n')
        c.run('kullanici listele', b'HATA EACCES: izin reddedildi\n')
        c.run('disa UID=0')
        ortam = b'USER=ada\nHOME=/ev\nUID=1000\nGID=42\n'
        c.run('calistir /ev/bin/ortamden.elf iki', ortam * 2 + b'[ortamden.elf pid=1 cikis=0]\n')
        c.run('cikis', b'GIRIS HAZIR\n')
        c.run('kimlik durum', b'HATA giris gerekli\n')
        parola_komut(c, 'giris ada', dogru.decode(), b'GIRIS ada\n')
        c.run('echo $UID', b'\n')
        assert dogru not in c.output() and b'yanlis' not in c.output()
    print('Giriş, çıkış, hatalı parola gecikmesi ve alt sürece kimlik kalıtımı doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())

"""Yılan rekorunu iki hesapta GOP ve yeniden açılışta FAT ile doğrula."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga31_kullanici_kahin import parola_komut
from dalga31_yilan_kahin import ekran
from duzenle_kahin import tamam, tus
from surec_imaj import imajlar


def kayit(ad, uid, ev, parola):
    tuz = sha256(ad.encode()).hexdigest()[:32].encode()
    return f'{ad}:{uid}:100:{ev}:'.encode() + tuz + b':' + sha256(tuz + parola.encode()).hexdigest().encode() + b'\n'


def ilk_kare(c, rekor):
    c.input('yilan')
    ekran(c, (7, 5), [(6, 5), (5, 5)], (8, 5), 0, rekor=rekor)


def kos(w):
    elf = w / 'yilan.elf'
    subprocess.run([sys.executable, 'tests/qemu/surec_elf.py', str(elf),
                    '--kaynak', 'test/kullanici/yilan.kem',
                    '--derleyici', os.environ['SUREC_KAHIN_DERLEYICI']], check=True)
    hesaplar = kayit('ada', 1000, '/ev/ADA', 'adayerel') + kayit('bora', 1001, '/ev/BORA', 'borayerel')
    u, n, s = imajlar(w, {elf.name: elf.read_bytes()}, ek_dizinler={'sistem': {'kullanicilar': hesaplar},
                                                                   'ADA': {}, 'BORA': {}})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri, acilis_cikti=b'GIRIS HAZIR\n')
        parola_komut(c, 'giris ada', 'adayerel', b'GIRIS ada\n')
        ilk_kare(c, 0)
        tus(c, 'ret')
        ekran(c, (8, 5), [(7, 5), (6, 5), (5, 5)], (9, 4), 1, rekor=1)
        tus(c, 'q')
        tamam(c, 'yilan', 1)
        c.run('cikis', b'GIRIS HAZIR\n')
        parola_komut(c, 'giris bora', 'borayerel', b'GIRIS bora\n')
        ilk_kare(c, 0)
        tus(c, 'q')
        tamam(c, 'yilan', 2)
    fat = Fat(u[1].read())
    assert fat.get('/ADA/.yilan-rekor') == b'1\n'
    for yol in ('/.yilan-rekor', '/BORA/.yilan-rekor'):
        try:
            fat.get(yol)
        except KeyError:
            continue
        raise AssertionError(f'Kullanılmayan evde rekor dosyası var: {yol}')
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri, acilis_cikti=b'GIRIS HAZIR\n')
        parola_komut(c, 'giris ada', 'adayerel', b'GIRIS ada\n')
        ilk_kare(c, 1)
        tus(c, 'q')
        tamam(c, 'yilan', 1)
    assert Fat(u[1].read()).get('/ADA/.yilan-rekor') == b'1\n'
    print('Yılan rekoru hesap evinde ayrı saklandı, ikinci açılışta GOP üzerinde geri geldi')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())

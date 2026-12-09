"""Düzenleyicide eşleşme onayı, çoklu geçmiş adımı ve kalıcı çıktı."""
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck
from duzenle_kahin import du_ekran, tamam, tus, yaz
from surec_imaj import imajlar


def degistir(c, eski, yeni, kip):
    tus(c, 'h', ctrl=True)
    yaz(c, f'{eski}\n{yeni}\n{kip}\n')


def kos(w):
    elf = w / 'duzenle.elf'
    subprocess.run([sys.executable, 'tests/qemu/surec_elf.py', str(elf),
                    '--kaynak', 'test/kullanici/duzenle.kem',
                    '--derleyici', os.environ['SUREC_KAHIN_DERLEYICI']], check=True)
    u, n, s = imajlar(w, {elf.name: elf.read_bytes()}, dosyalar={'duz.txt': b'ada\nada\nada'})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('bagla --yazilabilir usb0p2')
        yol = '/ev/veri/duz.txt'
        c.input('calistir /ev/bin/duzenle.elf /ev/veri/duz.txt')
        ilk = ['ada', 'ada', 'ada']
        du_ekran(c, yol, ilk, 0, 0)
        tus(c, 'f', ctrl=True)
        yaz(c, 'ada\n')
        du_ekran(c, yol, ilk, 1, 0, msg='  Bulundu')
        degistir(c, 'ada', 'yeni', 3)
        onay = '  E değiştir, H atla, Esc dur'
        du_ekran(c, yol, ilk, 0, 0, msg=onay)
        tus(c, 'h')
        du_ekran(c, yol, ilk, 1, 0, msg=onay)
        tus(c, 'e')
        du_ekran(c, yol, ['ada', 'yeni', 'ada'], 2, 0, True, onay)
        tus(c, 'e')
        kismi = ['ada', 'yeni', 'yeni']
        du_ekran(c, yol, kismi, 2, 4, True, '  Değiştirilen 2')
        tus(c, 'esc')
        yaz(c, 'u 2\n')
        du_ekran(c, yol, ilk, 1, 0, msg='  Geri alınan 2')
        tus(c, 'esc')
        yaz(c, 'y 2\n')
        du_ekran(c, yol, kismi, 2, 4, True, '  Yinelenen 2')
        degistir(c, 'yeni', 'silme', 3)
        du_ekran(c, yol, kismi, 1, 0, True, onay)
        tus(c, 'esc')
        du_ekran(c, yol, kismi, 1, 0, True, '  Değiştirilen 0')
        degistir(c, 'yeni', 'x', 2)
        tus(c, 'e')
        son = ['ada', 'x', 'x']
        du_ekran(c, yol, son, 2, 1, True, '  Değiştirilen 2')
        tus(c, 's', ctrl=True)
        du_ekran(c, yol, son, 2, 1, msg='  Kaydedildi')
        tus(c, 'q', ctrl=True)
        tamam(c, 'duzenle', 1)
    fsck(w, u[1], 'd31-duzelt')
    assert Fat(u[1].read()).get('/VERI/duz.txt') == b'ada\nx\nx'
    print('Onaylanan eşleşmeler, iki adımlı geri alma/yineleme ve FAT içeriği doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())

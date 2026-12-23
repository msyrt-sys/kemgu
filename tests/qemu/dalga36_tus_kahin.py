"""Fiziksel QEMU tuşlarını terminal çocuğunun bayt ızgarasıyla eşleştir."""

from surec_elf import CODEGEN
import os
from pathlib import Path
import shutil
import sys

from dalga33_pencere_kahin import boot, derle, ekran, imajlar, uygulamayi_kapat
from dalga36_terminal_kahin import satiri_bul
from surec_kahin import SurecConsole


GRUPLAR = (
    (('bracket_left', 'bracket_right', 'semicolon', 'i', ('apostrophe', 'shift'), 'comma', 'dot'),
     'ğüşıİöç'.encode()),
    (tuple((k, 'alt_r') for k in ('q', '3', '7', '0', '8', '9', 'minus', 'equal', 'bracket_right')),
     b'@#{}[]\\|~'),
    (tuple((k, 'ctrl') for k in 'cdzl'), b'\x03\x04\x1a\x0c'),
    (('up', 'down', 'left', 'right', 'home', 'end', 'pgup', 'pgdn'),
     b'\x1b[A\x1b[B\x1b[D\x1b[C\x1b[H\x1b[F\x1b[5~\x1b[6~'),
    (tuple(f'f{i}' for i in range(1, 7)), b'\x1bOP\x1bOQ\x1bOR\x1bOS\x1b[15~\x1b[17~'),
    (tuple(f'f{i}' for i in range(7, 13)), b'\x1b[18~\x1b[19~\x1b[20~\x1b[21~\x1b[23~\x1b[24~'),
    (('esc', 'backspace', 'tab', 'ret', 'x', 'y', 'z'), b'\x1b\x7f\t\rxyz'),
)


def kos(w, klavye, uygulamalar):
    usb, nvme, sata = imajlar(w, uygulamalar)
    with boot(w, usb[0], nvme, sata, klavye=klavye, i8042=klavye == 'ps2',
              ag_aygitlari=('-nic', 'none')) as (q, proc, seri):
        c = SurecConsole(w, q, proc, seri)
        bas = len(c.output())
        c.input('baslat masaustu terminal')
        ekran(c, ((1, 64, 64), (2, 192, 128)), 2, (0, 0), 'terminal açıldı', {1: ['> '], 2: ['> ']})
        c.input('cd /diskler/usb0p2/bin')
        c.input('calistir tusden.elf')
        satiri_bul(c, 'tus bekliyor')
        kalan = b''
        for tuslar, baytlar in GRUPLAR:
            for k in tuslar:
                c.vurus(k) if isinstance(k, str) else c.vurus(*k)
            kalan += baytlar
            while len(kalan) >= 8:
                satiri_bul(c, kalan[:8].hex())
                kalan = kalan[8:]
        assert not kalan
        satiri_bul(c, 'tus bitti')
        satiri_bul(c, '> ', sonra=250)
        uygulamayi_kapat(c, bas, 'baslat masaustu terminal')
        c.shutdown()
    print(f'TERMİNAL TUŞ OK {klavye}: Türkçe Q, AltGr, Ctrl, gezinme ve F1–F12', flush=True)


if __name__ == '__main__':
    w = Path(sys.argv[1]).resolve()
    assert sum(len(baytlar) for _, baytlar in GRUPLAR) == 112
    derleyici = CODEGEN
    konuk = w / 'tusden.kem'
    shutil.copyfile('tests/drivers/ekran/dalga36_tus_konuk.kem.in', konuk)
    elfler = {'masaustu.elf': os.environ.get('DALGA36_TERMINAL_KAYNAK', 'test/kullanici/masaustu.kem'),
              'tusden.elf': konuk}
    for dosya, kaynak in elfler.items():
        derle(derleyici, kaynak, w / dosya)
    uygulamalar = {dosya: (w / dosya).read_bytes() for dosya in elfler}
    for klavye in ('ps2', 'usb'):
        alt = w / klavye
        alt.mkdir()
        shutil.copytree(w / 'esp', alt / 'esp')
        shutil.copyfile(w / 'k.elf', alt / 'k.elf')
        kos(alt, klavye, uygulamalar)

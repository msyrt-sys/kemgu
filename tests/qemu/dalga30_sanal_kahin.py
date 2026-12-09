"""Alt+F1–F4, bağımsız ortam/komut geçmişi ve ekran geri kaydırma."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from psf_kahin import screendump
from surec_imaj import imajlar


def kos(w):
    metin = b''.join(f'Ekran satiri {i:03}\n'.encode() for i in range(72))
    u, n, s = imajlar(w, {}, dosyalar={'dolgu.txt': metin})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        def sec(no):
            c.vurus(f'f{no + 1}', 'alt')
            wait_for(p, lambda: c.sayi('ks_sanal_etkin') == no, seconds=6)

        def ekran():
            return screendump(q.f, w / 'sanal.ppm', q.response)

        c.run('ayarla AD=bir')
        c.run('cat /diskler/usb0p2/veri/dolgu.txt', metin)
        canli = ekran()
        c.vurus('pgup', 'shift')
        geri = ekran()
        assert geri != canli, 'birinci konsol kaymadı'
        for i, ad in enumerate(('iki', 'uc', 'dort'), 1):
            sec(i)
            c.run('echo $AD', b'\n')
            c.run(f'ayarla AD={ad}')
            c.run('echo $AD', ad.encode() + b'\n')
        sec(0)
        assert ekran() == geri, 'birinci konsol geri kaydırma konumunu kaybetti'
        c.run('echo $AD', b'bir\n')
        for i, ad in enumerate(('iki', 'uc', 'dort'), 1):
            sec(i)
            c.run('echo $AD', ad.encode() + b'\n')
            c.vurus('up')
            bas = seri.stat().st_size
            c.vurus('ret')
            wait_for(p, lambda: seri.read_bytes()[bas:] == ad.encode() + b'\nKABUK_HAZIR\n')
            c.expected = c.output()
        c.vurus('f5', 'alt')
        assert c.sayi('ks_sanal_etkin') == 3
    print('Dört sanal konsolun ortamı, komut geçmişi ve ekran kaydırması ayrık')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())

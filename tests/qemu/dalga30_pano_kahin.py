"""QMP klavyesi ile sanal konsollar arasında UTF-8 satır panosunu ölçer."""
from pathlib import Path
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar
from uefi_kabuk_kahin import keys


def kos(w):
    u, n, s = imajlar(w, {})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)

        def yaz(metin):
            for h in metin:
                k, shift = keys(h)
                c.vurus(k, 'shift' if shift else None)

        def komut_bitis(sonuc):
            c.vurus('ret')
            istem = b'KABUK_HAZIR\n'
            okunan = wait_for(p, lambda: x if (x := c.output()[len(c.expected):]).endswith(istem) else None,
                              seconds=5)
            assert okunan == sonuc + istem, (okunan, sonuc)
            c.expected += okunan

        def sec(no):
            c.vurus(f'f{no + 1}', 'alt')
            wait_for(p, lambda: c.sayi('ks_sanal_etkin') == no, seconds=6)

        c.vurus('v', 'ctrl', 'shift')
        c.run('echo bos', b'bos\n')
        yaz('ağaç')
        c.vurus('c', 'ctrl', 'shift')
        yaz('x')
        sec(1)
        yaz('echo ab')
        c.vurus('left')
        c.vurus('v', 'ctrl', 'shift')
        komut_bitis('aağaçb\n'.encode())

        sec(0)
        c.vurus('a', 'ctrl')
        c.vurus('k', 'ctrl')
        yaz('degismez')
        c.vurus('c', 'ctrl')
        sec(3)
        yaz('echo ')
        c.vurus('v', 'ctrl', 'shift')
        komut_bitis('ağaç\n'.encode())
        print('Pano: boş durum, Unicode, imleçte ekleme ve Alt+F4 geçti', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())

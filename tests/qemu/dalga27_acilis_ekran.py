"""Gerçek GOP çubuğunun evrelerini ve kalıcı açılış hatasını QMP ile ölç."""
import argparse
from pathlib import Path
import subprocess

from bekle import bekle, seri_oku
from dalga12_kahin import Console, boot
from erken_gop import kare
from surec_imaj import imajlar


def alan(q, w, nm, ad):
    p = w / 'acilis-alan.bin'
    q.call('pmemsave', {'val': nm[ad], 'size': 4, 'filename': str(p)})
    return int.from_bytes(p.read_bytes(), 'little')


def bar(q, w):
    gen, piksel = kare(q, w)
    return [piksel[(26*gen+x)*3:(26*gen+x)*3+3].hex() for x in (20, 84, 148, 212)]


def kos(w, hata):
    semboller = subprocess.check_output(['nm', '-n', w/'k.elf'], text=True).splitlines()
    nm = {l.split()[2]: int(l.split()[0], 16) for l in semboller if len(l.split()) == 3}
    usb, nvme, sata = imajlar(w, {})
    with boot(w, usb[0], nvme, sata, debug_cikis=not hata) as (q, p, seri):
        dolu, bos, kirmizi = '50d28c', '344063', 'f65764'
        if hata:
            bekle('ACPI hata çıktısı', lambda: seri_oku(seri),
                  lambda b: b'ACPI KAPI DENEMESI\n' in b, sure=25, surec=p)
            assert alan(q,w,nm,'erken_acilis_durum') == 257
            gen, once = kare(q,w)
            assert bar(q,w) == [kirmizi, bos, bos, bos]
            yazi = b''.join(once[(y*gen+8)*3:(y*gen+185)*3] for y in range(8,24))
            assert yazi.count(b'\xff\xff\xff') > 80 and yazi.count(bytes.fromhex('702027')) > 200
            assert q.call('query-status')['running'] and p.poll() is None
            assert kare(q,w)[1] == once
            print('ACILIS GOP kalıcı ACPI hatası OK', flush=True)
        else:
            bekle('ilk açılış evresi', lambda: seri_oku(seri),
                  lambda b: b'ACILIS_TSC devir 0\n' in b, sure=25, surec=p)
            def evre_gozle():
                renkler = bar(q,w)
                return renkler, seri_oku(seri)
            renkler, ham = bekle('GOP ilerleme çubuğu', evre_gozle,
                                lambda o: dolu in o[0] and set(o[0]) <= {dolu,bos}, sure=15, aralik=.002, surec=p)
            assert renkler == [dolu]*renkler.count(dolu) + [bos]*renkler.count(bos), renkler
            c = Console(w,q,p,seri)
            assert alan(q,w,nm,'erken_acilis_asamalar') == 31
            assert alan(q,w,nm,'erken_acilis_durum') == 5
            c.shutdown()
            print('ACILIS GOP aşamalar ve ilerleme çubuğu OK', renkler, flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('--hata', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.hata)

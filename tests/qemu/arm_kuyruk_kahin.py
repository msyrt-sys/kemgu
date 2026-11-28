"""Her açılışta iki çekirdeğin gerçekten iş aldığını ve kareler toplamını doğrular."""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys

from calisma_dizini import calisma_dizini

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from qemu_arm import hizlandirici, kos


def deger(veri, ad):
    es, = re.findall(rb'^' + ad + rb'=(\d+)\r?$', veri, re.M)
    return int(es)


def dene(elf, tur, hiz, smp):
    sonuc = Counter()
    en_az = [40, 40]
    with calisma_dizini(prefix='arm-kuyruk-') as td:
        for i in range(tur):
            seri = Path(td) / f'{i}.seri'
            try:
                kos(['-smp', str(smp), '-display', 'none', '-kernel', str(elf)], seri,
                    r'SMP QUEUE (OK|KISMI.*|FAIL.*)', 12, hiz=hiz)
                veri = seri.read_bytes()
                a, b = (deger(veri, ad) for ad in (b'cekirdek0 islenen', b'cekirdek1 islenen'))
                toplam = deger(veri, b'toplam')
                if a + b != 40 or toplam != sum(n*n for n in range(40)):
                    sonuc['HESAP'] += 1
                elif min(a, b) == 0 or b'SMP QUEUE KISMI' in veri:
                    sonuc['KISMI'] += 1
                elif b'SMP QUEUE OK' in veri.splitlines():
                    sonuc['OK'] += 1
                    en_az = [min(en_az[0], a), min(en_az[1], b)]
                else:
                    sonuc['HATA'] += 1
            except (OSError, ValueError, RuntimeError) as hata:
                print(f'{hiz} tur {i+1}: {hata}', file=sys.stderr)
                sonuc['HATA'] += 1
        print(f'ARM KUYRUK {hiz} smp={smp} tur={tur} OK={sonuc["OK"]} KISMI={sonuc["KISMI"]} '
              f'HESAP={sonuc["HESAP"]} HATA={sonuc["HATA"]} yeşil turlarda en az iş={en_az}', flush=True)
        if sonuc['OK'] != tur:
            raise RuntimeError('ARM kuyruk kapısı kırmızı')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('elf', type=Path)
    ap.add_argument('--tur', type=int, default=100)
    ap.add_argument('--smp', type=int, choices=(2, 4), default=2)
    ap.add_argument('--hiz', choices=('tcg', 'kvm', 'auto'))
    v = ap.parse_args()
    if v.tur < 1:
        ap.error('En az bir açılış gerekli')
    dene(v.elf.resolve(), v.tur, hizlandirici(v.hiz), v.smp)

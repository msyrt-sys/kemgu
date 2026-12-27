"""PXE kabuğundan masaüstünü aç, seri giriş ve dört bağımsız RGB özetiyle sına."""
import argparse
from pathlib import Path
import re
import sys

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK/d) for d in ('tools', 'tests/qemu', 'tests/drivers/uart',
                                     'tests/drivers/disk', 'tests/drivers/ag')]
from yuk.uzun107 import baglan, komut, dogrula
from masa_piksel import ILK, model, ozetler

IKI = (2, 80, 72)


def oturum(s, tur=1):
    komut(s, 'masaustu ac')
    try:
        veri = dogrula(s.bekle(b'MASAUSTU HAZIR ', sure=45)+s.bekle(b'\n', sure=5))
        hazir = re.search(rb'^MASAUSTU HAZIR (\d+)x(\d+)$', veri, re.M)
        if not hazir:
            raise ValueError(f'Ekran ölçüsü gelmedi {veri[-160:]!r}')
        print(hazir[0].decode())
        gen, yuk = map(int, hazir.groups())
        if not (640 <= gen <= 4096 and 480 <= yuk <= 2160):
            raise ValueError(f'Beklenmeyen ekran boyutu {gen}x{yuk}')

        def hedef(*pencereler):
            p = pencereler[-1]
            return ozetler(model(gen, yuk, pencereler, p[0]), gen, yuk, p)

        def denetle(v, beklenen):
            gelen = [a for a in v.splitlines() if a.startswith(b'EKRAN OZET')]
            if gelen != beklenen:
                raise ValueError(f'Ekran özeti {gelen!r}, beklenen {beklenen!r}')
            print(b'\n'.join(gelen).decode(), flush=True)

        def olay(k):
            komut(s, 'masa '+k, b'MASA KUYRUK\n')
            dogrula(s.bekle(b'MASA ISLENDI\n', sure=20))

        ilk, iki = hedef(ILK), hedef(ILK, IKI)
        denetle(komut(s, 'echo tek', b'\ntek\n'), ilk)
        komut(s, 'masa kayit ac', b'MASA KAYIT ACIK\n')
        try:
            for i in range(tur):
                # İlk menü öğesi terminal. İşaretçi, örneklenen alanlardan uzakta kalır.
                for bas in (0, 1, 0):
                    olay(f'fare 40 {yuk-13} {bas}')
                olay('fare 0 0 0')
                olay('tus 28 0 2 0')
                denetle(komut(s, 'ekran ozet'), iki)
                olay('tus 62 0 2 4')
                denetle(komut(s, 'ekran ozet'), ilk)
                print('Seri masaüstü turu', i+1, 'OK')
        finally:
            komut(s, 'masa kayit kapat', b'MASA KAYIT KAPALI\n')
    finally:
        komut(s, 'masaustu kapat')
        dogrula(s.bekle(sure=30))
    komut(s, 'sistem durum', b'KAYNAK surec fd soket 0 0 0\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seri', default='unix:build/seri.sock')
    p.add_argument('--gunluk', type=Path, required=True)
    p.add_argument('--tur', type=int, default=1)
    a = p.parse_args()
    if a.tur < 1:
        p.error('En az bir tur gerekli')
    with a.gunluk.open('x', encoding='utf-8') as log, baglan(a.seri, log) as seri:
        oturum(seri, a.tur)

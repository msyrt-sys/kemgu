"""PVH çekirdeğini son satırına kadar koşturur, sonra kapatır (D-1079).

Çekirdek sonunda hlt ile durur ve QEMU'yu kapatmaz. Eskiden `timeout 8` her koşumu sekiz
saniye bekletiyor, yüklü konakta ise çıktıyı ortasından kesiyordu. Süre artık yeni seri
satırı gelmeden geçen süredir. Kanıtların kendisi çıktıyı okuyan Makefile satırlarıdır.
"""
import argparse
from pathlib import Path
import re
import subprocess
import sys

from bekle import BeklemeAsimi, bekle, gozle, seri_oku


def kos(cikti, son, sonra, komut):
    cikti.unlink(missing_ok=True)
    desen = re.compile(son.encode(), re.M)
    with subprocess.Popen([*komut, '-serial', f'file:{cikti}'], stdin=subprocess.DEVNULL) as p:
        try:
            bekle(f'PVH son satırı {son}', lambda: seri_oku(cikti), desen.search,
                  sure=8, surec=p, ilerleme=len)
            if sonra:
                # Duran çekirdek yeni satır yazmaz. Kararı çıktıyı okuyan kanıt verir.
                gozle('PVH son satırdan sonrası', sonra, lambda: None, surec=p)
        finally:
            p.kill()


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('cikti', type=Path)
    a.add_argument('son', help='son satırın düzenli ifadesi')
    a.add_argument('--sonra', type=float, default=0, help='son satırdan sonra gözlenecek saniye')
    ayrac = sys.argv.index('--')
    v = a.parse_args(sys.argv[1:ayrac])
    try:
        kos(v.cikti, v.son, v.sonra, sys.argv[ayrac + 1:])
    except BeklemeAsimi as hata:
        raise SystemExit(f'FAIL: {hata}')

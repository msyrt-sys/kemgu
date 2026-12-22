"""H5 ölçütünü ham seri veya SOL JSONL kaydına uygula."""
import argparse
from pathlib import Path

from dayanim_olcut import cozumle, denetle
from seri_satir import satirlar


def incele(yol):
    ornekler = []
    for satir in satirlar(yol):
        if b'PANIK:' in satir or (ornekler and b'KEMGU EFI GIRIS' in satir):
            raise ValueError('panik veya yeniden açılış')
        if satir.startswith(b'DAYANIM'):
            ornekler.append(cozumle(satir))
    return denetle(ornekler)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('gunluk', type=Path)
    try:
        sonuc = incele(p.parse_args().gunluk)
    except (ValueError, OSError) as hata:
        print('DAYANIM RED', ' '.join(str(hata).splitlines()))
        return 1
    print('DAYANIM OK', sonuc)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

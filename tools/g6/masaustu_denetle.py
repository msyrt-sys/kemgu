"""Tek bir imzalı açılışın H5 ve H6 seri kayıtlarını denetle."""
import argparse
from pathlib import Path
import re

from kapi_denetle import denetle, kurallar
from seri_satir import satirlar

TABLO = Path(__file__).with_name('masaustu_beklenen.tsv')


def incele(yol, qemu=False, tam_hd=False):
    rapor = denetle(satirlar(yol), qemu)
    if tam_hd:
        from masa_tam import kayit
        kayit(satirlar(yol))
        return rapor
    kurallar76 = kurallar(TABLO)
    beklenen = [d for d, tur, _ in kurallar76 if tur == 'beklenen']
    yasak = [d for d, tur, _ in kurallar76 if tur == 'yasak']
    if len(beklenen) != 6:
        raise ValueError('GOP, hazır satırı ve dört bölge gerekli')
    _, hazir_deseni, *bolgeler = beklenen
    kalan = list(beklenen)
    hazir = False
    sira = 0
    for no, ham in enumerate(satirlar(yol), 1):
        if not ham.endswith(b'\n'):
            raise ValueError(f'{no}. satır yarım')
        s = ham.rstrip(b'\r\n').decode('utf-8', errors='replace')
        if any(d.search(s) for d in yasak):
            rapor.yasak.append(f'{no}: {s}')
        for d in beklenen:
            if d.search(s) and d in kalan:
                kalan.remove(d)
        if s.startswith('MASAUSTU HAZIR'):
            if hazir or not hazir_deseni.fullmatch(s):
                raise ValueError(f'{no}. satırda ikinci veya geçersiz hazır')
            hazir = True
        if s.startswith('EKRAN OZET'):
            if not hazir or not bolgeler[sira].fullmatch(s):
                raise ValueError(f'{no}. satırda sıra veya özet yanlış')
            sira = (sira+1) % 4
    if sira:
        raise ValueError('yarım ekran özeti grubu')
    rapor.eksik.extend(d.pattern for d in kalan)
    return rapor


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('gunluk', type=Path)
    p.add_argument('--tam-hd', action='store_true')
    p.add_argument('--qemu', action='store_true')
    a = p.parse_args()
    try:
        rapor = incele(a.gunluk, a.qemu, a.tam_hd)
    except (ValueError, OSError, re.error) as hata:
        p.exit(2, f'{hata}\n')
    print(rapor.ozet())
    return int(bool(rapor.eksik or rapor.yasak))


if __name__ == '__main__':
    raise SystemExit(main())

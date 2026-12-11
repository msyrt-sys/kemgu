"""Sabotaj kaydının bölüm sırasını ve ara koşum notlarını denetle."""
import argparse
from pathlib import Path
import re

KOK = Path(__file__).resolve().parents[2]
BOLUMLER = {31: 19, 33: 18, 34: 17, 35: 19, 36: 19}
ILK_EK = {36: 0}


def dogrula(envanter, ilerleme, *, dalga=31, bolum_sayisi=19):
    _, baslik, kalan = envanter.partition(f'\n## Dalga {dalga}\n')
    assert baslik, f'Dalga {dalga} envanteri eksik'
    tablo = kalan.partition('\n## ')[0]
    satirlar = re.findall(r'^\|\s*(Ek )?(\d+)\s*\|\s*[^|]+\|\s*[^|]+\|$', tablo, re.M)
    ana = [int(n) for ek, n in satirlar if not ek]
    ek = [int(n) for tur, n in satirlar if tur]
    assert ana == list(range(1, bolum_sayisi + 1)), (f'Dalga {dalga} bölüm sırası', ana)
    ek_notlar = [int(n) for n in re.findall(r'^## Ek (\d+)\.', ilerleme, re.M)]
    ilk = ILK_EK.get(dalga, 1)
    assert ek == ek_notlar == list(range(ilk, ilk + len(ek))), (f'Dalga {dalga} ek bölümleri', ek, ek_notlar)
    ara = re.findall(r'^## Ara tam takım (\d+)$', ilerleme, re.M)
    assert ara == ['5', '10', '15'], ('Zorunlu ara tam takımlar', ara)
    print(f'Dalga {dalga} envanteri doğrulandı, {len(ana)} bölüm ve {len(ek)} ek')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dalga', nargs='?', type=int, choices=BOLUMLER, default=31)
    dalga = parser.parse_args().dalga
    dogrula((KOK / 'belgeler/KEMGU_OS_Sabotaj_Envanteri.md').read_text(encoding='utf-8'),
            (KOK / f'docs/drivers/codex{dalga}_ilerleme.md').read_text(encoding='utf-8'),
            dalga=dalga, bolum_sayisi=BOLUMLER[dalga])

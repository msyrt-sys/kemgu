"""Dalga 31 sabotaj kaydının bölüm sırasını ve ara koşum notlarını denetle."""
from pathlib import Path
import re

KOK = Path(__file__).resolve().parents[2]


def dogrula(envanter, ilerleme):
    _, baslik, tablo = envanter.partition('\n## Dalga 31\n')
    assert baslik, 'Dalga 31 envanteri eksik'
    satirlar = re.findall(r'^\|\s*(Ek )?(\d+)\s*\|\s*[^|]+\|\s*[^|]+\|$', tablo, re.M)
    ana = [int(n) for ek, n in satirlar if not ek]
    ek = [int(n) for tur, n in satirlar if tur]
    assert ana == list(range(1, 20)), ('Dalga 31 bölüm sırası', ana)
    ek_notlar = [int(n) for n in re.findall(r'^## Ek (\d+)\.', ilerleme, re.M)]
    assert ek == ek_notlar, ('Dalga 31 ek bölümleri', ek, ek_notlar)
    ara = re.findall(r'^## Ara tam takım (\d+)$', ilerleme, re.M)
    assert ara == ['5', '10', '15'], ('Zorunlu ara tam takımlar', ara)
    print(f'Dalga 31 envanteri doğrulandı, {len(ana)} bölüm ve {len(ek)} ek')


if __name__ == '__main__':
    dogrula((KOK / 'belgeler/KEMGU_OS_Sabotaj_Envanteri.md').read_text(encoding='utf-8'),
            (KOK / 'docs/drivers/codex31_ilerleme.md').read_text(encoding='utf-8'))

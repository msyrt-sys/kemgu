"""Tam takımın ortak sessizlik bütçesi ve konağa özgü ölçüm geçmişi."""
import json
import os
from pathlib import Path
import platform
import sys

sys.path.append(str(Path(__file__).resolve().parents[2] / 'tools/kapi'))
from kilitli import kilit_al


def ayir(istek):
    """Beklemeden ÖNCE düş. Paralel kapılar aynı saniyeleri harcayamaz."""
    if not (d := os.getenv('KEMGU_SURE_DIZINI')):
        return min(istek, 12)
    yol = Path(d) / 'butce'
    with kilit_al(yol.with_suffix('.lock')):
        kalan = int(yol.read_text()) if yol.exists() else 300
        # Son CPU örneği ve uyanma payı dahil yukarıdan sınırla.
        pay = min(kalan, 15, int(istek) + 3)
        yol.write_text(str(kalan - pay))
        return max(0, pay - 3)


def kaydet(kapi, neden, deger):
    durum = 'OLCULEMEDI' if neden else 'OLCULDU'
    satir = f'{durum} {kapi} {neden or "sessiz"} {deger}'
    print(satir, flush=True)
    if d := os.getenv('KEMGU_SURE_DIZINI'):
        yol = Path(d) / 'olcum.tsv'
        with kilit_al(yol.with_suffix('.lock')), yol.open('a', encoding='utf-8') as f:
            print(satir, file=f)


def ozet(dizin, gecmis):
    # Aynı kapının iki derleyicisinden biri bile eksikse takım başına bir kez say.
    yol = dizin / 'olcum.tsv'
    satirlar = yol.read_text(encoding='utf-8').splitlines() if yol.exists() else []
    gorulen = {s.split()[1] for s in satirlar}
    eksik = {s.split()[1] for s in satirlar if s.startswith('OLCULEMEDI ')}
    with kilit_al(gecmis.with_suffix('.lock')):
        sonuc = dizin / 'ozet.json'
        if not sonuc.exists():
            sayac = json.loads(gecmis.read_text()) if gecmis.exists() else {}
            for ad in gorulen:
                sayac[ad] = sayac.get(ad, 0) + 1 if ad in eksik else 0
            tmp = gecmis.with_suffix('.tmp')
            tmp.write_text(json.dumps(sayac))
            tmp.replace(gecmis)
            sonuc.write_text(json.dumps(sayac))
        sayac = json.loads(sonuc.read_text())
    print(f'Ölçülemeyen kapı sayısı {len(eksik)}/{len(gorulen)}')
    for ad in sorted(eksik):
        print(f'  {ad} art arda {sayac[ad]} takım')
    kirmizi = sorted(ad for ad in eksik if sayac[ad] >= 5)
    if kirmizi:
        raise RuntimeError(f'En az beş takımda ölçülemedi: {kirmizi}')


if __name__ == '__main__':
    durum = Path(os.environ.get('XDG_STATE_HOME') or Path.home()/'.local/state')
    dizin = Path(os.environ['KEMGU_SURE_DIZINI'])
    dizin.mkdir(parents=True, exist_ok=True)
    ozet(dizin, durum / 'kemgu' / f'sure-{platform.node()}.json')

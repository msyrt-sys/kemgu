"""İki çekirdek IR'ının işlev adlarını ve dönüş ABI'lerini karşılaştırmaya hazırlar."""
from pathlib import Path
import re
import sys


def oku(yol):
    kayitlar = []
    tipler = {}
    for satir in yol.read_text(encoding='utf-8').splitlines():
        tip = re.fullmatch(r'(%[\w.]+) = type (\{[^{}%]*\})', satir)
        if tip:
            tipler[tip[1]] = tip[2]
        islev = re.match(r'define (.+?) @([^ (]+)\(', satir)
        if islev:
            kayitlar.append((islev[2], islev[1]))
        elif satir.startswith('define '):
            raise ValueError(f'Okunamayan işlev bildirimi ({yol}): {satir}')
    if not kayitlar:
        raise ValueError(f'{yol} içinde işlev tanımı bulunamadı')
    return kayitlar, tipler


def yaz(yol, kayitlar, tipler, diger):
    satirlar = []
    for ad, tip in kayitlar:
        karsi = diger.get(ad, '')
        # İki adlandırılmış türün adı da önemlidir. Yalnız bir taraf LLVM'in
        # gövde yazımını seçmişse dönüş alanlarını açık biçimde karşılaştır.
        if tip.startswith('{') or karsi.startswith('{'):
            tip = tipler.get(tip, tip)
            tip = re.sub(r'\s+', '', tip)
        satirlar.append(f'define {tip} @{ad}\n')
    yol.write_text(''.join(sorted(satirlar)), encoding='utf-8')


if __name__ == '__main__':
    sol, sag = map(Path, sys.argv[1:])
    a, at = oku(sol)
    b, bt = oku(sag)
    yaz(sol.with_suffix('.d'), a, at, dict(b))
    yaz(sag.with_suffix('.d'), b, bt, dict(a))

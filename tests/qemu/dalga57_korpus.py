"""Dalga 57 konuk zinciri ve clang karşılaştırması."""
from pathlib import Path
import sys

from dalga55_korpus import kos

YENI = ['cg_kesirli_double', 'cg_kesirli32_negatif_literal', 'cg_kesirli_dizi',
        'cg_kesirli_metin', 'cg_kesirli_ustel']
EK = {
    'kesir': '''işlev main() -> tam32 {
    değişken i: tam32 = 7;
    değişken a: kesirli64 = i olarak kesirli64;
    değişken b: kesirli32 = 7.0;
    yazdir_metin(kesirli_metin(a / 3.0));
    ver (b * 6.0) olarak tam32;
}''',
    'dilim': '''işlev main() -> tam32 {
    değişken x: kesirli64 = 0.0;
    değişken i: tam32 = 0;
    iken i < 500000 { x = x + 0.25; i = i + 1; }
    yazdir_metin(kesirli_metin(x));
    ver (x / 3125.0) olarak tam32;
}''',
}


def kaynaklar(w):
    yollar = [Path('test/cg_korpus', ad + '.kem') for ad in YENI]
    for ad, kaynak in EK.items():
        p = w / (ad + '.kem')
        p.write_text(kaynak, encoding='utf-8')
        yollar.append(p)
    return yollar


if __name__ == '__main__':
    w = Path(sys.argv[1]).resolve()
    kos(w, Path(sys.argv[2]), kaynaklar(w), {})

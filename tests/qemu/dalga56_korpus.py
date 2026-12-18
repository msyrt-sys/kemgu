"""Dalga 55 disk ve clang kâhinini yeni kabul edilen programlara uygula."""
from pathlib import Path
import sys

from dalga55_korpus import kos

YENI = [
    'cg7a_birlestir', 'cg7a_esit', 'cg7a_metin_donus', 'cg7a_param_bayt',
    'cg7a_turkce', 'cg7a_uzunluk',
]
EK = {
    'metin': '''işlev main() -> tam32 {
    değişken m: metin = metin_birlestir("Türk", "çe");
    yazdir_metin(m);
    yazdir_metin(metin_kes(m, 1, 2));
    yazdir_metin(metin_kes(m, -1, 40));
    yazdir_metin(metin_kes(m, 55, 3));
    eğer metin_esit(m, "Türk") { ver 1; }
    ver metin_uzunluk(m);
}''',
}
RED = {
    'kirp': 'işlev main() -> tam32 { ver metin_uzunluk(metin_kirp(" abc ")); }',
}


def kaynaklar(w):
    yollar = [Path('test/cg_korpus', ad + '.kem') for ad in YENI]
    for ad, metin in EK.items():
        yol = w / (ad + '.kem')
        yol.write_text(metin, encoding='utf-8')
        yollar.append(yol)
    return yollar


if __name__ == '__main__':
    w = Path(sys.argv[1]).resolve()
    kos(w, Path(sys.argv[2]), kaynaklar(w), RED)

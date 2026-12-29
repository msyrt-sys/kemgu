"""İki tek işlemcili TCG oturumu. JSON satırları standart çıktıda."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import cekirdek
import masa
from kiyas import oranlar
from hazirla import cekirdek as derle


def kos():
    if not __debug__:
        raise RuntimeError('Ölçümde Python doğrulamaları açık olmalı')
    bas = monotonic()
    sonuc = {}

    def kaydet(ad, komut, **alanlar):
        assert ad not in sonuc and komut > 0, (ad, komut)
        sonuc[ad] = dict(komut=komut, **alanlar)
        print(json.dumps({'is': ad, **sonuc[ad]}, ensure_ascii=False), flush=True)

    with TemporaryDirectory(dir='build', prefix='h173-') as td:
        w = Path(td).resolve()
        derle(w)
        masa.kos(w, kaydet)
        cekirdek.kos(w, kaydet)
    print('Alt sınıra oran', json.dumps(oranlar(sonuc)))
    print(f'HIZ173 {len(sonuc)} kayıt, {monotonic()-bas:.2f} sn. TCG süresi donanım hızı değildir.')
    return sonuc


if __name__ == '__main__':
    kos()

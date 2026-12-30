"""Aynı HTTP kaynağını sağlam ve bozuk biçimleriyle çalıştır."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag196')
from boz import boz


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    kod = Path('drivers/ag/http.kem').read_text(encoding='utf-8')
    test = Path(__file__).with_suffix('.kem.in').read_text(encoding='utf-8')
    with TemporaryDirectory(dir='build', prefix='s271-') as td:
        boz(Path(td), 'http271', kod+'\n'+test, [
            ('bag_ad', '0,10,"connection",doğru', '0,10,"connection",yanlış', 11),
            ('bag_ayrac', 'http_bayt(s,10)==58 ve ', '', 13),
            ('boy_ad', '0,i,"content-length",doğru', '0,i,"content-length",yanlış', 14),
            ('boy_ayrac', ' ve http_bayt(s,14)==58', '', 15),
        ])

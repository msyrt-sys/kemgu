"""ARM ağ kapısı. Zaman yerine konuk komutlarını ve teldeki kesitleri say."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from boz import kos
from olcum import AG, konuk, program
from surec_elf import derle


def yuva(w, imaj):
    kaynak = w/'tut.kem'
    kaynak.write_bytes(Path('tests/ag196/yuva.kem.in').read_bytes())
    derle('build/codegen', kaynak, w/'tut.elf', arm=True)
    with kabuk_ac(w/'t', imaj, dosyalar={'bin': {'tut.elf': (w/'tut.elf').read_bytes()}},
                  ek=('-no-reboot',), ag=AG) as (c, q, _):
        for _ in range(2):
            b = c.komut('baslat tut ana', sure=20)
            kod = c.komut('sonuc')
            print(b, kod)
            assert b == b'32 OK\n' and kod == b'0\n'


def sinir(ag, adet):
    # Python: ceil(32768/1460)=23, 8*ceil(4096/1460)=24.
    # Bir ek kısa kesite izin ver. Taban 90 binin üstünde.
    return 23 <= adet <= 25 and 0 < ag <= 30000*adet


def ana():
    imaj = Path('build/kem_os.img')
    os.environ['KEMGU_ARM_HIZ'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='a196-') as d:
        w = Path(d).resolve()
        yuva(w, imaj)
        ag, adet = konuk(w, imaj, program(w, False), None, True)
        assert sinir(ag, adet), (ag, adet)
        assert not sinir(30000*adet+1, adet)
        assert not sinir(ag, 26) and not sinir(ag, 22) and not sinir(0, adet)
    kos()
    print('AG196 OK')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    ana()

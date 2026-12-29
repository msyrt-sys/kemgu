"""İlk ve ikinci başlatmanın tamamında fiziksel istekleri say."""
from pathlib import Path
import os
import struct
import sys
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from kapi import io
from olc import programlar
from yas115 import Sayac


def yuklenen(b):
    ph, = struct.unpack_from('<Q', b, 32)
    boy, adet = struct.unpack_from('<HH', b, 54)
    return sum(struct.unpack_from('<Q', b, ph+i*boy+32)[0] for i in range(adet)
               if struct.unpack_from('<I', b, ph+i*boy)[0] == 1)


def dene(w, imaj, program):
    iz = Sayac(w, imaj.with_suffix('.elf'))
    with kabuk_ac(w/'q', imaj, dosyalar={'bin': {'bos.elf': program}},
                  ek=('-no-reboot', *iz.ek)) as (c, q, _):
        for i in range(2):
            ilk = io(q)
            once = iz.oku()
            c.komut('baslat bos', b'')
            komut = sum(iz.fark(once).values())
            fark = io(q)-ilk
            c.komut('sonuc', b'0\n')
            print('ELF', i+1, imaj, komut, dict(fark), flush=True)
            if i == 0:
                # Yükleyici yalnız bellek bölümlerini okur, simge tablosunu değil.
                assert yuklenen(program) <= fark['rd_bytes'] <= len(program)+4096
            else:
                assert not fark and 0 < komut < 1500000


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    os.environ['KEMGU_ARM_HIZ'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='elf197-') as td:
        w = Path(td).resolve()
        dene(w, Path(sys.argv[1] if len(sys.argv)>1 else 'build/kem_os.img'), programlar(w)['bos.elf'])

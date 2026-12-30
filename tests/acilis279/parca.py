"""İkinci 64 KiB parçasında hem kopuk hem de yer değiştirmiş FAT zinciri."""
import struct

from arm_ramfb_kahin import kabuk_ac
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga43_arm import EK
from gorunum139 import baslik
from masa100 import ODAK, hucre
from masa103 import Masa
from surec_imaj import dosyali_fat


def sinama(w, c, m):
    esp, veri = w/'esp.fat', w/'veri.fat'
    dosyali_fat(esp, {})
    dosyali_fat(veri, {'bin': {'masaustu.elf': m.read_bytes()},
                      'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}})
    b = bytearray(veri.read_bytes())
    f = Fat(b)
    ilk, boy, _ = f.get('/BIN')['masaustu.elf']
    assert f.spc == 1 and boy > 4*65536
    # FAT32 için 65536//512 = 128 küme. İkinci ve dördüncü dilimleri değiştir.
    adim = 65536//512
    bas, = struct.unpack_from('<H', b, 14)
    def bag(k, son):
        for ofset in (bas*512, bas*512+len(f.fat)):
            struct.pack_into('<I', b, ofset+4*k, son)

    for kopuk in (True, False):
        if kopuk:
            bag(ilk+adim, 0x0fffffff)
        else:
            bag(ilk+adim, ilk+adim+1)
            for i, j in ((1, 3), (4, 2), (3, 1), (2, 4)):
                bag(ilk+i*adim-1, ilk+j*adim)
            a = (f.first+ilk-2+adim)*512
            z = a+2*65536
            b[a:a+65536], b[z:z+65536] = b[z:z+65536], b[a:a+65536]
            assert Fat(b).get('/BIN/masaustu.elf') == m.read_bytes()
        veri.write_bytes(b)
        disk = w/'deney.img'
        gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])
        with kabuk_ac(w/('kisa' if kopuk else 'parcali'), c.with_suffix('.img'),
                      True, disk=disk, ek=EK) as (seri, q, _):
            if kopuk:
                hata = seri.komut('baslat masaustu oturum')
                assert b'kisa zincir' in hata, hata
            else:
                seri.yaz(b'baslat masaustu oturum\n')
                hucre(Masa(w, seri, q, c), *baslik(), 'Terminal 1', arka=ODAK)
    print('PARCA279 OK kısa zincir ve parçalı ELF')

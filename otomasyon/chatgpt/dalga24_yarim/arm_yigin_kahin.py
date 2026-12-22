"""ARM kullanıcısının yığın sınırını, FAR ve L3 girdileriyle ölçer."""
import argparse
from pathlib import Path
import struct

from arm_deney_derle import deney_derle
from arm_smp_kahin import makine
from bekle import bekle
from qemu_arm import hizlandirici
from smp_kahin import bellek, sayac, semboller


def kos(w, derleyici):
    imaj = deney_derle(w, 'arm_yigin_konuk.kem', derleyici=derleyici)
    sim = semboller(imaj.with_suffix('.elf'))
    with makine(w, imaj, Path('build/kem_user.elf'), 2, hizlandirici(), 3) as (q, p, seri):
        bekle('ARM yığın süreçleri bitti', seri.read_bytes, lambda b: b'ARM YIGIN SON' in b,
              sure=12, surec=p)
        q.call('stop')
        d = sayac(q, w, sim['kap_etkin'])
        sonuclar = list(struct.iter_unpack('<20Q', bellek(q, w, d+4224, 320)))
        taban = 0x421f0000
        esr = (1 << 64)-sonuclar[0][5]
        far = sonuclar[0][19]
        assert esr >> 26 == 0x24 and esr & 0x7f == 0x47 and far == taban-16, ('ARM yığın ESR/FAR', esr, far)
        assert [r[3] for r in sonuclar] == [4, 4] and sonuclar[1][5] == 0, sonuclar
        for r in sonuclar:
            pte = r[14]+((taban-0x42000000)//4096-1)*8
            koruma, ilk_yigin = struct.unpack('<2Q', bellek(q, w, pte, 16))
            assert koruma == 0 and ilk_yigin & 3 == 3, ('ARM yığın koruma PTE', koruma, ilk_yigin)
        print(f'ARM YIGIN/QMP ESR={esr:#x} FAR={far:#x} diğer süreç çıkış=0')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici', type=Path)
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici)

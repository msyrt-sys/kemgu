"""Bilet sırasını ve her işlemcinin payını paylaşılan sayacın dışında doğrular."""
from pathlib import Path
import re
import struct
from time import monotonic

from arm_deney_derle import deney_derle
from arm_smp_kahin import cpu_aff, makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from smp_kahin import bellek, sayac, semboller
from qemu_arm import hizlandirici


def dene(imaj, hiz, gic, n):
    sim = semboller(imaj.with_suffix('.elf'))
    with calisma_dizini(prefix='arm-kilit-') as td:
        w = Path(td)
        with makine(w, imaj, Path('build/kem_user.elf'), n, hiz, gic) as (q, p, seri):
            bas = monotonic()
            try:
                bekle('ARM bilet kilidinin son sayacı', seri.read_bytes,
                      lambda s: re.search(rb'^ARM KILIT (?:SAYAC [0-9a-f]+|.* HATA)\r?\n', s, re.M),
                      sure=20, surec=p)
            finally:
                q.call('stop')
                alan = sayac(q, w, sim['kas_kayitlar'])
                k = sayac(q, w, sim['kak_deney_alani'])
                if alan and k:
                    ham = bellek(q, w, alan, 512*n)
                    satir = list(struct.iter_unpack('<64Q', ham))
                    biten = [r[36] for r in satir]
                    yazim = sum(r[37] for r in satir)
                    toplam = sayac(q, w, k+64)
                    print(f'ARM KILIT {hiz} v{gic} n={n} sayaç={toplam} yerel yazım={yazim} '
                          f'kayıp={yazim-toplam} Atomic={sayac(q,w,k+40)} biten={biten} süre={monotonic()-bas:.3f} sn', flush=True)
            assert alan and k and len(cpu_aff(q, w, sim)) == len(q.call('query-cpus-fast')) == n
            es = re.search(rb'^ARM KILIT SAYAC ([0-9a-f]+)\r?$', seri.read_bytes(), re.M)
            assert es and int(es[1],16) == toplam == yazim == n * 2048
            assert biten == [2048]*n and sayac(q, w, k+96) == 1
            assert [r[38] for r in satir[1:]] == list(range(n-1, 0, -1))
            assert sayac(q, w, k+104) == n-1
            assert sayac(q, w, k) == sayac(q, w, k+8) == toplam
            biletler = struct.iter_unpack('<Q', bellek(q, w, k+256, toplam*8))
            assert all(ticket == (i,) for i, ticket in enumerate(biletler)), 'Bilet sırası bozuldu'


if __name__ == '__main__':
    with calisma_dizini(prefix='arm-kilit-derle-') as td:
        imaj = deney_derle(Path(td), 'arm_kilit_konuk.kem')
        for hiz in ['tcg'] + (['kvm'] if hizlandirici() == 'kvm' else []):
            for n in (2,4,8):
                dene(imaj, hiz, 3 if hiz == 'kvm' else 2, n)

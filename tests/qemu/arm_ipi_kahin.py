"""İki ardışık SGI'yi tüm kaynak/hedef çiftlerinde ve duruş sonrasında doğrular."""
from pathlib import Path
from statistics import median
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
    with calisma_dizini(prefix='arm-ipi-') as td:
        w = Path(td)
        with makine(w, imaj, Path('build/kem_user.elf'), n, hiz, gic) as (q, p, seri):
            def konuk():
                # Seri yalnız sonda dolar. Verilen yanıtların toplamı arada ilerlemeyi gösterir.
                b, alan = seri.read_bytes(), sayac(q, w, sim['kas_kayitlar'])
                ham = bellek(q, w, alan, 512*n) if alan else b''
                return b, alan, sum(r[45] for r in struct.iter_unpack('<64Q', ham))

            kayit, _, _ = bekle('SGI yanıt ve duruş', konuk,
                                   lambda d: b'ARM SGI DURUS' in d[0].splitlines() or b'HATA' in d[0],
                                   sure=12, aralik=.05, surec=p, ilerleme=lambda d: (len(d[0]), d[2]))
            alan = sayac(q, w, sim['kas_kayitlar'])

            def oku():
                return list(struct.iter_unpack('<64Q', bellek(q, w, alan, 512*n)))

            if b'ARM SGI DURUS' not in kayit:
                q.call('stop')
                print(f'SGI hata: {kayit!r}, çağrı/yanıt={[(r[44],r[45]) for r in oku()]}', flush=True)
                raise AssertionError('SGI tamamlanmadı')
            assert f'ARM SGI CIFT {n*n}'.encode() in kayit.splitlines()
            assert len(cpu_aff(q,w,sim)) == len(q.call('query-cpus-fast')) == n
            duran = bekle('her CPU kendi duruş kesmesini işledi', oku,
                          lambda rows: all(r[46] == 1 for r in rows), sure=2, surec=p)
            ilk = [r[16] for r in duran]
            bas = monotonic()

            def duruyor():
                assert [r[16] for r in oku()] == ilk, 'Duruş sonrası tık ilerledi'
                return monotonic()-bas >= .10

            bekle('duruş sonrası on PPI dönemi', duruyor, sure=2, surec=p)
            q.call('stop')
            assert all(r[44] == r[45] == r[43] == 2*n for r in duran)
            if gic == 2:
                assert len(set(r[31] for r in duran)) == n
            f = duran[1][19]
            tablo = sayac(q, w, sim['kai_sonuclar'])
            gecikme = [v*1e6/f for v, in struct.iter_unpack('<Q', bellek(q,w,tablo,16*n*n))]
            # Üst sınırı konuk koyar (kas_ipi_cagir, 1 sn koşan süre). Duvar gecikmesi yalnız ölçümdür.
            assert min(gecikme) > 0, gecikme
            print(f'ARM SGI {hiz} v{gic} n={n} çift={n*n} gidiş-dönüş={2*n*n} '
                  f'µs min/medyan/maks={min(gecikme):.1f}/{median(gecikme):.1f}/{max(gecikme):.1f} '
                  f'duran={len(duran)}', flush=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='arm-ipi-derle-') as td:
        imaj = deney_derle(Path(td), 'arm_ipi_konuk.kem')
        for hiz, gic in [('tcg',2), ('tcg',3)] + ([('kvm',3)] if hizlandirici() == 'kvm' else []):
            for n in (2,4,8):
                dene(imaj, hiz, gic, n)

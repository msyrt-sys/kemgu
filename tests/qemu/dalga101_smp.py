"""QMP'den her işçinin bekleme nedeni ve ilerlemesini izle."""
from pathlib import Path
import struct
from time import monotonic

from arm_smp_kahin import makine, cpu_aff
from bekle import bekle
import gorev_bellek_kahin as gb
from smp_kahin import bellek, sayac, semboller


def kos(n, imaj, hiz, tur):
    sim = semboller(imaj.with_suffix('.elf'))
    with gb.calisma_dizini(prefix='d101-smp-') as td:
        w = Path(td)
        with makine(w, imaj, Path('build/kem_user.elf'), n, hiz, 3, netdev=None) as (q,p,seri):
            assert sorted(c['cpu-index'] for c in q.call('query-cpus-fast')) == list(range(n))
            durum = ('başlangıç', 'bilet kilidi', 'semafor', 'bariyer', 'bitti')
            son, an = None, monotonic()

            def izle():
                nonlocal son, an
                a = sayac(q, w, sim['kas_kayitlar'])
                if not a:
                    return None
                kayit = list(struct.iter_unpack('<64Q', bellek(q,w,a,n*512)))
                yeni = [r[36] for r in kayit]
                if yeni != son:
                    son, an = yeni, monotonic()
                if monotonic()-an > 10:
                    raise AssertionError([(i, durum[r[35]], r[36], r[37]) for i,r in enumerate(kayit)])
                return seri.read_bytes()

            bekle('işçiler', izle, lambda s: s and b'GB SON' in s, sure=180, aralik=.1, surec=p)
            q.call('stop')
            assert len(set(cpu_aff(q,w,sim))) == n
            a = sayac(q,w,sim['kas_kayitlar'])
            kayit = list(struct.iter_unpack('<64Q', bellek(q,w,a,n*512)))
            k = kayit[0][34]
            bilet, sunulan, *_, izin, kilit, sem = struct.unpack('<11Q', bellek(q,w,k,88))
            assert bilet == sunulan == sum(r[38] for r in kayit) >= n*tur
            assert izin == 1 and kilit == sem == n*tur
            derinlik = struct.unpack(f'<{n}Q', bellek(q,w,k+96,8*n))
            assert all(128 <= d < 16384 for d in derinlik), derinlik
            print('BSP/AP yığın (bayt)', derinlik, flush=True)
            assert all(r[35:38] == (4,tur,tur) and r[34] == k and r[38] >= tur for r in kayit)
            sonuc = f'KILIT {n*tur} SEMAFOR {n*tur} BARIYER {tur}\nGB SON\n'
            assert seri.read_bytes().replace(b'\r', b'').endswith(sonuc.encode())
            print(hiz,n,sonuc.strip(), 'bilet', bilet, flush=True)


def matris(hiz=None, tur=100000):
    if hiz is None:
        hiz = 'kvm' if gb.kvm_var() else 'tcg'
    with gb.calisma_dizini(prefix='d101-k-') as td:
        w = Path(td)
        ortak = Path(gb.__file__).with_name('gorev_bellek_konuk.kem').read_text(encoding='utf-8')
        kaynak = Path(__file__).with_suffix('.kem').read_text(encoding='utf-8')
        kaynak += Path(__file__).with_name('dalga101_arm.kem').read_text(encoding='utf-8')
        ek = w/'ek.kem'
        ek.write_text(ortak.split('// --- HEAP ---')[0]+f'sabit D101_TUR: tam64={tur};\n'+kaynak,
                      encoding='utf-8')
        imaj = gb.derle(w,'arm',konuk=ek)
        for n in (2,4):
            kos(n, imaj,hiz,tur)


if __name__ == '__main__':
    matris()

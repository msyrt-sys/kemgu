"""SVC 61 ve EL0/EL1 süreç yığınları. Desen yalnız deney imajına girer."""
import struct
from pathlib import Path
from tempfile import TemporaryDirectory

from arm_deney_derle import deney_derle
from arm_smp_kahin import makine, cpu_aff
from bekle import bekle
from qemu_arm import hizlandirici
from smp_kahin import bellek, sayac, semboller


def derle(w):
    t = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    for eski, yeni in [
        ('kul_kap_svc(13,kim,0);', '''eğer kim!=pid { kul_kap_svc(13,-3,0); }
    kul_kap_svc(13,kul_masa102(pid*8),0);'''),
        ('kap_sifir(pa,4096);', 'memset(pa olarak *tam8,165,4096);'),
        ('değişken sp: tam64 = y+16384-816;', '''memset(y olarak *tam8,165,16384);
    değişken sp: tam64 = y+16384-816;''')
    ]:
        assert t.count(eski) == 1, eski
        t = t.replace(eski, yeni)
    kaynak = w/'yigin.kem'
    kaynak.write_text(t, encoding='utf-8')
    return deney_derle(w, 'masa102_el0.kem', derleyici=Path('build/codegen'), cekirdek=kaynak)


def derinlik(b):
    # İlk değişmiş sekizli. Tamamı desen kalan yığın ölçülmüş sayılmaz.
    i = next(i for i in range(0, len(b), 8) if b[i:i+8] != b'\xa5'*8)
    assert i >= 4096, i
    return len(b)-i


def kos(w, imaj, n):
    w.mkdir()
    sim = semboller(imaj.with_suffix('.elf'))
    with makine(w, imaj, Path('build/kem_user.elf'), n, hizlandirici(), 3, netdev=None) as (q, p, seri):
        b = bekle('EL0', seri.read_bytes, lambda b: b'MASA102 SON' in b, sure=20, surec=p)
        q.call('stop')
        assert b.count(b'MASA102 SON') == 1
        assert len(q.call('query-cpus-fast')) == len(set(cpu_aff(q, w, sim))) == n
        assert sayac(q, w, sim['kas_adet']) == n
        d = sayac(q, w, sim['kap_etkin'])
        olcum = []
        for pid in range(1, 5):
            r = struct.unpack('<20Q', bellek(q, w, d+4224+(pid-1)*160, 160))
            assert r[3] == 4 and r[6] == r[1] and r[8] == pid and r[17] == 16, r
            # -1 desteklenmeyen çağrı. ABI eklenirse bu kaydı yeniden değerlendir.
            assert r[5] == 2**64-1, ('SVC 61', r[5])
            sayfalar = struct.unpack('<16Q', bellek(q, w, r[14]+(512-16)*8, 128))
            assert all(v & 3 == 3 for v in sayfalar)
            el0 = derinlik(b''.join(bellek(q, w, v & 0x0000fffffffff000, 4096) for v in sayfalar))
            el1 = derinlik(bellek(q, w, r[15], 16384))
            assert el1 >= 816
            olcum.append((el0, el1))
        assert all(a[0] < b[0] for a, b in zip(olcum, olcum[1:])), olcum
        print(f'ARM {n} CPU, PID 1–4 OK, SVC 61 = -1, EL0/EL1 bayt {olcum}')


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='y102-') as td:
        w = Path(td).resolve()
        imaj = derle(w)
        for n in (2, 4):
            kos(w/str(n), imaj, n)

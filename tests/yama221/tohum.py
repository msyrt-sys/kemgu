"""1667'deki tek ihlali kaldırınca aynı programın denetimden geçtiğini göster."""
from pathlib import Path
import subprocess
import sys


def tanik(arac, dizin, cg):
    # Yalnız geçici kopyayı içe al. Bu betik her defasında ayrı süreçte çağrılır.
    sys.path.insert(0, arac)
    import uretken_karma as karma
    from uretken_bozuk import ACIK_IHLAL

    for kacin in [(*karma.ACIK, *ACIK_IHLAL), ()]:
        u, _ = karma.uret(1667, True, kacin)
        dosyalar = karma.demet([u], 'p')
        ihlal = u.bozuk_n.yaz()
        if sum(s.count(ihlal) for s in dosyalar.values()) != 1:
            raise RuntimeError('Tek ihlal bekleniyor')
        for boz, bek in [(True, 'T001'), (False, 'OK')]:
            for ad, s in dosyalar.items():
                if not boz:
                    s = s.replace(ihlal, '')
                (dizin / f'{ad or "p"}.kem').write_text(s, encoding='utf-8', newline='')
            c = subprocess.run([cg, '--checkdump', dizin / 'p.kem'], check=True,
                               capture_output=True, timeout=10)
            if [s.split('\t')[0] for s in c.stdout.decode().splitlines()] != [bek]:
                raise RuntimeError(f'1667 için {bek} bekleniyordu, gelen {c.stdout!r}')


if __name__ == '__main__':
    tanik(sys.argv[1], Path(sys.argv[2]), sys.argv[3])

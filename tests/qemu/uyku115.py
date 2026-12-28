"""İki vCPU'da PID 2 yalnız AP'de hesap yaparken BSP'nin çalışma payı."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic_ns
import sys

from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from sabotaj104 import imaj, degistir
from smp_kahin import sayac, semboller
from surec_elf import derle
from yas115 import bellek_bekle


def olc(w, img, veri, ad):
    sim = semboller(img.with_suffix('.elf'))
    bellek_bekle()
    with kabuk_ac(w/'vm', img, dosyalar=veri, ek=('-smp', '2', '-no-reboot')) as (c, q, _):
        def oku(a):
            return sayac(q, w, sim[a] if isinstance(a, str) else a)

        cpular = {v['cpu-index']: Path('/proc')/str(v['thread-id'])/'schedstat'
                  for v in q.call('query-cpus-fast')}
        assert set(cpular) == {0, 1} and oku('kas_adet') == 2
        c.komut('baslat yanki109', b'')
        c.komut('baslat yanki109 &', b'pid=2\n')
        r, = [r for i in range(8) if (r := oku(oku('ael_isler')+8*i))]
        bekle('AP ilk dilim', lambda: oku(r+32) >= 5, surec=c.surec)
        assert oku(oku(r+144)+96) == 2

        def ornek():
            return [monotonic_ns(), *(int(cpular[i].read_text(encoding='ascii').split()[0])
                                      for i in (0, 1)), oku(r+32), oku('kem_tik')]

        a = ornek()
        bekle('AP yüz dilim', lambda: oku(r+32) >= a[3]+100, surec=c.surec, sure=30)
        b = ornek()
        sn, bsp, ap, dilim, tik = [y-x for x, y in zip(a, b)]
        print(ad, 'BSP %', round(bsp*100/sn, 3), 'AP %', round(ap*100/sn, 3),
              'dilim', dilim, 'tık', tik, flush=True)
        assert ap > 0 and tik > 0 and dilim >= 100
        c.komut('echo dene', b'dene\n')
        c.komut('sonlandir %2', b'')
        assert b'SONLANDIRILDI' in c.komut('bekle %2')
        assert oku('ael_bos') == 3584 and not oku('ael_dolu')
        assert not oku(oku('kas_kayitlar')+512+264)
        return bsp/sn


def dene(w, kip):
    elf = w/'yanki109.elf'
    bellek_bekle()
    derle('build/codegen', Path('tests/qemu/yanki109.kem'), elf, arm=True)
    veri = {'bin': {elf.name: elf.read_bytes()}}
    img = Path('build/kem_os.img').resolve()
    pay = olc(w, img, veri, kip)
    if kip != 'once':
        assert pay < .2, ('BSP dönerek bekliyor', pay)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='uy115-') as td:
        dene(Path(td).resolve(), sys.argv[1])

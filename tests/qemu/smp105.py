"""Dört gerçek istisna kaynağı, sekiz adres alanı, 25 kez geri dönüş."""
from pathlib import Path
import shutil
import struct
import sys
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from arm_tlb_kahin import yayin_dogrula
from bekle import bekle
from smp_kahin import arm_fdler, bellek, sayac, semboller
from surec_elf import derle


def kos(w, img, derleyici, tur=25):
    elf = w/'smp105.elf'
    derle(derleyici, Path('tests/qemu/smp105.kem'), elf, arm=True)
    veri = {'bin': {elf.name: elf.read_bytes()}, '': {'veri.txt': b'KEMGU'}}
    sim = semboller(img.with_suffix('.elf'))
    yayin_dogrula(img.with_suffix('.elf'))
    with kabuk_ac(w/'vm', img, dosyalar=veri, ek=('-no-reboot', '-smp', '4')) as (c, q, _):
        def oku(a):
            return sayac(q, w, a if isinstance(a, int) else sim[a])

        def tablo():
            p = oku('ael_isler')
            if not p:
                return []
            return [r for r in struct.unpack('<8Q', bellek(q, w, p, 64)) if r]

        def fdler():
            return sum(len(arm_fdler(q, w, r)[1]) for r in tablo())

        def hazir():
            xs = tablo()
            return len(xs) == 8 and all(oku(r+96) and oku(oku(r+96)+16) == 7 for r in xs)

        assert oku('kas_adet') == 4 and not tablo() and fdler() == 0
        for i in range(tur):
            pidler = range(i*8+1, i*8+9)
            for pid in pidler:
                c.komut('baslat smp105 &', f'pid={pid}\n'.encode())
            bekle('Sekiz ELF', hazir, surec=c.surec)
            q.call('stop')
            try:
                xs = tablo()
                cpular = sorted(oku(oku(r+144)+96) for r in xs)
                assert cpular == [1, 1, 2, 2, 3, 3, 4, 4], ('işlemciler', cpular)
                assert len({oku(r+8) >> 48 for r in xs}) == 8
                assert oku('ael_dolu') == 255 and fdler() == 8
                assert 0 < oku('ael_bos') < 3584
            finally:
                q.call('cont')
            for pid in pidler:
                c.komut(f'sonlandir %{pid}', b'')
                cevap = c.komut(f'bekle %{pid}')
                assert b'SONLANDIRILDI' in cevap, (pid, cevap)
            assert fdler() == 0 and not tablo() and oku('ael_dolu') == 0
            assert oku('ael_bos') == 3584 and not any(bellek(q, w, oku('ael_sahip'), 3584*8))
            print((i+1)*8, 'ELF, CPU', cpular, 'FD 0 → 8 → 0, boş çerçeve 3584')


if __name__ == '__main__':
    if not shutil.which('qemu-system-aarch64'):
        print('ATLANDI (qemu-system-aarch64 yok): smp105')
    else:
        with TemporaryDirectory(dir='build', prefix='smp105-') as tmp:
            kos(Path(tmp).resolve(), Path('build/kem_os.img').resolve(), sys.argv[1])

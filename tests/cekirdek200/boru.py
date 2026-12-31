"""Derlemesi uzun iki olumsuz imaj, yalnız ayrı komutla çalışır."""
from pathlib import Path
from tempfile import TemporaryDirectory

from ag_arm_derle import derle
from arm_ramfb_kahin import kabuk_ac
from boz import degistir
from olc import programlar
from olc200 import oku


def dene(w):
    s = oku(Path('build/kem_os_comb.kem'))
    fd = oku(Path('runtime/mimari/arm64/kem_fd_hw.kem'))
    assert fd in s
    elf = programlar(w, ('sinir',))
    for ad, once, sonra in [
        ('temel', '', ''),
        ('hizali', 'kg_oku64(kaynak+j+24)', 'kg_oku64(kaynak+j+16)'),
        ('hizasiz', 'kis_buf_oku8(k,7)', 'kis_buf_oku8(k,6)'),
    ]:
        imaj = Path('build/kem_os.img')
        if once:
            src = w/(ad+'.kem')
            src.write_text(degistir(s, once, sonra), encoding='utf-8', newline='')
            imaj = derle(w/ad, 'build/kemgu', src)
        with kabuk_ac(w/('q'+ad), imaj, dosyalar={'bin': elf}, ek=('-no-reboot',)) as (c, q, _):
            assert len(q.call('query-cpus-fast')) == 1
            c.komut('baslat sinir', b'')
            kod = c.komut('sonuc')
            print(ad, kod, flush=True)
            assert kod == (b'46\n' if once else b'0\n')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='boru200-') as td:
        dene(Path(td).resolve())

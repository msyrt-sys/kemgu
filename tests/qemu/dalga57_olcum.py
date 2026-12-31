"""Aynı IR için konak nesne üretimini ve konuktaki ilk redde kadar ölçümü kaydet."""
from statistics import median
import subprocess
import time

from surec_elf import kullanici_bayraklari


def clang_olc(w, d, hedef, tam):
    # Normal konak derlemesindeki gibi tanımla çakışan bildirimleri ayıkla.
    dosya = w / 'olc.ll'
    dosya.write_bytes(subprocess.check_output(['awk', '-f', 'test/strip_defined_declares.awk'], input=tam))
    hedef_o = w / 'olc.o'
    sureler, rss = [], []
    for _ in range(3):
        bas = time.monotonic_ns()
        subprocess.run(['/usr/bin/time', '-f', '%M', '-o', w / 'rss', 'clang', '-target',
                        hedef + '-unknown-none', '-Wno-override-module', '-ffreestanding', '-O0',
                        *kullanici_bayraklari(hedef == 'aarch64'), '-c', '-x', 'ir', dosya, '-o', hedef_o], check=True)
        sureler.append((time.monotonic_ns() - bas) / 1e6)
        rss.append(int((w / 'rss').read_text()))
        assert hedef_o.read_bytes().startswith(b'\x7fELF')
    print('CLANG57', d, hedef, len(tam), round(median(sureler), 2), 'ms', median(rss), 'KiB RSS',
          hedef_o.stat().st_size, 'bayt nesne', flush=True)


def tik_olc(once, ilk, son, sonra):
    """10 ms çözünürlükte aynı tik içindeki işi, durmuş saatten ayır."""
    assert once <= ilk <= son <= sonra and once < sonra, (once, ilk, son, sonra)
    return (son - ilk) * 10


def konuk_olc(d, hedef, olcumler, alt, sinir, *, tikler=None):
    assert len(olcumler) == 3, olcumler
    if tikler is not None:
        assert hedef == 'x86_64' and len(tikler) == len(olcumler)
        assert [tik_olc(*t) for t in tikler] == [s for s, _ in olcumler]
        print('KONUK57 tik (QMP, giriş, ret, QMP)', tikler, '0 ms = aynı tik (<10 ms)')
    for sure, tepe in olcumler:
        assert (sure > 0 or (sure == 0 and tikler is not None)) and sure < 5000, sure
        assert alt <= tepe <= sinir, tepe
    print('KONUK57', d, hedef, olcumler, 'medyan ms ve tepe bayt',
          round(median(s for s, _ in olcumler), 3), max(t for _, t in olcumler), flush=True)

"""Aynı IR için konak nesne üretimini ve konuktaki ilk redde kadar ölçümü kaydet."""
from statistics import median
import subprocess
import time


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
                        '-mgeneral-regs-only', '-c', '-x', 'ir', dosya, '-o', hedef_o], check=True)
        sureler.append((time.monotonic_ns() - bas) / 1e6)
        rss.append(int((w / 'rss').read_text()))
        assert hedef_o.read_bytes().startswith(b'\x7fELF')
    print('CLANG57', d, hedef, len(tam), round(median(sureler), 2), 'ms', median(rss), 'KiB RSS',
          hedef_o.stat().st_size, 'bayt nesne', flush=True)


def konuk_olc(d, hedef, olcumler, alt, sinir):
    assert len(olcumler) == 3, olcumler
    for sure, tepe in olcumler:
        assert 0 < sure < 5000 and alt <= tepe <= sinir, (sure, tepe)
    print('KONUK57', d, hedef, olcumler, 'medyan ms ve tepe bayt',
          round(median(s for s, _ in olcumler), 3), max(t for _, t in olcumler), flush=True)

"""Yalnız çekirdeğin eski özel sayaçlarını, piksel özetlerini ve
bozmalarını sınayan tarihsel deneyler için bağımsız bir konuk üret.
Normal ARM imajını ve ELF masaüstü kapılarını değiştirme.
"""
import atexit
import os
from urun208 import anahtar, depo, ortak
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil


def metin(kaynak=Path('build/kem_os_comb.kem')):
    s = kaynak.read_text(encoding='utf-8')
    ek = Path(__file__).with_suffix('.kem.in').read_text(encoding='utf-8')
    dal, govde = ek.split('// --- gövdeler ---\n')
    for eski, yeni in [('    eğer bm_esit(cmd,"yilan") {', dal+'    eğer bm_esit(cmd,"yilan") {'),
                       ('işlev arf_masa_baytlar(', govde+'\nişlev arf_masa_baytlar('),
                       ('eğer arf_adres==0 { ver; }\n        eğer arf_kalan>0',
                        'eğer arf_adres==0 veya arf_masa_bildiriyor { ver; }\n        eğer arf_kalan>0')]:
        assert s.count(eski) == 1, eski
        s = s.replace(eski, yeni)
    return s


def yaz(w, kaynak=Path('build/kem_os_comb.kem')):
    w.mkdir(exist_ok=True, parents=True)
    yol = w/'ramfb_eski.kem'
    yol.write_text(metin(kaynak), encoding='utf-8')
    return yol


EKLER = ('boot/kabuk_yardim.dat', 'boot/kilavuz.dat')


def paylasilabilir(kaynak):
    if os.environ.get('KEMGU_CEKIRDEK_ONBELLEK') == '0':
        return False
    for yol in EKLER:
        kaynak = kaynak.replace(f'.incbin "{yol}"', '')
    return '.incbin' not in kaynak.lower() and '.include' not in kaynak.lower()


def imaj(derleyici='build/codegen'):
    from ag_arm_derle import derle
    d = Path(shutil.which(derleyici) or derleyici)
    kok = Path('build').resolve()
    with TemporaryDirectory(dir=kok, prefix='rf-') as td:
        w = Path(td)
        kaynak = yaz(w)
        if not paylasilabilir(kaynak.read_text(encoding='utf-8')):
            # Çağıran img ve yanındaki ELF'i iş bitene kadar birlikte kullanır.
            gecici = TemporaryDirectory(dir=kok, prefix='rf-ozel-')
            atexit.register(gecici.cleanup)
            return derle(Path(gecici.name), d, kaynak)
        girdiler = [kaynak, 'build/bm_a64_start.o', 'linker/bare-metal-aarch64.ld',
                    'test/strip_defined_declares.awk', 'tests/qemu/ag_arm_derle.py',
                    *EKLER]
        ad = anahtar('ramfb', (d, 'awk', 'clang', 'llvm-nm', 'llvm-objcopy', 'ld.lld'),
                     girdiler, ('arm64', '-O2'))
        dosyalar = ('kem_os.img', 'kem_os.elf')

        def uret(ara):
            derle(w, d, kaynak)
            for isim in dosyalar:
                (w/isim).rename(ara/isim)

        hedef = ortak(depo(), ad, dosyalar, uret)
        print('Tarihsel RAMFB deneyi', hedef.name, flush=True)
        return hedef/'kem_os.img'

"""Yalnız çekirdeğin eski özel sayaçlarını, piksel özetlerini ve
bozmalarını sınayan tarihsel deneyler için bağımsız bir konuk üret.
Normal ARM imajını ve ELF masaüstü kapılarını değiştirme.
"""
from functools import lru_cache
from hashlib import sha256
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


@lru_cache(None)
def imaj(derleyici='build/codegen'):
    from ag_arm_derle import derle
    d = Path(shutil.which(derleyici) or derleyici)
    kok = Path('build').resolve()
    with TemporaryDirectory(dir=kok, prefix='rf-') as td:
        w = Path(td)
        kaynak = yaz(w)
        ozet = sha256()
        for p in [kaynak, d, Path('build/bm_a64_start.o'), Path('linker/bare-metal-aarch64.ld'),
                  Path('test/strip_defined_declares.awk'), Path('tests/qemu/ag_arm_derle.py')]:
            ozet.update(p.read_bytes())
        # İçe aktarılan modüller değişince birleşik birim aynı kalabilir.
        for p in sorted(Path('drivers').rglob('*.kem')):
            ozet.update(p.read_bytes())
        hedef = kok/('ramfb-eski-'+ozet.hexdigest()[:20])
        if not hedef.exists():
            derle(w, d, kaynak)
            alt = w/'imaj'
            alt.mkdir()
            for ad in ('kem_os.img', 'kem_os.elf'):
                (w/ad).rename(alt/ad)
            try:
                alt.rename(hedef)
            except OSError:
                if not hedef.is_dir():
                    raise
        print('Tarihsel RAMFB deneyi', hedef.name, flush=True)
        return hedef/'kem_os.img'

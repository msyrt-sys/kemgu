"""Bozmaları yalnız geçici çekirdeklere uygula. Derleme hatası kanıt sayılmaz."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import ag_arm_derle
from durum import CODEGEN, arac, arm_kos, hazirla

BAS = Path('boot/start_aarch64.S')


def tek(s, once, sonra):
    if s.count(once) != 1 or once == sonra:
        raise ValueError(once)
    return s.replace(once, sonra)


def bagla(w, s):
    w.mkdir()
    asm = w/'bas.S'
    asm.write_text(s, encoding='utf-8', newline='')
    nesne, elf, img = (w/('bas.'+ek) for ek in ('o', 'elf', 'img'))
    subprocess.run([arac('clang'), '-target', 'aarch64-unknown-none', '-c', asm, '-o', nesne], check=True)
    subprocess.run([arac('ld.lld'), '-m', 'aarch64linux', '-T', 'linker/bare-metal-aarch64.ld',
                    '--defsym=__kem_yukleme_tabani=0x40080000', '--gc-sections', '-o', elf,
                    'build/kem_os_routed.o', nesne], check=True)
    subprocess.run([arac('llvm-objcopy'), '-O', 'binary', elf, img], check=True)
    return img


def dene(w):
    elf = hazirla(w, True)
    s = BAS.read_text(encoding='utf-8')
    # SVC ve IRQ aynı makroyu kullanır. q18 ve q19'u kaydetmeyen makro
    # ilk çağrıdan sonra eski (sıfır) çifti geri yüklemelidir.
    for kod, once, sonra in [
            (32, 'stp q18, q19, [sp, #560]', 'nop'),
            (33, 'msr fpcr, x9\n    msr fpsr, x10', 'nop\n    msr fpsr, x10')]:
        img = bagla(w/str(kod), tek(s, once, sonra))
        assert arm_kos(w/f'q{kod}', elf, img) == kod
        print('BOZ205 yakalandı', kod, once)
    # Boş belleğin tesadüfen sıfır gelmesini önle. İki imajın tek farkı
    # sıfırlamanın son 832 baytı kapsaması (816 bayt ve hizalama payı).
    kaynak = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    once = 'kap_sifir(d,boy); kak_kur(d,10);\n    kg_yaz64(d+72,1); kg_yaz64(d+120,i+32);'
    for kod, boy in [(0, 'boy'), (31, 'boy-832')]:
        p = w/f'kirli{kod}.kem'
        yeni = 'kg_yaz64(((d+boy)&(~15))-816+272,205);\n    '+once.replace('(d,boy)', f'(d,{boy})')
        p.write_text(tek(kaynak, once, yeni), encoding='utf-8', newline='')
        img = ag_arm_derle.derle(w/str(kod), CODEGEN, p)
        assert arm_kos(w/f'q{kod}', elf, img) == kod
        print('BOZ205 kirli yuva', boy, kod)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='b205-') as td:
        dene(Path(td).resolve())

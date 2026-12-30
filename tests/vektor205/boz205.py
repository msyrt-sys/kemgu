"""Bozmaları yalnız geçici çekirdeklere uygula. Derleme hatası kanıt sayılmaz."""
import os
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory

import ag_arm_derle
from durum import CODEGEN, arac, arm_kos, hazirla, pc_kos
from imaj197 import HARNESS, bagla as pc_bagla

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


def dene_pc(w):
    elf = hazirla(w, False)
    pc_bagla(w/'saglam')
    s = (w/'saglam/dosya197.kem').read_text(encoding='utf-8')
    # FXSAVE64 alanında XMM0 ofseti 160. Son çiftin iki düşük yarısını
    # geçersiz kıl. Diğer deneyde yalnız MXCSR geri dönüşünü engelle.
    ilk = 'memset(p olarak *tam8,0,512);\n    // İlk dilimde'
    for kod, once, sonra in [
            (0, ilk, 'kxm_y64(p+160,205);\n    '+ilk),
            (31, ilk, 'kxm_y64(p+160,205);\n    '+ilk.replace(',512)', ',160)')),
            (32, 'fxsave64 ($0)\nfninit', 'fxsave64 ($0)\nmovq $$0, 384($0)\nmovq $$0, 400($0)\nfninit'),
            (33, 'fxrstor64 ($0)', 'fxrstor64 ($0)\nldmxcsr 512($0)')]:
        d = w/f'pc{kod}'
        d.mkdir()
        p = d/'dosya197.kem'
        p.write_text(tek(s, once, sonra), encoding='utf-8', newline='')
        subprocess.run(['bash', HARNESS], check=True, env=dict(os.environ, UEFI_CALISMA_DIZINI=str(d),
                       UEFI_KAYNAK=str(p), KEMGU_TAHLIYE='1', UEFI_YALNIZ_DERLE='1'))
        assert pc_kos(d/'q', elf, d) == kod
        print('BOZ205 PC', kod)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='b205-') as td:
        if '--pc' in sys.argv:
            dene_pc(Path(td).resolve())
        else:
            dene(Path(td).resolve())

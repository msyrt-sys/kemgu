"""Ortak havuzun x86_64 makine kodunu ve tek kural bozma sonuçlarını denetle."""
from pathlib import Path
import subprocess
import tempfile

D = Path(__file__).parent
X = Path('tests/drivers/hiz174')


def oku(p):
    return p.read_text(encoding='utf-8')


def kos(w, kaynak, beklenen, deney=None):
    p = w/'test.kem'
    p.write_text(kaynak + '\n' + (deney or oku(D/'yokla.kem.in')), encoding='utf-8', newline='')
    ir = subprocess.check_output(['build/kemgu', '--llvm', '--mimari', 'x86_64-none', p])
    cc = ['clang', '-target', 'x86_64-unknown-none', '-mgeneral-regs-only', '-ffreestanding']
    subprocess.run(cc + ['-O2', '-Wno-override-module', '-c', '-x', 'ir', '-', '-o', w/'test.o'],
                   input=ir, check=True)
    subprocess.run(['ld.lld', '-T', w/'deney.ld', '--oformat=binary', '-o', w/'bios.bin',
                    w/'bas.o', w/'test.o'], check=True)
    r = subprocess.run(['qemu-system-x86_64', '-accel', 'tcg', '-display', 'none', '-nodefaults',
                        '-no-reboot', '-m', '64', '-device', 'isa-debug-exit,iobase=0xf4,iosize=1',
                        '-bios', w/'bios.bin'], timeout=8)
    assert r.returncode == 2*beklenen+1, (beklenen, r.returncode)


def hazirla(w):
    # Dalga 174 uzun kip girişi. Deney dönüşünü doğrudan QEMU'ya ilet.
    bas = oku(X/'sifir.S').split('  mov $0x10fff8,%edi')[0] + """
  call dene193
  out %al,$0xf4
  hlt
.global kdl_panik
kdl_panik:
  mov $63,%al
  out %al,$0xf4
  hlt
.section .reset,"ax"
.code16
  ljmp $0xf000,$0
  .fill 11,1,0
"""
    subprocess.run(['clang', '-target', 'x86_64-unknown-none', '-x', 'assembler', '-c', '-',
                    '-o', w/'bas.o'], input=bas.encode(), check=True)
    (w/'deney.ld').write_text(oku(X/'sifir.ld').replace('*(.text*)', '*(.text*) *(.rodata*)'), encoding='utf-8', newline='')


def dene():
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    s = oku(Path('runtime/kem_dosya_onbellek.kem'))
    with tempfile.TemporaryDirectory(dir='build', prefix='do193-') as td:
        w = Path(td)
        hazirla(w)
        kos(w, s, 0)
        kurallar = [('do_al(a+8)==bag', 'doğru', 3), ('i==n {', 'i<=n {', 4),
                    ('do_al(p+8)!=no', 'yanlış', 8), ('do_al(p)!=do_al(a)', 'yanlış', 9),
                    ('ofs+n!=do_al(a+24)', 'yanlış', 10)]
        for i, ad in enumerate(('bag', 'yazim', 'aygit', 'nesil', 'uid', 'gid')):
            kurallar.append((f'do_al(h+{16+8*i})!={ad}', 'yanlış', 13+i))
        for once, sonra, kod in kurallar:
            ilk, ayir, son = s.partition('işlev do_yazildi(')
            assert ilk.count(once) == 1, once
            kos(w, ilk.replace(once, sonra)+ayir+son, kod)
            print('KIRMIZI', once, kod)
        print('X86_64 HAVUZ OK', len(kurallar))


if __name__ == '__main__':
    dene()

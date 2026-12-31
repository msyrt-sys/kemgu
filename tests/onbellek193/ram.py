"""Sabit yerleşimli ana çekirdekten bağımsız küçük RAM deneyi."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from qemu_arm import kos


def dene():
    d = Path(__file__).parent
    with TemporaryDirectory(dir='build', prefix='ram193-') as td:
        w = Path(td)
        kaynak = w/'ram.kem'
        # Çekirdek ayırıcısının gerçek serbest liste ve bump kodu.
        heap = Path('runtime/kem_heap.kem').read_text(encoding='utf-8')
        heap = (heap[:heap.index('çıplak işlev malloc(')]
                + heap[heap.index('çıplak işlev kem_heap_ayir('):heap.index('çıplak işlev free(')])
        kaynak.write_text(heap + Path('runtime/kem_dosya_onbellek.kem').read_text(encoding='utf-8')
                          + (d/'ram.kem.in').read_text(encoding='utf-8'), encoding='utf-8', newline='')
        ir = subprocess.check_output(['build/kemgu', '--llvm', '--mimari', 'arm64', kaynak])
        cc = ['clang', '-target', 'aarch64-unknown-none', '-ffreestanding', '-mgeneral-regs-only']
        subprocess.run(cc + ['-O2', '-Wno-override-module', '-c', '-x', 'ir', '-', '-o', w/'ram.o'],
                       input=ir, check=True)
        subprocess.run(cc + ['-c', d/'ram.S', '-o', w/'bas.o'], check=True)
        subprocess.run(['ld.lld', '-Ttext=0x40080000', '-o', w/'ram.elf', w/'bas.o', w/'ram.o'], check=True)
        kos(['-kernel', str(w/'ram.elf'), '-m', '64', '-display', 'none', '-nic', 'none', '-no-reboot'],
            w/'seri', '0', 8, hiz='tcg')
        assert (w/'seri').read_bytes() == b'0\n'
        print('ARM64 64 MiB OK, 32 sayfa, 224 tahliye, 8 MiB ek tahsis')


if __name__ == '__main__':
    dene()

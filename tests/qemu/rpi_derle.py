"""Ürün yazılımı eklemeden KEMGU ARM64 ham Pi imajı oluştur."""
from pathlib import Path
import subprocess
import re
import sys


def derle(w, derleyici):
    return pi_derle(w, derleyici, deney=False)


def pi_derle(w, derleyici, *, deney):
    from rpi_kuyruk_derle import kuyruk_derle
    kaynak = w / 'pi.kem'
    kaynak.write_text('\n'.join(Path(ad).read_text(encoding='utf-8') for ad in [
        'runtime/kem_heap.kem', 'runtime/kem_dtb.kem', 'runtime/mimari/arm64/kem_kesif.kem',
        'runtime/mimari/arm64/rpi/kesif.kem', 'runtime/mimari/arm64/rpi/smp.kem',
        'runtime/mimari/arm64/kem_gic_hw.kem', 'runtime/mimari/arm64/rpi/gic.kem',
        'runtime/mimari/arm64/rpi/kesme.kem', 'runtime/mimari/arm64/rpi/video.kem', 'runtime/mimari/arm64/rpi/sd.kem', 'runtime/mimari/arm64/rpi/fat.kem',
        'runtime/mimari/arm64/rpi/dwc2.kem', 'runtime/mimari/arm64/rpi/seri.kem',
        'runtime/mimari/arm64/rpi/kabuk.kem'
    ]), encoding='utf-8')
    # Pi kabuğu çıplak donanım işlevleriyle tek bir ARM64 birimidir.
    subprocess.run(['build/kemgu', '--check', '--mimari', 'arm64', kaynak], check=True)
    ham, ir = w/'ham.ll', w/'pi.ll'
    with ham.open('wb') as f:
        subprocess.run([derleyici, '--llvm', '--mimari', 'arm64', kaynak], stdout=f, check=True)
    with ir.open('wb') as f:
        subprocess.run(['awk', '-f', 'test/strip_defined_declares.awk', ham], stdout=f, check=True)
    cc = ['clang', '-target', 'aarch64-unknown-none', '-ffreestanding', '-nostdlib', '-O2',
          '-Wno-override-module', '-ffunction-sections', '-fdata-sections', '-c']
    subprocess.run([*cc, ir, '-o', w/'pi.o'], check=True)
    subprocess.run([sys.executable, 'tools/codex/erken_font.py', 'drivers/ekran/font_tr16.kem', w/'font.h'], check=True)
    glif = bytes(int(v, 16) for v in re.findall(r'0x([a-f0-9]+)', (w/'font.h').read_text(encoding='ascii')))
    assert len(glif) == 95*16
    (w/'font.bin').write_bytes(glif)
    (w/'font.S').write_text('.section .rodata\n.global pi_font\npi_font: .incbin "font.bin"\n', encoding='ascii')
    subprocess.run([*cc, 'font.S', '-o', 'font.o'], cwd=w, check=True)
    subprocess.run([*cc, 'boot/rpi/basla.S', '-o', w/'basla.o'], check=True)
    kuyruk_derle(w, cc, deney=deney)
    subprocess.run(['ld.lld', '-m', 'aarch64linux', '--gc-sections', '-T',
                    'boot/rpi/bare-metal-aarch64-rpi.ld', w/'basla.o', w/'font.o', w/'pi.o', w/'kuyruk.o',
                    '-o', w/'pi.elf'], check=True)
    subprocess.run(['llvm-objcopy', '-O', 'binary', w/'pi.elf', w/'kernel8.img'], check=True)
    return w/'kernel8.img'


def paketle(imaj, dizin):
    import shutil
    dizin.mkdir(exist_ok=True)
    for kaynak in (imaj, Path('boot/rpi/config.txt'), Path('boot/rpi/dosyalar.txt')):
        shutil.copyfile(kaynak, dizin/kaynak.name)
    return dizin/'kernel8.img'

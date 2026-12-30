"""Aynı IR, iki hedef. Büyük ELF taraması isteğe bağlı ve kapıdan ayrı."""
from contextlib import contextmanager
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import surec_elf as elf


@contextmanager
def eski():
    # Sadece karşılaştırma imajında eski genel yazmaç kısıtı ve çit kodlaması.
    nesne = elf.ir_nesne

    def cevir(ir, hedef, arm=False):
        if not arm:
            ir.write_bytes(ir.read_bytes().replace(b'call void @llvm.x86.sse2.lfence()',
                           b'call void asm sideeffect "lfence", "~{memory}"()'))
        nesne(ir, hedef, arm)

    with patch.dict(os.environ, KEMGU_ELF_ONBELLEK='0'), patch.object(elf, 'ir_nesne', cevir), \
            patch.object(elf, 'kullanici_bayraklari', return_value=('-mgeneral-regs-only',)):
        yield


def dokum(p):
    return subprocess.check_output([elf.arac('llvm-objdump'), '-d', '--no-show-raw-insn', p], encoding='utf-8')


def denetle(s, arm):
    if arm:
        assert not re.search(r'\bz\d+\.', s)
        return len(re.findall(r'\b(?:v\d+\.|q\d+\b)', s))
    assert not re.search(r'^\s*[0-9a-f]+:\s+(?:v\w+|pshufb)\b|%[yz]mm', s, re.M)
    return s.count('%xmm')


def kisa(w):
    for arm in (False, True):
        # LLVM sürücüsü double bekler. Tamsayı dönüşü aynı bitleri
        # yanlış yazmaçta bırakır ve 0.1 gibi geçerli sabitler reddedilir.
        hedef = 'aarch64-unknown-none' if arm else 'x86_64-unknown-none'
        for kaynak, imza in [(elf.KEMGU_KESIR_ABI, rb'double @kdl_metin_kesirli\(ptr'),
                              (elf.KEMGU_ONDALIK, rb'ptr @kdl_kesirli_metin\(double')]:
            abi = subprocess.check_output([elf.arac('clang'), '-target', hedef, '-ffreestanding',
                    *elf.kullanici_bayraklari(arm), '-S', '-emit-llvm', kaynak, '-o', '-'])
            assert re.search(rb'^define .*\b'+imza, abi, re.M), (hedef, kaynak)
        ir, nesne = w/'v.ll', w/'v.o'
        cit = '' if arm else 'call void @llvm.x86.sse2.lfence()'
        ir.write_text(f'''declare void @llvm.x86.sse2.lfence()
define void @topla(ptr %p, ptr %q) {{
  %a = load <16 x i8>, ptr %p, align 1
  %b = load <16 x i8>, ptr %q, align 1
  {cit}
  %c = add <16 x i8> %a, %b
  store <16 x i8> %c, ptr %p, align 1
  {cit}
  ret void
}}
''', encoding='utf-8', newline='')
        elf.ir_nesne(ir, nesne, arm)
        s = dokum(nesne)
        assert denetle(s, arm) and ('16b' if arm else 'paddb') in s, s
        assert s.count('lfence') == (0 if arm else 2), s
    for yasak in ('pshufb', 'vpaddb'):
        try:
            denetle('  0: '+yasak+' %xmm0, %xmm1', False)
        except AssertionError:
            continue
        raise AssertionError(yasak)
    print('VEKTOR205 NEON, SSE2, iki LFENCE ve iki karşı örnek OK')


def citler(w):
    for ad, yol in [('ssh_kex', 'examples/drivers/ssh_kex.kem.in'),
                    ('tls_probe', 'tests/drivers/ag/dalga39_tls_konuk.kem.in')]:
        (w/(ad+'.kem')).write_bytes(Path(yol).read_bytes())
    for ad in 'ssh_kex tls_probe ssh ssh-anahtar tls indir paket sunucu'.split():
        kaynak = (w if ad in ('ssh_kex', 'tls_probe') else Path('test/kullanici'))/(ad+'.kem')
        p = w/(ad+'.elf')
        with eski():
            elf.derle(elf.CODEGEN, kaynak, p)
        once, boy = dokum(p).count('lfence'), p.stat().st_size
        elf.derle(elf.CODEGEN, kaynak, p)
        s = dokum(p)
        sonra = s.count('lfence')
        print('CIT205', ad, once, sonra, boy, p.stat().st_size, denetle(s, False), flush=True)
        assert once == sonra and (once > 0 or ad == 'sunucu')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='i205-') as td:
        kisa(Path(td))
        if sys.argv[1:] == ['--citler']:
            citler(Path(td))

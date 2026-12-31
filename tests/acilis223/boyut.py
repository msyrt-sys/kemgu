"""ELF dosya boyu, yüklenen baytlar ve en büyük yirmi işlev."""
from collections import defaultdict
from pathlib import Path
import struct
import subprocess

import surec_elf

BASLANGIC = ['build/bm_x86_'+s+'.o' for s in ('start', 'kesme', 'gorev', 'uart', 'yazdir', 'panik')]


def incele(yol):
    veri = yol.read_bytes()
    assert veri[:6] == b'\x7fELF\x02\x01'
    ph, = struct.unpack_from('<Q', veri, 32)
    boy, adet = struct.unpack_from('<HH', veri, 54)
    assert boy == 56 and adet
    yuk, kod, bellek = 0, [], 0
    for i in range(adet):
        tur, izin, ofs, adres, _, n, m, _ = struct.unpack_from('<II6Q', veri, ph + i*boy)
        if tur == 1:
            assert n <= m and ofs+n <= len(veri)
            yuk += n
            bellek += m
            if izin & 1:
                kod.append((adres, adres+n, ofs))
    assert kod
    simge = {}
    for satir in subprocess.check_output(['llvm-nm', '-S', yol], text=True).splitlines():
        if len(t := satir.split()) == 4 and t[2] in ('T', 't') and int(t[1], 16):
            simge[int(t[0], 16)] = (int(t[1], 16), t[3])
    # Adres takma adlarını tek say. Aynı makine kodu, ayrı adres gereksinimini dışlamaz.
    tekrar = defaultdict(list)
    for a, (n, ad) in simge.items():
        for bas, son, ofs in kod:
            if bas <= a and a+n <= son:
                tekrar[veri[ofs+a-bas:ofs+a-bas+n]].append(ad)
                break
    ortak = sorted(((len(b)*(len(adlar)-1), adlar) for b, adlar in tekrar.items()
                    if len(adlar)>1), reverse=True)
    return (len(veri), yuk, bellek, sorted(simge.values(), reverse=True)[:20], ortak)


def rapor(yol):
    boy, yuk, bellek, buyuk, ortak = incele(yol)
    print(yol.name, 'dosya', boy, 'PT_LOAD', yuk, 'bellek', bellek,
          'eş gövde', sum(x for x, _ in ortak), 'örnek', ortak[:2])
    for n, ad in buyuk:
        print(n, ad)


def kucuk_masa(yol, arm):
    # Bayrakları önbellek anahtarına da katan asıl kullanıcı tarifini çalıştır.
    ir, ld = surec_elf.IR_BAYRAKLARI, surec_elf.LD_BAYRAKLARI
    try:
        surec_elf.IR_BAYRAKLARI = tuple('-Oz' if x=='-O2' else x for x in ir)
        surec_elf.LD_BAYRAKLARI = (*ld, '--icf=safe')
        surec_elf.derle('build/codegen', Path('test/kullanici/masaustu.kem'), yol, arm=arm)
    finally:
        surec_elf.IR_BAYRAKLARI, surec_elf.LD_BAYRAKLARI = ir, ld


def kucuk_pc(w):
    # Önce bağımsız bölümler oluştur. Kök UEFI tarifi tek .text ile bağlanır.
    subprocess.run(['clang', '-target', 'x86_64-unknown-none', '-ffreestanding', '-nostdlib',
                    '-mgeneral-regs-only', '-O2', '-Wno-override-module', '-ffunction-sections',
                    '-fdata-sections', '-x', 'ir', w/'k.ll', '-c', '-o', w/'bolum.o'], check=True)
    with (w/'atilan.txt').open('wb') as kayit:
        subprocess.run(['ld.lld', '-m', 'elf_x86_64', '-T', 'linker/bare-metal-uefi-x86_64.ld',
                        '--gc-sections', '--print-gc-sections', '-o', w/'k.elf',
                        w/'bolum.o', *BASLANGIC], stdout=kayit, check=True)


def kucuk_arm(w):
    elf = w/'kem_os.elf'
    subprocess.run(['ld.lld', '-m', 'aarch64linux', '-T', 'linker/bare-metal-aarch64.ld',
                    '--defsym=__kem_yukleme_tabani=0x40080000', '--gc-sections', '--icf=safe',
                    '-z', 'max-page-size=4096', '-o', elf, 'build/kem_os_routed.o',
                    'build/bm_a64_start.o'], check=True)
    subprocess.run(['llvm-objcopy', '-O', 'binary', elf, w/'kem_os.img'], check=True)

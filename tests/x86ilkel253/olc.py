"""İki hedefte aynı KEMGU gövdelerini tek vCPU üzerinde komut komut karşılaştır."""
import argparse
from functools import cache
import os
from pathlib import Path
import re
import struct
import sys
import subprocess as sp
import tempfile

D = Path(__file__).resolve().parent
X = Path('runtime/mimari/x86_64')
ADLAR = ('kopya', 'hizasiz', 'ileri', 'geri', 'doldur', 'esit', 'son_fark')
BOYLAR = [1 << i for i in range(21)]


@cache
def oku(p, taban):
    if taban is None:
        return p.read_text(encoding='utf-8')
    if not re.fullmatch('[0-9a-f]{7,40}', taban):
        raise ValueError('Yerel commit kimliği bekleniyor')
    return sp.check_output(['git', 'cat-file', 'blob', f'{taban}:{p.as_posix()}'],
                           env=dict(os.environ, GIT_NO_LAZY_FETCH='1')).decode('utf-8')


def islev(p, ad, taban):
    s = oku(p, taban)
    ilk = 'çıplak işlev ' + ad + '('
    assert s.count(ilk) == 1, ad
    i = s.index(ilk)
    satir = s[i:s.index('\n', i)]
    if satir.endswith('}'):
        return satir + '\n'
    return s[i:s.index('\n}', i)+2] + '\n'


def kaynak(x, taban=None):
    def grup(p, *adlar):
        return ''.join(islev(p, ad, taban) for ad in adlar)

    # Eski x86 çekirdeği ve ARM64 ortak bellek işlevlerini kullanır.
    if not x or taban:
        bellek = grup(Path('runtime/kem_heap.kem'), 'memcpy', 'memmove', 'memset')
    else:
        bellek = grup(X/'kem_mmu_hw.kem', 'kxm_tasi', 'kxm_doldur')
    if not x:
        arm = Path('runtime/mimari/arm64')
        return (bellek + grup(arm/'kem_vfs_hw.kem', 'kdl_metin_esit')
                + grup(Path('runtime/kem_gorev_cekirdek.kem'), 'kg_yaz64')
                + grup(arm/'kem_surec_hw.kem', 'kap_sifir'))
    mmu = X/'kem_mmu_hw.kem'
    sabit = ''.join(l for l in oku(mmu, taban).splitlines(True)
                    if l.startswith(('sabit KXM_', 'sabit KMMU_')))
    surec = X/'kem_surec_hw.kem'
    sabit += ''.join(l for l in oku(surec, taban).splitlines(True)
                     if l.startswith(('sabit KXS_', 'yapı KxsSonuc ')))
    return (sabit + grup(mmu, 'kxm_y64', 'kxm_o64', 'kxm_cr3_oku', 'kxm_cr3_yaz',
                         'kxm_cerceve', 'kdl_mmu_kur_x86', 'kmmu_as_olustur')
            + grup(surec, 'kxs_tablo_kopya', 'kxs_dilim', 'kxs_smp_gir',
                   'kxs_fp_adres', 'kxs_fp_kur', 'kxs_baglam', 'kxs_sonuc_al')
            + grup(X/'kem_bellek_harita.kem', 'uefi_sayfa_sifirla')
            + bellek + grup(X/'kem_gc_yurut.kem', 'kdl_metin_esit'))


def kur(w, x, s, *ek):
    hedef = 'x86_64-unknown-none' if x else 'aarch64-unknown-none'
    cc = ['clang', '-target', hedef, '-ffreestanding', '-nostdlib', '-O2',
          '-Wno-override-module', '-c']
    if x:
        cc += ['-mgeneral-regs-only', '-mno-red-zone']
    kem = w/'ilkel.kem'
    kem.write_text(s, encoding='utf-8', newline='')
    ir = sp.check_output(['build/kemgu', '--llvm', '--mimari', 'x86_64-none' if x else 'arm64', kem])
    # test/strip_defined_declares.awk ile aynı çift bildirim temizliği.
    tanim = set(re.findall(rb'^define .*?@(\w+)\(', ir, re.M))
    (w/'ilkel.ll').write_bytes(b''.join(l for l in ir.splitlines(True)
        if not ((m := re.match(rb'declare .*?@(\w+)\(', l)) and m[1] in tanim)))
    sp.run([*cc, w/'ilkel.ll', '-o', w/'ilkel.o'], check=True)
    sp.run([*cc, '-fno-strict-aliasing', '-Wall', '-Werror', *ek, D/'konuk.c', '-o', w/'konuk.o'], check=True)
    ld = ['ld.lld', '-o', w/'ilkel.elf']
    if x:
        sp.run([*cc, 'boot/start_x86_64.S', '-o', w/'giris.o'], check=True)
        sp.run([*cc, D/'abi.S', '-o', w/'abi.o'], check=True)
        ld += ['-T', 'linker/bare-metal-x86_64.ld', w/'giris.o', w/'abi.o']
        # Kullanılmayan UEFI ve kesme yollarını durdur.
        for ad in ('erken_adim', 'erken_gop_esle', 'erken_idt_kur', 'erken_istisna',
                   'kdl_istisna_isle', 'kdl_kesme_isle'):
            ld.append('--defsym='+ad+'=_halt')
    else:
        ld += ['-Ttext=0x40200000', '-e', '_start']
    sp.run([*ld, w/'konuk.o', w/'ilkel.o'], check=True)


def konuk(w, x, bekle, *ek):
    q = ['qemu-system-x86_64', '-cpu', 'qemu64', '-debugcon', 'stdio',
         '-serial', 'none', '-device', 'isa-debug-exit,iobase=0xf4,iosize=4'] if x else [
         'qemu-system-aarch64', '-M', 'virt', '-cpu', 'cortex-a57', '-serial', 'stdio']
    p = sp.run([*q, '-accel', 'tcg', '-smp', '1', '-m', '128M', '-display', 'none',
                '-no-reboot', '-monitor', 'none', '-nic', 'none', '-kernel', w/'ilkel.elf',
                *ek], stdout=sp.PIPE, timeout=40)
    if p.returncode != (3 if x else 0) or p.stdout.strip() != bekle:
        raise RuntimeError((p.returncode, p.stdout))


def olc(w, x, taban=None):
    ek = ['-DTABAN'] if taban else []
    kur(w, x, kaynak(x, taban), *ek)

    def simgeler(p):
        return {ad: (int(a, 16), int(n, 16)) for a, n, tur, ad in
                (l.split() for l in sp.check_output(['llvm-nm', '-S', '--defined-only', p],
                                                    text=True).splitlines()) if tur == 'T'}
    elf = simgeler(w/'ilkel.elf')
    aralik = [elf[k] for k in simgeler(w/'ilkel.o')]
    alt = min(a for a, n in aralik)
    ust = max(a+n for a, n in aralik)
    assert elf['isaret'][0] < alt and all(n for a, n in aralik)
    adet = len(BOYLAR)*len(ADLAR) + (8 if x else 1)
    say = w/'say'
    say.write_bytes(bytes(8*(adet+1)))
    konuk(w, x, b'OLC253', '-plugin', f"{w}/say.so,p={say},a={alt},u={ust},i={elf['isaret'][0]},n={adet}")
    n, *deger = struct.unpack(f'<{adet+1}Q', say.read_bytes())
    assert n == adet and min(deger) > 0, (n, deger)
    if x:
        print("kxs_tablo, UEFI, MMU kur, alan kur, BSP, AP, FP, kayıt", *deger[-8:], file=sys.stderr)
    else:
        print("ARM64 kap_sifir", deger[-1], file=sys.stderr)
    return deger


def sayac_kur(w):
    sp.run(['cc', '-O2', '-Wall', '-Werror', '-shared', '-fPIC', D/'say.c',
            '-o', w/'say.so'], check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--taban', help='Ortak bellek işlevlerini kullanan yerel commit kimliği')
    args = p.parse_args()
    with tempfile.TemporaryDirectory(dir='build', prefix='olc253-') as t:
        w = Path(t).resolve()
        sayac_kur(w)
        print('mimari', 'boy', *ADLAR, sep='\t')
        for x in (False, True):
            v = olc(w, x, args.taban)
            for i, n in enumerate(BOYLAR):
                print('x86_64' if x else 'arm64', n, *v[i*len(ADLAR):(i+1)*len(ADLAR)], sep='\t')


if __name__ == '__main__':
    main()

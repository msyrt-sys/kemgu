"""Model B'deki ARM64 kullanıcı ELF'inden çıkan LLVM IR'ı konakta doğrula."""

import argparse
from pathlib import Path
import re
from struct import unpack_from
import subprocess

from ag_arm_derle import arac
from uretim233 import c_nesnesi
from arm_deney_derle import deney_derle
from arm_smp_kahin import makine
from bekle import bekle
from calisma_dizini import calisma_dizini
from dalga52_arm_token import BAS, ORTAK, SON, disk_yaz, nesne
from qemu_arm import hizlandirici
from surec_elf import kullanici_bayraklari, BELLEK_RT, KEMGU_KESIR_ABI, KEMGU_METIN_ABI, KEMGU_ONDALIK, KEMGU_SURUCU, KEMGU_TUTAMAC_RT, TUTAMAC_DENEME

RUNTIME = Path('runtime/mimari/arm64/kullanici/kem_llvm.kem')
GIRIS = Path('test/kullanici/kemgu_arm_llvm.kem.in')
KAYNAKLAR = {
    'kesir32': 'işlev main() -> tam32 { değişken x: kesirli32 = 0.1; ver 0; }\n',
    'temel': 'işlev main() -> tam32 { ver 53; }\n',
    'fonksiyon': 'işlev kare(a:tam32) -> tam32 { ver a*a; }\nişlev main() -> tam32 { ver kare(7); }\n',
    'ondalik': 'işlev main() -> tam32 { değişken a: kesirli64=1.2345678901234567; ver 0; }\n',
}


# Havuzun başı tek yerde yazılıdır: aracın kendi kaynağı.
LLVM_HEAP = int(re.search(r'^sabit KAT_LLVM_HEAP: tam64=(0x[0-9a-f]+);',
                          Path('runtime/mimari/arm64/kullanici/kem_llvm.kem').read_text(encoding='utf-8'), re.M)[1], 16)


def elf_derle(w, derleyici, giris, *, girdi=None, surucu=KEMGU_SURUCU):
    arac_kaynak = w / 'llvm-arac.kem'
    arac_kaynak.write_bytes(b'\n'.join(p.read_bytes() for p in (*ORTAK, KEMGU_TUTAMAC_RT, BELLEK_RT, RUNTIME, KEMGU_METIN_ABI)))
    with arac_kaynak.open('ab') as f:
        if girdi is None:
            f.write('\nçıplak işlev kat_ana_kaynak(ad: metin) -> metin { ver kdl_dosya_oku(ad); }\n'.encode())
        else:
            f.write(Path('test/kullanici/parcalar/ir_arm_kaynak.kem').read_bytes())
    derleyici_kaynak = w / 'llvm-surucu.kem'
    derleyici_kaynak.write_bytes(surucu.read_bytes() + giris.read_bytes())
    # Derleyici 2 MB'lık süreç penceresinde havuzun (KAT_LLVM_HEAP) altına sığmalı: hız değil boyut.
    # Ortak dizileri ayrı işlevlere toplamak kodu 157 KB küçültür; -Oz bunu IR girdisinde kendiliğinden yapmaz.
    # İkinci geçiş sürücüyü 64 KiB daha küçültür. IR girdisi de havuzun altında kalır.
    ek = ('-Oz', '-mllvm', '-enable-machine-outliner=always', '-mllvm', '-machine-outliner-reruns=1')
    arac_nesne = nesne(w, derleyici, arac_kaynak, 'arac', ek=ek)
    surucu_nesne = nesne(w, derleyici, derleyici_kaynak, 'surucu', ek=ek)
    subprocess.run([arac('llvm-objcopy'), '--keep-global-symbol', 'kemgu_arm_llvm_main', surucu_nesne], check=True)
    nesneler = [arac_nesne, surucu_nesne]
    if girdi is not None:
        nesneler.append(girdi)
    for kaynak in (KEMGU_KESIR_ABI, KEMGU_ONDALIK):
        sonuc = w / (kaynak.stem + '.o')
        bayraklar = ('-target', 'aarch64-unknown-none', '-ffreestanding', '-nostdlib',
                     '-O2', '-ffunction-sections', '-fdata-sections', *kullanici_bayraklari(True), *ek)
        c_nesnesi(arac('clang'), bayraklar, kaynak, sonuc)
        nesneler.append(sonuc)
    elf = w / 'kemgu.elf'
    subprocess.run([arac('ld.lld'), '-m', 'aarch64linux', '-z', 'max-page-size=4096',
                    '-T', 'linker/user-aarch64.ld', '--gc-sections', '-o', elf, *nesneler], check=True)
    veri = elf.read_bytes()
    giris, phoff = unpack_from('<QQ', veri, 24)
    phboy, adet = unpack_from('<HH', veri, 54)
    assert giris == 0x54000000
    for i in range(adet):
        tur, bayrak, _, va, _, _, boy, _ = unpack_from('<II6Q', veri, phoff + i * phboy)
        if tur == 1:
            assert bayrak & 3 != 3 and giris <= va <= va + boy <= LLVM_HEAP, (hex(va), boy)
    print(f'ARM LLVM ELF {derleyici} {len(veri)} bayt', flush=True)
    return elf


def tutamac_kos(w, derleyici, cekirdek, bicim):
    """[D-1205] Nesilli dosya tutamacı: kapatılmış dosyayı kullanan ve iki kez kapatan süreç paniktir; dolan tablo değildir."""
    w = w / 'tutamac'
    w.mkdir()
    giris = w / 'tutamac.kem.in'
    giris.write_text('işlev kemgu_arm_llvm_main(kaynak: metin,yol: metin) -> tam32 { ver tutamac_dene(bayt(kaynak,0) olarak tam32-48,yol); }\n'
                     'işlev bayt(s: metin,i: tam32) -> tam32 { ver metin_bayt(s,i) olarak tam32; }\n', encoding='utf-8')
    elf = elf_derle(w, derleyici, giris, surucu=TUTAMAC_DENEME)
    kapali = b'kapatilmis tutamac kullanildi\n'
    for ornek, beklenen, kod in ((0, kapali, 134), (1, kapali, 134), (2, b'', 0)):
        tur = w / str(ornek)
        tur.mkdir()
        disk = tur / 'disk.img'
        disk_yaz(disk, elf.read_bytes(), str(ornek).encode(), b'--llvm', b'KAYN')
        with makine(tur, cekirdek, elf, 1, bicim, 3, disk=disk, netdev=None) as (q, p, seri):
            bitis = SON + b'\n' + str(kod).encode() + b'\n'
            ham = bekle(f'tutamaç {ornek}', seri.read_bytes, lambda b: bitis in b or b'ARM TOKEN HATA' in b, sure=20, surec=p, bildirim=seri)
            assert bitis in ham, (ornek, ham[-300:])
            veri = ham.split(BAS + b'\n', 1)[1].split(SON + b'\n', 1)[0]
            assert veri == beklenen, (ornek, veri[:200])
    print(f'ARM DOSYA TUTAMACI OK {derleyici}', flush=True)


def kos(w, derleyici, giris, ir=False):
    elf = elf_derle(w, derleyici, giris)
    cekirdek = deney_derle(w, 'dalga52_arm_token_konuk.kem', derleyici=Path(derleyici))
    bicim = hizlandirici()
    tutamac_kos(w, derleyici, cekirdek, bicim)
    vakalar = []
    kaynaklar = dict(KAYNAKLAR)
    for ad in ('cg5_gcd', 'cg5_fib', 'cg6_i64param'):
        kaynaklar[ad] = Path('test/cg_korpus', ad + '.kem').read_text(encoding='utf-8')
    for ad, kaynak in kaynaklar.items():
        dosya = w / (ad + '.kem')
        veri = kaynak.encode()
        dosya.write_bytes(veri)
        beklenen = subprocess.check_output(['build/codegen', '--llvm', '--mimari', 'arm64', dosya])
        if ad.startswith('cg'):
            x86 = subprocess.check_output(['build/codegen', '--llvm', '--mimari', 'x86_64-none', dosya])
            assert len(veri) < 512 and len(beklenen) <= 65536
            assert beklenen.startswith(b'target triple = "aarch64-unknown-none-elf"')
            assert beklenen.splitlines()[1:] == x86.replace(b' noredzone {', b' {').splitlines()[1:]
            print('D55 ARM IR', ad, len(veri), len(beklenen), flush=True)
        vakalar.append((ad, veri, b'--llvm', b'KAYN', beklenen, 0))
    vakalar.extend((
        ('eksik', b'', b'--llvm', b'YOKK', b'kemgu: kaynak okunamadi\n', 1),
        ('kip', b'', b'--parse', b'KAYN', b'Kullanim: kemgu --llvm <MiniFS-adi>\n', 2),
    ))
    for ad, kaynak, kip, dosya_adi, beklenen, kod in vakalar:
        tur = w / (ad + '-konuk')
        tur.mkdir()
        disk = tur / 'disk.img'
        disk_yaz(disk, elf.read_bytes(), kaynak, kip, dosya_adi)
        with makine(tur, cekirdek, elf, 1, bicim, 3, disk=disk, netdev=None) as (q, p, seri):
            bitis = SON + b'\n' + str(kod).encode() + b'\n'
            ham = bekle(ad, seri.read_bytes, lambda b: SON + b'\n' in b or b'ARM TOKEN HATA' in b,
                        sure=20, surec=p, bildirim=seri)
            assert SON + b'\n' in ham, (ad, ham[-600:])
            veri = ham.split(BAS + b'\n', 1)[1].split(SON + b'\n', 1)[0]
            assert veri == beklenen, (ad, len(veri), len(beklenen), veri[:160], beklenen[:160])
            bekle(ad + ' çıkış kodu', seri.read_bytes, lambda b: bitis in b, sure=3, surec=p, bildirim=seri)
    print(f'DALGA53 ARM LLVM OK {derleyici} {bicim}', flush=True)
    if ir:
        from dalga56_arm import kos as ir_kos
        alt = w.resolve() / 'ir'
        alt.mkdir()
        ir_kos(alt, derleyici, [], cekirdek.resolve())


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('--giris', type=Path, default=GIRIS)
    p.add_argument('--ir', action='store_true')
    a = p.parse_args()
    with calisma_dizini(prefix='d53-arm-ir-') as tmp:
        kos(Path(tmp), a.derleyici, a.giris, a.ir)

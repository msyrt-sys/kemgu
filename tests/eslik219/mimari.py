"""Tek IR'ın iki arka ucu ile KEMGU'nun ayrı hedef seçimini karıştırma."""
from collections import Counter
import re
import subprocess as sp

from dene import birim, llvm, yaz
from iz import isaretle


def iz_cagrilari(kod):
    return Counter(re.findall(r'call void @iz219\(i32 (\d+), i32 (\d+)\)', kod))


def ayni_ir(d, isaretli):
    # İki nesnenin e_machine alanları ile hedefi, LLVM'deki çağrılarla kuralı doğrula.
    bek = iz_cagrilari(isaretli)
    # Her (program, kural) için farklı dış simge, nesnede adres düzeltmesi bırakır.
    # Aynı işaretli girişten iki arka uçta da gerçek çağrıları sayabilmek için.
    adli = re.sub(r'call void @iz219\(i32 (\d+), i32 (\d+)\)',
                  r'call void @iz219_\1_\2()', isaretli)
    adli += ''.join(f'declare void @iz219_{no}_{k}()\n' for no, k in bek)
    yaz(d/'ortak.ll', adli)
    for mim, makine in (('aarch64', 183), ('x86_64', 62)):
        cmd = ['clang', '-target', mim+'-unknown-linux-gnu', '-Wno-override-module', '-O0']
        nesne = d/(mim+'.o')
        sp.run([*cmd, '-c', d/'ortak.ll', '-o', nesne], check=True, timeout=30)
        bas = nesne.read_bytes()[:20]
        if bas[:6] != b'\x7fELF\x02\x01' or int.from_bytes(bas[18:20], 'little') != makine:
            raise ValueError(('hedef', mim, bas))
        tablo = sp.check_output(['readelf', '-rW', nesne], encoding='utf-8', timeout=10)
        cagrilar = Counter(re.findall(r'\biz219_(\d+)_(\d+)\b', tablo))
        if cagrilar != bek:
            raise ValueError(('nesnedeki izler değişti', mim, bek - cagrilar, cagrilar - bek))


def hedef_izleri(d, ps, acik, kapali):
    yerli, isaretli = isaretle(acik, ps)
    ayni_ir(d, isaretli)
    diger = llvm(d, birim(ps), ['--mimari', 'x86_64'])
    if not diger.startswith('target triple = "x86_64-'):
        raise ValueError('x86_64 hedefi seçilmedi')
    yaz(d/'x86.ll', diger)
    sp.run(['clang', '-target', 'x86_64-pc-windows-gnu', '-c', d/'x86.ll',
            '-o', d/'ayri.obj'], check=True, timeout=30)
    x86 = isaretle(diger, ps)[0]
    kalan = {(no, ad) for no, ad in yerli if ad in ('maske', 'tur')}
    if x86 != kalan or isaretle(kapali, ps)[0] != kalan:
        raise ValueError(('hedef/kapalı izleri', x86 ^ kalan, isaretle(kapali, ps)[0] ^ kalan))
    return x86

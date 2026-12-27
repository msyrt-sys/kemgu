"""G6 için imzalı KEMUPD2 ve ayrı IPv4 PXE girişini hazırla."""
import argparse
from ipaddress import IPv4Address
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / 'tools/guncelleme'))
from paketle import paketle


def uret(elf, cikti, anahtar, surum, sunucu='10.57.0.1', derleyici='kemgu', onbellek=False, ramdisk=None):
    with anahtar.open('rb') as f:
        acik = Ed25519PrivateKey.from_private_bytes(f.read(33)).public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    ip = IPv4Address(sunucu).packed
    cikti.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=KOK/'build') as gecici:
        w = Path(gecici)
        def calistir(*komut, **kw):
            subprocess.run(komut, cwd=KOK, check=True, **kw)

        def dizi(veri):
            return '{' + ','.join(map(str, veri)) + '}'

        paketle(anahtar, 'x86_64', surum, elf, [], w/'KEMGU.KGU')
        ek = ''
        if ramdisk is not None:
            if onbellek:
                raise ValueError('RAM diski fiziksel önbellekle kullanılamaz')
            from ramdisk import paket
            if ramdisk.is_dir() and anahtar.resolve().is_relative_to(ramdisk.resolve()):
                raise ValueError('İmza anahtarı imaj dizininde olamaz')
            (w/'KEMGU.RD').write_bytes(paket(ramdisk, anahtar, surum))
            (w/'KEMGU.RD').chmod(0o600)
            ek = f'#define KEMGU_PXE_RAM {surum}ULL\n'
        if onbellek:
            with (w/'KEMGU.KGU').open('rb') as f:
                baslik = f.read(128)
            ek = ('#define KEMGU_PXE_ONBELLEK 1\n'
                  f'static const U8 beklenen[128]={dizi(baslik)};\n'
                  f'static const U64 paket_boyu={(w/"KEMGU.KGU").stat().st_size};\n')
        (w/'yayinci.h').write_text(f'static const U8 yayinci[32]={dizi(acik)};\n'
                                   f'static _Alignas(4) U8 sunucu[16]={dizi(ip)};\n' + ek, encoding='ascii')
        birim = w/'ag.kem'
        birim.write_bytes(b'\n'.join((KOK/p).read_bytes() for p in (
            'runtime/kem_heap.kem', 'runtime/kem_dizi_genis.kem', 'boot/efi/ag.kem')))
        with (w/'ham.ll').open('wb') as f:
            calistir(KOK/'build'/derleyici, '--llvm', '--mimari', 'x86_64-none', birim, stdout=f)
        with (w/'ag.ll').open('wb') as f:
            calistir('awk', '-f', 'test/strip_defined_declares.awk', w/'ham.ll', stdout=f)
        # Bellek işlevleri de açık kalır: yapı kopyasının `memcpy` çağrısını IR'da kimse anmaz, arka uç ekler.
        calistir('opt', '-passes=internalize,globaldce,default<O2>',
                 '-internalize-public-api-list=ag_dogrula,ag_ram_dogrula,kem_heap_kur,kdl_global_bolge_al,memcpy,memmove,memset',
                 w/'ag.ll', '-o', w/'ag.bc')
        clang = ['clang', '--target=x86_64-unknown-windows', '-mno-red-zone', '-O2', '-c']
        calistir(*clang, '-Wno-override-module', w/'ag.bc', '-o', w/'ag.obj')
        calistir(*clang, '-ffreestanding', '-fno-stack-protector', '-fno-builtin',
                 '-Wall', '-Wextra', '-Werror', '-DKEMGU_PXE_IMZALI', '-I', w,
                 'boot/efi/stub.c', '-o', w/'stub.obj')
        calistir('lld-link', '-subsystem:efi_application', '-entry:efi_main', '-nodefaultlib',
                 f'-out:{w}/KEMGU.EFI', w/'stub.obj', w/'ag.obj')
        if ramdisk is not None:
            (w/'KEMGU.RD').replace(cikti/'KEMGU.RD')
        for ad in ('KEMGU.KGU', 'KEMGU.EFI'):
            (w/ad).replace(cikti/ad)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('elf', type=Path)
    p.add_argument('cikti', type=Path)
    p.add_argument('--anahtar', type=Path, required=True)
    p.add_argument('--surum', type=int, required=True)
    p.add_argument('--sunucu', default='10.57.0.1')
    p.add_argument('--derleyici', choices=['kemgu', 'codegen'], default='kemgu')
    p.add_argument('--ramdisk', type=Path, help='8.3 adlarıyla dizin veya ham FAT32 imajı')
    p.add_argument('--onbellek', action='store_true',
                   help='QEMU deneyinde ayrılmış K58CACHE.BIN dosyasını kullan')
    uret(**vars(p.parse_args()))

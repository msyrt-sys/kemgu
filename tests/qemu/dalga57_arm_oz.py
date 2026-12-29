"""AArch64 konuğunda üreticinin gerçek IR'ı ve büyük girdi denetimi."""
from pathlib import Path
import struct
import subprocess
import sys

from arm_deney_derle import deney_derle
from calisma_dizini import calisma_dizini
from dalga55_ir import genis_yapi, simge_siniri
from dalga56_arm import SAYFA, TABAN, derle, calistir_elf, hizlandirici
from dalga57_olcum import clang_olc, konuk_olc
from smp_kahin import bellek, semboller

KAPASITE = 704 * 1024


def kos(w, d):
    veri, yer = derle(w, d, KAPASITE)
    tam = subprocess.check_output(['build/codegen', '--llvm', '--mimari', 'arm64', w / 'ir.kem'])
    assert 65536 < len(tam) <= KAPASITE
    clang_olc(w, d, 'aarch64', tam)
    adres = semboller(w / 'ir.elf')['kem_bump']
    assert TABAN <= adres < TABAN + 0x110000
    olcumler = []

    def say(q, tur):
        # KELF_USTK + 40, sonuç kodunun ardından gelen iki sözcük.
        tik, frekans = struct.unpack('<QQ', bellek(q, tur, SAYFA + 0x1ff000 + 40, 16))
        bump, = struct.unpack('<Q', bellek(q, tur, SAYFA + adres - TABAN, 8))
        olcumler.append((tik * 1000 / frekans, bump - 0x54110000))

    cekirdek = deney_derle(w, 'dalga52_arm_token_konuk.kem', derleyici=Path(d))
    hiz = hizlandirici()

    def uret(ad, ir, boy=None, olc=None):
        arac = bytearray(veri)
        assert len(ir) <= KAPASITE
        struct.pack_into('<Q', arac, yer, len(ir) if boy is None else boy)
        arac[yer+8:yer+8+len(ir)] = ir
        return calistir_elf(w / ad, cekirdek, hiz, arac, True, olc=olc)

    kisa = genis_yapi(b'aarch64', 64)
    kod, elf = uret('kisa', kisa)
    assert kod == 0, (kod, elf[:120])
    assert uret('uzun', kisa.ljust(KAPASITE, b'\n')) == (0, elf)
    assert calistir_elf(w / 'kos', cekirdek, hiz, elf) == (42, b'')
    assert uret('fazla', b'', KAPASITE + 1) == (1, b'ir_elf: IR boyut siniri asildi\n')
    assert uret('son', kisa.ljust(65536, b'\n') + b'bozuk\n') == (
        1, b'ir_elf: desteklenmeyen IR\n65536\nbozuk\n')
    sinir, cok, tani = simge_siniri(b'aarch64')
    sonuc, program = uret('simge', sinir)
    assert sonuc == 0, (sonuc, len(program))
    assert calistir_elf(w / 'simge-kos', cekirdek, hiz, program) == (42, b'')
    assert uret('simge-fazla', cok) == (1, tani)
    engel = b'@kem_bump = internal global i64 0'
    for i in range(3):
        kod, tani = uret(f'tam{i}', tam, olc=say)
        assert kod == 1 and tani == b'ir_elf: desteklenmeyen IR\n%d\n%s\n' % (
            tam.index(engel), engel), (kod, tani[:140])
    konuk_olc(d, 'aarch64', olcumler, 168192, 0x90000)
    print('ARM57 ÖZ', d, hiz, len(tam), tam.index(engel), engel.decode(), 'kontrol 42', flush=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='d57-oz-') as tmp:
        kos(Path(tmp).resolve(), sys.argv[1])

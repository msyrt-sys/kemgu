"""Konukta .kem → LLVM → ELF → süreç zinciri. Konak yalnız kâhindir."""
from pathlib import Path
import re
import subprocess
import sys

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_kahin import boot
from surec_elf import denetle, derle
from surec_imaj import imajlar


def kos(w, derleyici, konsol):
    programlar = {}
    for ad, kaynak in [('kemgu', 'test/kullanici/kemgu.kem'), ('ir', 'test/kullanici/parcalar/ir_elf.kem')]:
        elf = w / (ad + '.elf')
        derle(derleyici, Path(kaynak), elf)
        programlar[elf.name] = elf.read_bytes()
    ornekler = {
        'kat': ('x * 3 + 1', 'kat(14)-1', 14 * 3 + 1 - 1),
        'art': ('x + 5', 'art(7)', 7 + 5),
        'az': ('x - 12', 'az(27)*3', (27 - 12) * 3),
    }
    kaynaklar, ir = {}, {}
    for ad, (govde, cagri, _) in ornekler.items():
        veri = (f'işlev {ad}(x: tam32) -> tam32 {{ ver {govde}; }}\n'
                f'işlev main() -> tam32 {{ ver {cagri}; }}\n').encode()
        yol = w / f'{ad}.kem'
        yol.write_bytes(veri)
        kaynaklar[yol.name] = veri
        ir[ad] = subprocess.check_output(['build/codegen', '--llvm', '--mimari', 'x86_64-none', yol])
    kaynaklar.update({'kesik.ll': ir['kat'][:-3], 'fark.ll': ir['kat'].replace(b'call i32 @kat', b'call i32 @yok'),
                      'tur.ll': ir['kat'].replace(b'mul i32', b'udiv i32')})
    usb, nvme, sata = imajlar(w, programlar, dosyalar=kaynaklar)
    boy = {}

    def olc(ham):
        m = re.fullmatch(rb'ELF bayt, heap, tik\n(\d+)\n(\d+)\n(\d+)\n\[ir.elf pid=\d+ cikis=0\]\n', ham)
        assert m, ham[-150:]
        boy[ad], heap, tik = map(int, m.groups())
        print('D54 ELF', derleyici, ad, len(kaynaklar[ad + '.kem']), len(ir[ad]), boy[ad], heap, tik, flush=True)

    def cikis(ham):
        assert re.fullmatch(fr'\[{ad}.elf pid=\d+ cikis={sonuc}\]\n'.encode(), ham), ('dönüş', sonuc, ham[-100:])

    def red(ham):
        assert re.fullmatch(rb'ir_elf: desteklenmeyen IR\n\d+\n[^\n]+\n\[ir.elf pid=\d+ cikis=1\]\n', ham), ham[-100:]

    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = konsol(w, q, p, ser)
        for ad, (_, _, sonuc) in ornekler.items():
            c.run(f'/ev/bin/kemgu.elf --llvm /ev/veri/{ad}.kem > /ev/{ad}.ll')
            c.run(f'calistir /ev/bin/ir.elf /ev/{ad}.ll /ev/{ad}.elf', olc)
            c.run(f'calistir /ev/{ad}.elf', cikis)
        for ad in ('kesik', 'fark', 'tur'):
            c.run(f'calistir /ev/bin/ir.elf /ev/veri/{ad}.ll /ev/hata.elf', red)
        c.shutdown()
    fat = Fat(usb[1].read())
    assert 'HATA.ELF' not in {s.upper() for s in fat.directory(fat.root)}
    for ad in ornekler:
        assert icerik(fat, ad + '.ll') == ir[ad]
        elf = w / (ad + '.elf')
        elf.write_bytes(icerik(fat, elf.name))
        assert elf.stat().st_size == boy[ad]
        denetle(elf)
    print('DALGA54 ELF üç dönüş ve üç ret geçti', flush=True)


if __name__ == '__main__':
    from boru_kahin import BoruConsole
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]), BoruConsole)

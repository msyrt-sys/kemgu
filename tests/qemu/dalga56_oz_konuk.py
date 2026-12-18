"""Üretecin kendi kaynağını ve bir işlevini gerçek konukta derlemeyi dene."""
from pathlib import Path
import re
import subprocess
import sys

from acilis_kaydi import icerik
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga55_ir import llvm
from dalga55_korpus import konak
from surec_elf import derle
from surec_imaj import imajlar

sys.path.insert(0, 'tools/codex')
from dalga56_oz import PARCA, kaynak


def kos(w, d):
    paket = {}
    for ad, p in [('kemgu', Path('test/kullanici/kemgu.kem')), ('olc', PARCA.with_name('ir_olc.kem')),
                  ('ir', PARCA)]:
        hedef = w / (ad + '.elf')
        derle(d, p, hedef)
        paket[hedef.name] = hedef.read_bytes()
    birim = kaynak(w, d)
    tam = llvm(birim)
    satir, = [s for s in PARCA.read_text(encoding='utf-8').splitlines() if s.startswith('işlev ir_hizala(')]
    alt = w / 'alt.kem'
    alt.write_text(satir + '\nişlev main() -> tam32 { ver ir_hizala(39, 6) olarak tam32; }\n', encoding='utf-8')
    assert konak(w, alt) == (42, b'')
    tek = subprocess.run(['build/codegen', '--llvm', '--mimari', 'x86_64-none', PARCA], capture_output=True)
    assert tek.returncode == 1 and tek.stderr.startswith(b'T002 ') and not tek.stdout
    assert len(tam) > 65536
    sinir = llvm(alt).ljust(65536, b'\n')
    dosyalar = {'alt.kem': alt.read_bytes(), 'tek.kem': PARCA.read_bytes(),
                'tam.kem': birim.read_bytes(), 'konak.ll': tam, 'tam.ll': sinir,
                'bayt.kem': Path('drivers/ag/bayt.kem').read_bytes()}
    usb, nvme, sata = imajlar(w, paket, dosyalar=dosyalar)
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = BoruConsole(w, q, p, ser)
        for komut in ('mkdir /ev/veri/drivers', 'mkdir /ev/veri/drivers/ag',
                      'cp /ev/veri/bayt.kem /ev/veri/drivers/ag/bayt.kem'):
            c.run(komut)
        for ad in ('alt', 'tek', 'tam'):
            def sonuc(ham):
                if ad == 'alt':
                    assert re.fullmatch(rb'\d+\n\d+\n42\n\[olc.elf pid=\d+ cikis=0\]\n', ham), ham[-120:]
                else:
                    tani = tek.stderr if ad == 'tek' else b'PANIK: dizi buyutulemedi (tahsis basarisiz)\n'
                    assert re.fullmatch(re.escape(tani) + rb'\[olc.elf pid=\d+ cikis=3\]\n', ham), (
                        ad, len(ham), len(tani), ham[:80], ham[-80:])
            c.run('calistir /ev/bin/olc.elf ' + ad, sonuc)

        def buyuk(ham):
            assert re.fullmatch(rb'ir_elf: IR 65536 bayti asiyor\n\[ir.elf pid=\d+ cikis=1\]\n', ham), ham

        def gecerli(ham):
            assert re.fullmatch(rb'ELF bayt, heap, tik\n(\d+\n){3}\[ir.elf pid=\d+ cikis=0\]\n', ham), ham

        c.run('calistir /ev/bin/ir.elf /ev/veri/konak.ll /ev/yeni.elf', buyuk)
        c.run('calistir /ev/bin/ir.elf /ev/veri/tam.ll /ev/sinir.elf', gecerli)
        c.shutdown()
    fat = Fat(usb[1].read())
    adlar = {ad.lower() for ad in fat.directory(fat.root)}
    assert {'yeni.elf', 'tek.elf', 'tam.elf'}.isdisjoint(adlar)
    assert icerik(fat, 'alt.ll') == llvm(alt)
    assert icerik(fat, 'sinir.elf') == icerik(fat, 'alt.elf')
    assert icerik(fat, 'veri/drivers/ag/bayt.kem') == dosyalar['bayt.kem']
    print('D56 OZ', d, len(PARCA.read_bytes()), len(birim.read_bytes()), len(tam),
          'tek', tek.stderr.splitlines()[0], 'tam tahsis reddi, alt 42, 64 KiB OK')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))

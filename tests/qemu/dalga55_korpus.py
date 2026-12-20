"""Konukta kaynak → IR → ELF. Konak referansını ve disk baytlarını karşılaştır."""
from pathlib import Path
import re
import subprocess
import sys

from acilis_kaydi import icerik
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga55_ir import llvm
from surec_elf import denetle, derle
from surec_imaj import imajlar

KORPUS = [Path('test/cg_korpus', ad + '.kem') for ad in (
    'cg_bos_donus', 'cg5_fib', 'cg5_fakt', 'cg5_gcd', 'cg5_kare',
    'cg1_bolme', 'cg1_mod', 'cg4_elseif', 'cg6_i64param', 'cg6_tam64',
)] + [Path('test/ornekler', ad + '.kem') for ad in ('dongu_toplam', 'toplama')]
RED = {'ret1': 'işlev main() -> tam32 { ver arg_sayi(); }',
       'ret2': 'işlev main() -> tam32 { ver metin_uzunluk(metin_kirp(" abc ")); }'}


def konak(w, kaynak, calisma='build/kdl_runtime.o'):
    exe = w / kaynak.stem
    ir = subprocess.check_output(['build/codegen', '--llvm', kaynak])
    subprocess.run(['clang', '-O0', '-x', 'ir', '-', '-x', 'none', calisma,
                    '-o', exe], input=ir, check=True)
    r = subprocess.run([exe], capture_output=True, timeout=5)
    assert r.returncode >= 0 and not r.stderr, (kaynak, r)
    return r.returncode, r.stdout


def kos(w, d, korpus=KORPUS, red=RED):
    programlar = {}
    for ad, kaynak in [('kemgu', 'test/kullanici/kemgu.kem'),
                       ('ir', 'test/kullanici/parcalar/ir_elf.kem'),
                       ('olc', 'test/kullanici/parcalar/ir_olc.kem')]:
        elf = w / (ad + '.elf')
        derle(d, Path(kaynak), elf)
        programlar[elf.name] = elf.read_bytes()
    etiket = '55' if korpus is KORPUS else ('57' if not red else '56')
    yollar = {f'd{i}': yol for i, yol in enumerate(korpus)}
    dosya = {ad + '.kem': yol.read_bytes() for ad, yol in yollar.items()}
    dosya.update({ad + '.kem': kaynak.encode() for ad, kaynak in red.items()})
    ret_ir = {}
    for ad in red:
        kaynak = w / (ad + '.kem')
        kaynak.write_bytes(dosya[kaynak.name])
        ret_ir[ad] = llvm(kaynak)
    # Kısa gruplar klavye maliyetini düşürür. Her satır ayrı süreçtir.
    gruplar = []
    # D56'da aynı betiğin ilk süreci çıkmışken ikincisi hâlâ çalışabiliyor.
    # Her D56 sürecinin kendi hazır istemini aynı 15 sn içinde iste.
    adet = {'55': 4, '56': 1, '57': 2}[etiket]
    for i in range(0, len(yollar), adet):
        grup = list(yollar)[i:i+adet]
        betik = f'olc{i}.ks'
        dosya[betik] = ''.join(f'calistir /ev/bin/olc.elf {ad}\n' for ad in grup).encode()
        gruplar.append((betik, grup))
    beklenen = {ad: konak(w, yol) for ad, yol in yollar.items()}
    assert any(cikti for _, cikti in beklenen.values())
    usb, nvme, sata = imajlar(w, programlar, dosyalar=dosya)
    sure = {}
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = BoruConsole(w, q, p, ser)
        for betik, grup in gruplar:
            def sonuc(ham):
                for ad in grup:
                    m = re.match(rb'(\d+)\n(\d+)\n(\d+)\n\[olc.elf pid=\d+ cikis=0\]\n', ham)
                    assert m and int(m[3]) == beklenen[ad][0], (ad, beklenen[ad][0], ham)
                    sure[ad] = tuple(map(int, m.groups()[:2]))
                    ham = ham[m.end():]
                assert not ham, ham
            c.run('calistir /ev/veri/' + betik, sonuc)

        def ret(ham):
            assert re.fullmatch(rb'\[olc.elf pid=\d+ cikis=4\]\n', ham), ham
        for ad in red:
            c.run('calistir /ev/bin/olc.elf ' + ad, ret)
        c.shutdown()
    fat = Fat(usb[1].read())
    for ad in red:
        assert icerik(fat, ad + '.ll') == ret_ir[ad], ad
        assert ad.upper() + '.ELF' not in {s.upper() for s in fat.directory(fat.root)}
        assert re.fullmatch(rb'ir_elf: desteklenmeyen IR\n\d+\n[^\n]+\n', icerik(fat, ad + '.log'))
    for ad, yol in yollar.items():
        assert icerik(fat, ad + '.ll') == llvm(yol), yol
        cikti = ad + '.out'
        boy, = (v[1] for k, v in fat.directory(fat.root).items() if k.lower() == cikti)
        assert (icerik(fat, cikti) if boy else b'') == beklenen[ad][1], yol
        elf = w / (ad + '.elf')
        elf.write_bytes(icerik(fat, elf.name))
        denetle(elf)
        print(f'D{etiket}', d, yol.stem, elf.stat().st_size, *sure[ad], flush=True)
    print(f'DALGA{etiket} KORPUS OK',
          d, len(yollar), 'program', len(red), 'ret')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))

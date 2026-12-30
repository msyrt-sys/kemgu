"""Her genişlikte iki uçta okuma ve yazma. Panik kodu ve tanısı konakla aynı olmalı."""
from functools import cache
from pathlib import Path
import shutil
import re
import signal
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from dalga55_ir import llvm
from surec_elf import derle
from surec_imaj import imajlar


def sinirlar():
    for islem, miktar in (('/', 0), ('%', 0), ('<<', -1), ('>>', 32)):
        yield f'işlev main() -> tam32 {{ değişken i: tam32 = {miktar}; ver 3 {islem} i; }}'
    for indis in (-1, 1):
        for eylem in ('ver d[i]();', 'dizi_yaz(d, i, f); ver 0;'):
            yield f"""işlev main() -> tam32 {{
    değişken f: işlev() -> tam32 = || 3;
    değişken d: Dizi<işlev() -> tam32> = [f];
    değişken i: tam32 = {indis};
    {eylem}
}}"""
        for islem in ('ver dizi_al(d, i);', 'dizi_yaz(d, i, 3); ver 0;'):
            yield f"""işlev main() -> tam32 {{
    değişken d: Dizi<tam32> = [7];
    değişken f: işlev(tam32) -> tam32 = |i: tam32| {{ {islem} }};
    ver f({indis});
}}"""
    for tur in ('Y', 'tam8', 'tam16', 'tam32', 'tam64', 'metin', 'kesirli32', 'kesirli64'):
        deger = '"abc"' if tur == 'metin' else f'(7 olarak {tur})'
        if tur.startswith('kesirli'):
            deger = '0.5'
        if tur == 'Y':
            deger = 'Y { a: 7, b: 9 }'
        for indis in (-1, 1):
            for komut in (f'değişken y: {tur} = dizi_al(d, i);', f'dizi_yaz(d, i, {deger});'):
                on = 'yapı Y { a: tam32; b: tam64; }\n' if tur == 'Y' else ''
                yield on + f'''işlev main() -> tam32 {{
    değişken d: Dizi<{tur}> = [];
    dizi_ekle(d, {deger});
    değişken i: tam32 = {indis};
    {komut}
    ver 0;
}}'''


@cache
def panik_komutu():
    # test/panik182.sh ile aynı koşul. Boruya bağlı döküm yardımcısı
    # beklenen paniklerde beş saniyelik konak süresini tüketmesin.
    desen = Path('/proc/sys/kernel/core_pattern')
    arac = shutil.which('prlimit')
    if sys.platform.startswith('linux') and arac:
        try:
            if desen.read_bytes().startswith(b'|'):
                komut = (arac, '--core=1:1', '--')
                if subprocess.run([*komut, 'true'], stderr=subprocess.DEVNULL).returncode == 0:
                    return komut
        except OSError:
            pass
    return ()


def konak_panik(w, yol, calisma='build/kdl_runtime.o'):
    exe = w / yol.stem
    ir = subprocess.check_output(['build/codegen', '--llvm', yol])
    subprocess.run(['clang', '-O0', '-x', 'ir', '-', '-x', 'none', calisma,
                    '-o', exe], input=ir, check=True)
    r = subprocess.run([*panik_komutu(), exe], cwd=w, capture_output=True, timeout=5)
    assert r.returncode == -signal.SIGABRT and not r.stdout, (yol, r.returncode)
    assert r.stderr.startswith(b'PANIK: '), (yol, r.stderr)
    return 128 - r.returncode, r.stderr


def kos(w, d):
    elf = w / 'ir.elf'
    derle(d, Path('test/kullanici/parcalar/ir_elf.kem'), elf)
    dosya, denemeler = {}, []
    for i, kaynak in enumerate(sinirlar()):
        ad = f's{i}'
        yol = w / (ad + '.kem')
        yol.write_text(kaynak, encoding='utf-8')
        dosya[ad + '.ll'] = llvm(yol)
        kod, hata = konak_panik(w, yol)
        denemeler.append((ad, kod, hata))
    gruplar = []
    for i in range(0, len(denemeler), 5):
        grup = denemeler[i:i+5]
        ad = f't{i}.ks'
        dosya[ad] = ''.join(f'calistir /ev/bin/ir.elf /ev/veri/{a}.ll /ev/{a}.elf\n'
                            f'calistir /ev/{a}.elf\n' for a, _, _ in grup).encode()
        gruplar.append((ad, grup))
    usb, nvme, sata = imajlar(w, {'ir.elf': elf.read_bytes()}, dosyalar=dosya)
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = BoruConsole(w, q, p, ser)
        for ad, grup in gruplar:
            def denetle(ham):
                for a, kod, hata in grup:
                    m = re.match(rb'ELF bayt, heap, tik\n(\d+\n){3}\[ir\.elf pid=\d+ cikis=0\]\n'
                                 + re.escape(hata) + fr'\[{a}\.elf pid=\d+ cikis={kod}\]\n'.encode(), ham)
                    assert m, (a, kod, hata, ham[:200])
                    ham = ham[m.end():]
                assert not ham, ham
            c.run('calistir /ev/veri/' + ad, denetle)
        c.shutdown()
    print('DALGA56 SINIR OK', d, len(denemeler))


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))

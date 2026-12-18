"""Gerçek ir.elf ile tüm tek dosya girdilerini ölç. Üretilen ELF'leri çalıştırma."""
from pathlib import Path
import json
import re
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot
from surec_elf import derle
from surec_imaj import imajlar


def kos(w, d):
    elf = w / 'ir.elf'
    derle(d, Path('test/kullanici/parcalar/ir_elf.kem'), elf)
    tablo, dosyalar, sirada = {}, {}, []
    for dizin in ('test/cg_korpus', 'test/ornekler'):
        for yol in sorted(Path(dizin).glob('*.kem')):
            r = subprocess.run(['build/codegen', '--llvm', '--mimari', 'x86_64-none', yol],
                               capture_output=True, timeout=60)
            if r.returncode:
                assert r.returncode == 1 and r.stderr, (yol, r.returncode)
                tablo[str(yol)] = 'ön uç ' + r.stderr.decode().split()[0]
            elif len(r.stdout) > 65536:
                tablo[str(yol)] = 'IR > 64 KiB'
            else:
                assert r.stdout.startswith(b'target triple'), yol
                dosyalar[f'i{len(sirada)}.ll'] = r.stdout
                sirada.append(str(yol))
    # FAT dizinindeki arama maliyeti birikmesin. Her 72 kaynakta imajlar yenilenir.
    for bas in range(0, len(sirada), 72):
        son = min(len(sirada), bas+72)
        tur(w, elf, sirada, tablo, {f'i{i}.ll': dosyalar[f'i{i}.ll'] for i in range(bas, son)}, bas, son)
    assert tablo['test/cg_korpus/cg5_fib.kem'] == 'kabul'
    assert tablo['test/cg_korpus/cg6_trunc.kem'].startswith('ön uç ')
    print('KAPSAM56', d.name, json.dumps(tablo, sort_keys=True, ensure_ascii=False))


def tur(w, elf, sirada, tablo, dosyalar, bas, son):
    gruplar = []
    for i in range(bas, son, 8):
        grup = range(i, min(i + 8, son))
        betik = ''.join(f'calistir /ev/bin/ir.elf /ev/veri/i{j}.ll /ev/x{j}\n' for j in grup)
        ad = f't{i}.ks'
        dosyalar[ad] = betik.encode()
        gruplar.append((ad, grup))
    usb, nvme, sata = imajlar(w, {'ir.elf': elf.read_bytes()}, dosyalar=dosyalar)
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = BoruConsole(w, q, p, ser)
        for ad, grup in gruplar:
            def sonuc(ham):
                kayit = re.split(rb'\[ir\.elf pid=\d+ cikis=(\d+)\]\n', ham)
                assert len(kayit) == 2 * len(grup) + 1 and not kayit[-1], (ad, ham[:500], ham[-120:])
                for j, metin, kod in zip(grup, kayit[::2], kayit[1::2]):
                    if kod == b'0':
                        assert re.fullmatch(rb'ELF bayt, heap, tik\n(\d+\n){3}', metin), metin
                        durum = 'kabul'
                    else:
                        m = re.fullmatch(rb'ir_elf: desteklenmeyen IR\n(\d+)\n([^\n]+)\n', metin)
                        assert kod == b'1' and m, (j, metin, kod)
                        durum = m[2].decode().strip()
                        if durum == 'eksik IR':
                            assert b'@main(' not in dosyalar[f'i{j}.ll'], sirada[j]
                            durum = 'main yok'
                    tablo[sirada[j]] = durum
            c.run(f'calistir /ev/veri/{ad}', sonuc)
        c.shutdown()


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))

"""Konukta üretilen simge adreslerini ve panikte etkin işlevi denetle."""
from pathlib import Path
import re
import struct
import subprocess
import sys

from acilis_kaydi import icerik
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga56_sinir import konak_panik
from surec_elf import derle, yuklemeyi_denetle
from surec_imaj import imajlar


def simgeler(p, veri):
    p.write_bytes(veri)
    # Burada main bir kullanıcı simgesidir. Tam tanım kümesini aşağıda
    # denetle, önceden bağlanmış sistem araçlarının ad listesini kullanma.
    assert yuklemeyi_denetle(p) == (len(veri), 1)
    # Tek yük bölümünün ardından bölüm tablosu, simgeler ve adlar gelir.
    sh, = struct.unpack_from('<Q', veri, 40)
    boy, = struct.unpack_from('<Q', veri, 96)
    assert 4096+boy <= sh and sh+4*64 < len(veri)
    nm = subprocess.check_output(['llvm-nm', '--defined-only', p], text=True)
    assert len(nm.splitlines()) == 2
    tablo = {ad: int(va, 16) for va, tur, ad in map(str.split, nm.splitlines()) if tur == 'T'}
    assert set(tablo) == {'hesap', 'main'} and tablo['hesap'] < tablo['main'], tablo
    for ad, va in tablo.items():
        yer = va - 0x54200000 + 4096
        etiket = f'Islev: {ad}\0'.encode()
        assert 4096 + len(etiket) <= yer < 4096 + boy
        assert veri[yer-len(etiket):yer] == etiket, ad


def kos(w, d):
    paket = {}
    for ad, p in [('kemgu', 'kemgu.kem'), ('ir', 'parcalar/ir_elf.kem')]:
        elf = w / (ad + '.elf')
        derle(d, Path('test/kullanici', p), elf)
        paket[elf.name] = elf.read_bytes()
    dosya, bek = {}, {}
    for ad, islem, arg in [('bol', 'ver 7 / x;', 0), ('kay', 'ver 1 << x;', 32),
                           ('dizi', 'değişken d: Dizi<tam32> = [42]; ver d[x];', 1),
                           ('don', 'ver x;', 0)]:
        son = f'hesap({arg})'
        if ad == 'don':
            son = '4 / ' + son
        yol = w / (ad + '.kem')
        yol.write_text(f'''işlev hesap(x: tam32) -> tam32 {{ {islem} }}
işlev main() -> tam32 {{ ver {son}; }}
''', encoding='utf-8')
        dosya[yol.name] = yol.read_bytes()
        kod, tani = konak_panik(w, yol)
        assert kod == 134
        bek[ad] = tani + (b'Islev: main\n' if ad == 'don' else b'Islev: hesap\n')
    dosya['ret.kem'] = 'işlev main() -> tam32 { ver arg_sayi(); }'.encode()
    # Açılış parantezi veya satır sonu gelmeden biten işlev adı.
    dosya['yarim.ll'] = b'target triple = "x86_64-unknown-none-elf"\ndefine i32 @yarim'
    usb, nvme, sata = imajlar(w, paket, dosyalar=dosya)
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = BoruConsole(w, q, p, ser)
        c.run('cd /ev/veri')
        for ad, tani in bek.items():
            def basari(ham):
                assert re.fullmatch(rb'ELF bayt, heap, tik\n(\d+\n){3}' + ad.encode() +
                                    rb'\.elf\n\[kemgu\.elf pid=\d+ cikis=0\]\n', ham), (ad, ham)

            def panik(ham):
                assert re.fullmatch(re.escape(tani) + fr'\[{ad}\.elf pid=\d+ cikis=134\]\n'.encode(), ham), (ad, ham)

            c.run(f'kemgu derle --ayikla {ad}.kem', basari)
            c.run(f'calistir /ev/veri/{ad}.elf', panik)

        def ret(ham):
            assert re.fullmatch(rb'ir_elf: desteklenmeyen IR\n\d+\n[^\n]+\nkemgu: derleme basarisiz\n'
                                rb'\[kemgu\.elf pid=\d+ cikis=1\]\n', ham), ham

        c.run('kemgu derle --ayikla ret.kem', ret)
        def yarim(ham):
            assert re.fullmatch(rb'ir_elf: desteklenmeyen IR\n\d+\ndefine i32 @yarim\n'
                                rb'\[ir\.elf pid=\d+ cikis=1\]\n', ham), ham

        c.run('ir --ayikla yarim.ll yarim.elf', yarim)
        c.shutdown()
    fat = Fat(usb[1].read())
    veri, = [k for ad, (k, _, _) in fat.directory(fat.root).items() if ad.lower() == 'veri']
    adlar = {ad.lower() for ad in fat.directory(veri)} - {'.', '..'}
    assert adlar == set(dosya) | {ad + '.elf' for ad in bek}, adlar
    for ad in bek:
        simgeler(w / (ad + '.elf'), icerik(fat, 'veri/' + ad + '.elf'))
    print('DALGA57 AYIKLA OK', d, len(bek), 'panik, ret ve simgeler')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))

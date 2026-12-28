"""H5. Aynı ELF deneyi iki çekirdekte, FAT, /ram ve salt okunur ext4."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import statistics
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic_ns
from unittest.mock import patch
from uuid import UUID

from ag104 import CEKIRDEK, SeriAkis, SurecConsole, boot, cekirdek_derle, imajlar, kabuk_ac, seri_komut
from bekle import bekle
from dalga12_imaj import DATA, gpt
from g6.ramdisk import olustur
import surec_elf
from surec_imaj import kurulu_esp
from yas115 import bellek_bekle

LINUX = UUID('0FC63DAF-8483-4772-8E79-3D69D8477DE4')
MIB = bytes(range(256))*4096


def derle(w, arm):
    # Deney ELF’inde aç, kapat, oku, bilgi ve akış çağrılarını say.
    sis = 'runtime/kullanici/ortak/kem_sis.kem'
    kaynak = Path(sis).read_text(encoding='utf8')
    oku = 'ver sis_cagir(43,fd,buf,n);'
    kapat = 'ver sis_cagir(42,fd,0,0);'
    assert kaynak.count(oku) == kaynak.count(kapat) == 1
    kod = ('küresel değişken okuma117: tam64=0;\n'
           'küresel değişken dosya117: tam64=0;\n' + kaynak)
    for no in (41, 42, 43, 46, 89):
        yer = f'ver sis_cagir({no},'
        assert kod.count(yer) == 1
        kod = kod.replace(yer, 'dosya117=dosya117+1; '+yer)
    kod = kod.replace(oku, 'okuma117=okuma117+1; '+oku).replace(
        kapat, 'eğer okuma117>=64 { sis_metin("oku "); sis_metin(tam_metin(okuma117)); '
        'sis_metin(" dosya "); sis_metin(tam_metin(dosya117)); sis_bayt_yaz(1,10); } '+kapat)
    gecici = w/'sis.kem'
    gecici.write_text(kod, encoding='utf8')
    ortak = tuple(str(gecici) if s == sis else s for s in surec_elf.ORTAK)
    elf = w/'p.elf'
    with patch.object(surec_elf, 'ORTAK', ortak):
        surec_elf.derle('build/codegen', Path('tests/qemu/parca117.kem'), elf, arm=arm)
    programlar = {elf.name: elf.read_bytes()}
    if not arm:
        # Uzun bellek ölçümündeki aynı dosya yükünü kısa kapıda da doğrula.
        ad = w/'ad117.elf'
        surec_elf.derle('build/codegen', Path('tests/qemu/basamak117.kem'), ad)
        programlar[ad.name] = ad.read_bytes()
    return programlar


def ext4(w):
    kok = w/'ext'
    kok.mkdir()
    veri = MIB[:100000]+bytes((9, 10, 11))
    (kok/'test.bin').write_bytes(veri)
    imaj = w/'ext.img'
    with imaj.open('wb') as f:
        f.truncate(64*len(MIB))
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext4', '-b', '1024', '-O', '^dir_index',
                    '-d', kok, imaj], check=True)
    assert subprocess.check_output(['debugfs', '-R', 'cat /test.bin', imaj]) == veri
    return imaj


def sure_olc(komut, satir, seri):
    # Dosya açma, ELF yükleme, tuş yankısı ve sonuç sorgusu dışarıda.
    # İki işaret tek okumada geldiyse bu örneğe süre biçilemez.
    ilk = seri.stat().st_size
    with ThreadPoolExecutor(max_workers=1) as havuz:
        sonuc = havuz.submit(komut, satir)

        def izle():
            if sonuc.done():
                sonuc.result()
            return seri.read_bytes()[ilk:]

        a = bekle("okuma başı", izle, lambda b: b'BAS117' in b, aralik=.0002, bildirim=seri)
        bas = monotonic_ns()
        bekle("okuma sonu", izle, lambda b: b'SON117' in b, aralik=.0002, bildirim=seri)
        ms = (monotonic_ns()-bas)/1e6
        return sonuc.result(), None if b'SON117' in a else ms


def dene(komut, kok, seri):
    for kip, yer in [('yaz', kok), ('yaz', '/ram'), ('salt', '/mnt/deney')]:
        print(kip, yer, komut(f'baslat p {kip} {yer}/test.bin'))
    sure = {'bayt': [], 'blok': []}
    for kip in ['bayt', 'blok', 'blok', 'bayt']*4:
        if len(sure[kip]) == 3:
            continue
        b, ms = sure_olc(komut, f'baslat p {kip} {kok}/veri/mb.bin', seri)
        print(kip, ms, 'ms', b)
        # python3 -c 'print(2**20//16384+1,2**20//16384+5)' → son okuma ve dört ek çağrı.
        assert re.findall(rb'oku (\d+) dosya (\d+)\n', b) == [(b'65', b'69')], b
        if ms is not None:
            sure[kip].append(ms)
    assert all(len(v) == 3 for v in sure.values()), sure
    a, b = map(statistics.median, sure.values())
    print(f'1 MiB okuma ortancası bayt {a:.2f} ms, blok {b:.2f} ms, oran {a/b:.3f}')


def arm(w, elf, ext):
    (w/'bos').mkdir()
    ram = w/'ram.fat'
    ram.write_bytes(olustur(w/'bos', arm=True))
    with kabuk_ac(w/'vm', Path('build/kem_os.img').resolve(), dosyalar={'bin': elf, 'veri': {'mb.bin': MIB}},
                  bolumler=((ram, 0, DATA), (ext, 0, LINUX))) as (s, _, _):
        s.komut('bagla ext4 virtio0p4 /mnt/deney', b'')

        def calistir(satir):
            b = s.komut(satir, sure=60)
            kod = s.komut('sonuc')
            assert kod == b'42\n', (satir, kod, b)
            return b

        dene(calistir, '/ev', s.seri)


def x86(w, elf, ext):
    cekirdek_derle(w, 'build/codegen', CEKIRDEK)
    usb, _, sata = imajlar(w, elf, dosyalar={'mb.bin': MIB})
    kurulu_esp(usb[0])
    nvme, = gpt(w/'ext4-nvme.img', [(ext, 0, DATA)])
    with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
              ag_aygitlari=('-nic', 'none'), smp=1) as (q, p, ser):
        SurecConsole(w, q, p, ser)
        with ser.open('rb') as f:
            f.seek(0, 2)
            s = SeriAkis(p, f)
            for satir in ['bagla --yazilabilir usb0p2', 'bagla ext4 nvme0p1 /mnt/deney']:
                b = seri_komut(s, satir)
                assert b'HATA' not in b, b

            def calistir(satir):
                b = seri_komut(s, satir)
                assert b' cikis=42]' in b, (satir, b)
                return b

            dene(calistir, '/diskler/usb0p2', ser)
            b = seri_komut(s, 'baslat ad117')
            assert b'500 tur tamam\n' in b and b' cikis=0]' in b, b
    assert nvme.read() == ext.read_bytes()


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--mimari', choices=['arm', 'x86'])
    sec = p.parse_args().mimari
    for ad, kos in [('arm', arm), ('x86', x86)]:
        if not sec or ad == sec:
            bellek_bekle()
            with TemporaryDirectory(dir='build', prefix='p117-') as d:
                w = Path(d).resolve()
                print(ad)
                kos(w, derle(w, ad == 'arm'), ext4(w))

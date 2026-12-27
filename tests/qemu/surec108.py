"""ARM64 süreç ömrü, bekleme sınırları ve aktarım sözleşmesi."""
import argparse
from pathlib import Path
import re
from struct import iter_unpack
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from dalga43_arm import EK, AG
from dalga12_imaj import DATA
from dalga31_arm_kullanici_kahin import ext2_imaj
from smp_kahin import bellek, sayac, semboller
from surec_elf import derle


def paket(w, d):
    dosyalar = {}
    for kaynak in (Path('tests/qemu/surec108.kem'), Path('test/kullanici/ortamden.kem')):
        elf = w/kaynak.with_suffix('.elf').name
        if kaynak.stem == 'surec108':
            temel = kaynak.with_name('kaynak_omru.kem').read_text(encoding='utf-8')
            hedef = w/kaynak.name
            hedef.write_text(temel.split('işlev kullanici_main(')[0]+kaynak.read_text(encoding='utf-8'),
                             encoding='utf-8')
            kaynak = hedef
        derle(d, kaynak, elf, arm=True)
        dosyalar[elf.name] = elf.read_bytes()
    return {'bin': dosyalar}


def kos(w, img, veri, cpu, n, sec):
    sim = semboller(img.with_suffix('.elf'))
    sorun = []
    with kabuk_ac(w/f'vm{cpu}', img, True, dosyalar=veri,
                  bolumler=((w/"ext2.img", 0, DATA),), ek=(*EK, '-no-reboot', '-smp', str(cpu)), ag=AG) as (c, q, _):
        def oku(ad):
            return sayac(q, w, sim[ad])

        assert max(1, oku('kas_adet')) == cpu

        def dene(ad, komut, denetle):
            if sec and ad not in sec:
                return
            v = c.komut(komut, sure=180)
            sonuc = c.komut('sonuc')
            ok = sonuc == b'0\n' and denetle(v)
            print(cpu, ad, v, sonuc, 'OK' if ok else 'KIRMIZI', flush=True)
            if not ok:
                sorun.append((cpu, ad))
            q.call('stop')
            try:
                assert oku('ael_bos') == 3584 and not any(bellek(q, w, oku('ael_sahip'), 3584*8))
                assert not oku('ael_dolu') and not any(bellek(q, w, oku('ael_isler'), 64))
                sk = oku('sk_alan')
                assert sk and not any(v for v, in iter_unpack('<Q1016x', bellek(q, w, sk, 32*1024)))
            finally:
                q.call('cont')

        def zaman(v, kod):
            m = re.search(rb'^OMUR sure (\d+) (\d+)$', v, re.M)
            return (m and 70 <= int(m[1]) <= 750 and 1400 <= int(m[2]) <= 1750
                    and f'OMUR donus {kod} {kod}\n'.encode() in v and b'OMUR sinyal108 0 0\n' in v)

        dene('zincir', f'baslat surec108 zincir {n}', lambda v: f'OMUR zincir {n} 0\n'.encode() in v)
        dene('soket', 'baslat surec108 sinyal108 1', lambda v: zaman(v, -110))
        dene('ekran', 'baslat surec108 sinyal108 2', lambda v: zaman(v, 0))
        c.komut('bagla ext2-rw virtio0p3 /mnt/veri', b'')
        dene('paket', 'baslat surec108 paket108 0', lambda v: b'OMUR paket108 -16 0\n' in v)
        for satir in ('ayarla GIZLI=yerel', 'disa AD=Agac Is', 'disa BOS='):
            c.komut(satir, b'')
        dene('ortam', 'baslat ortamden iki', lambda v: v.count(b'AD=Agac Is\nBOS=\n') == 2 and b'GIZLI' not in v)
    return sorun


def sinav(img, derleyici, n, sec=(), cpular=(1, 4)):
    with TemporaryDirectory(dir='build', prefix='s108-') as td:
        w = Path(td).resolve()
        ext2_imaj(w)
        veri = paket(w, derleyici)
        sorun = []
        for cpu in cpular:
            sorun.extend(kos(w, img, veri, cpu, n, sec))
        if sorun:
            raise AssertionError(sorun)
        print('Süreç108 OK', n, 'öksüz, 3584 boş çerçeve, 0 süreç, 0 soket')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--adet', type=int, default=1, choices=(1, 200))
    p.add_argument('--derleyici', default='build/codegen')
    a = p.parse_args()
    sinav(Path('build/kem_os.img').resolve(), a.derleyici, a.adet)

"""Diskten çalışan EL0 programları. İzinleri TTBR'den bağımsız olarak çöz."""
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from smp_kahin import bellek, sayac, semboller
from surec_elf import derle

MASKE = 0x0000fffffffff000
CERCEVE = 3584
KAYNAKLAR = ('echo', 'wc', 'kedi', 'boruden', 'hesap', 'merhaba', 'buyukelf', 'surecden', 'sinyal', 'abi103', 'fp103')


def derle_elf(w, derleyici):
    dosya = {}
    for ad in KAYNAKLAR:
        p = Path('tests/qemu' if ad in ('abi103', 'fp103') else 'test/kullanici')/(ad+'.kem')
        elf = w/(ad+'.elf')
        derle(derleyici, p, elf, arm=True)
        dosya[elf.name] = elf.read_bytes()
    return dosya


def sayfalar(q, w, r, sahip):
    ttbr = sayac(q, w, r+8)
    l1 = ttbr & MASKE
    l2 = sayac(q, w, l1+8) & MASKE
    tablolar = [l1, l2]
    veriler = {}
    izinler = set()
    for i in range(7):
        bas = 0x54200000 + (i << 21)
        l3 = sayac(q, w, l2+((bas >> 21) & 511)*8) & MASKE
        tablolar.append(l3)
        for j, (g,) in enumerate(struct.iter_unpack('<Q', bellek(q, w, l3, 4096))):
            if g == 0:
                continue
            va = bas+j*4096
            assert g & 0x843 == 0x843, (hex(va), hex(g))
            yaz, kos = not g & 128, not g & (1 << 54)
            assert not (yaz and kos), ('W^X', hex(va))
            assert va < 0x54e00000 or va >= 0x54f00000 and yaz and not kos
            izinler.add((yaz, kos))
            veriler[va] = g & MASKE
    assert (False, True) in izinler and (True, False) in izinler
    assert all(va in veriler for va in range(0x54f00000, 0x55000000, 4096))
    assert 0x54eff000 not in veriler and len(veriler) == sayac(q, w, r+136)
    fiziksel = set(tablolar) | set(veriler.values())
    assert len(fiziksel) == len(tablolar)+len(veriler)
    assert fiziksel == {0x45200000+i*4096 for i, kim in enumerate(sahip) if kim == r}
    return ttbr >> 48, fiziksel


def kos(w, imaj, dosya):
    sim = semboller(imaj.with_suffix('.elf'))
    with kabuk_ac(w/'vm', imaj, True, dosyalar={'bin': dosya},
                  ek=('-no-reboot', '-smp', '2')) as (c, q, _):
        def oku(ad):
            return sayac(q, w, sim[ad])

        def iade():
            assert oku('ael_bos') == CERCEVE, ('iade', oku('ael_bos'))
            assert not any(bellek(q, w, oku('ael_sahip'), CERCEVE*8))
            assert not any(bellek(q, w, oku('ael_isler'), 64))

        def calistir(ad, kod=0, cikti=b''):
            c.komut('baslat '+ad, cikti, sure=25)
            sonuc = c.komut('sonuc')
            assert sonuc == f'{kod}\n'.encode(), (ad, sonuc)
            iade()

        for i in (1, 2):
            c.komut('baslat hesap uzun surekli &', f'pid={i}\n'.encode())
            c.komut(f'oldur -DURDUR {i}', f'[{i}] durdu\n'.encode())
        q.call('stop')
        try:
            sahip = struct.unpack('<3584Q', bellek(q, w, oku('ael_sahip'), CERCEVE*8))
            assert sahip.count(0) == oku('ael_bos'), ('iade', sahip.count(0), oku('ael_bos'))
            yuva = struct.unpack('<8Q', bellek(q, w, oku('ael_isler'), 64))
            (a, x), (b, y) = [sayfalar(q, w, r, sahip) for r in yuva if r]
            assert a != b and x.isdisjoint(y)
            print('ASID', a, b, 'ayrık çerçeve', len(x), len(y), 'W^X ve koruma OK')
        finally:
            q.call('cont')
        for i in (1, 2):
            c.komut(f'sonlandir %{i}', b'')
            assert b'SONLANDIRILDI' in c.komut(f'bekle %{i}')
        iade()
        c.komut('baslat sinyal sonlandir &', b'pid=3\n')
        r = sayac(q, w, oku('ael_isler')+16)
        kanal = sayac(q, w, r+96)
        bekle('SINYAL HAZIR', lambda: sayac(q, w, kanal+16),
              lambda n: n >= len(b'SINYAL HAZIR\n'), surec=c.surec)
        c.komut('oldur -SONLANDIR 3', b'')
        cikti = c.komut('bekle %3')
        assert cikti.startswith(b'SINYAL HAZIR\nSINYAL 15\nSINYAL DONDU\n'), ('sinyal', cikti)
        iade()
        for i in (4, 5):
            c.komut('baslat fp103 &', f'pid={i}\n'.encode())
        tablo = oku('ael_isler')
        bekle('FP/SIMD iki işin dönüşü', lambda: bellek(q, w, tablo, 64),
              lambda b: not any(b), sure=10, surec=c.surec)
        for i in (4, 5):
            assert b'cikis=0]' in c.komut(f'bekle %{i}'), ('FP/SIMD', i)
        iade()
        calistir('abi103')
        calistir('surecden yigin-sinir')
        calistir('surecden yigin-asim', 139)
        calistir('merhaba iki', 2, b'/ev/bin/merhaba.elf\niki\n')
        calistir('buyukelf')
        calistir('boruden')
        calistir('surecden')
        c.komut('baslat echo bir iki uc | baslat wc -w', b'3\n')
        c.komut('baslat echo bir iki uc > /ev/satir', b'')
        c.komut('baslat wc -w < /ev/satir', b'3\n')
        iade()
        for _ in range(100):
            c.komut('baslat echo merhaba', b'merhaba\n')
            iade()
        print('ARM ELF, SVC, sinyal, boru, 100 çocuk ve 100 aç-kapat OK', CERCEVE)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='s103-') as td:
        kok = Path(td).resolve()
        kos(kok, Path('build/kem_os.img').resolve(), derle_elf(kok, sys.argv[1]))

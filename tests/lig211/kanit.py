"""Hızlı ve denetimli yolları ayrı ayrı zorla."""
import re
import struct
import subprocess as sp
from lig import KOK, bagla, kos, oku, yaz

KAYNAK = KOK/'dongu/kanit.kem.in'


def yapi(ir):
    def bul(ad):
        return re.search(r'^define [^\n]*@'+ad+r'211\(.*?^}', ir, re.M | re.S)[0]
    s = bul('secim')
    return ('insertvalue {i8, i64} undef, i8 1, 0' in s and
            'insertvalue {i8, i64} zeroinitializer' in s,
            'getelementptr i32, ptr' in bul('yarim'),
            'icmp ugt i32' in bul('maske') and 'getelementptr i32, ptr' in bul('maske'))


def dene(d, derleyici='build/kemgu'):
    kod = oku(KAYNAK)
    f = d/'kanit.kem'
    for a, b, beklenen in [
        ('j = (j+1) & 7;', 'j = j+1;', (True, True, False)),
        ('j = (j+1) & 7;', 'j = (j+1) & 15;', (True, True, False)),
        ('değişken j: tam32 = n-1-i;\n        t', 'değişken j: tam32 = n-1-i; j = j-1; t', (True, False, True)),
        ('iken i < n/2 {\n        değişken j: tam32 = n-1-i;\n        t',
         'iken i < n/(n-1) {\n        değişken j: tam32 = n-1-i;\n        t', (True, False, True)),
        ('dışa işlev maske211', 'gerçekzamanlı işlev rt211() -> tam32 { ver 0; }\ndışa işlev maske211', (False,)*3),
        ('dışa işlev maske211', 'işlev giz211(x: sabitsüre<tam32>) -> sabitsüre<tam32> { ver x; }\ndışa işlev maske211', (False,)*3),
    ]:
        if kod.count(a) != 1:
            raise ValueError(a)
        yaz(f, kod.replace(a, b, 1))
        if yapi(kos(derleyici, '--llvm', f)) != beklenen:
            raise ValueError(b)
    ir = kos(derleyici, '--llvm', KAYNAK)
    if yapi(ir) != (True,)*3:
        raise ValueError(yapi(ir))
    ll = d/'kanit.ll'
    yaz(ll, ir)
    exe = bagla(d/'kanit', [ll, KOK/'dongu/kanit.c'], 'K')
    if kos(exe) != '100000 eşlik geçti\n':
        raise ValueError('Kâhin çıktısı')
    for kip in ('maske', 'ters'):
        for n in range(8):
            p = sp.run([exe, kip, str(n)], capture_output=True, timeout=5)
            iz = struct.pack('=16I', *((i+1 if kip == 'maske' else 32-i) if i < n else 0 for i in range(16)))
            hata = f'PANIK: dizi sınır ihlali (i={n}, boyut={n})\n'.encode()
            if (p.returncode, p.stdout, p.stderr) != (86, iz, hata):
                raise ValueError((kip, n, p))
    print('Üç kural, altı olumsuz şekil, 100000 eşlik, 16 panik ve yazma sırası geçti')

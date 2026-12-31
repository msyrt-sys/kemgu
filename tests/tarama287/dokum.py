"""Clang döngü başlığından bir turu çıkar. llvm-mca dalları izlemez."""
import re
import sys
import tempfile
from pathlib import Path
from olc import HIZ, ISLER, KOK, derle, kos, oku, uret


def govde(asm, ad):
    return asm.split('\n'+ad+':', 1)[1].split('.Lfunc_end', 1)[0]


def yollar(g, x86):
    # Derleyicinin iç döngü dediği başlığa, başka bir döngüyü dolaşmadan dön.
    # Dış tura çıkmayı önlemek için üst döngünün başlığını da kes.
    komut, etiket, bas, dis = [], {}, [], set()
    for satir in g.splitlines():
        s = satir.split('#' if x86 else '//')[0].strip()
        if s.endswith(':'):
            etiket[s[:-1]] = len(komut)
        if 'Inner Loop Header:' in satir:
            bas.append(len(komut))
        elif 'This Loop Header:' in satir:
            dis.add(len(komut))
        elif s and not s.startswith('.') and not s.endswith(':'):
            komut.append(s)
    if not bas:
        raise ValueError(('Döngü başlığı', bas))

    def gez(i, iz):
        if i in dis or i == len(komut) or (iz and i in bas and i != iz[0]):
            return
        if i in iz:
            if i == iz[0]:
                yield [komut[j] for j in iz]
            return
        op = komut[i].split()[0]
        if op in ('ret', 'retq', 'brk', 'ud2'):
            return
        if re.fullmatch(r'j\w+' if x86 else r'b(\.\w+)?|[ct]bn?z', op):
            yield from gez(etiket[komut[i].split()[-1]], iz+[i])
        if op not in ('jmp', 'b'):
            yield from gez(i+1, iz+[i])

    # Dış döngü açıldığında aynı iç döngünün birden fazla kopyası olur.
    izler = []
    for ilk in bas:
        yollar = list(gez(ilk, []))
        if not yollar:
            raise ValueError(('Geri kenar bulunamadı', ilk))
        izler.extend(yollar)
    return izler


def yukler(iz, x86):
    if x86:
        return sum(bool(re.match(r'(mov[zs]?b\w*|cmpb)\s+.*\(', s)) for s in iz)
    return sum(s.startswith(('ldrb', 'ldrsb')) for s in iz)


def tur(g, x86):
    izler = yollar(g, x86)
    # Önce bütün yükler gerçekleşsin. Sonra en uzun yolu seç.
    iz = max(izler, key=lambda z: (yukler(z, x86), len(z)))
    if not yukler(iz, x86):
        raise ValueError('Bayt okunmadı')
    return iz


def mca(iz, cpu):
    s = kos('llvm-mca', '-mtriple=x86_64-linux-gnu', '-mcpu='+cpu,
            '-iterations=100', '-summary-view', girdi='\n'.join(iz)+'\n')
    if int(re.search(r'Instructions:\s+(\d+)', s)[1]) != len(iz)*100:
        raise ValueError(s)
    return re.search(r'Block RThroughput:\s+([0-9.]+)', s)[1]


def dokum(d, arac, ad):
    if arac:
        a, b = (derle('x86_64', ir) for ir in uret(d, arac))
    else:
        a = derle('x86_64', oku(KOK/'karsilik.c'), 'c')
        # İki LP64 hedefin ortak libc bildirimlerini konakta aç.
        b = derle('x86_64', kos('clang', '-E', HIZ/'tarama.c'), 'cpp-output')
    for is_ad in ISLER+['tarama']:
        g = govde(b, 'main') if is_ad == 'tarama' else govde(a, is_ad+('287' if arac else '_c'))
        iz = tur(g, True)
        print(is_ad, ad, yukler(iz, True), len(iz), mca(iz, 'znver3'), mca(iz, 'skylake'),
              ' · '.join(' '.join(s.split()) for s in iz), sep='\t', flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='dokum287-') as td:
        print('iş', 'kol', 'yük', 'komut', 'znver3', 'skylake', 'iz', sep='\t')
        for ad, arac in zip(('C', 'T', 'K'), (None, *sys.argv[1:]), strict=True):
            dokum(Path(td), arac, ad)

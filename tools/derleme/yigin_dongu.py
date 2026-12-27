#!/usr/bin/env python3
"""[D-1160] LLVM IR'ında yığını her turda büyüten `alloca` arar.

Kural: bir `alloca` bir döngünün içindeyse, o döngünün HER turu `alloca`dan ÖNCE alınmış bir yığın kaydına
(`llvm.stacksave`) dönen bir `llvm.stackrestore`dan geçmelidir. "Önce": kayıt `alloca`ya baskındır (dominate).
Gövdenin başında alınan kayıt koşuldaki `alloca`yı KORUMAZ; geri almanın yalnız var olması bu yüzden yetmez.

Kullanım: yigin_dongu.py DOSYA.ll...   (kusur varsa çıkış 1)
"""
import re
import sys

ETIKET = re.compile(r'^([-\w.$]+|"[^"]*"):')
DAL = re.compile(r'label %([-\w.$]+|"[^"]*")')
TANIM = re.compile(r'^\s+(%\S+) = ')
GERI = re.compile(r'call void @llvm\.stackrestore\S*\(ptr (%[^)\s]+)\)')


def islevler(yol):
    ad, govde = None, []
    with open(yol, encoding='utf-8') as d:
        for s in d:
            if s.startswith('define '):
                ad, govde = re.search(r'@("[^"]*"|[^(]+)\(', s)[1], []
            elif s.startswith('}') and ad is not None:
                yield ad, govde
                ad = None
            elif ad is not None:
                govde.append(s.rstrip('\n'))


def bloklar(govde):
    b, sira, simdi = {}, [], None
    for s in govde:
        m = ETIKET.match(s)
        if m:
            simdi = m[1]
            b[simdi] = []
            sira.append(simdi)
        elif s.strip() and not s.lstrip().startswith(';'):
            if simdi is None:
                simdi = '<giris>'
                b[simdi] = []
                sira.append(simdi)
            b[simdi].append(s)
    return b, sira


def baskinlar(sira, ard):
    """Yalnız erişilen bloklar; küme yerine sıra numaralı en yakın baskın (Cooper, Harvey, Kennedy)."""
    son, gorulen, yigin = [], {sira[0]}, [(sira[0], iter(ard[sira[0]]))]
    while yigin:
        x, it = yigin[-1]
        for y in it:
            if y not in gorulen:
                gorulen.add(y)
                yigin.append((y, iter(ard[y])))
                break
        else:
            son.append(x)
            yigin.pop()
    no = {x: i for i, x in enumerate(son)}
    onc = {x: [] for x in son}
    for x in son:
        for y in ard[x]:
            onc[y].append(x)
    yakin = {sira[0]: sira[0]}
    degisti = True
    while degisti:
        degisti = False
        for x in reversed(son[:-1]):
            yeni = None
            for o in onc[x]:
                if o not in yakin:
                    continue
                if yeni is None:
                    yeni = o
                    continue
                a = o
                while a != yeni:
                    while no[a] < no[yeni]:
                        a = yakin[a]
                    while no[yeni] < no[a]:
                        yeni = yakin[yeni]
            if yakin.get(x) != yeni:
                yakin[x] = yeni
                degisti = True
    return yakin


def baskin_mi(yakin, a, b):
    while b != a:
        if yakin[b] == b:
            return False
        b = yakin[b]
    return True


def denetle(yol):
    """(işlev sayısı, döngüdeki alloca sayısı, [korumasız alloca açıklaması])"""
    ni = icinde = 0
    kotu = []
    for ad, govde in islevler(yol):
        ni += 1
        if not any(' = alloca ' in s for s in govde):
            continue
        b, sira = bloklar(govde)
        ard = {x: [y for y in DAL.findall('\n'.join(ss[-1:] if ss and ' br ' in ' ' + ss[-1] else ss)) if y in b]
               for x, ss in b.items()}
        yakin = None
        kayit, geri = {}, []
        for x in sira:
            for i, s in enumerate(b[x]):
                if '@llvm.stacksave' in s:
                    kayit[TANIM.match(s)[1]] = (x, i)
                g = GERI.search(s)
                if g:
                    geri.append((x, g[1]))
        for x in sira[1:]:
            for i, s in enumerate(b[x]):
                if ' = alloca ' not in s:
                    continue
                if yakin is None:
                    yakin = baskinlar(sira, ard)
                if x not in yakin:
                    continue    # erişilemeyen blok

                def donulur(engel):
                    gor, bak = set(), [x]
                    while bak:
                        y = bak.pop()
                        if y in engel:
                            continue
                        for z in ard[y]:
                            if z == x and z not in engel:
                                return True
                            if z not in gor:
                                gor.add(z)
                                bak.append(z)
                    return False
                if not donulur(()):
                    continue
                icinde += 1
                engel = set()
                for y, k in geri:
                    if k not in kayit or y not in yakin:
                        continue
                    kx, ki = kayit[k]
                    if (kx == x and ki < i) or (kx != x and baskin_mi(yakin, kx, x)):
                        engel.add(y)
                if donulur(engel):
                    kotu.append(f'@{ad} {x}: {s.strip()}')
    return ni, icinde, kotu


def main():
    rc = 0
    for yol in sys.argv[1:]:
        ni, icinde, kotu = denetle(yol)
        print(f'{yol}\t{ni} işlev\t{icinde} döngü içi alloca\t{len(kotu)} korumasız')
        for k in kotu[:5]:
            print('    ' + k)
        rc |= bool(kotu)
    return rc


if __name__ == '__main__':
    sys.exit(main())

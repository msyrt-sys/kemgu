#!/usr/bin/env python3
"""Kusurlu üretken programını küçült: `main` gövdesinden aynı sonucu veren en az satırı bırakır.

    python3 tools/derleme/kucult.py build/uretken/u7.kem [--derleyici …] [--runtime …]
    python3 tools/derleme/kucult.py --karma TOHUM [--yol O0 …]     (uretken.py --karma programı; ağaç üstünde, yürüterek)"""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import time


def sonuc(a, metin, yol):
    yol.write_text(metin, encoding='utf-8')
    ll = yol.with_suffix('.ll')
    c = subprocess.run([a.derleyici, '--checkdump', str(yol)], capture_output=True, encoding='utf-8', timeout=30)
    if c.stdout.strip() != 'OK':
        return 'RET '+c.stdout.split('\t')[0]
    with ll.open('wb') as f:
        c = subprocess.run([a.derleyici, '--llvm', str(yol)], stdout=f, stderr=subprocess.PIPE, timeout=30)
    if c.returncode:
        return 'ÜRETİM'
    ikili = yol.with_suffix('.exe')
    c = subprocess.run(['clang', '-w', '-x', 'ir', str(ll), '-x', 'none', a.runtime, '-o', str(ikili), '-lm', '-lpthread'],
                       capture_output=True, encoding='utf-8', timeout=120)
    if c.returncode:
        s = next((x for x in c.stderr.split('\n') if 'error:' in x), '')
        return 'IR '+re.sub(r"[%@'][^ ]*", '', s.split('error:')[-1])
    try:
        r = subprocess.run([str(ikili)], capture_output=True, timeout=10).returncode
    except subprocess.TimeoutExpired:
        return 'ZAMAN'
    return 'DOĞRU' if r == 42 else 'YANLIŞ' if 0 < r < 42 else f'ÇÖKME {r}'


def parcalar(satir):
    """Dengeli deyim aralıkları, uzundan kısaya."""
    out = []
    for i in range(len(satir)):
        d = 0
        for j in range(i, len(satir)):
            d += satir[j].count('{')-satir[j].count('}')
            if d < 0:
                break
            if d == 0:
                out.append((i, j+1))
    return sorted(out, key=lambda x: x[0]-x[1])


def karma(a):
    """Karma programını ağacından küçült: deyim ve bildirim siler, ifadeyi aynı tipli alt ifadesiyle ya da literalle değiştirir.
    Beklenen çıktı her adımda yeniden yürütülerek bulunur; kusurun sınıfı ve iletisi korunur."""
    import uretken_karma as k
    u, _ = k.uret(a.karma, a.red, () if a.acik else k.ACIK)
    a.sakla, a.demet, kok = True, 1, f'k{a.karma}'
    Path(a.cikti).mkdir(parents=True, exist_ok=True)

    def saglam():
        """Silinen bildirime ya da metoda başvuru kalmadı mı."""
        sil = {f'\x01{b.no}\x02' for b in u.bil if b.sil}
        if not sil:
            return True
        metin = ''.join(u.bil_yaz(b) for b in u.bil)
        return not any(x in metin for x in sil) and not any(
            isinstance(n, k.N) and n.tur == 'metot' and (n.v.sil or n.v.uyg.sil or n.v.oz and any(b.tur == 'uygula' and b.oz is n.v.oz and b.sil for b in u.bil)) for n in gez())

    def imza():
        if not saglam():
            return None
        try:
            bek = b'' if a.red else u.yurut()
        except (k.Atla, KeyError, AssertionError, IndexError, AttributeError, TypeError):
            return None
        r = k.sina(a, [u], [bek], kok, [] if a.red else a.yol)
        if a.red:
            return 'KABUL' if not r and any(n is u.bozuk_n for n in gez()) else None
        if not r:
            return None
        _, yol, sinif, ek = r[0]
        if sinif == 'RET':
            c = k.kos_sinirli([a.derleyici, '--checkdump', f'{a.cikti}/{kok}.kem'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30)
            return 'RET', frozenset(x.split('\t')[0] for x in c.stdout.decode().split('\n') if x)
        return yol, sinif, re.sub(r"[%@'][^ ]*|\d+", '', ek.split('|')[0]) if sinif != 'YANLIŞ' else ''

    def kokler():
        for b in u.bil:
            if b.sil:
                continue
            for x in (getattr(b, 'govde', None), b.metin):
                if x is not None and b.tur not in ('metot', 'özmetot'):
                    yield x
            if b.tur in ('uygula', 'özellik'):
                yield from (m.govde for m in b.met if m.govde and not m.sil)

    def gez():
        yigin = list(kokler())
        while yigin:
            x = yigin.pop()
            yield x
            yigin += x.d if isinstance(x, k.Blok) else x.k

    ilk = imza()
    if ilk is None:
        sys.exit('kusur yok')
    son = time.time()+a.sure

    def tutar():
        if time.time() > son:
            return False
        y = imza()
        return y == ilk or ilk[0] == 'RET' and y and y[0] == 'RET' and y[1] <= ilk[1]

    degisti = True
    while degisti and time.time() < son:
        degisti = False
        gor, yeni = set(), {u.ana.no}    # ulaşılmayan bildirimleri birlikte at
        while yeni:
            n = yeni.pop()
            gor.add(n)
            b = u.bil[n]
            yeni |= {int(x) for x in re.findall('\x01(\\d+)\x02', u.bil_yaz(b))}-gor
            yeni |= {x.no for x in u.bil if x.tur == 'uygula' and x.tip is b and not x.sil}-gor
        at = [b for b in u.bil if b.no not in gor and not b.sil and b.tur not in ('metot', 'özmetot')]
        for b in at:
            b.sil = True
        if at and tutar():
            degisti = True
        else:
            for b in at:
                b.sil = False
        for b in u.bil:   # bildirimler
            if not b.sil and b.tur != 'ana':
                b.sil = True
                if tutar():
                    degisti = True
                else:
                    b.sil = False
        for x in list(gez()):   # deyimler: önce büyük parçalar
            if isinstance(x, k.Blok):
                n = len(x.d)
                while n:
                    i = 0
                    while i < len(x.d):
                        eski, x.d = x.d, x.d[:i]+x.d[i+n:]
                        if len(eski) == len(x.d) or x.son and i+n >= len(eski) or not tutar():
                            x.d = eski
                            i += n
                        else:
                            degisti = True
                    n //= 2
                i = 0
                while i < len(x.d):   # deyimi iç bloğuyla değiştir
                    for y in x.d[i].k:
                        if isinstance(y, k.Blok) and (not x.son or i+1 < len(x.d) or y.son):
                            eski, x.d = x.d, x.d[:i]+y.d+x.d[i+1:]
                            if tutar():
                                degisti = True
                                break
                            x.d = eski
                    i += 1
        u.saf, u.bag, u.kap = True, k.Baglam('boş'), [[]]
        for x in list(gez()):   # ifadeler
            if isinstance(x, k.Blok):
                continue
            for i, y in enumerate(x.k):
                if isinstance(y, k.Blok) or y.t is None or isinstance(y.t, str) and y.t == 'boş' or y.tur in ('ad', '&ad') or i == 0 and x.tur in ('kapanış çağrısı', 'metot', 'alan'):
                    continue
                aday, yigin = [], list(y.k)
                while yigin:
                    z = yigin.pop(0)
                    if isinstance(z, k.N):
                        if z.t == y.t and (y.bag or not z.bag):
                            aday.append(z)
                        yigin += z.k
                if y.k:
                    try:
                        u.dugum, u.butce = 0, 40
                        z = u.lit(y.t, 0)
                        aday.insert(0, u.tipli(z) if z.bag and not y.bag else z)
                    except (k.Olmaz, k.Atla):
                        pass
                for z in aday[:4]:
                    if len(z.yaz()) >= len(y.yaz()):
                        continue
                    x.k[i] = z
                    if tutar():
                        degisti = True
                        break
                    x.k[i] = y
    imza()
    print(ilk)
    for f in sorted(Path(a.cikti).glob(f'{kok}*.kem')):
        print(f'// --- {f.name}\n{f.read_text(encoding="utf-8")}')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('dosya', type=Path, nargs='?')
    p.add_argument('--karma', type=int)
    p.add_argument('--red', action='store_true')
    p.add_argument('--acik', action='store_true')
    p.add_argument('--yol', nargs='*', default=['O0'])
    p.add_argument('--sure', type=int, default=120)
    p.add_argument('--cikti', default='build/kucult')
    p.add_argument('--derleyici', default='build/codegen')
    p.add_argument('--runtime', default='build/kdl_runtime.o')
    a = p.parse_args()
    if a.karma is not None:
        a.derleyici, a.runtime = (str(Path(x).resolve()) for x in (a.derleyici, a.runtime))
        return karma(a)
    metin = a.dosya.read_text(encoding='utf-8')
    bas, govde = metin.split('işlev main() -> tam32 {\n')
    satir = govde.rstrip().split('\n')[:-1]
    yol = a.dosya.with_name(a.dosya.stem+'_k.kem')
    yaz = lambda s: bas+'işlev main() -> tam32 {\n'+'\n'.join(s)+'\n}\n'
    hedef = sonuc(a, metin, yol)
    if hedef == 'DOĞRU':
        sys.exit('program doğru, küçültülecek kusur yok')
    degisti = True
    while degisti:
        degisti = False
        for i, j in parcalar(satir):
            aday = satir[:i]+satir[j:]
            if sonuc(a, yaz(aday), yol) == hedef:
                satir, degisti = aday, True
                break
    yol.write_text(yaz(satir), encoding='utf-8')
    print(f'{hedef}\n'+'\n'.join(satir))


if __name__ == '__main__':
    main()

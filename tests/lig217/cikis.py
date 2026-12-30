"""Son atama sonraki döngü koşulunu yanlış kıldığında doğrudan çıkış deneyi."""
import re
import tempfile
from pathlib import Path

from deney import duzelt
from lig import hazirla, kem, oku, yaz
from olc import tablo

ISLER = ['bagac', 'satranc']


def kisalt(m):
    # Yalnız yan etkisiz başlık. Son atama sabit veya sınırın kendisi.
    # İkinci biçimde sınırın pozitifliği ve çarpımın taşmadığı girdi önkoşulu.
    blok = dict(re.findall(r'^(bb\d+):\n((?:  [^\n]*\n)+)', m[0], re.M))
    s = m[0]
    for ad, kod in blok.items():
        son = re.search(r'store i32 (%?\d+), ptr (%\d+)\n  br label %(bb\d+)\n\Z', kod)
        if not son:
            continue
        atama, yer, ara = son.groups()
        geri = re.fullmatch(r'  br label %(bb\d+)\n', blok[ara])
        if not geri:
            continue
        bas = blok[geri[1]]
        ilk = r'  (%\d+) = load i32, ptr '+yer+r'\n'
        bit = (r'  (%\d+) = and i32 \1, (\d+)\n  (%\d+) = icmp eq i32 \2, 0\n'
               r'  %\d+ = zext i1 \4 to i32\n  br i1 \4, label %bb\d+, label %(bb\d+)\n')
        kat = (r'  (%\d+) = mul i32 ([1-9]\d*), \1\n  (%\d+) = load i32, ptr (%\d+)\n'
               r'  (%\d+) = icmp slt i32 \2, \4\n  %\d+ = zext i1 \6 to i32\n'
               r'  br i1 \6, label %bb\d+, label %(bb\d+)\n')
        if atama.isdecimal():
            a = re.fullmatch(ilk+bit, bas)
            if not a or not (int(atama) & int(a[3])):
                continue
            cikis = a[5]
        else:
            a = re.fullmatch(ilk+kat, bas)
            if not a or not kod[:son.start()].endswith(f'{atama} = load i32, ptr {a[5]}\n  '):
                continue
            cikis = a[7]
        eski = '\n'+ad+':\n'+kod
        s = s.replace(eski, eski.replace('br label %'+ara+'\n', 'br label %'+cikis+'\n'))
    return s


if __name__ == '__main__':
    d = Path(tempfile.mkdtemp(dir='build', prefix='cikis217-'))
    hazirla(d, isler=ISLER)
    ll = kem(d)
    s = oku(ll)
    yeni = re.sub(r'^define [^@\n]+@\w+\(.*?^}', kisalt, s, flags=re.S | re.M)
    if sum(a != b for a, b in zip(s.splitlines(), yeni.splitlines(), strict=True)) != 5:
        raise ValueError('Beş çıkış bekleniyor')
    kollar = {'K': ll, 'C': None}
    for kol in ('J', 'S', 'JS', 'JST', 'JSB', 'JSTB'):
        ir = yeni if 'J' in kol else s
        for k in kol.removeprefix('J'):
            ir = duzelt(ir, k)
        kollar[kol] = d/(kol+'.ll')
        yaz(kollar[kol], ir)
    tablo(d, kollar, ISLER, tur=61)

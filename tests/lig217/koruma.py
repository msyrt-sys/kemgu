"""Üçüncü tur. Hızlı kopyalar ve eski kollar tek modülde, giriş sınaması dahil."""
from pathlib import Path
import re
import tempfile

from deney import duzelt
from lig import KOK, hazirla, kem, kos, oku, yaz
from olc import tablo

UC = ['seyrek', 'fark', 'fft']


def sayac_adimi(s):
    # Aynı yuvaya geri yazılan +1, artıştan önceki ve sonraki yuva aynı.
    desen = (r'  (%\d+) = load i32, ptr (%\d+)\n'
             r'  (%\d+) = add i32 \1, 1\n  store i32 \3, ptr \2$')
    def adim(m):
        hedef = m[4]
        bas = re.search(r'^'+hedef+r':\n  %\d+ = load i32, ptr '+m[2]+r'$', s[:m.start()], re.M)
        return m[0].replace('add i32', 'add nsw i32') if bas else m[0]
    s = re.sub(desen+r'\n  br label %(bb\d+)$', adim, s, flags=re.M)
    if s.count('add nsw i32') != 5:
        raise ValueError('Üç iç ve iki dış sayaç bekleniyor')
    return s


def kopya(ir):
    # Dış adları koruma.c verir. Kopyalarda yalnız belirtilen yardımcılar değişir.
    ek = []
    for ad in UC:
        govde, = re.findall(r'^define i32 @'+ad+r'\(.*?^}', ir, re.M | re.S)
        hizli = govde.replace('@'+ad+'(', '@hizli_'+ad+'(')
        if ad == 'fark':
            hizli = sayac_adimi(hizli)
        else:
            if ad == 'fft':
                hizli = duzelt(hizli, 'T')
            hizli = re.sub(r'@kdl\.(al|yaz)(k?\.i\d+)', r'@seri.\1\2', hizli)
        ek.append(hizli)
        ir = ir.replace(govde, govde.replace('@'+ad+'(', '@yavas_'+ad+'('))
    for f in re.findall(r'^define internal [^@\n]+@kdl\.(?:al|yaz)k?\.i\d+\(.*?^}', ir, re.M | re.S):
        f = duzelt(f, 'S')
        if 'label %genel,' in f:
            f = duzelt(f, 'G')
        if '.i64(' in f:
            f = duzelt(f, 'B')
        ek.append(f.replace('@kdl.', '@seri.', 1))
    return ir+'\n'+'\n'.join(ek)+'\n'


def koru(d, ll):
    kos('clang', '-O2', '-S', '-emit-llvm', KOK/'koruma.c', '-o', d/'on.ll')
    on = oku(d/'on.ll')
    hedef, = re.findall('^target triple .*$', on, re.M)
    duzen, = re.findall('^target datalayout .*$', on, re.M)
    if hedef not in oku(ll):
        raise ValueError('Hedef üçlüsü uyuşmuyor')
    yaz(d/'kopya.ll', duzen+'\n'+kopya(oku(ll)))
    kos('llvm-link', '-S', d/'on.ll', d/'kopya.ll', '-o', d/'koru.ll')
    return d/'koru.ll'


if __name__ == '__main__':
    d = Path(tempfile.mkdtemp(dir='build', prefix='koru217-'))
    hazirla(d, isler=UC)
    ll = kem(d)
    tablo(d, {'K': ll, 'P': koru(d, ll), 'C': None}, UC, tur=41)

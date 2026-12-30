"""Her tanığın yalnız açık kopyasına, çalışabilen bir yanlış hesap yerleştir."""
import re

from dene import Fark, KOK, RUNTIME, birim, calistir, cc, karsilastir, llvm, tablo, yaz
from hedef import KURALLAR, Program, hedef
from iz import GOVDE, gerekli, isaretle
from kucult import kucult

BOZ = {
    'serit': (r'fmul <8 x double>', 'fadd <8 x double>'),
    'maske': (r'or <4 x i1>', 'and <4 x i1>'),
    'tur': (r'(@kdl\.al\.i32\(ptr %\d+, i32 )1\)', r'\g<1>0)'),
    'kalan': (r'and i64 %kl', 'xor i64 %kl'),
    'secim': (r'select i1 %\d+, i32', 'select i1 false, i32'),
    'ilerle': (r'and i32 (%\d+), 3', r'and i32 \1, 0'),
    'kopya': (r'store <4 x i64> %\d+,', 'store <4 x i64> zeroinitializer,'),
    'uyum': (r'lshr i64 (%\d+), 5', r'lshr i64 \1, 6'),
    'adim': (r'(zext i1 %\d+ to i32\n  %\d+ = )add i32', r'\1sub i32'),
}


def kirmizi(d):
    ps = [hedef(k, int(k == 'uyum')) for k in KURALLAR]
    kural = {p.no: p.kural for p in ps}
    acik = llvm(d, birim(ps))
    izler = isaretle(acik, ps)[0]
    gerekli(ps, izler)
    for p in ps:
        try:
            gerekli(ps, izler - {(p.no, p.kural)})
        except ValueError:
            continue
        raise ValueError(('İz kaybı görülmedi', p.kural))

    def degistir(m):
        ad = kural[int(m[1])]
        desen, yeni = BOZ[ad]
        kod, adet = re.subn(desen, yeni, m[0], count=2 if ad == 'kopya' else 1)
        if adet != (2 if ad == 'kopya' else 1) or kod == m[0]:
            raise ValueError(('Uygulanmadı', ad))
        return kod

    yaz(d/'boz.c', tablo(ps))
    once = []
    for kod in (acik, GOVDE.sub(degistir, acik)):
        yaz(d/'boz.ll', kod)
        cc('-O3', d/'boz.ll', '-Iruntime', '-I', KOK, d/'boz.c', RUNTIME, '-lm', '-o', d/'boz')
        rc, cikti, hata = calistir(d/'boz', ps)[0]
        if rc or hata or len(cikti.splitlines()) != len(ps):
            raise ValueError(('Bozma çalışmadı', rc, hata))
        once.append(cikti.splitlines(keepends=True))
    for i, p in enumerate(ps):
        a, b = (satir[i] for satir in once)
        if int(a.split()[1]) != p.bek:
            raise ValueError(('Bozma tabanı yanlış', p.no))
        try:
            bozuk = once[0].copy()
            bozuk[i] = b
            karsilastir(ps, {'kapali': [(0, b''.join(once[0]), b'')],
                             'uc': [(0, b''.join(bozuk), b'')]})
        except Fark as hata:
            if a != b and hata.args[0][:2] == (p.no, 'uc'):
                print('KIRMIZI', p.kural, int(a.split()[1]), int(b.split()[1]))
                continue
        raise ValueError(('Bozma kaçtı', p.kural))

    # Çıkışlar ve ilk satırlar aynıyken tam panik iletisi ayırt edilmelidir.
    p = Program(0, '', panik=True)
    baz = [(0, b'', b''), (-6, b'', b'PANIK: x\na\n')]
    try:
        karsilastir([p], {'kapali': baz, 'uc': [baz[0], (-6, b'', b'PANIK: x\nb\n')]})
    except Fark:
        print('KIRMIZI panik ikinci satır')
    else:
        raise ValueError('Panik farkı görülmedi')

    p = Program(0, 'değişken b = 77;\ndeğişken a = n + 123;\nver (a + 99) olarak tam64;')
    kisa, sonuc = kucult(d, p, 'uc', lambda ir: ir.replace('add i32 ', 'sub i32 '))
    if len(kisa.govde.splitlines()) >= 3 or '123' in kisa.govde or '99' in kisa.govde:
        raise ValueError(('Küçültme eksik', kisa))
    print('Küçültme', repr(kisa.govde), [int(x[1].split()[1]) for x in sonuc])

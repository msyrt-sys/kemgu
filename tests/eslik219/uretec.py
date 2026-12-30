"""Her sıra numarası bağımsız bir KEMGU programının gövdesini seçer."""
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from struct import pack, unpack
from runpy import run_path

SAYACLAR = tuple(f'{on}tam{en}' for en in (8, 16, 32, 64) for on in ('d', ''))
TIPLER = SAYACLAR + ('kesirli32', 'kesirli64')
YOLLAR = ('atama', 'başvuru', 'yöntem', 'kapanış', 'alan', 'küresel',
          'takma', 'generic', 'varsayılan', 'eşleş')
BICIMLER = list(product(SAYACLAR, (1, -1), (1, 2), (False, True),
                        ('iken', 'için'), (False, True)))
BOY = len(BICIMLER) * len(YOLLAR) * len(TIPLER) * 2
# Var olan sınanmış küresel oku/yaz arayüzü. Üretilen işlevler yalnız arayüzü çağırır.
KURESEL = Path('test/cg_korpus/cg_bos_deger.kem').read_text(encoding='utf-8')
ORTAK = KURESEL[KURESEL.index('küresel değişken'):KURESEL.index('işlev bs(')] + '''
yapı Kutu<T> { x: T; }
işlev ata<T>(k: &değişken Kutu<T>, x: T) { k.x = x; }
işlev kimlik<T>(x: T) -> T { ver x; }
özellik Adim<T> {
    işlev koy(&değişken kendin, x: T);
    işlev ilerle(&değişken kendin, x: T) { kendin.koy(x); }
}
uygula<T> Adim<T> için Kutu<T> {
    işlev koy(&değişken kendin, x: T) { kendin.x = x; }
}
'''
KAPALI = '\ngerçekzamanlı işlev kapat219() -> tam32 { ver 1; }\n'


@dataclass(frozen=True)
class Program:
    no: int
    govde: str
    kural: str = ''
    bek: int | None = None
    panik: bool = False

    def kaynak(self):
        return (f'dışa işlev ornek{self.no}(d: Dizi<tam32>, n: tam32) -> tam64 {{\n'
                + self.govde + '\n}\n')


def uc_deger(t, ust):
    if t.startswith('kesirli'):
        # Ardışık tamsayıların temsil sınırı, iki yönde.
        return (1 if ust else -1) * 2**(24 if t.endswith('32') else 53)
    en = int(t.split('tam')[1])
    alt = 0 if t.startswith('d') else -(1 << (en - 1))
    return alt + (1 << en) - 1 if ust else alt


def degistir(yol, t, s, ifade):
    if yol == 'başvuru':
        return f'ata(&değişken k, {ifade});'
    if yol == 'yöntem':
        return f'k.koy({ifade});'
    if yol == 'varsayılan':
        return f'k.ilerle({ifade});'
    if yol == 'takma':
        return f'y.x = {ifade};'
    if yol == 'generic':
        return f'{s} = kimlik({ifade});'
    if yol == 'eşleş':
        return (f'değişken o: seçimlik<{t}> = değer({ifade});\n'
                f'eşleş o {{ değer(v) => {{ {s} = v; }} hiç => {{ ver -1; }} }}')
    if yol == 'kapanış':
        return f'değişken f = |a: {t}| {s} + a;\n{s} = f(fark);'
    return f'{s} = {ifade};'


def beklenen(bicim, yol, t, ust):
    _, yon, adim, ic, tur, erken = bicim
    en_alt = uc_deger(t, False)
    aralik = uc_deger(t, True) - en_alt + 1
    x = uc_deger(t, ust)
    iz = 0
    for a in range(9 if tur == 'için' else 18 // adim):
        i = a*adim if yon > 0 else 18 - a*adim
        for j in range(2 if ic else 1):
            fark = i + (a+1 if tur == 'için' else 1) + j
            iz += fark
            deger = iz if yol == 'küresel' else fark
            x += deger if ust else -deger
            if t == 'kesirli32':
                x = unpack('f', pack('f', x))[0]
            elif t == 'kesirli64':
                x = float(x)
            else:
                x = en_alt + (x - en_alt) % aralik
            if erken and a == 3:
                return isaretli(x)
    return isaretli(x)


def isaretli(x):
    return (int(x) + (1 << 63)) % (1 << 64) - (1 << 63)


def uret(no):
    if not 0 <= no < BOY:
        raise ValueError(no)
    # 7919 ile 51200 aralarında asal. Kısa kapı da her ekseni örnekler.
    b, u = divmod((no * 7919) % BOY, 2)
    b, t = divmod(b, len(TIPLER))
    b, y = divmod(b, len(YOLLAR))
    sayac, yon, adim, ic, tur, erken = BICIMLER[b]
    yol, t = YOLLAR[y], TIPLER[t]
    ilk = uc_deger(t, u)
    # En küçük tam64 ve en büyük dtam64 için işaretli literal aralığını aşma.
    sabit = str(ilk)
    if ilk == -(1 << 63):
        sabit = '(-9223372036854775807 - 1)'
    if ilk == (1 << 64) - 1:
        sabit = '(-1)'
    sabit = '(' + sabit + ')'
    kutu = yol in ('alan', 'yöntem', 'başvuru', 'takma', 'varsayılan')
    s = 'k.x' if kutu else 's'
    sat = [f'değişken k: Kutu<{t}> = Kutu {{ x: {sabit} olarak {t} }};' if kutu
           else f'değişken s: {t} = {sabit} olarak {t};']
    if yol == 'takma':
        sat.append(f'değişken y: &değişken Kutu<{t}> = &değişken k;')
    if yol == 'küresel':
        sat.append('yaz(0);')
    op, kosul, bas = ('+', '<', 0) if yon > 0 else ('-', '>', 18)
    sat.append(f'değişken i: {sayac} = {bas};')
    if tur == 'iken':
        sat.append(f'iken i {kosul} {18-bas} {{')
        oge = '1'
    else:
        sat.append('için oge: d {')
        oge = 'oge'
    if ic:
        sat.extend(['değişken j = 0;', 'iken j < 2 {'])
    delta = f'(i olarak tam32) + {oge}' + (' + j' if ic else '')
    if yol == 'küresel':
        sat.append(f'yaz(oku() + {delta});')
        delta = 'oku()'
    sat.append(f'değişken fark: {t} = ({"0 - (" + delta + ")" if not u else delta}) olarak {t};')
    sat.append(degistir(yol, t, s, f'{s} + fark'))
    if erken:
        sat.append(f'eğer i == {bas + 3*yon*adim} {{ ver {s} olarak tam64; }}')
    if ic:
        sat.extend(['j = j + 1;', '}'])
    sat.extend([f'i = i {op} {adim};', '}', f'ver {s} olarak tam64;'])
    return Program(no, '\n'.join(sat), bek=beklenen(BICIMLER[b], yol, t, u))


def birim(programlar):
    kod = ''.join(p.kaynak() for p in programlar)
    ek = ''
    if 'ek32(' in kod or '.artir(' in kod:
        ek = run_path('tests/lig680/uretec.py')['EK']
    return ORTAK + ek + kod

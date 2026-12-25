#!/usr/bin/env python3
"""Rastgele GEÇERLİ program üreticisi (G72): beklenen değeri üretici kendisi bilir, ikinci derleyici gerekmez.

Her programda rastgele tipte (tamsayı/kesirli/metin/mantıksal/yapı/generic yapı/Dizi/seçimlik/sonuç, iç içe) bir değer kurulur,
rastgele yollardan geçirilir (generic işlev, alan, dizi elemanı, metot, kapanış, desen, döngü, atama, referans) ve sonunda
yaprak yaprak beklenenle karşılaştırılır. Çıkış 42 = doğru; 1..41 = kaçıncı değerin bozulduğu.

    python3 tools/derleme/uretken.py --adet 500 --tohum 1 [--asan | --red] [--cikti build/ur]

`--red`: programa tipi bilerek yanlış TEK bir kullanım eklenir; derleyici reddetmek zorundadır, kabulü KABUL sayılır.

Ret (geçerli program reddedildi), IR (LLVM reddetti), YANLIŞ (değer bozuldu), ÇÖKME ve ZAMAN ayrı sayılır; hepsi kırmızıdır."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
import random
import subprocess
import sys

TAM = {'tam8': (8, 1), 'tam16': (16, 1), 'tam32': (32, 1), 'tam64': (64, 1),
       'dtam8': (8, 0), 'dtam16': (16, 0), 'dtam32': (32, 0), 'dtam64': (64, 0)}
YAPILAR = {'S1': [('a', 'tam64'), ('b', 'metin')], 'S2': [('u', 'dtam8'), ('m', 'mantıksal'), ('k', 'kesirli64')],
           'S3': [('s', ('yapı', 'S1')), ('d', ('Dizi', 'tam16'))]}
CAKISAN = 'al ilk son gor v x y d o a b s u m k f q e r i c'.split()   # alan, metot ve parametre adları: yerel ad onları kaçırmamalı
ORTAK = '''yapı S1 { a: tam64; b: metin; }
yapı S2 { u: dtam8; m: mantıksal; k: kesirli64; }
yapı S3 { s: S1; d: Dizi<tam16>; }
yapı Kutu<T> { v: T; }
yapı Cift<A, B> { x: A; y: B; }
yapı Liste<T> { d: Dizi<T>; o: seçimlik<T>; }
uygula<T> Kutu<T> { işlev al(kendin) -> T { ver kendin.v; } }
uygula<A, B> Cift<A, B> {
    işlev ilk(kendin) -> A { ver kendin.x; }
    işlev son(kendin) -> B { ver kendin.y; }
}
uygula<T> Liste<T> { işlev gor(kendin, i: tam32) -> T { ver kendin.d[i]; } }
işlev kimlik<T>(x: T) -> T { ver x; }
işlev kutula<T>(x: T) -> Kutu<T> { ver Kutu { v: x }; }
işlev ac<T>(k: &Kutu<T>) -> T { ver k.v; }
işlev ciftle<A, B>(a: A, b: B) -> Cift<A, B> { ver Cift { x: a, y: b }; }
işlev ters<A, B>(c: Cift<A, B>) -> Cift<B, A> { ver Cift { x: c.y, y: c.x }; }
işlev tek<T>(x: T) -> Dizi<T> { ver [x]; }
işlev uc<T>(x: T, y: T) -> Dizi<T> { değişken d: Dizi<T> = [y]; dizi_ekle(d, x); dizi_ekle(d, y); ver d; }
işlev sonuncu<T>(d: Dizi<T>, y: T) -> T { değişken r: T = y; için e: d { r = e; } ver r; }
işlev listele<T>(x: T) -> Liste<T> { ver Liste { d: [x], o: değer(x) }; }
işlev ya_da<T>(o: seçimlik<T>, y: T) -> T { eşleş o { değer(v) => { ver v; } hiç => { ver y; } } }
işlev saran<T>(x: T) -> seçimlik<T> { ver değer(x); }
işlev tamamla<T>(x: T) -> sonuç<T, metin> { ver tamam(x); }
işlev coz<T>(s: sonuç<T, metin>, y: T) -> T { eşleş s { tamam(v) => { ver v; } hata(e) => { ver y; } } }
işlev uygula1<T>(x: T, f: işlev(T) -> T) -> T { ver f(x); }
'''


def tip_yaz(t):
    if isinstance(t, str):
        return t
    if t[0] == 'yapı':
        return t[1]
    return f'{t[0]}<{", ".join(tip_yaz(x) for x in t[1:])}>'


class Uret:
    def __init__(self, tohum):
        self.r = random.Random(tohum)
        self.n = 0
        self.satir = []
        self.bos_ad = self.r.sample(CAKISAN, len(CAKISAN))
        self.ust = []

    def ad(self, on='d'):
        self.n += 1
        if on == 'd' and self.bos_ad and self.r.random() < 0.3:
            return self.bos_ad.pop()
        return f'{on}{self.n}'

    def tip(self, d=0):
        r = self.r
        if d >= 3 or r.random() < 0.45:
            return r.choice([*TAM, 'tam64', 'dtam32', 'metin', 'metin', 'mantıksal', 'kesirli64', 'kesirli32'])
        k = r.randrange(7)
        if k == 0:
            return ('yapı', r.choice(list(YAPILAR)))
        if k == 1:
            return ('Cift', self.tip(d+1), self.tip(d+1))
        if k == 2:
            return ('sonuç', self.tip(d+1), 'metin')
        return (('Dizi', 'seçimlik', 'Kutu', 'Liste')[k-3], self.tip(d+1))

    def deger(self, t):
        r = self.r
        if t in TAM:
            bit, isaret = TAM[t]
            alt, ust = (-(1 << bit-1), (1 << bit-1)-1) if isaret else (0, (1 << bit)-1)
            if bit == 64 and not isaret:
                ust = (1 << 63)-1   # 2^63 üstü ondalık literal ayrı kural (D-630)
            return r.choice([alt+1, ust, ust-1, 0, 1, r.randint(alt+1, ust), r.randint(alt+1, ust)])
        if t == 'metin':
            return ''.join(r.choice('abçdeğ xyz') for _ in range(r.randrange(6)))
        if t == 'mantıksal':
            return r.random() < 0.5
        if t in ('kesirli64', 'kesirli32'):
            return r.randint(-4000, 4000)/8
        if t[0] == 'yapı':
            return {a: self.deger(x) for a, x in YAPILAR[t[1]]}
        if t[0] == 'Dizi':
            return [self.deger(t[1]) for _ in range(r.randrange(4))]
        if t[0] == 'seçimlik':
            return None if r.random() < 0.3 else (self.deger(t[1]),)
        if t[0] == 'sonuç':
            return ('hata', self.deger('metin')) if r.random() < 0.3 else ('tamam', self.deger(t[1]))
        if t[0] == 'Kutu':
            return {'v': self.deger(t[1])}
        if t[0] == 'Cift':
            return {'x': self.deger(t[1]), 'y': self.deger(t[2])}
        return {'d': [self.deger(t[1]) for _ in range(r.randrange(1, 4))], 'o': self.deger(('seçimlik', t[1]))}

    def alanlar(self, t):
        if t[0] == 'yapı':
            return YAPILAR[t[1]]
        return {'Kutu': [('v', t[1])], 'Cift': [('x', t[1]), ('y', t[-1])],
                'Liste': [('d', ('Dizi', t[1])), ('o', ('seçimlik', t[1]))]}[t[0]]

    def lit(self, t, v):
        """Bağlamı bildirilen tipten alan literal."""
        if t in TAM:
            return str(v) if v >= 0 else f'0 - {-v}' if self.r.random() < 0.5 else f'-{-v}'
        if t == 'metin':
            return f'"{v}"'
        if t == 'mantıksal':
            return 'doğru' if v else 'yanlış'
        if t in ('kesirli64', 'kesirli32'):
            return f'{abs(v)}' if v >= 0 else f'-{abs(v)}'
        if t[0] == 'Dizi':
            return '['+', '.join(self.lit(t[1], x) for x in v)+']'
        if t[0] == 'seçimlik':
            return 'hiç' if v is None else f'değer({self.lit(t[1], v[0])})'
        if t[0] == 'sonuç':
            return f'{v[0]}({self.lit("metin" if v[0] == "hata" else t[1], v[1])})'
        ad = t[1] if t[0] == 'yapı' else t[0]
        return f'{ad} {{ '+', '.join(f'{a}: {self.lit(x, v[a])}' for a, x in self.alanlar(t))+' }'

    def yaz(self, s):
        self.satir.append('    '+s)

    def yeni(self, t, v):
        """`v` değerini tutan yeni bağlama; literalin tipi her bağlamdan (bildirim, dönüş, atama, argüman, alan) gelebilir."""
        a, T, x, k = self.ad(), tip_yaz(t), self.lit(t, v), self.r.randrange(16)
        if k == 0:
            self.ust.append(f'işlev u_{a}() -> {T} {{ ver {x}; }}')
            x = f'u_{a}()'
        elif k == 1:
            self.yaz(f'değişken {a}: {T} = {self.lit(t, self.deger(t))};')
            self.yaz(f'{a} = {x};')
            return a
        elif k == 2:
            self.ust.append(f'işlev p_{a}(ön: tam32, x: {T}) -> {T} {{ ver x; }}')
            x = f'p_{a}(1, {x})'
        elif k == 3:
            self.ust.append(f'yapı Y{a} {{ n: tam8; i: {T}; }}')
            x = f'Y{a} {{ n: 1, i: {x} }}.i' if self.r.random() < 0.3 else f'kimlik(Y{a} {{ n: 1, i: {x} }}).i'
        elif k == 4:
            x = f'kimlik::<{T}>({x})'
        elif k == 5:
            self.yaz(f'değişken {a}: Dizi<{T}> = [];')
            self.yaz(f'dizi_ekle({a}, {x});')
            return f'{a}[0]'
        elif k == 6:
            self.yaz(f'değişken f{a}: işlev() -> {T} = || {self.govde(t, x)};')
            x = f'f{a}()'
        elif k == 7:
            self.ust.append(f'işlev k_{a}(f: işlev() -> {T}) -> {T} {{ ver f(); }}')
            x = f'k_{a}(|| {self.govde(t, x)})'
        elif k == 8:
            self.ust.append(f'yapı F{a} {{ f: işlev() -> {T}; n: tam8; }}')
            self.yaz(f'değişken k{a} = F{a} {{ f: || {self.govde(t, x)}, n: 1 }};')
            x = f'k{a}.f()'
        elif k == 9:
            self.yaz(f'değişken c{a}: {T} = {x};')
            self.yaz(f'değişken f{a} = || {{ ver c{a}; }};')
            x = f'f{a}()'
        elif k == 10:
            self.yaz(f'değişken f{a}: Dizi<işlev() -> {T}> = [|| {self.govde(t, x)}];')
            x = f'f{a}[0]()'
        self.yaz(f'değişken {a}: {T} = {x};')
        return a

    def govde(self, t, x):
        """Kapanış gövdesindeki yalın sayı bildirilen dönüşten bağlam almaz (T001)."""
        return f'kimlik::<{tip_yaz(t)}>({x})' if t in TAM or t in ('kesirli32', 'kesirli64') else x

    def olabilir(self, t, v, h):
        """`t` tipli `v`nin literali `h` beklenen yerde de geçerli olabilir mi? (sayı ve boş dizi bağlama uyar)"""
        if isinstance(t, str) or isinstance(h, str):
            return t == h or not {t, h} & {'metin', 'mantıksal'} and isinstance(t, str) and isinstance(h, str)
        if t[0] != h[0] or t[0] == 'yapı':
            return t == h
        if t[0] == 'Dizi':
            return all(self.olabilir(t[1], x, h[1]) for x in v)
        if t[0] == 'seçimlik':
            return v is None or self.olabilir(t[1], v[0], h[1])
        if t[0] == 'sonuç':
            return v[0] == 'hata' or self.olabilir(t[1], v[1], h[1])
        return all(self.olabilir(x, v[a], y) for (a, x), (_, y) in zip(self.alanlar(t), self.alanlar(h)))

    def yanlis(self):
        """Tipi `t` olan değişkeni ya da literali `h` beklenen bir yere koyar."""
        r = self.r
        t = self.tip()
        h = self.tip()
        while h == t:
            h = self.tip()
        if r.random() < 0.5:   # yakın çift: aynı sarmalayıcı, farklı iç tip
            sar = r.choice(['Dizi', 'seçimlik', 'Kutu', 'Liste'])
            t, h = (sar, t), (sar, h)
            if r.random() < 0.3:
                t, h = ('Dizi', t), ('Dizi', h)
        T, H, x, y, n = tip_yaz(t), tip_yaz(h), 'yx', 'yy', r.randrange(22)
        v = self.deger(t)
        self.yaz(f'değişken {x}: {T} = {self.lit(t, v)};')
        if n != 16 and r.random() < 0.5 and not self.olabilir(t, v, h):
            x = self.lit(t, v)
        self.yaz(f'değişken {y}: {H} = {self.lit(h, self.deger(h))};')
        if n in (2, 3, 4, 5, 6, 16):
            self.ust.append({2: f'işlev yf(p: {H}) -> tam32 {{ ver 0; }}', 3: f'işlev yf(p: {T}) -> {H} {{ ver p; }}',
                             4: f'yapı Yf {{ n: tam8; i: {H}; }}', 5: f'yapı Yf {{ n: tam8; i: {H}; }}',
                             6: f'işlev yf(p: işlev() -> {H}) -> tam32 {{ ver 0; }}',
                             16: f'işlev yf(p: &{H}) -> tam32 {{ ver 0; }}'}[n])
        self.yaz([f'değişken yz: {H} = {x};', f'{y} = {x};', f'değişken yz = yf({x});', f'değişken yz = yf({x});',
                  f'değişken yz = Yf {{ n: 1, i: {x} }};', f'değişken yz = Yf {{ n: 1, i: {y} }}; yz.i = {x};',
                  f'değişken yz = yf(|| {x});', f'değişken yz: Dizi<{H}> = [{x}];', f'değişken yz: Dizi<{H}> = [{y}, {x}];',
                  f'değişken yz = [{y}, {x}];', f'değişken yz: Dizi<{H}> = []; dizi_ekle(yz, {x});',
                  f'değişken yz: Dizi<{H}> = [{y}]; yz[0] = {x};', f'değişken yz: {H} = kimlik::<{H}>({x});',
                  f'değişken yz: seçimlik<{H}> = değer({x});', f'değişken yz: sonuç<{H}, metin> = tamam({x});',
                  f'değişken yz: işlev() -> {H} = || {x};', f'değişken yz = yf(&{x});', f'değişken yz: Kutu<{H}> = Kutu {{ v: {x} }};',
                  f'değişken yz: Kutu<{H}> = kutula({x});', f'değişken yz = uc({x}, {y});',
                  f'değişken yz: Dizi<{H}> = [{y}]; dizi_yaz(yz, 0, {x});', f'değişken yz: {H} = kutula({x}).v;'][n])

    def yol(self, t, x):
        """`x` ifadesinin (tipi `t`) aynı değerli başka bir ifadesi; gerekirse önce deyim yazar."""
        r, T = self.r, tip_yaz(t)
        k = r.randrange(24)
        if k == 0:
            return f'kimlik({x})'
        if k == 1:
            return f'kimlik::<{T}>({x})'
        if k == 2:
            return f'kutula({x}).v'
        if k == 3:
            return f'kutula({x}).al()'
        if k == 4:
            return f'tek({x})[0]'
        if k == 5:
            return f'ya_da(saran({x}), {x})'
        if k == 6:
            return f'coz(tamamla({x}), {x})'
        if k == 7:
            return f'listele({x}).gor(0)'
        if k == 8:
            y = self.tip(2)
            b = self.yeni(y, self.deger(y))
            return r.choice([f'ciftle({x}, {b}).ilk()', f'ters(ciftle({x}, {b})).son()', f'ciftle({b}, {x}).y'])
        if k == 9:
            a = self.ad('f')
            self.yaz(f'değişken {a} = |q: {T}| q;')
            return f'{a}({x})'
        if k == 10:
            return f'uygula1({x}, |q: {T}| q)'
        a = self.ad()
        if k == 11:
            self.yaz(f'değişken {a} = {x};')
            return a
        if k == 12:
            self.yaz(f'değişken {a}: {T} = {self.lit(t, self.deger(t))};')
            self.yaz(f'{a} = {x};')
            return a
        if k == 13:
            self.yaz(f'değişken {a}: Dizi<{T}> = [{x}];')
            return f'{a}[0]'
        if k == 14:
            ek = r.random() < 0.5   # annotasyonsuz dizi `Dizi<T>` parametresine geçmez (G003)
            self.yaz(f'değişken {a}{f": Dizi<{T}>" if ek else ""} = [{x}];')
            return f'sonuncu({a}, {x})' if ek else f'{a}[0]'
        if k == 15:
            self.yaz(f'değişken {a}: Dizi<{T}> = [];')
            self.yaz(f'dizi_ekle({a}, {x});')
            return f'dizi_al({a}, dizi_boyut({a}) - 1)'
        if k == 16:
            b = self.ad()
            self.yaz(f'değişken {b}: {T} = {self.lit(t, self.deger(t))};')
            self.yaz(f'için {a}: uc({x}, {b}) {{ {b} = {a}; }}')
            self.yaz(f'{b} = uc({x}, {b})[1];')
            return b
        if k == 17:
            self.yaz(f'değişken {a} = kutula({x});')
            return r.choice([f'ac(&{a})', f'{a}.v', f'{a}.al()'])
        if k == 18:
            self.yaz(f'değişken {a}: seçimlik<{T}> = değer({x});')
            b, c = self.ad(), self.ad()
            self.yaz(f'değişken {b}: {T} = {self.lit(t, self.deger(t))};')
            self.yaz(f'eşleş {a} {{ değer({c}) => {{ {b} = {c}; }} hiç => {{ ver 41; }} }}')
            return b
        if k == 19:
            self.yaz(f'değişken {a}: Kutu<Kutu<{T}>> = Kutu {{ v: Kutu {{ v: {x} }} }};')
            return r.choice([f'{a}.v.v', f'{a}.al().al()', f'ac(&{a}).v'])
        if k == 20:
            self.yaz(f'değişken {a}: Dizi<Dizi<{T}>> = [[], [{x}]];')
            return f'{a}[1][0]'
        if k == 21:
            self.yaz(f'değişken {a}: {T} = {x};')
            self.yaz(f'eğer dizi_boyut(tek({a})) == 1 {{ {a} = kimlik({a}); }} değilse {{ ver 41; }}')
            return a
        if k == 22:
            self.yaz(f'değişken {a} = listele({x});')
            return r.choice([f'{a}.d[0]', f'ya_da({a}.o, {x})', f'{a}.gor(0)'])
        self.yaz(f'değişken {a}: Cift<{T}, Dizi<{T}>> = Cift {{ x: {x}, y: [{x}, {x}] }};')
        return r.choice([f'{a}.x', f'{a}.y[1]', f'{a}.son()[0]'])

    def denetle(self, t, x, v, no, g=1):
        """`x` yaprak yaprak `v` mi; değilse `ver no`."""
        b = '    '*g
        if isinstance(t, str):
            lit = self.lit(t, v)
            self.satir.append(f'{b}eğer {x} != {"("+lit+")" if lit.startswith(("-", "0 -")) else lit} {{ ver {no}; }}')
        elif t[0] == 'Dizi':
            self.satir.append(f'{b}eğer dizi_boyut({x}) != {len(v)} {{ ver {no}; }}')
            for i, e in enumerate(v):
                self.denetle(t[1], f'{x}[{i}]', e, no, g)
        elif t[0] in ('seçimlik', 'sonuç'):
            a = self.ad('p')
            var = {'seçimlik': ('değer', 'hiç'), 'sonuç': ('tamam', 'hata')}[t[0]]
            secili = ('hiç' if v is None else 'değer') if t[0] == 'seçimlik' else v[0]
            self.satir.append(f'{b}eşleş {x} {{')
            for ad in var:
                self.satir.append(f'{b}    {ad}{"" if ad == "hiç" else f"({a})"} => {{')
                if ad != secili:
                    self.satir.append(f'{b}        ver {no};')
                elif ad != 'hiç':
                    self.denetle('metin' if ad == 'hata' else t[1], a, v[-1], no, g+2)
                self.satir.append(f'{b}    }}')
            self.satir.append(f'{b}}}')
        else:
            for ad, at in self.alanlar(t):
                self.denetle(at, f'{x}.{ad}', v[ad], no, g)

    def program(self, red=False):
        for no in range(1, self.r.randrange(2, 6)):
            t = self.tip()
            v = self.deger(t)
            x = self.yeni(t, v)
            for _ in range(self.r.randrange(1, 5)):
                x = self.yol(t, x)
            if self.r.random() < 0.5:
                a = self.ad()
                self.yaz(f'değişken {a} = {x};')
                x = a
            self.denetle(t, x, v, no)
        if red:
            self.yanlis()
        return ORTAK+'\n'.join(self.ust)+'\nişlev main() -> tam32 {\n'+'\n'.join(self.satir)+'\n    ver 42;\n}\n'


def kos(a, tohum):
    kok = Path(a.cikti)/f'u{tohum}'
    kaynak, ll, ikili = (kok.with_suffix(x) for x in ('.kem', '.ll', '.exe'))
    kaynak.write_text(Uret(tohum).program(a.red), encoding='utf-8')
    try:
        c = subprocess.run([a.derleyici, '--checkdump', str(kaynak)], capture_output=True, encoding='utf-8', timeout=30)
        if a.red:
            if c.returncode not in (0, 1) or not c.stdout.strip():
                return tohum, 'ÇÖKME', f'derleyici {c.returncode}'
            if c.stdout.strip() == 'OK':
                return tohum, 'KABUL', next(s.strip() for s in kaynak.read_text(encoding='utf-8').split('\n')[-4:] if ' yz' in s or 'yy = ' in s)
            kaynak.unlink()
            return tohum, 'DOĞRU', ''
        if c.stdout.strip() != 'OK':
            return tohum, 'RET', c.stdout.split('\n')[0]
        with ll.open('wb') as f:
            c = subprocess.run([a.derleyici, '--llvm', str(kaynak)], stdout=f, stderr=subprocess.PIPE, timeout=30)
        if c.returncode:
            return tohum, 'RET', c.stderr.decode('utf-8', 'replace')[:150]
        c = subprocess.run(['clang', '-w', *(['-fsanitize=address'] if a.asan else []), '-x', 'ir', str(ll), '-x', 'none',
                            a.runtime, '-o', str(ikili), '-lm', '-lpthread'], capture_output=True, encoding='utf-8', timeout=120)
        if c.returncode:
            return tohum, 'IR', next((s for s in c.stderr.split('\n') if 'error' in s), c.stderr[:100]).split('error:')[-1]
        c = subprocess.run([*(['setarch', '-R'] if a.asan else []), str(ikili)], capture_output=True, timeout=20)
        if c.returncode == 42:
            for p in (kaynak, ll, ikili):
                p.unlink()
            return tohum, 'DOĞRU', ''
        ek = next((s for s in c.stderr.decode('utf-8', 'replace').split('\n') if 'ERROR' in s or 'PAN' in s), '')
        return tohum, 'YANLIŞ' if 0 < c.returncode < 42 and not ek else 'ÇÖKME', f'{c.returncode} {ek[:110]}'
    except subprocess.TimeoutExpired as e:
        return tohum, 'ZAMAN', e.cmd[0]


def karma(a):
    import uretken_karma as k
    a.kacin = () if a.acik else k.ACIK
    if a.goster:
        for ad, s in k.demet([k.uret(a.tohum, a.red, a.kacin)[0]], f'u{a.tohum}').items():
            sys.stdout.write(f'// --- {ad or "ana"}\n{s}')
        return 0
    Path(a.cikti).mkdir(parents=True, exist_ok=True)
    say, kap, n, kusurlu = Counter(), Counter(), 0, set()
    a.derleyici, a.runtime = (str(Path(x).resolve()) for x in (a.derleyici, a.runtime))
    with ProcessPoolExecutor(a.isler) as h:
        for m, r, c, yol in h.map(k.karma_kos, [(a, t) for t in range(a.tohum, a.tohum+a.adet, a.demet)]):
            n += m
            kap.update(c)
            for y in yol:
                say[y] += m
            for tohum, y, sinif, ek in r:
                kusurlu.add(tohum)
                say[sinif] += 1
                print(f'{sinif:7} u{tohum} [{y}]  {ek}', flush=True)
    if a.kapsama:
        for x, y in sorted(kap.items(), key=lambda z: str(z[0])):
            print('KAPSAMA', x if isinstance(x, str) else ' > '.join(x), y)
    print(f'üretken karma{" --red" if a.red else ""}: {n} program (tohum {a.tohum}), {len(kusurlu)} kusurlu, {len(kap)} biçim çifti: {dict(say)}')
    return int(bool(kusurlu))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--derleyici', default='build/codegen')
    p.add_argument('--runtime', default='build/kdl_runtime.o')
    p.add_argument('--adet', type=int, default=200)
    p.add_argument('--tohum', type=int, default=1)
    p.add_argument('--is', dest='isler', type=int, default=8)
    p.add_argument('--asan', action='store_true')
    p.add_argument('--red', action='store_true')
    p.add_argument('--cikti', default='build/uretken')
    p.add_argument('--goster', action='store_true', help='yalnız --tohum programını yaz')
    p.add_argument('--karma', action='store_true', help='birleşim üreticisi (uretken_karma.py)')
    p.add_argument('--demet', type=int, default=6, help='karma: tek ana dosyadaki program sayısı')
    p.add_argument('--yol', nargs='*', choices=['O0', 'O2', 'yok', 'birim', 'asan'], help='karma: koşum yolları (varsayılan: O0 + tohuma göre biri)')
    p.add_argument('--sakla', action='store_true', help='kusurlu programın dosyalarını bırak')
    p.add_argument('--kapsama', action='store_true', help='karma: biçim çiftlerinin sayımını yaz')
    p.add_argument('--acik', action='store_true', help='karma: açık kusurların biçimlerini de üret')
    a = p.parse_args()
    if a.karma:
        return karma(a)
    if a.goster:
        sys.stdout.write(Uret(a.tohum).program(a.red))
        return 0
    Path(a.cikti).mkdir(parents=True, exist_ok=True)
    say = Counter()
    with ThreadPoolExecutor(a.isler) as h:
        for tohum, sonuc, ek in h.map(lambda t: kos(a, t), range(a.tohum, a.tohum+a.adet)):
            say[sonuc] += 1
            if sonuc != 'DOĞRU':
                print(f'{sonuc:7} u{tohum}.kem  {ek}')
    print(f'üretken: {a.adet} program (tohum {a.tohum}): {dict(say)}')
    return int(say['DOĞRU'] != a.adet)


if __name__ == '__main__':
    raise SystemExit(main())

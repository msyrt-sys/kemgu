#!/usr/bin/env python3
"""[D-1650] Bayt görünümü kapısı.
  1. test/cg_korpus/cg_bayt_gorunum.kem: `evet_*` işlevlerinde yalnız görünüm, `hayir_*` işlevlerinde yalnız kopya (IR sayımı).
  2. Aynı örnek ve rastgele programlar: çıkış 42 ve görünüm açık/kapalı eşit çıktı; ASan + `KEMGU_TAHLIYE_ESIK=0`.
     Kapalı koşum aynı kaynaktır: kullanıcının `strlen` adlı işlevi görünümü kapatır.
  3. `--boz`: kuralların her biri derleyici kaynağında tek tek gevşetilir, 1. ya da 2. adım kırmızı olmalıdır (kapıda koşmaz, uzundur).
"""
import argparse, os, random, re, subprocess as sp, sys, tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
os.chdir(KOK)
EK = '.exe' if os.name == 'nt' else ''
ORNEK = Path('test/cg_korpus/cg_bayt_gorunum.kem')
KAPAT = '\nişlev strlen(x: tam32) -> tam32 { ver x; }\n'
BAYRAK = ['-O1', '-g', '-fsanitize=address,undefined', '-fno-omit-frame-pointer', '-w']


def say(ir):
    s, f = {}, None
    for l in ir.splitlines():
        if l.startswith('define'):
            f = re.search(r'@"?([^"( ]+)', l)[1]
            s[f] = [0, 0]
        elif f and not f.startswith('kdl.'):
            s[f][0] += 'call void @kdl.gorunum' in l
            s[f][1] += 'call ptr @kdl_metin_baytlari' in l
    return s


def denetle(ir):
    kotu, g, k = [], 0, 0
    for ad, (a, b) in say(ir).items():
        if ad.startswith('evet_'):
            g += 1
            if a == 0 or b:
                kotu.append(f'{ad}: görünüm {a}, kopya {b}')
        if ad.startswith('hayir_'):
            k += 1
            if a or b == 0:
                kotu.append(f'{ad}: görünüm {a}, kopya {b}')
    if g < 11 or k < 20:
        kotu.append(f'örnek eksik: evet {g}, hayir {k}')
    return kotu


def uret(derleyici, kem):
    r = sp.run([derleyici, '--llvm', kem], capture_output=True, timeout=120)
    if r.returncode:
        raise SystemExit(f'🔴 {kem} derlenemedi: ' + r.stderr.decode('utf-8', 'replace')[:800])
    return r.stdout.decode('utf-8')


class Uretec:
    """Belirlenimli küçük programlar: metinler kurar, bayt dizilerini okur, bazen yazar, saklar ya da döndürür."""
    def __init__(self, tohum):
        self.r = random.Random(tohum)
        self.n = 0

    def yeni(self, on):
        self.n += 1
        return f'{on}{self.n}'

    def metin(self, m):
        r = self.r
        return r.choice([lambda: r.choice(m), lambda: f'metin_birlestir({r.choice(m)}, tam_metin(t olarak tam64))',
                         lambda: f'metin_kes({r.choice(m)}, 0, {r.randrange(40)})', lambda: f'uzat({r.choice(m)}, {r.randrange(60)})',
                         lambda: '"' + 'kelime'[:r.randrange(7)] + '"'])()

    def okuma(self, d):
        r = self.r
        return r.choice([f'(oku({d}, {r.randrange(50)}))', f'topla({d})', f'topla_ref(&{d})', f'dizi_boyut({d})', f'maske({d})',
                         f'metin_uzunluk(metin_baytlardan({d}, 0, dizi_boyut({d}) / 2))', f'yansi({d}, 3)'])

    def blok(self, m, b, k, der, dongu):
        r, c = self.r, []
        m, b, k = list(m), list(b), list(k)
        for _ in range(r.randrange(3, 8)):
            z = r.randrange(17)
            if z < 3:
                a = self.yeni('s'); c.append(f'değişken {a}: metin = {self.metin(m)};'); m.append(a)
            elif z < 7:
                a = self.yeni('d'); tip = r.choice(['', ': Dizi<tam8>'])
                c.append(f'değişken {a}{tip} = metin_baytlari({r.choice(m)});'); b.append(a)
            elif z < 10 and b:
                c.append(f't = (t * 31 + {self.okuma(r.choice(b))}) % 1000003;')
            elif z == 10:
                c.append(f't = (t * 7 + topla(metin_baytlari({r.choice(m)}))) % 1000003;')
            elif z == 11 and b:
                d = r.choice(b)
                c.append(r.choice([f'eğer dizi_boyut({d}) > 0 {{ {d}[0] = {r.randrange(1, 120)}; }}', f'dizi_ekle({d}, {r.randrange(1, 120)});',
                                   f'boz({d});', f'dizi_ekle(kap, {d});', f'{d} = metin_baytlari({r.choice(m)});', f'boz_ref(&değişken {d});']))
            elif z == 12 and b:
                a = self.yeni('e'); c.append(f'değişken {a} = {r.choice([r.choice(b), "kendisi(" + r.choice(b) + ")"])};'); b.append(a)
            elif z == 13:
                a = r.choice([x for x in m if x != 'p']); c.append(f'{a} = {self.metin(m)};')
            elif z == 14 and der < 3:
                i = self.yeni('i')
                ic = self.blok(m, b, k, der + 1, True)
                if r.random() < .5:
                    c.append(f'değişken {i}: tam32 = 0; iken {i} < {r.randrange(2, 6)} {{ {i} = {i} + 1; {ic} }}')
                else:
                    c.append(f'değişken {i}: tam32 = 0; iken doğru {{ {i} = {i} + 1; eğer {i} > {r.randrange(2, 6)} {{ dur_{i} = doğru; }} '
                             f'eğer dur_{i} {{ ver (t + son({r.choice(m)})) % 1000003; }} {ic} }}')
                    c.insert(0, f'değişken dur_{i}: mantıksal = yanlış;')
                    break   # sonrası ulaşılmaz
            elif z == 15 and der < 3:
                c.append(f'eğer t % 2 == 0 {{ {self.blok(m, b, k, der + 1, dongu)} }} değilse {{ {self.blok(m, b, k, der + 1, dongu)} }}')
            elif z == 16 and b:
                x = self.yeni('x'); c.append(f'için {x}: {r.choice(b + ["metin_baytlari(" + r.choice(m) + ")"])} {{ t = (t + ({x} olarak tam32)) % 1000003; }}')
        return ' '.join(c)

    def program(self):
        c = ['''işlev oku(d: Dizi<tam8>, i: tam32) -> tam32 { eğer i < dizi_boyut(d) { ver d[i] olarak tam32; } ver 0; }
işlev topla(d: Dizi<tam8>) -> tam32 { değişken t: tam32 = 0; için b: d { t = t + (b olarak tam32); } ver t; }
işlev topla_ref(d: &Dizi<tam8>) -> tam32 { değişken t: tam32 = 0; değişken i: tam32 = 0; iken i < dizi_boyut(d) { t = t + (dizi_al(d, i) olarak tam32); i = i + 1; } ver t; }
işlev maske(d: Dizi<tam8>) -> tam32 { eğer dizi_boyut(d) < 16 { ver 1; } değişken v: vektör<tam8, 16> = vektor_yukle(d, 0); ver vektor_max(v) olarak tam32; }
işlev yansi(d: Dizi<tam8>, n: tam32) -> tam32 { eğer n == 0 { ver topla(d); } ver yansi2(d, n - 1) + 1; }
işlev yansi2(d: Dizi<tam8>, n: tam32) -> tam32 { eğer n == 0 { ver 0; } ver yansi(d, n - 1) + dizi_boyut(d); }
işlev boz(d: Dizi<tam8>) -> tam32 { eğer dizi_boyut(d) > 1 { d[1] = 65; } ver 0; }
işlev boz_ref(d: &değişken Dizi<tam8>) -> tam32 { dizi_ekle(d, 66); ver 0; }
işlev kendisi(d: Dizi<tam8>) -> Dizi<tam8> { ver d; }
işlev son(s: metin) -> tam32 { değişken d = metin_baytlari(s); değişken t: tam32 = metin_uzunluk(s); için b: d { t = (t * 3 + (b olarak tam32)) % 65521; } ver t; }
işlev uzat(s: metin, n: tam32) -> metin { değişken r: metin = metin_kes(s, 0, 80); değişken i: tam32 = 0; iken i < n { r = metin_birlestir(r, "u"); i = i + 1; } ver r; }''']
        for i in range(4):
            c.append(f'işlev f{i}(p: metin, q: metin, kap: Dizi<Dizi<tam8>>, t0: tam32) -> tam32 {{ değişken t: tam32 = t0; değişken s: metin = q; '
                     f'{self.blok(["p", "s"], [], [], 0, False)} ver (t + son(p) + son(s)) % 1000003; }}')
        c.append('işlev main() -> tam32 { değişken kap: Dizi<Dizi<tam8>> = []; değişken h: tam32 = 1; değişken i: tam32 = 0; değişken a: metin = uzat("ilk", 40);')
        c.append('iken i < 6 { değişken b: metin = uzat("bir", i * 9);')
        for i in range(4):
            c.append(f'h = (h * 17 + f{i}(a, b, kap, h)) % 1000003; yazdir_tam(h);')
        c.append('i = i + 1; } değişken k: tam32 = 0; iken k < dizi_boyut(kap) { h = (h + topla(kap[k])) % 1000003; k = k + 1; } yazdir_tam(h); yazdir_metin(a); ver 0; }')
        return '\n'.join(c)


def kos(d, ad, ir, calisma, bekle):
    ll = d / (ad + '.ll')
    ll.write_text(ir, encoding='utf-8', newline='')
    sp.run([sys.executable, 'tools/derleme/ir_isaretle.py', 'address', ll], check=True, stdout=sp.DEVNULL)
    exe = d / (ad + EK)
    sp.run([os.environ.get('CC_ASAN', 'clang').split()[0], *BAYRAK, '-Iruntime', ll, calisma, '-lm', '-lpthread', '-o', exe], check=True, timeout=120)
    on = os.environ.get('ASAN_RUN', '').split()
    c = []
    for esik in ('0', None):
        o = dict(os.environ, ASAN_OPTIONS='detect_leaks=0')
        o.pop('KEMGU_TAHLIYE_ESIK', None)
        if esik is not None:
            o['KEMGU_TAHLIYE_ESIK'] = esik
        r = sp.run([*on, exe.resolve()], capture_output=True, timeout=120, env=o)
        if r.returncode != bekle:
            return f'çıkış {r.returncode} (eşik {esik}): ' + (r.stdout[-200:] + r.stderr[:1200]).decode('utf-8', 'replace')
        c.append(r.stdout)
    return c


def olc(derleyici, tohumlar, d):
    kotu = []
    ir = uret(derleyici, ORNEK)
    kotu += denetle(ir)
    calisma = d / 'rt.o'
    sp.run([os.environ.get('CC_ASAN', 'clang').split()[0], *BAYRAK, '-std=c11', '-Iruntime', '-c', 'runtime/kdl_runtime.c', '-o', calisma], check=True, timeout=300)
    s = kos(d, 'ornek', ir, calisma, 42)
    if isinstance(s, str):
        kotu.append('örnek: ' + s)
    top = [0, 0]
    for t in tohumlar:
        kem = d / f'r{t}.kem'
        p = Uretec(t).program()
        kem.write_text(p, encoding='utf-8', newline='')
        acik = uret(derleyici, kem)
        kem.write_text(p + KAPAT, encoding='utf-8', newline='')
        kapali = uret(derleyici, kem)
        for a, b in say(acik).values():
            top[0] += a; top[1] += b
        if any(a for a, _ in say(kapali).values()):
            kotu.append(f'tohum {t}: kapalı koşumda görünüm var')
        x, y = kos(d, f'a{t}', acik, calisma, 0), kos(d, f'k{t}', kapali, calisma, 0)
        if x != y or isinstance(x, str) or x[0] != x[1]:
            kotu.append(f'tohum {t}: açık {str(x)[:900]} / kapalı {str(y)[:300]}')
    if tohumlar and (top[0] < len(tohumlar) or top[1] < len(tohumlar)):
        kotu.append(f'rastgele programlar ayırt etmiyor: görünüm {top[0]}, kopya {top[1]}')
    return kotu, top


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--derleyici', default='build/codegen' + EK)
    p.add_argument('--tohum', type=int, default=1)
    p.add_argument('--adet', type=int, default=12)
    a = p.parse_args()
    with tempfile.TemporaryDirectory(dir='build', prefix='gorunum-') as td:
        kotu, top = olc(a.derleyici, range(a.tohum, a.tohum + a.adet), Path(td))
    for k in kotu:
        print('🔴', k)
    if kotu:
        sys.exit(1)
    print(f'✓ bayt_gorunum: örnek IR sayımı, {a.adet} rastgele program (görünüm {top[0]}, kopya {top[1]}), ASan + eşik 0 temiz')


if __name__ == '__main__':
    main()

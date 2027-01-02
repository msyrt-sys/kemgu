"""Eşdeğer yazım sınaması [D-1035]: aynı anlamın başka yazımı aynı sonucu vermeli.

Her kaynakta bir dönüşümün bütün yerleri birlikte uygulanır (reddedilirse ikiye bölünerek kabul edilen en büyük kümeler
bulunur). Yazımlar: `d[i]` ↔ `dizi_al`, `d[i] = v` ↔ `dizi_yaz`; `değişken x: T = v` değerinin bir taşıyıcıdan geçmesi
(dizi elemanı, yapı alanı, kapanış dönüşü, referans, generic işlev, çeşit yükü, seçimlik, işlev parametresi).
Kabul edilen program aynı sonucu vermelidir: farklı sonuç SESSİZ YANLIŞ, derlenmeyen IR de hatadır; bağışlama listesi yoktur.
Kapı her kaynakta dönüşümlerin üçte birini dener (kaynak sırasına göre döner); `--hepsi` tamamını.
"""
import argparse, os, re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anotasyon import DIZINLER, EN_BUYUK, KOK, kos  # noqa: E402

PAY = 3
EN_AZ = 2000           # kapı kipinde geçerli varyant; boş tarama yeşil vermesin
BILDIRIM = re.compile(r'(?<![\w.])değişken (\w+): ')
AD = r'(?<![\w.:])([^\W\d]\w*)'


def ortu(s):
    """Dizgi/karakter/yorum baytlarını boşlukla örter; uzunluk ve satırlar korunur."""
    c, i, n = list(s), 0, len(s)
    while i < n:
        if s.startswith('//', i):
            j = s.find('\n', i); j = n if j < 0 else j
        elif s.startswith('/*', i):
            d, j = 1, i + 2
            while j < n and d:
                if s.startswith('/*', j): d += 1; j += 2
                elif s.startswith('*/', j): d -= 1; j += 2
                else: j += 1
        elif s.startswith('r#"', i):
            j = s.find('"#', i + 3); j = n if j < 0 else j + 2
        elif s[i] == '"':
            j = s.find('"', i + 1); j = n if j < 0 else j + 1
        elif s[i] == "'" and (m := re.compile(r"'[^'\n]*'").match(s, i)):
            j = m.end()
        else:
            i += 1
            continue
        for k in range(i, j):
            if c[k] != '\n':
                c[k] = '\x01'
        i = j
    return ''.join(c)


def kapa(o, i):
    """o[i] açan ayraç; eşi. -1: yok"""
    es, d = {'(': ')', '[': ']', '{': '}'}, []
    for k in range(i, len(o)):
        if o[k] in es: d.append(es[o[k]])
        elif o[k] in ')]}':
            if not d or d.pop() != o[k]: return -1
            if not d: return k
    return -1


def sona(o, i, bitis):
    """i'den, derinlik 0'daki ilk `bitis` karakterine"""
    k = i
    while k < len(o):
        if o[k] in '([{':
            k = kapa(o, k)
            if k < 0: return -1
        elif o[k] in bitis: return k
        elif o[k] in ')]}': return -1
        k += 1
    return -1


def arg(s, o, a, b):
    r, i = [], a
    while True:
        j = sona(o, i, ',')
        if j < 0 or j > b: return r + [s[i:b]]
        r.append(s[i:j]); i = j + 1


def bildirimler(s, o):
    for m in BILDIRIM.finditer(o):
        e = sona(o, m.end(), '=;')
        if e < 0 or o[e] != '=': continue
        z = sona(o, e + 1, ';')
        if z > 0: yield m.start(), z + 1, m[1], s[m.end():e].strip(), s[e + 1:z].strip()


def tasiyici(ad):
    """(yer değiştirme listesi üreten işlev, dosya başına eklenecek tanım)"""
    def uret(s, o):
        r, yazan = [], set(re.findall(r'işlev (\w+)(?:<[^>]*>)?\(\s*&değişken kendin', s))   # alıcısına yazan yöntemler
        for n, (a, b, x, t, v) in enumerate(bildirimler(s, o)):
            # Kapanış değeri kopyalar: `&a` kopyanın adresidir, `&değişken a` kopyayı değiştirir (dil tanımı G550); yazım eşdeğer değildir.
            if ad == 'kapanis' and (t.startswith('*') and '&' in v or '&değişken' in v): continue
            if ad == 'kapanis' and yazan.intersection(re.findall(r'\.(\w+)\(', v)): continue   # `k.koy(s)` de kopyaya yazar
            g, on = f'es_{n}', ''
            son = f'değişken {x}: {t} = '
            if ad == 'dizi': y = f'değişken {g}: Dizi<{t}> = [{v}]; {son}{g}[0];'
            elif ad == 'dizi_al': y = f'değişken {g}: Dizi<{t}> = [{v}]; {son}dizi_al({g}, 0);'
            elif ad == 'dizi_yaz': y = f'değişken {g}t: {t} = {v}; değişken {g}: Dizi<{t}> = [{g}t, {g}t]; {g}[1] = {g}t; {son}{g}[1];'
            elif ad == 'ikili_dizi': y = f'değişken {g}: Dizi<Dizi<{t}>> = [[{v}]]; {son}{g}[0][0];'
            elif ad == 'yapi': y, on = f'değişken {g}: Es{n} = Es{n} {{ v: {v} }}; {son}{g}.v;', f'yapı Es{n} {{ b: dtam8; v: {t}; }}\n'
            elif ad == 'generic_yapi': y = f'değişken {g}: EsG<{t}> = EsG {{ v: {v} }}; {son}{g}.v;'
            elif ad == 'kapanis': y = f'değişken {g}: işlev() -> {t} = || {v}; {son}{g}();'
            elif ad == 'kapanis_param': y = f'değişken {g} = |es_p: {t}| es_p; {son}{g}({v});'
            elif ad == 'kapanis_blok': y = f'değişken {g} = |es_p: {t}, es_k: tam32| {{ eğer es_k > 0 {{ ver es_p; }} ver es_p; }}; {son}{g}({v}, 1);'
            elif ad == 'yakala': y = f'değişken {g}: {t} = {v}; değişken {g}f = || {g}; {son}{g}f();'
            elif ad == 'ref': y = f'değişken {g}: {t} = {v}; değişken {g}r = &{g}; {son}*{g}r;'
            elif ad == 'ref_dizi': y = f'değişken {g}: {t} = {v}; değişken {g}r: Dizi<&{t}> = [&{g}]; {son}*{g}r[0];'
            elif ad == 'islev': y, on = f'{son}es_i{n}({v});', f'işlev es_i{n}(es_p: {t}) -> {t} {{ ver es_p; }}\n'
            elif ad == 'islev_ref': y, on = f'değişken {g}: {t} = {v}; {son}es_i{n}(&{g});', f'işlev es_i{n}(es_p: &{t}) -> {t} {{ ver *es_p; }}\n'
            elif ad == 'generic': y = f'{son}es_g::<{t}>({v});'
            elif ad == 'cesit': y, on = f'değişken {g}: Ec{n} = Ec{n}::A({v}); değişken {x}: {t} = es_c{n}({g});', f'çeşit Ec{n} {{ A({t}), B }}\nişlev es_c{n}(es_p: Ec{n}) -> {t} {{ eşleş es_p {{ Ec{n}::A(es_v) => {{ ver es_v; }} Ec{n}::B => {{ ver es_c{n}(es_p); }} }} }}\n'
            elif ad == 'secimlik': y = f'değişken {g}: seçimlik<{t}> = değer({v}); {son}es_s::<{t}>({g});'
            elif ad == 'sonuc': y = f'değişken {g}: sonuç<{t}, metin> = tamam({v}); {son}es_r::<{t}>({g});'
            elif ad == 'atama': y = f'değişken {g}: {t} = {v}; {son}{g}; {x} = {g};'
            r.append((a, b, y, on))
        return r
    return uret


GENEL = '''yapı EsG<X> { v: X; }
işlev es_g<X>(es_p: X) -> X { ver es_p; }
işlev es_s<X>(es_p: seçimlik<X>) -> X { eşleş es_p { değer(es_v) => { ver es_v; } hiç => { ver es_s::<X>(es_p); } } }
işlev es_r<X>(es_p: sonuç<X, metin>) -> X { eşleş es_p { tamam(es_v) => { ver es_v; } hata(es_e) => { ver es_r::<X>(es_p); } } }
'''


def indeks_oku(s, o):
    r = []
    for m in re.finditer(AD + r'\[', o):
        b = kapa(o, m.end() - 1)
        if b < 0 or not s[m.end():b].strip(): continue
        ard = o[b + 1:].lstrip()
        if (ard.startswith('=') and not ard.startswith('==')) or re.match(r'(\.\w+)+\s*=(?!=)', ard) or ard.startswith('['): continue
        if o[:m.start()].rstrip().endswith('&') or 'değişken' == o[:m.start()].rstrip()[-8:]: continue
        r.append((m.start(), b + 1, f'dizi_al({m[1]}, {s[m.end():b]})', ''))
    return r


def indeks_yaz(s, o):
    r = []
    for m in re.finditer(r'(?<=[;{}])\s*' + AD + r'\[', o):
        b = kapa(o, m.end() - 1)
        n = re.compile(r'\s*=(?!=)').match(o, b + 1) if b > 0 else None
        z = sona(o, n.end(), ';') if n else -1
        if z > 0: r.append((m.start(1), z, f'dizi_yaz({m[1]}, {s[m.end():b]}, {s[n.end():z].strip()})', ''))
    return r


def yerlesik(ad, kac):
    def uret(s, o):
        r = []
        for m in re.finditer(r'(?<![\w.:])' + ad + r'\(', o):
            b = kapa(o, m.end() - 1)
            if b < 0: continue
            a = [x.strip() for x in arg(s, o, m.end(), b)]
            if len(a) != kac or not re.fullmatch(r'[^\W\d][\w.]*', a[0]): continue
            r.append((m.start(), b + 1, f'{a[0]}[{a[1]}]' + (f' = {a[2]}' if kac == 3 else ''), ''))
        return r
    return uret


def ref_taban(s, o):
    """`d[i]` → `(&d)[i]`"""
    return [(m.start(), m.end(1), f'(&{m[1]})', '') for m in re.finditer(AD + r'(?=\[)', o)
            if not o[:m.start()].rstrip().endswith('&') and not re.search(r'[;{}]\s*$', o[:m.start()])]


DONUSUM = {'indeks→dizi_al': indeks_oku, 'indeks=→dizi_yaz': indeks_yaz, 'dizi_al→indeks': yerlesik('dizi_al', 2),
           'dizi_yaz→indeks=': yerlesik('dizi_yaz', 3), 'ref_taban': ref_taban}
DONUSUM |= {k: tasiyici(k) for k in ('dizi', 'dizi_al', 'dizi_yaz', 'ikili_dizi', 'yapi', 'generic_yapi', 'kapanis', 'kapanis_param',
                                     'kapanis_blok', 'yakala', 'ref', 'ref_dizi', 'islev', 'islev_ref', 'generic', 'cesit', 'secimlik',
                                     'sonuc', 'atama')}


def uygula(s, d):
    for a, b, y, _ in sorted(d, reverse=True): s = s[:a] + y + s[b:]
    return s + '\n' + ''.join(x[3] for x in d) + (GENEL if any('EsG' in x[2] or '::<' in x[2] for x in d) else '')


def ayrik(d):
    r, son = [], -1
    for x in sorted(d):
        if x[0] >= son: r.append(x); son = x[1]
    return r


def dosya(derleyici, yol, dizin, adlar):
    s = yol.read_text(encoding='utf-8')
    kok = kos(derleyici, yol, dizin / yol.stem)
    if not isinstance(kok, tuple): return 0, 0, []
    o, n, yer, fark = ortu(s), 0, 0, []
    for t in adlar:
        yigin = [ayrik(DONUSUM[t](s, o))]
        while yigin:
            d = yigin.pop()
            if not d: continue
            y = dizin / f'{yol.stem}_{n}_{len(yigin)}.kem'
            y.write_text(uygula(s, d), encoding='utf-8', newline='')
            b = kos(derleyici, y, y.with_suffix('.out'))
            y.unlink()
            if b == 'RED' or (b != kok and len(d) > 1):
                if len(d) > 1: yigin += [d[:len(d) // 2], d[len(d) // 2:]]
                continue
            n += 1; yer += len(d)
            if b != kok:
                a = d[0][0]
                fark.append((yol.name, t, s.count('\n', 0, a) + 1, ' '.join(s[a:d[0][1]].split())[:90], kok[0], b if isinstance(b, str) else b[0]))
    return n, yer, fark


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--derleyici', default='build/codegen')
    p.add_argument('--is', dest='isci', type=int, default=min(10, os.cpu_count() or 1))
    p.add_argument('--donusum', nargs='*', default=list(DONUSUM), choices=list(DONUSUM))
    p.add_argument('--dosya', nargs='*', type=Path)
    p.add_argument('--hepsi', action='store_true')
    a = p.parse_args()
    if os.name == 'nt':
        print('ATLANDI (Windows: binlerce süreç başlatır): esdeger; aynı üretici Linux ve ARM64 takımında ölçülür')
        return 0
    derleyici = str(Path(a.derleyici).resolve())
    kaynak = a.dosya or [f for d in DIZINLER for f in sorted((KOK / d).glob('*.kem'))
                         if f.stat().st_size < EN_BUYUK and 'işlev main' in f.read_text(encoding='utf-8')]
    with tempfile.TemporaryDirectory(dir=KOK / 'build', prefix='esdeger-') as td, ThreadPoolExecutor(a.isci) as h:
        hep = a.hepsi or bool(a.dosya)
        sonuc = list(h.map(lambda x: dosya(derleyici, x[1], Path(td), [t for j, t in enumerate(a.donusum) if hep or (x[0] + j) % PAY == 0]),
                           enumerate(kaynak)))
    fark = [x for r in sonuc for x in r[2]]
    for ad, t, satir, m, bek, olc in fark:
        print(f'🔴 {"GEÇERSİZ IR" if olc == "GECERSIZ" else "SESSİZ YANLIŞ"} [{t}] {ad}:{satir} {bek} → {olc}  {m}')
    say, az = sum(r[0] for r in sonuc), 0
    if len(a.donusum) == len(DONUSUM) and not a.dosya and say < EN_AZ:
        az = 1
        print(f'🔴 yalnız {say} geçerli varyant (en az {EN_AZ})')
    print(f'=== eşdeğer yazım: {len(kaynak)} kaynak, {say} varyant, {sum(r[1] for r in sonuc)} yer, {len(fark) + az} hata ===')
    return 1 if fark or az else 0


if __name__ == '__main__':
    sys.exit(main())

"""D-1680…D-1682'nin biçimlerini ve sınırlarını rastgele kuran program üreteci."""
import random


class U:
    def __init__(s, tohum):
        s.z = random.Random(tohum)
        s.no = 0
        s.duz = False

    def ad(s, k):
        s.no += 1
        return f'{k}{s.no}'

    def sec(s, *a):
        return s.z.choice(a)

    # --- ifadeler: r kesirli64, t tam32, u tam64 adları ---
    def kes(s, o, d=2):
        z = s.z.random()
        if d == 0 or z < .25:
            if o['r'] and s.z.random() < .7:
                return s.z.choice(o['r'])
            return s.sec('0.5', '1.25', '2.0', '-0.75')
        if z < .4:
            return f'{s.sec("a", "b")}[{s.ix(o)}]'
        if z < .5:
            return f'(({s.tam(o, 1)}) olarak kesirli64)'
        if z < .55:
            return f'(-{s.kes(o, d-1)})'
        return f'({s.kes(o, d-1)} {s.sec("+", "-", "*", "*", "/")} {s.kes(o, d-1)})'

    def tam(s, o, d=2):
        z = s.z.random()
        if d == 0 or z < .35:
            return s.z.choice(o['t'] + ['m', '3', '7'])
        if z < .5:
            return f'{s.sec("c", "e")}[{s.ix(o)}]'
        if z < .65:
            return f'({s.tam(o, d-1)} {s.sec("/", "%")} {s.sec(2, 3, 7, 16)})'
        if z < .72:
            return f'({s.tam(o, d-1)} {s.sec("<<", ">>")} {s.sec(1, 3)})'
        return f'({s.tam(o, d-1)} {s.sec("+", "-", "*", "&", "|", "^")} {s.tam(o, d-1)})'

    def ix(s, o):
        k = o['x']
        a, b = s.z.choice(k), s.z.choice(k)
        if s.duz:   # bütün indisler dizinin içinde: kapı açılır, uçlar tam sınırda sınanır
            return a
        return s.sec(a, a, f'{a}+{s.z.randrange(4)}', f'{a}+{b}', f'{a}*2+{b}', f'({a}+{b})/2', f'{a}*m+{b}', f'n-1-{a}', f'{a}%5', f'{a}&7', '2', f'{a}-1')

    def kosul(s, o):
        k = f'{s.kes(o, 1)} {s.sec("<", "<=", ">", ">=", "==", "!=")} {s.kes(o, 1)}'
        if s.z.random() < .4:
            k = f'{s.tam(o, 1)} {s.sec("<", ">", "==", "!=")} {s.tam(o, 1)}'
        if s.z.random() < .2:
            k = f'({k}) {s.sec("ve", "veya")} {s.tam(o, 0)} < 9'
        return k

    # --- şerit ---
    def ic(s, o, g, dis):
        """Sayılı ya da yakınsama iç döngüsü. `o`daki adlar okunur, `r`dekilerden biri birikir."""
        p = g + '    '
        r = s.z.choice(o['yaz'])
        oo = {k: list(v) for k, v in o.items()}
        if s.z.random() < .4:
            k = s.ad('k')
            sat = [f'{g}değişken {k}: tam32 = 0;',
                   f'{g}iken {k} < {s.sec(5, 12, 30)} ve {r}*{r} {s.sec("<", "<=")} {s.sec("4.0", "50.0")} {{',
                   f'{p}{r} = {r}*{s.sec("1.5", "0.5", r)} + {s.kes(dict(o, x=["2"]), 0)};']
            if s.z.random() < .4:
                q = s.z.choice(o['yaz'])
                sat += [f'{p}{q} = {q} + {r};']
            sat += [f'{p}{k} = {k} + 1;', f'{g}}}']
            o['t'].append(k)
            return sat
        eski = [x for x in o['j']]
        bas = s.sec('0', '0', '0', '1', 'i', 'i+1', 'm')
        if eski and s.z.random() < .4:
            k = s.z.choice(eski)
            sat = [f'{g}{k} = {bas};']
        else:
            k = s.ad('j')
            sat = [f'{g}değişken {k}: tam32 = {bas};']
            o['j'].append(k)
        sat += [f'{g}iken {k} < {s.sec("n", "m", "6", "m+3", "n", "i", "i+2")} {{']
        oo['x'] = o['x'] + [k]
        oo['t'] = o['t'] + [k]
        oo['j'] = []   # süren döngünün sayacı yeniden kurulmaz: program bitmezdi
        for _ in range(s.z.randrange(3)):
            v = s.ad('v')
            if s.z.random() < .3:
                sat += [f'{p}değişken {v}: tam32 = {s.ix(oo)};']
                oo['t'].append(v)
                oo['x'].append(v)
            else:
                sat += [f'{p}değişken {v}: kesirli64 = {s.kes(oo)};']
                oo['r'].append(v)
                oo['yaz'].append(v)
        if s.z.random() < .25:
            sat += s.ic(oo, p, dis)
        if s.z.random() < .3:
            q = s.z.choice(oo['yaz'])
            sat += [f'{p}eğer {s.kosul(oo)} {{ {q} = {s.kes(oo, 1)}; }}' + (f' değilse {{ {r} = {r} - 1.0; }}' if s.z.random() < .5 else '')]
        sat += [f'{p}{r} = {r} {s.sec("+", "-")} {s.kes(oo)};', f'{p}{k} = {k} + 1;', f'{g}}}']
        return sat

    def serit(s, f):
        s.duz = s.z.random() < .3
        g = '        '
        o = {'r': ['kr'], 't': ['i'], 'x': ['i'], 'yaz': [], 'j': []}
        sat = [f'dışa işlev is{f}(a: Dizi<kesirli64>, b: Dizi<kesirli64>, c: Dizi<tam32>, e: Dizi<tam32>, h: Dizi<tam64>, n: tam32, m: tam32) -> tam64 {{',
               '    değişken kr: kesirli64 = 1.5;', '    değişken ds: kesirli64 = 0.25;', '    değişken ts: tam64 = 3;', '    değişken oz: kesirli64 = 0.0;',
               f'    değişken i: tam32 = {s.sec(0, 0, 0, 1, 3)};', f'    iken i < {s.sec("n", "n", "n-1", "m+9")} {{']
        for _ in range(1 + s.z.randrange(2)):
            v = s.ad('r')
            sat += [f'{g}değişken {v}: kesirli64 = {s.kes(o, 1)};']
            o['r'].append(v)
            o['yaz'].append(v)
        if s.z.random() < .3:
            v = s.ad('w')
            sat += [f'{g}değişken {v}: tam32 = {s.ix(o)};']
            o['t'].append(v)
            o['x'].append(v)
        if s.z.random() < .3:
            sat += [f'{g}oz = {s.kes(o, 1)};']
            o['r'].append('oz')
            o['yaz'].append('oz')
        for _ in range(1 + s.z.randrange(2)):
            sat += s.ic(o, g, o)
            if s.z.random() < .3:
                sat += [f'{g}eğer {s.kosul(o)} {{ {s.z.choice(o["yaz"])} = {s.kes(o, 1)}; }}']
        if s.z.random() < .3:   # yalnız iç yakınsama döngüsünde geçen, dış turlar arasında yaşayan değer
            q, k, j, w = s.ad('q'), s.ad('k'), s.ad('j'), s.ad('y')
            sat[7:7] = [f'{g}değişken {q}: kesirli64 = 0.5;', f'{g}değişken {w}: tam32 = 0;', f'{g}değişken {j}: tam32 = 0;', f'{g}iken {j} < {s.sec(3, "m")} {{',
                        f'{g}    değişken {k}: tam32 = 0;', f'{g}    iken {k} < 9 ve {q}*{q} < 50.0 {{', f'{g}        {q} = {q}*1.5 + {s.sec("a[i]", "((i%7) olarak kesirli64)*0.1")};'.replace('a[i]', '((i%5) olarak kesirli64)'),
                        f'{g}        {w} = {w} + 1;', f'{g}        {k} = {k} + 1;', f'{g}    }}', f'{g}    {q} = {q} * 0.25;' if s.z.random() < .3 else '', f'{g}    {j} = {j} + 1;', f'{g}}}']
            sat.append(f'{g}{o["yaz"][0]} = {o["yaz"][0]} + ({w} olarak kesirli64);')
        if s.z.random() < .2:
            sat += [f'{g}{s.z.choice(o["yaz"])} = b[2] * 0.5;', f'{g}b[2] = b[2] + {s.z.choice(o["yaz"])};']
        r = s.z.choice(o['yaz'])
        for _ in range(1 + s.z.randrange(3)):
            sat += [s.sec(f'{g}{s.sec("a", "b")}[i+{s.sec(0, 0, 1)}] = {r};', f'{g}{s.sec("a", "b")}[i] = {s.kes(o, 1)};',
                          f'{g}ds = ds + {s.kes(o, 1)};' if not any('ds =' in x for x in sat) else f'{g}b[i] = {r};',
                          f'{g}{s.sec("a", "b")}[m] = {s.sec("a", "b")}[m] - {r};', f'{g}b[2] = b[2] + {r}*0.5;',
                          f'{g}c[i] = {s.tam(o, 1)};', f'{g}h[i] = (({s.tam(o, 1)}) olarak tam64) * 7;',
                          f'{g}ts = ts + (({s.tam(o, 1)}) olarak tam64);' if not any('ts =' in x for x in sat) else f'{g}a[i] = {r};')]
        sat += [f'{g}i = i + 1;', '    }', '    eğer dizi_boyut(h) > 1 { h[0] = ts; }', '    eğer dizi_boyut(b) > 3 { b[3] = ds + oz; }', '    ver (i olarak tam64) + ts;', '}']
        return '\n'.join(sat)

    # --- koşullu yazma ---
    def yazma(s, f):
        t, d, q = s.sec(('kesirli64', 'a', 'b'), ('tam32', 'c', 'e'), ('tam64', 'h', 'h'))
        i1, i2 = s.sec('k*m+j', 'j', 'j+1', 'n-1-j', 'k+j*2'), s.sec('j', 'k*m+j', 'j+2')
        v = s.sec('v', f'{q}[{i2}]', f'v + {q}[{i2}]', f'v - {q}[{i2}]*v', f'{d}[j]')
        kar = s.sec('<', '>', '<=', '==', '!=')
        kos = s.sec(f'{v} {kar} {d}[{i1}]', f'{d}[{i1}] {kar} {v}', f'{d}[{i1}] {kar} v', f'v {kar} {d}[{i2}]')
        ilk = {'kesirli64': '0.5', 'tam32': '7', 'tam64': '7'}[t]
        return f'''dışa işlev is{f}(a: Dizi<kesirli64>, b: Dizi<kesirli64>, c: Dizi<tam32>, e: Dizi<tam32>, h: Dizi<tam64>, n: tam32, m: tam32) -> tam64 {{
    değişken k: tam32 = 0;
    değişken v: {t} = {ilk};
    değişken say: tam64 = 0;
    iken k < 5 {{
        değişken j: tam32 = {s.sec(0, 0, 1)};
        iken j < {s.sec('n', 'm', 'n-1')} {{
            eğer {kos} {{ {d}[{i1}] = {v}; }}
            say = say + (j olarak tam64);
            j = j + 1;
        }}
        eğer k < dizi_boyut({d}) {{ v = {d}[k]; }}
        k = k + 1;
    }}
    ver say;
}}'''

    # --- koşulu sınır olan, düzensiz ilerleyen indis ---
    def ilerle(s, f):
        q, t = s.sec(('c', 'tam32'), ('e', 'tam32'), ('h', 'tam64'))
        e = s.sec('s', 's', 's+k', 'k+s', 's+k-2', 's+3')
        uz = s.sec(e, e, f'{e}-m', f'{e}-1', f'{e}-k', f'{e}+1', 's', 's-1')
        sin = s.sec('n', 'n', 'dizi_boyut(c)', '9', 'm*2', '2147483640')
        bas = s.sec(0, 0, 1, 'm', '0 - 1', 'k')
        if s.z.random() < .35:   # 32 bitin ucu: koşulun sol yanı, sağ yanı ya da sayacın kendisi sarar
            e, uz, sin, bas = s.sec(('s-u', 's-u', 'n', 'u'), ('s-u', 's-u-1', '2147483640', 'u+1'), ('s+u', 's+u', 'n', '60'), ('s+u', 's+u-u', 'n', 'u'), ('s', 's', 'n-u-u', '0'),
                                    ('s+k', 's', '0-u-u', '0'), ('s', 's-u', 'n+u', 'u'), ('s+u', 's+u-u', 'm+u', '0'))
        kos = s.sec(f'{e} < {sin}', f'{e} < {sin}', f'z < 40 ve {e} < {sin}', f'{e} < {sin} ve {q}[{e}] != {q}[{uz}]', f'z < 25 ve {e} < {sin} ve {q}[{e}] % 5 != 3',
                    f'{q}[{uz}] != 4 ve {e} < {sin}')
        adim = s.sec('s = s + 1;', 's = s + 2;', f'eğer x % 3 == 0 {{ s = s + 1; }} değilse {{ s = s + {s.sec(2, 5)}; }}', 's = s + 1; eğer x > 7 { s = s + 1; }',
                     's = s + (z & 3) + 1;', 'eğer x == 9 { s = s - 1; } s = s + 2;', 's = 1 + s;')
        kol = s.sec('0 => { t = t + y; } 1 => { t = t ^ x; }', f'2 => {{ t = t * 3; }} 3 => {{ eğer x > 5 {{ s = s + 1; }} }}', '1 => { ver t; }', f'0 => {{ {q}[{uz}] = {q}[{uz}] + 1; }}')
        es = s.sec('', f'eşleş x & 3 {{ {kol} _ => {{ t = t - 1; }} }}')
        yaz = s.sec('', f'{q}[{e}] = {q}[{uz}] + 1;', f'{q}[{e}] = 5;')
        g = [f'değişken x: tam64 = {q}[{e}] olarak tam64;', f'değişken y: tam64 = {q}[{uz}] olarak tam64;', yaz, es]
        g = g[:2] + s.sec([adim] + g[2:], g[2:] + [adim], g[2:] + [adim, f't = t + ({q}[{e}] olarak tam64);'])
        return f'''dışa işlev is{f}(a: Dizi<kesirli64>, b: Dizi<kesirli64>, c: Dizi<tam32>, e: Dizi<tam32>, h: Dizi<tam64>, n: tam32, m: tam32) -> tam64 {{
    değişken t: tam64 = 0;
    değişken k: tam32 = {s.sec(0, 0, 1)};
    değişken z: tam32 = 0;
    değişken u: tam32 = 2147483600;
    iken k < 4 {{
        değişken s: tam32 = {bas};
        iken {kos} {{
            {(chr(10) + ' '*12).join(x for x in g if x)}
            t = t * 31 + x;
            z = z + 1;
            eğer z > 3000 {{ ver t; }}
        }}
        k = k + 1;
    }}
    ver t;
}}'''

    # --- ortak önek: iki yerden başlayan karşılaştırma, uçları dizinin ve 32 bitin sınırında ---
    def uyum(s, f):
        t = s.sec('tam32', 'tam32', 'tam32', 'dtam8', 'tam8', 'dtam16', 'tam16', 'dtam32', 'tam64')
        p, q = s.sec(('c', 'e'), ('c', 'c'), ('e', 'c')) if t == 'tam32' else s.sec(('p', 'q'), ('p', 'p'))
        yerel = '' if t == 'tam32' else f"""
    değişken p: Dizi<{t}> = [];
    değişken q: Dizi<{t}> = [];
    i = 0;
    iken i < dizi_boyut(c) {{ dizi_ekle(p, (c[i] * {s.sec(1, 129, 255)}) olarak {t}); i = i + 1; }}
    i = 0;
    iken i < dizi_boyut(e) {{ dizi_ekle(q, (e[i] * {s.sec(1, 129, 255)}) olarak {t}); i = i + 1; }}"""
        x, y = s.sec('s+k', 's+k', 'k+s', 's', 's+k+2', 's+k-1'), s.sec('s', 's+j', 's+j', 's+k-j', 's+j-1')
        ilk = s.sec('0', '0', '1', 'j', '3-k', '-1')
        lar = [(x, s.sec('n', 'n', 'n', 'n', 'n', 'n', f'dizi_boyut({p})', 'n+1')), (y, s.sec('n', 'n', 'n', 'n', 'n', 'm', f'dizi_boyut({q})', 'm')), ('s', s.sec('7', '8', '9', '17', '255', 'm'))]
        if s.z.random() < .4:   # 32 bitin ucu
            lar.append(s.sec(('s+u', 'u+u'), ('s-u', '3-u-u'), ('s+u', 'u+40'), ('s-u-u', '0'), ('s-u-u', 'm-9'), ('s', 'u+u'), ('s+u', 'n'), ('s', 'n-u-u-u')))
        uc = lar[3:]
        lar = lar[:3]
        s.z.shuffle(lar)
        lar = lar[:s.z.randrange(1, 4)] + uc
        s.z.shuffle(lar)
        kos = ' ve '.join(f'{a} < {b}' for a, b in lar)
        son = s.sec(f'{p}[{x}] == {q}[{y}]', f'{p}[{x}] == {q}[{y}]', f'{q}[{y}] == {p}[{x}]', *[f'{p}[{x}] == {q}[{y}]']*5, f'{p}[{x}] != {q}[{y}]', f'{p}[{x}] == {q}[2]')
        adim = s.sec(*['s = s + 1;']*12, 's = s + 2;', 's = 1 + s;', 's = s + 1; t = t + 1;')
        once = s.sec(*['']*9, 'ek32(&değişken s);', 's.artir();')
        sonra = s.sec('', '', '', 's.artir();', 'ek32(&değişken s);') if once else ''
        return f'''dışa işlev is{f}(a: Dizi<kesirli64>, b: Dizi<kesirli64>, c: Dizi<tam32>, e: Dizi<tam32>, h: Dizi<tam64>, n: tam32, m: tam32) -> tam64 {{
    değişken t: tam64 = 0;
    değişken u: tam32 = 2147483600;
    değişken i: tam32 = 0;
    iken i < dizi_boyut(c) {{ eğer c[i] % {s.sec(3, 5, 11)} != 1 {{ c[i] = {s.sec(0, -1, 7)}; }} i = i + 1; }}
    i = 0;
    iken i < dizi_boyut(e) {{ eğer e[i] % {s.sec(5, 11, 37)} != 1 {{ e[i] = {s.sec(0, 0, 7)}; }} i = i + 1; }}{yerel}
    değişken k: tam32 = 0;
    iken k < 5 {{
        değişken j: tam32 = 0;
        iken j < 4 {{
            değişken s: tam32 = {ilk};
            {once}
            iken {kos} ve {son} {{ {adim} }}
            {sonra}
            t = t * 31 + (s olarak tam64);
            h[(k * 4 + j) % 7] = t;
            j = j + 1;
        }}
        k = k + 1;
    }}
    ver t;
}}'''

    # --- koşullu adım: koşulun yan etkisi, paniği ve sırası aynı kalmalı ---
    def adim(s, f):
        t = s.sec('tam32', 'tam32', 'tam64', 'dtam32')
        d, q = s.sec(('c', 'e'), ('a', 'b'), ('h', 'h'), ('c', 'c'))
        kar = s.sec('<', '>', '<=', '>=', '<', '==')
        x, y = s.sec('i', 'i+1', 'i*2+1', '(s olarak tam32)', '(s olarak tam32)+1'), s.sec('i', 'i+2', 'i*2', '(s olarak tam32)', 'n-1-i')
        k = f'{d}[{x}] {kar} {q}[{y}]'
        k = s.sec(k, k, f'{x} < dizi_boyut({d}) ve {k}', f'i % 3 != 1 ve i < n - 2 ve {k}', f'(i < 3 veya i > 5) ve {k}', f'{k} ve {k}', f'art(h) < 900 ve {k}', f'{k} veya i == 4')
        # sayacı yazılı ataması dışında değiştirenler: yöntem alıcısı, başvuru, kapanış
        once, ara = s.sec(*[('', '')]*6, ('', 's.artir();'), ('', 'eğer i % 4 == 1 { s.artir(); }'), (f'değişken w: &değişken {t} = &değişken s;', 'güvensiz { *w = *w ^ 1; }'),
                          ('değişken sy = |x: tam32| x + (s olarak tam32);', 't = t + (sy(i) olarak tam64);'))
        g = s.sec('s = s + 1;', 's = s + 1;', 's = s - 1;', 's = s + 2;', 's = s + 1; t = t + 5;')
        return f'''dışa işlev is{f}(a: Dizi<kesirli64>, b: Dizi<kesirli64>, c: Dizi<tam32>, e: Dizi<tam32>, h: Dizi<tam64>, n: tam32, m: tam32) -> tam64 {{
    değişken t: tam64 = 0;
    değişken s: {t} = {s.sec(0, 1, 2147483647, 3)};
    değişken i: tam32 = {s.sec(0, 0, 1)};
    {s.sec('', '', '', 'a[2] = 0.0 / 0.0; b[3] = -0.0;')}
    {once}
    iken i < n {{
        eğer {k} {{ {g} }}
        t = t * 31 + (s olarak tam64);
        {s.sec('', 'c[i] = i;', 'h[i] = t;')}
        {ara}
        i = i + 1;
    }}
    ver t + (s olarak tam64);
}}'''

    # --- kısa kopya: aynı dizide iki yöne kayma, ayrık ve örtüşen diziler ---
    def kopya(s, f):
        d, k = s.sec('ab', 'aa', 'bb', 'ba', 'ce', 'cc', 'ee', 'ec', 'hh')
        x, y = s.sec('i', 'i', 'i+1', 'i+3', 'i+t'), s.sec('i', 'i+1', 'i+2', 'i+t', 'i-1')
        return f'''dışa işlev is{f}(a: Dizi<kesirli64>, b: Dizi<kesirli64>, c: Dizi<tam32>, e: Dizi<tam32>, h: Dizi<tam64>, n: tam32, m: tam32) -> tam64 {{
    değişken t: tam32 = 0;
    değişken r: tam64 = 0;
    iken t < 5 {{
        değişken i: tam32 = {s.sec(0, 1, 't')};
        iken i < {s.sec('m', 'm+t', 'n', 'n-3*t')} {{
            {d}[{x}] = {k}[{y}];
            i = i + 1;
        }}
        r = r * 100 + (i olarak tam64);
        t = t + 1;
    }}
    ver r;
}}'''

    # --- koşulda okunan gözenin gölgesi: yazmalar o gözeye denk gelebilir, dizinin iki adı olabilir ---
    def golge(s, f):
        z = s.z
        q, o = s.sec(('c', 'e'), ('e', 'c'), ('c', 'c'), ('h', 'h'))
        k = z.choice([0, 0, 1, 2, 7])
        tip = 'tam64' if q == 'h' else 'tam32'
        sg = f'(s olarak {tip})'
        ix = lambda: s.sec(f'({s.sec("s", "i", "s*3", "s+m")}) & 7', str(k), 's', 's % 3', f'{k}+s%2', 'n-1-s', f'{q}[{k}] & 3' if q != 'h' else 's & 1')
        dg = lambda: s.sec(f'{q}[{k}] - 1', f'{o}[{ix()}]', f'{q}[{k}] ^ {o}[{ix()}]', f'(s*5) olarak {tip}', f'{q}[{k}] / 2', '0')
        yz = lambda: f'{s.sec(q, o)}[{ix()}] = {dg()};'
        ic = f"""değişken i: tam32 = {s.sec('0', '1', 's & 3')}; değişken j: tam32 = {s.sec('7', '5', f'n - 1', 'm')};
        iken i < j {{ değişken t: {tip} = {q}[i]; {q}[i] = {q}[j]; {q}[j] = t; {s.sec('', '', f'eğer {q}[i] > {o}[j] {{ {q}[i] = {o}[j]; }}')} i = i + 1; j = j - {s.sec(1, 1, 1, 2)}; }}"""
        duz = f'değişken i: tam32 = {s.sec(0, 1, "s & 1")};'
        son = f'iken i < 4 {{ {q}[i] = {q}[i] - 1; i = i + 1; }}'
        gol = f'değişken {q}: Dizi<{tip}> = {o};' if q != o else ''
        ek = s.sec('', '', '', f'eğer {q}[{k}] % 5 == 3 {{ {yz()} }}', f'eğer s == 9 {{ ver ({q}[{k}] olarak tam64) + 5; }}', f'eğer s % 4 == 1 {{ {q}[{k}] = 4; }} değilse {{ {yz()} }}', son, gol,
                   f'dizi_yaz({q}, {k}, {q}[{k}] - 1);', f'{s.sec("a", "b")}[{ix()}] = 1.5;', f'{s.sec("c", "h")}[{ix()}] = 3;', f'iken i < 5 {{ {q}[i] = {o}[i + 1]; i = i + 1; }}')
        ks = s.sec(f'{q}[{k}] {s.sec("!=", ">", "<")} {s.sec("0", "3", sg)}', f'{q}[{k}] + {q}[{k}] % 3 > {sg}', f'{sg} < {q}[{k}]')
        return f"""dışa işlev is{f}{IMZA}
    değişken s: tam32 = 0;
    değişken r: tam64 = 0;
    iken {f'{ks} ve s < 60' if z.random() < .6 else f's < 60 ve {ks}'} {{
        {s.sec(ic, duz, duz)}
        {yz()}
        {ek}
        {s.sec('', yz())}
        r = r * 31 + (({s.sec(q, q, o)}[{s.sec(k, k, 2)}] + (i olarak {tip})) olarak tam64);
        s = s + 1;
    }}
    {q}[{k}] = 6;
    r = r * 31 + ({q}[{k}] olarak tam64);
    ver r * 100 + (s olarak tam64);
}}"""

    # --- iki uçtan yaklaşan indis: uçlar dışarıda, adım ikişer, ek atama, adres ---
    def ikiuc(s, f):
        z = s.z
        p, q = s.sec(('c', 'c'), ('c', 'e'), ('e', 'e'), ('h', 'h'), ('a', 'b'))
        i0 = s.sec('0', '0', 'm', 'm - 2', '-1', 't')
        j0 = s.sec('n - 1', 'n - 1', 'n', 'n - 2', 'n + 1', 'm + t', '2147483647' if p == 'h' else '399')
        ai, aj = s.sec(*['i = i + 1;']*7, 'i = i + 2;', 'i = 1 + i;'), s.sec(*['j = j - 1;']*7, 'j = j - 2;', 'j = j + 1;')
        kos = s.sec('i < j', 'i < j', 'j > i', 'i <= j', 'i < j ve t < 9', 'i != j')
        x, y = s.sec('i', 'i', 'j'), s.sec('j', 'j', 'i')
        gv = s.sec(f'değişken v = {p}[{x}]; {p}[{x}] = {q}[{y}]; {q}[{y}] = v;', f'eğer {p}[{x}] < {q}[{y}] {{ r = r + 1; }}',
                   f'eğer {p}[{x}] != {q}[{y}] {{ {p}[{x}] = {q}[{y}]; }}', f'{p}[{x}] = {q}[{y}];')
        ek = s.sec('', '', '', '', 'i = i + 1;', 'i = i + 1;', 'i = i + 1;', 'eğer t == 2 { j = j - 1; }', 'eğer t == 1 { i = 90000; }', 'ek32(&değişken i);', 'j.artir();', 'değişken w: tam32 = 0; iken w < 2 { j = j - 1; w = w + 1; }',
                   'değişken y: &değişken tam32 = &değişken j; güvensiz { *y = *y + 3; }')
        if z.random() < .15:
            aj, ek = 'değişken w: tam32 = 0; iken w < 9 { j = j - 1; w = w + 1; }', ''
            gv = s.sec(gv, '') + aj + gv.replace('v', 'v2')
            aj = ''
        sir = [gv, ai, aj, ek]
        if z.random() < .3:
            z.shuffle(sir)
        if z.random() < .25:
            sir = [f'eğer {p}[{x}] > {q}[{y}] {{ {ai} }} değilse {{ {aj} {gv} }}', ek]
        c = '\n            '
        return f"""dışa işlev is{f}{IMZA}
    değişken t: tam32 = 0;
    değişken r: tam64 = 0;
    iken t < 4 {{
        değişken i: tam32 = {i0};
        değişken j: tam32 = {j0};
        değişken son: tam32 = 0;
        iken ({kos}) ve son < 900 {{
            {c.join(sir)}
            son = son + 1;
        }}
        r = r * 100 + ((i * 3 + j) olarak tam64);
        t = t + 1;
    }}
    ver r;
}}"""

    # --- toplu eklemede yapı ve seçimlik öğe ---
    def ekle(s, f):
        z = s.z
        tur = s.sec('Uc', 'Uc', 'Ic', 'Me', 'sec')
        ix = lambda: s.sec('i', 'i', 'i', 'i+1', 'i/2', 'n-1-i')
        uc = lambda: f'Uc {{ x: {s.sec("i", f"c[{ix()}]", "i*m")}, y: {s.sec("0.5", f"a[{ix()}]")}, z: {s.sec("i % 3 == 1", f"c[{ix()}] > 4", "doğru")} }}'
        yp = {'Uc': uc, 'Ic': lambda: f'Ic {{ u: {uc()}, v: {s.sec("7", f"h[{ix()}]")} }}', 'Me': lambda: f'Me {{ m: {s.sec(chr(34) + "abc" + chr(34), "tam_metin(i olarak tam64)")}, x: {ix()} }}', 'sec': lambda: s.sec('hiç', f'değer({s.sec("i", f"c[{ix()}]")})', f'değer(c[{ix()}])')}[tur]
        tip = 'seçimlik<tam32>' if tur == 'sec' else tur
        oku = {'Uc': 'k(p1[q])', 'Me': '((metin_uzunluk(p1[q].m) * 100 + p1[q].x) olarak tam64)', 'Ic': '(k(p1[q].u) * 7 + p1[q].v)', 'sec': 'ks(p1[q])'}[tur]
        yer = ('dizi_olustur(en)', 'dizi_olustur(en + en)', 'dizi_olustur(en + 3)')
        ilk = f'değişken g0: {tip} = {"değer(3)" if tur == "sec" else "ilk" + tur + "()"};'
        gv = [s.sec(f'dizi_ekle(p1, {yp()});', f'değişken w: {tip} = {yp()}; dizi_ekle(p1, w);', f'dizi_ekle(p1, g0); g0 = {yp()};')]
        gv += [s.sec('', '', f'dizi_ekle(p2, {yp()});', f'dizi_ekle(p1, {yp()});', 'eğer i % 3 == 0 { dizi_ekle(p2, g0); }', 'eğer dizi_boyut(p1) > 9 { ver 5; }',
                     f'g0 = p1[dizi_boyut(p1) - 1];', 'p2 = p1;', f'e[{ix()}] = i;', 'dizi_ekle(p3, i);')]
        return f"""dışa işlev is{f}{IMZA}
    değişken en: tam32 = n;
    eğer en < 0 {{ en = 0; }}
    değişken p1: Dizi<{tip}> = {s.sec('[]', *yer)};
    değişken p2: Dizi<{tip}> = {s.sec('[]', yer[0], 'p1', 'p1')};
    değişken p3: Dizi<tam32> = [];
    {ilk}
    değişken i: tam32 = {s.sec(0, 0, 1)};
    iken i < n {{
        {chr(10).join(gv)}
        i = i + 1;
    }}
    değişken r: tam64 = (dizi_boyut(p1) + dizi_boyut(p2) * 100 + dizi_boyut(p3)) olarak tam64;
    değişken q: tam32 = 0;
    iken q < dizi_boyut(p1) {{ r = r * 31 + {oku}; q = q + 1; }}
    q = 0;
    iken q < dizi_boyut(p2) {{ r = r * 31 + {oku.replace('p1', 'p2')}; q = q + 1; }}
    ver r;
}}"""

    # --- salt okunur özyineleme: başlık parametrede; yazan, büyüten, başka dizi geçiren ikizler ---
    def bas(s, f):
        z = s.z
        q, o, tip = s.sec(('c', 'e', 'tam32'), ('e', 'c', 'tam32'), ('h', 'h', 'tam64'))
        d = s.sec('d', 'd', 'd', 'd', 'd', 'd', 'd', 'x')
        alt = s.sec('i + 1', 'i * 2 + 1', 'i - 1', 'i / 2 - 1', '(d[i] olarak tam32) % 50')
        alt2 = s.sec('i + 2', 'i * 2 + 2', 'i + 7')
        oku = s.sec('d[i]', 'dizi_al(d, i)', 'd[i] + d[0]', f'd[i / 2] ^ (dizi_boyut(d) olarak {tip})')
        ek = s.sec(*['']*8, f'd[i / 2] = 5;', 'dizi_ekle(d, 7);', 'dizi_ekle(x, 7);', 'değişken w: tam32 = 0; iken w < 3 { r = r + (x[w] olarak tam64); w = w + 1; }',
                   f'x = d;', f'd = x;', 'değişken b: &değişken tam32 = &değişken i; güvensiz { *b = *b ^ 1; }', 'i.artir();', f'eğer i == 3 {{ d = dizi_olustur(2); }}',
                   f'değişken y: {tip} = d[i]; r = r + (y olarak tam64);')
        dur = s.sec(f'(i >= n) veya (k <= 0)', '(i < 0) veya (i >= dizi_boyut(d)) veya (k <= 0)', 'k <= 0')
        iki = s.sec('', f'eğer (r & 1) == 0 {{ r = r - g{f}({d}, x, {alt2}, n, k - 2); }}', f'eşleş i % 3 {{ 0 => {{ r = r + g{f}(d, {s.sec("x", "x", "d")}, {alt2}, n, k - 3); }} _ => {{ r = r + 1; }} }}')
        return f"""işlev g{f}(d: Dizi<{tip}>, x: Dizi<{tip}>, i: tam32, n: tam32, k: tam32) -> tam64 {{
    eğer {dur} {{ ver (i olarak tam64) * 3; }}
    değişken r: tam64 = ({oku}) olarak tam64;
    {ek}
    r = r * 5 + g{f}({d}, x, {alt}, n, k - 1);
    {iki}
    ver r + (dizi_boyut(d) olarak tam64) + (d[{s.sec('i', '0')}] olarak tam64);
}}
dışa işlev is{f}{IMZA}
    değişken u: Dizi<{tip}> = [];   // büyüyebilen kopyalar: koşucunun tamponu bölgede değildir
    değişken v: Dizi<{tip}> = [];
    için y: {q} {{ dizi_ekle(u, y); }}
    için y: {o} {{ dizi_ekle(v, y); }}
    {s.sec('', '', 'v = u;')}
    değişken t: tam64 = g{f}(u, v, {s.sec('0', '0', '1', 'm', 'n - 1')}, n, 9) * 3 + g{f}(v, u, 0, n, m);
    ver t * 7 + ((dizi_boyut(u) + dizi_boyut(v)) olarak tam64);
}}"""

    # --- kalan yinelemesi ---
    def kalan(s, f):
        z = s.z
        genis = z.random() < .5
        c = z.choice([3, 8, 97, 1024, 139968, 2642244, 2642245, 2642246, 1 << 20, 2147483647 if genis else 46340, 2147483648 if genis else 1000,
                      4294967296 if genis else 500, 1 << 61 if genis else 77, (1 << 61) - 1 if genis else 9973, 4294967311 if genis else 31,
                      20000003 if genis else 29, 26422447 if genis else 101])
        ust = (1 << 63) - 1 if genis else (1 << 31) - 1
        a = z.choice([2, 3, 5, 129, 3877, 48271, z.randrange(2, 1 << 31), 1 << 20])
        if z.random() < .65:
            a = max(2, min(a, ust // c))
        b = z.choice([0, 1, 29573, z.randrange(1 << 20)])
        if z.random() < .8:
            b = min(b, max(0, ust - (c - 1)*a))
        t = 'tam64' if genis else 'tam32'
        ek = '' if b == 0 and z.random() < .5 else f' + {b}'
        bic = s.sec(f's * {a}{ek}', f'{a} * s{ek}')
        ilk = z.choice([0, 1, c - 1, c, -1, -c, 42, c // 2, ust])
        if ilk > ust:
            ilk = ust
        kul = s.sec('c[i] = (s olarak tam32);', 'h[i] = (s olarak tam64);', 'eğer s % 3 == 0 { h[i] = (s olarak tam64) + 1; }', 'eğer (s olarak tam64) == 5 { ver 77; }',
                    'değişken q: tam32 = 0; iken q < 3 { h[i] = h[i] + (s olarak tam64); q = q + 1; }')
        ek2 = s.sec('', '', 'eğer i == 5 { s = 3; }', 's = s + 1;', 'yaz_ek(&değişken s);', 's.artir();')
        once = s.sec('', kul)
        return f'''dışa işlev is{f}(a: Dizi<kesirli64>, b: Dizi<kesirli64>, c: Dizi<tam32>, e: Dizi<tam32>, h: Dizi<tam64>, n: tam32, m: tam32) -> tam64 {{
    değişken s: {t} = {ilk};
    değişken i: tam32 = 0;
    değişken top: tam64 = 0;
    iken i < n {{
        {once}
        s = ({bic}) % {c};
        {kul.replace(' q', ' q2').replace('(q', '(q2')}
        {ek2.replace('yaz_ek', 'ek32' if t == 'tam32' else 'ek64')}
        top = top * 31 + (s olarak tam64);
        i = i + 1;
    }}
    ver top + (s olarak tam64);
}}'''


EK = '''işlev art(h: Dizi<tam64>) -> tam64 { h[0] = h[0] + 1; ver h[0] % 1000; }
işlev ek32(x: &değişken tam32) { güvensiz { *x = *x + 2; } }
işlev ek64(x: &değişken tam64) { güvensiz { *x = *x + 2; } }
özellik Artir { işlev artir(&değişken kendin); }
uygula Artir için tam32 { işlev artir(&değişken kendin) { güvensiz { *kendin = *kendin + 2; } } }
uygula Artir için dtam32 { işlev artir(&değişken kendin) { güvensiz { *kendin = *kendin + 2; } } }
uygula Artir için tam64 { işlev artir(&değişken kendin) { güvensiz { *kendin = *kendin + 2; } } }
'''
IMZA = '(a: Dizi<kesirli64>, b: Dizi<kesirli64>, c: Dizi<tam32>, e: Dizi<tam32>, h: Dizi<tam64>, n: tam32, m: tam32) -> tam64 {'
# Rastgele kurulması seyrek, her biri tek bir korumaya dayanan şerit gövdeleri.
ELLE = [
    # aynı sayaç, aynı yazı, ikinci döngünün sınırı büyük
    'değişken r: kesirli64 = 0.0; değişken j: tam32 = 0; iken j < 2 { r = r + a[j]; j = j + 1; } j = 0; iken j < n { r = r * 0.5 + a[j]; j = j + 1; } b[i] = r;',
    # başlangıcı şeritten şeride değişen sayaç
    'değişken r: kesirli64 = 1.0; değişken j: tam32 = i; iken j < n { r = r * 0.5 + a[j]; j = j + 1; } b[i] = r;',
    'değişken r: kesirli64 = 1.0; değişken j: tam32 = 0; iken j < i { r = r * 0.5 + a[j]; j = j + 1; } b[i] = r;',
    # iç döngüler arasında yaşayan, yalnız duran şeritte bozulan değer
    'değişken r: kesirli64 = 1.0; değişken q: kesirli64 = 0.5; değişken j: tam32 = 0; iken j < 3 { değişken k: tam32 = 0; iken k < i % 5 + 1 { r = r * 0.5 + q; q = q * 1.25; k = k + 1; } j = j + 1; } b[i] = r;',
    # sayacın döngüden önceki ve sonraki değeri
    'değişken r: kesirli64 = 0.5; değişken j: tam32 = 0; iken j < n { r = r * 0.5 + a[j]; j = j + 1; } değişken u: tam32 = j; j = 0; iken j < 2 { r = r * 0.5 + a[u]; j = j + 1; } b[i] = r;',
    # yerel indis, bölme, maske
    'değişken r: kesirli64 = 0.5; değişken u: tam32 = (i + 3) / 2; değişken j: tam32 = 0; iken j < 5 { r = r * a[u] + a[(i + j) & 3]; j = j + 1; } a[i] = r;',
    # yazılan gözeyi bir sonraki tur okur
    'değişken r: kesirli64 = 0.5; değişken j: tam32 = 0; iken j < 3 { r = r * 0.5 + a[i]; j = j + 1; } a[i + 1] = r;',
    # iki ayrı gözede birikim, biri öteki turda okunur
    'değişken r: kesirli64 = 0.5; değişken j: tam32 = 0; iken j < 3 { r = r * 0.5 + b[2]; j = j + 1; } b[2] = b[2] + r;',
    # maskeli döngüde iç döngü: duran şerit iç döngüyü bitiremez
    'değişken r: kesirli64 = 1.0; değişken k: tam32 = 0; iken k < i % 3 { değişken z: tam32 = k; iken z != i % 3 { r = r * 0.5 + 1.0; z = z + 1; } k = k + 1; } b[i] = r;',
]
YAPI = """yapı Uc { x: tam32; y: kesirli64; z: mantıksal; }
yapı Ic { u: Uc; v: tam64; }
yapı Me { m: metin; x: tam32; }
işlev ilkMe() -> Me { ver Me { m: "q", x: 1 }; }
işlev k(u: Uc) -> tam64 { değişken r: tam64 = (u.x olarak tam64) * 5 + ((u.y * 64.0) olarak tam64); eğer u.z { r = r + 1; } ver r; }
işlev ks(s: seçimlik<tam32>) -> tam64 { eşleş s { değer(v) => { ver v olarak tam64; } hiç => { ver 77; } } }
işlev ilkUc() -> Uc { ver Uc { x: 1, y: 0.25, z: doğru }; }
işlev ilkIc() -> Ic { ver Ic { u: ilkUc(), v: 9 }; }
"""
KAPALI = '\ngerçekzamanlı işlev kapat680() -> tam32 { ver 1; }\n'   # bu programda bütün hız kuralları kapalıdır


def program(tohum, tur, adet):
    u = U(f'{tohum}-{tur}')
    if tur == 'elle':
        return ''.join(f'dışa işlev is{i}{IMZA} değişken i: tam32 = {(tohum + i) % 3}; iken i < n {{ {ELLE[i % len(ELLE)]} i = i + 1; }} ver i olarak tam64; }}\n' for i in range(adet))
    return EK + (YAPI if tur == 'ekle' else '') + '\n'.join(getattr(u, tur)(i) for i in range(adet)) + '\n'


def tablo(adet):
    return ('#include <stdint.h>\n' + ''.join(f'extern int64_t is{i}();\n' for i in range(adet)) +
            'int64_t (*isler[])() = {' + ', '.join(f'is{i}' for i in range(adet)) + f'}};\nconst int is_sayisi = {adet};\n')


def bicim225(kod):
    """Aynı erişimin kanıtsız ikizleri. İşlev adları dışında bağımsız."""
    import re
    islev = dict(re.findall(r'^işlev (\w+)(\(.*?^})', kod, re.M | re.S))
    olumsuz = {}
    def ekle(ad, tur, eski, yeni):
        s = islev[ad]
        if s.count(eski) != 1:
            raise ValueError((ad, eski))
        ad2 = ad+'_'+tur
        olumsuz[ad2] = 'işlev '+ad2+s.replace(eski, yeni).replace(ad+'(', ad2+'(')

    # Önceki yöntem çağrısı, kapanış ve ödünç verme de gözden kaçmamalı.
    for ad, deg in [('ofset', 'm'), ('maske', 'n'), ('satir', 'n'), ('toplu', 'n'), ('cift', 'm'),
                    ('indirgeme', 'u'), ('azalan', 'j'), ('kirp', 'n'), ('paket', 'i')]:
        for tur, on in [('alici', f'{deg}.artir();'), ('adres', f'ek32(&değişken {deg});'),
                        ('odunc', f'değişken r = &{deg};'),
                        ('kapanis', f'değişken oku = |v: tam32| v+{deg};')]:
            ekle(ad, tur, '-> tam32 {', '-> tam32 { '+on)
    ekle('satir', 'guvensiz', 'değişken j =', 'güvensiz { n = n+1; } değişken j =')
    ekle('satir', 'kuresel', 'değişken j =', 'güvensiz { n = dis225; } değişken j =')
    kod = 'küresel değişken dis225: tam32 = 1;\n'+kod
    # Tarama payı tur sayısına bakar: erken dönen ya da atlayan döngüde pay tutmaz.
    ekle('toplu', 'erken', 'z[i] = t;', 'eğer t == 7 { ver i; } z[i] = t;')
    ekle('toplu', 'atla', 'i = i+1;', 'i = i+2;')
    ekle('indirgeme', 'guvensiz', 'değişken i =', 'güvensiz { u = u+1; } değişken i =')
    ekle('indirgeme', 'atla', 'i = i+1;', 'i = i+2;')
    ekle('satir', 'kosullu', 'z[j] = z[j-1]+1;', 'eğer j < n { z[j] = z[j-1]+1; }')
    ekle('toplu', 'genis', 'a: Dizi<tam32>', 'a: Dizi<tam64>')
    olumsuz['toplu_genis'] = olumsuz['toplu_genis'].replace('a[j]', '(a[j] olarak tam32)')
    ekle('toplu', 'sayac', 'i = i+1;', 'i = i+1; i = i+1;')
    ekle('toplu', 'dolaysiz', 'b[y[j]]', 'b[j]')
    ekle('indirgeme', 'yan', 'u+x[i]', 'v+x[i]')
    ekle('indirgeme', 'girdi', 'u+x[i]', 'u+n')
    ekle('indirgeme', 'bolme', '(v+u)%23', '(v+u)/23')
    ekle('indirgeme', 'ikiz', 'v = (v+u)%23', 'u = (u+u)%23')
    ekle('paket', 'ilk', 'a[i] = 7;', 'a[i] = n;')
    ekle('paket', 'indis', 'a[i+1]', 'a[n+1]')
    ekle('kirp', 'ust', 'v = 7;', 'v = 6;')
    ekle('kirp', 'eksi', 'v = -5;', 'v = 5;')
    ekle('kirp', 'kosul', 'v < -5', 'n < -5')
    ekle('kirp', 'diger', 'v = -5; }', 'v = 1; } değilse { v = -5; }')
    ekle('azalan', 'oz', 'j-x[i]', 'j-x[j]')
    ekle('azalan', 'yonet', 'j >= x[i]', 'j > x[i]')
    ekle('azalan', 'tekrar', 'j = j-1;', 'j = j-1; j = j-1;')
    ekle('azalan', 'guncelle', 'j-x[i]', 'i-x[i]')
    ekle('maske', 'kaynak2', 'v >> 1', 'v >> 32')
    ekle('maske', 'sifir', ' & 3', ' & 0')
    ekle('cift', 'yon', 'j < n', 'j > n')
    olumsuz['cift_yon'] = olumsuz['cift_yon'].replace('j = j+1;', 'j = j-1;')
    ekle('cift', 'tek', 'b[q] = a[j*m]+a[j*m+1]; b[q+1] = b[p]+1.0;', 'b[q] = 1.0;')
    ekle('ofset', 'yaz', 'j = j+1;', 'm = m-1; j = j+1;')
    ekle('ofset', 'sayac', 'j = j+1;', 'i = i+1; j = j+1;')
    ekle('ofset', 'buyu', 'j = j+1;', 'dizi_ekle(x,3); j = j+1;')
    ekle('ofset', 'olcek', 'z[i+m]', 'z[2*i+m]')
    ekle('ofset', 'sabit', 'z[i+m]', 'z[i+1]')
    ekle('maske', 'ad', 'z[d] = v;', 'd = d & 3; z[d] = v;')
    ekle('maske', 'kaynak', 'z[d] = v;', 'v = v+1; z[d] = v;')
    ekle('maske', 'kaydir', 'v >> 1', 'v << 1')
    ekle('maske', 'degisken', 'v >> 1', 'v >> i')
    ekle('maske', 'yerel', 'v = x[i]', 'v = i')
    ekle('maske', 'uzun', 'x: Dizi<tam32>', 'x: Dizi<tam64>')
    olumsuz['maske_uzun'] = olumsuz['maske_uzun'].replace('z[d] = v;', 'z[d] = v olarak tam32;')
    ekle('satir', 'iki', 'j = j+1;', 'j = j+1; j = j+1;')
    ekle('satir', 'adim', 'j = j+1;', 'j = j+2;')
    ekle('satir', 'kisa', 'j <= n', 'j < n')
    ekle('satir', 'sinir', 'j = j+1;', 'n = n-1; j = j+1;')
    ekle('satir', 'uzun', 'j = 1;', 'j: tam64 = 1;')
    olumsuz['satir_uzun'] = olumsuz['satir_uzun'].replace('j <= n', 'j <= (n olarak tam64)').replace('ver j;', 'ver j olarak tam32;')
    ekle('toplu', 'ikinci', 'j = j+1;', 'j = j+1; j = j+1;')
    ekle('toplu', 'adim', 'j = j+1;', 'j = j+2;')
    ekle('toplu', 'ust', 'j < x', 'j <= x')
    ekle('toplu', 'ilk', 'j = x[i]', 'j = y[i]')
    ekle('toplu', 'buyu', 'z[i] = t;', 'dizi_ekle(y,1); z[i] = t;')
    ekle('cift', 'yerel', 'b[q] =', 'p = p+1; b[q] =')
    ekle('cift', 'dis', 'j = j+1;', 'm = m+1; j = j+1;')
    ekle('cift', 'buyu', 'j = j+1;', 'dizi_ekle(b,1.0); j = j+1;')
    ekle('indirgeme', 'tas', '%23', '%2147483647')
    ekle('indirgeme', 'sifir', '%23', '%1')
    ekle('indirgeme', 'terim', 'v+u', 'v+n')
    ekle('indirgeme', 'isaret', 'u+x[i]', 'u-x[i]')
    ekle('agac', 'diger', 'agac(a,b,i-1)', 'agac(a,a,i-1)')
    ekle('agac', 'buyu', 'ver b[0];', 'dizi_ekle(b,7); ver b[0];')
    ekle('agac', 'ata', 'ver b[0];', 'b = a; ver b[0];')
    ekle('agac', 'alici', 'ver b[0];', 'i.artir(); ver b[0];')
    ekle('paket', 'atla', 'a[i+1]', 'a[i+3]')
    ekle('paket', 'eksi', 'a[i+1]', 'a[i-1]')
    ekle('paket', 'deger', ' = 5;', ' = a[i];')
    ekle('gom', 'bilinmez', 'doldur(a,3)', 'doldur(a,n)')
    ekle('gom', 'sifir', 'doldur(a,3)', 'doldur(a,0)')
    ekle('kirp', 'isaret', 'v < -5', 'v > -5')
    ekle('kirp', 'deger', 'v = -5', 'v = -6')
    ekle('kirp', 'hedef', 'v = -5', 'n = -5')
    ekle('kirp', 'ara', 'v = 7;', 'a[i] = v; v = 7;')
    ekle('azalan', 'adim', 'j = j-1;', 'j = j-2;')
    ekle('azalan', 'yon', 'j = j-1;', 'j = j+1;')
    ekle('azalan', 'indis', 'j = j-1;', 'i = i+1; j = j-1;')
    ekle('azalan', 'taban', 'j-x[i]', 'j-z[i]')
    ekle('azalan', 'isaret', 'j-x[i]', 'j+x[i]')
    return EK+kod+'\n'+'\n'.join(olumsuz.values())+'\n', list(olumsuz)

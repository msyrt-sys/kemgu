"""Karma üreticinin ihlal kataloğu (uretken.py --karma --red): geçerli programın rastgele bir deyim yerine TEK bir ihlal.

Her ihlal o noktadaki kapsamı kullanır (yerel adlar, alan yolları, işlevler, metotlar, varyantlar); yanlış tipli değer her zaman
tipi kesin bir ifadedir (yalın literal değil), yani bağlamdan uyum sağlayamaz. Derleyici programı reddetmek ZORUNDADIR."""
import re

from uretken_karma import KES, SKALER, TAM, Bildirim, N, Olmaz, Tip, V, ik, opak, parcalari, ty

TAMLAR = list(TAM)
# Açık kusurların ihlalleri (test/uretken_acik, LOOP): kapıda üretilmez, `--acik` ile üretilir. Kusur kapanınca satırı SİL.
ACIK_IHLAL = ('yük eksik (parantezsiz)', 'metot alıcısı', 'desen yükü sayısı', 'alan yinelenen', 'yinelenen varyant', 'fazla özellik yöntemi',
              'opak T +', 'kendin atama', 'generic göz', 'lineer aritmetik', 'kanal yönü', 'gizli küresel', 'boş işlevde metot', 'lineer sonsuz döngüde')


def baska(u, t):
    """`t`den farklı, ona yakın bir tip."""
    r = u.r
    a = [r.choice(SKALER), r.choice(TAMLAR), ('Dizi', t), ('seçimlik', t), r.choice(SKALER)]
    if t in TAM:
        bit, isaret = TAM[t]
        a += [x for x, (b, i) in TAM.items() if b == bit or i == isaret]*2
    if t in KES:
        a += [x for x in KES if x != t]*3
    if not isinstance(t, str) and t[0] in ('Dizi', 'seçimlik'):
        a += [t[1], ('seçimlik' if t[0] == 'Dizi' else 'Dizi', t[1]), (t[0], baska(u, t[1]))]
    if t[0] == 'sonuç':
        a += [t[1], ('sonuç', t[2], t[1]), ('sonuç', t[1], baska(u, t[2]))]
    if t[0] == 'B':
        a += [('B', x, tuple('tam32' for _ in x.tps)) for x in u.bil if isinstance(x, Tip) and hasattr(x, 'hazir') and u.gorur(x.dosya) and x is not t[1]]
        if t[2]:
            a += [('B', t[1], (baska(u, t[2][0]), *t[2][1:]))]*3
    if t[0] == 'İ':
        a += [('İ', (*t[1], 'tam8'), t[2]), ('İ', t[1], baska(u, t[2])), t[2] if t[2] != 'boş' else 'tam8']*2
    a = [x for x in a if x != t]
    return r.choice(a)


def yanlis(u, t):
    """Tipi kesin ve `t` olmayan ifade."""
    for _ in range(6):
        x = baska(u, t)
        if opak(x) and x[0] != 'T':
            continue
        if x[0] == 'İ':
            n = u.degisken_oku(x)
            if n is None:
                continue
            return n
        return u.ifade(x, 1, False)
    raise Olmaz


def kesin(u, t, d=1):
    return u.ifade(t, d, False)


def korumali(u, kor, p, k):
    """Deyimi yolun dizi koruması içine al."""
    if not kor:
        return p, k
    n = u.koru(kor, [N(None, p, k, None)])[0]
    return n.p, n.k


def b_bagla(u):
    t = u.tip()
    return f'bildirim {t if isinstance(t, str) else t[0]}', [f'değişken zz: {ty(t)} = ', 0, ';'], [yanlis(u, t)]


def b_ata(u):
    h, kor = u.yol(True)
    if generic_goz(u, h) or 'kendin atama' in u.kacin and h.v is not None and h.t not in SKALER:
        raise Olmaz
    return 'atama '+h.tur, *korumali(u, kor, [0, ' = ', 1, ';'], [h, yanlis(u, h.t)])


def generic_goz(u, h):
    """`generic göz`: elemanı kullanıcı tipi ya da `T` olan dizinin gözüne yanlış tipte yazma sorulmuyor."""
    x = h
    while x.v is None and x.k:
        x = x.k[0]
    return 'generic göz' in u.kacin and (opak(h.t) or bool(u.bag.tps) or x.v is not None and (x.v.zayif or x.v.t is not None and any(y[0] == 'B' and y[2] for y in parcalari(x.v.t))))


def b_ekle(u):
    h, kor = u.yol(lambda t: t[0] == 'Dizi')
    if generic_goz(u, h):
        raise Olmaz
    if u.sans(.5):
        return 'dizi_ekle ögesi', *korumali(u, kor, ['dizi_ekle(', 0, ', ', 1, ');'], [h, yanlis(u, h.t[1])])
    return 'dizi_yaz ögesi', *korumali(u, kor, ['dizi_yaz(', 0, ', 0, ', 1, ');'], [h, yanlis(u, h.t[1])])


def b_indeks(u):
    t = ('Dizi', u.tip(1, False))
    d = u.degisken_oku(t) or kesin(u, t)
    k = u.r.randrange(3)
    if k == 0:
        return 'indeks tipi', ['değişken zz = dizi_al(', 0, ', ', 1, ');'], [d, kesin(u, u.r.choice(['metin', 'mantıksal', 'kesirli64']))]
    if k == 1:
        return 'dizi olmayan indeksleme', ['değişken zz = ', 0, '[0];'], [kesin(u, u.r.choice([*TAM, *KES, 'mantıksal']))]
    return 'dizi olmayan dolaşma', ['için zz: ', 0, ' { }'], [kesin(u, u.r.choice([*TAM, *KES, 'mantıksal']))]


def cagrilar(u):
    a = [b for b in u.bil if b.tur == 'işlev' and b.govde is not None and u.gorur(b.dosya) and not any(s for _, s in b.tps)]
    u.r.shuffle(a)
    return a


def b_cagri(u):
    for b in cagrilar(u):
        m = {a: u.targ(1) for a, _ in b.tps}
        bas = b.im+('::<'+', '.join(ty(m[a]) for a, _ in b.tps)+'>' if b.tps else '')+'('
        try:
            k, p = u.argumanlar(b.par, m, 2, True)
        except Olmaz:
            continue
        s = u.r.randrange(4)
        i = u.r.randrange(len(k)) if k else 0
        if s < 2 and k:
            k[i] = yanlis(u, ik(b.par[i].t, m))
            return 'argüman tipi'+(' (başvuru)' if b.par[i].ref else ''), [bas, *p, ');'], k
        if s == 2 and k:
            del k[i]
            return 'argüman eksik', [bas, *u.arali(len(k)), ');'], k
        if s == 3:
            k.append(kesin(u, u.skaler()))
            return 'argüman fazla', [bas, *u.arali(len(k)), ');'], k
    raise Olmaz


def b_generic(u):
    r = u.r
    k = r.randrange(5)
    a, b = r.sample(['tam32', 'metin', 'mantıksal', 'kesirli64', 'dtam8', 'tam64'], 2)
    if k == 0:
        return 'generic çelişen T', [f'{u.secen.im}(doğru, ', 0, ', ', 1, ');'], [kesin(u, a), kesin(u, b)]
    if k == 1:
        return 'turbofish uyuşmaz', [f'{u.kimlik.im}::<{a}>(', 0, ');'], [kesin(u, b)]
    if k == 2:
        return 'turbofish sayısı', [f'{u.kimlik.im}::<{a}, {b}>(', 0, ');'], [kesin(u, a)]
    x = [y for y in u.bil if isinstance(y, Tip) and hasattr(y, 'hazir') and u.gorur(y.dosya)]
    if not x:
        raise Olmaz
    y = r.choice(x)
    if k == 3:
        return 'tip argümanı sayısı', [f'değişken zz: Dizi<{y.im}<{", ".join(["tam8"]*(len(y.tps)+1))}>> = [];'], []
    if not y.tps:
        raise Olmaz
    return 'tip argümanı eksik', [f'değişken zz: Dizi<{y.im}{"<"+", ".join(["tam8"]*(len(y.tps)-1))+">" if len(y.tps) > 1 else ""}> = [];'], []


def b_opak(u):
    """Kısıtsız tip parametresiyle işlem."""
    a = [v for v in u.gorunen(lambda v: v.t[0] == 'T' and not v.ref) if not u.bag.tps.get(v.t[1])]
    if not a:
        raise Olmaz
    v = u.r.choice(a)
    k = u.r.randrange('opak T +' in u.kacin, 5)
    return [('opak T +', [f'değişken zz = {v.ad} + {v.ad};'], []), ('opak T alanı', [f'değişken zz = {v.ad}.x;'], []),
            ('opak T metodu', [f'{v.ad}.yokmetot();'], []), ('opak T → tam32', [f'değişken zz: tam32 = {v.ad};'], []),
            ('opak T olarak', [f'değişken zz = {v.ad} olarak tam32;'], [])][k]


def b_metot(u):
    a = [b for b in u.bil if b.tur == 'metot' and b.govde is not None and u.gorur(b.uyg.dosya)]
    u.r.shuffle(a)
    for b in a:
        m = {x: u.targ(2) for x, _ in b.sahip[1].tps}
        s = ik(b.sahip, m)
        k = u.r.randrange(3)
        try:
            y = u.gorunen(lambda x: x.t == s and not x.kilit and x.ref != 'r')
            al = u.yol_kok(u.r.choice(y)) if y else u.tipli(u.lit(s, 1))
            if not y and (b.par[0].ref == 'm' or 'metot alıcısı' in u.kacin):
                continue
            c, p = u.argumanlar(b.par[1:], m, 2, False, 1)
        except Olmaz:
            continue
        if k == 0 and c:
            i = u.r.randrange(len(c))
            c[i] = yanlis(u, ik(b.par[i+1].t, m))
            return 'metot argüman tipi', [0, f'.{b.ad}(', *p, ');'], [al, *c]
        if k == 1:
            if c and u.sans(.5):
                c.pop()
            else:
                c.append(kesin(u, u.skaler()))
            return 'metot argüman sayısı', [0, f'.{b.ad}(', *u.arali(len(c), 1), ');'], [al, *c]
        if k == 2 and b.ret != 'boş':
            t = baska(u, ik(b.ret, m))
            if not opak(t):
                return 'metot dönüşü', [f'değişken zz: {ty(t)} = ', 0, f'.{b.ad}(', *p, ');'], [al, *c]
    raise Olmaz


def b_ver(u):
    if u.versiz:
        raise Olmaz
    if u.bag.ret == 'boş':
        if 'boş işlevde metot' in u.kacin:
            return 'boş işlevde değer', ['eğer ', 0, ' { ver 1; }'], [kesin(u, 'mantıksal')]
        return 'boş işlevde değer', ['eğer ', 0, ' { ver ', 1, '; }'], [kesin(u, 'mantıksal'), kesin(u, u.skaler())]
    if u.sans(.15):
        return 'değersiz ver', ['eğer ', 0, ' { ver; }'], [kesin(u, 'mantıksal')]
    return 'ver tipi'+(' (kapanış)' if u.bag.lam else ''), ['eğer ', 0, ' { ver ', 1, '; }'], [kesin(u, 'mantıksal'), yanlis(u, u.bag.ret)]


def kullanici(u, tur):
    a = [b for b in u.bil if isinstance(b, Tip) and b.tur == tur and hasattr(b, 'hazir') and u.gorur(b.dosya)]
    if not a:
        raise Olmaz
    b = u.r.choice(a)
    m = {x: u.targ(2) for x, _ in b.tps}
    return b, m, ('B', b, tuple(m[x] for x, _ in b.tps))


def b_yapi(u):
    b, m, t = kullanici(u, 'yapı')
    ad = [a for a, _ in b.alan]
    k = [kesin(u, ik(x, m)) for _, x in b.alan]
    i, s = u.r.randrange(len(ad)), u.r.randrange(3 if 'alan yinelenen' in u.kacin else 4)
    if s == 0:
        k[i] = yanlis(u, ik(b.alan[i][1], m))
        e = 'alan tipi'
    elif s == 1:
        del ad[i], k[i]
        e = 'alan eksik'
    elif s == 2:
        ad.append('yokalan')
        k.append(kesin(u, 'tam32'))
        e = 'alan fazla'
    else:
        ad.append(ad[i])
        k.append(kesin(u, ik(b.alan[i][1], m)))
        e = 'alan yinelenen'
    p = [f'değişken zz: {ty(t)} = {b.im} {{ ']
    for j, a in enumerate(ad):
        p += [f'{", " if j else ""}{a}: ', j]
    return e, [*p, ' };'], k


def b_varyant(u):
    b, m, t = kullanici(u, 'çeşit')
    a, yuk = u.r.choice(b.var)
    k = [kesin(u, ik(x, m)) for x in yuk]
    s = u.r.randrange(4)
    if s == 0 and k:
        i = u.r.randrange(len(k))
        k[i] = yanlis(u, ik(yuk[i], m))
        e = 'yük tipi'
    elif s == 1 and len(k) > ('yük eksik (parantezsiz)' in u.kacin):
        k.pop()
        e = 'yük eksik'
    elif s == 2:
        k.append(kesin(u, 'tam32'))
        e = 'yük fazla'
    else:
        a, k, e = 'Olmayan', [], 'varyant yok'
    return e, [f'değişken zz: {ty(t)} = {b.im}::{a}', *(['(', *u.arali(len(k)), ')'] if k else []), ';'], k


def b_kosul(u):
    k = u.r.randrange(3)
    x = kesin(u, u.r.choice([*TAM, *KES, 'metin']))
    if k == 0:
        return 'eğer koşulu', ['eğer ', 0, ' { }'], [x]
    if k == 1:
        return 'iken koşulu', ['iken ', 0, ' { }'], [x]
    return 've işleneni', ['değişken zz = ', 0, ' ve ', 1, ';'], [kesin(u, 'mantıksal'), x]


def b_islec(u):
    r = u.r
    k = r.randrange(7)
    a, b = r.sample(TAMLAR, 2)
    if k < 2:
        return f'karışık genişlik {a}/{b}', ['değişken zz = ', 0, f' {r.choice("+-*/%&|^")} ', 1, ';'], [kesin(u, a), kesin(u, b)]
    if k == 2:
        return f'karışık karşılaştırma {a}/{b}', ['değişken zz = ', 0, f' {r.choice(["<", "==", "!=", ">="])} ', 1, ';'], [kesin(u, a), kesin(u, b)]
    if k == 3:
        x = r.choice(['metin', 'mantıksal'])
        return f'{x} aritmetiği', ['değişken zz = ', 0, f' {r.choice("-*/%&|^")} ', 1, ';'], [kesin(u, x), kesin(u, x)]
    if k == 4:
        x = r.choice(KES)
        return 'kesirli bit işlemi', ['değişken zz = ', 0, f' {r.choice(["&", "|", "^", "<<", ">>"])} ', 1, ';'], [kesin(u, x), kesin(u, x)]
    if k == 5:
        op, x = r.choice([('değil ', a), ('-', 'metin'), ('-', 'mantıksal'), ('~', 'kesirli64'), ('değil ', 'metin'), ('*', a), ('~', 'mantıksal')])
        return f'tekli {op.strip()} {x}', [f'değişken zz = {op}', 0, ';'], [kesin(u, x)]
    x = r.choice([('metin', 'tam32'), ('tam32', 'metin'), (('Dizi', 'tam8'), 'tam32'), ('mantıksal', 'metin'), ('metin', 'tam8')])
    return f'geçersiz olarak {ty(x[0])}→{x[1]}', ['değişken zz = ', 0, f' olarak {x[1]};'], [kesin(u, x[0])]


def b_ad(u):
    r = u.r
    k = r.randrange(9)
    if k == 0:
        return 'tanımsız ad', ['yazdir_tam64(yokad);'], []
    if k == 1:
        return 'tanımsız işlev', ['yokislev(', 0, ');'], [kesin(u, 'tam32')]
    if k == 2:
        return 'tanımsız tip', ['değişken zz: YokTip = ', 0, ';'], [kesin(u, 'tam32')]
    if k == 3:
        return 'blok dışı ad', ['{ değişken zz = ', 0, '; } değişken zy = zz;'], [kesin(u, u.skaler())]
    if k == 4:
        return 'döngü adı dışarıda', ['için zz: ', 0, ' { } değişken zy = zz;'], [kesin(u, ('Dizi', u.skaler()))]
    if k == 5:
        return 'desen adı dışarıda', ['eşleş ', 0, ' { değer(zz) => { } hiç => { değişken zy = zz; } }'], [kesin(u, ('seçimlik', u.skaler()))]
    if k == 6:
        t = u.skaler()
        return 'kapanış parametresi dışarıda', [f'değişken zf = |zz: {t}| zz; değişken zy = zz;'], []
    if k == 7:
        return 'kendinden önce ad', ['değişken zz: tam32 = zz;'], []
    return 'yinelenen ad', ['değişken zz = ', 0, '; değişken zz = ', 1, ';'], [kesin(u, 'tam32'), kesin(u, 'metin')]


def b_alan(u):
    a = u.gorunen(lambda v: v.t[0] == 'B' and v.t[1].tur == 'yapı')
    if not a or u.sans(.2):
        x = kesin(u, u.r.choice([*TAM, 'mantıksal', *KES]))
        return 'yapı olmayanın alanı', ['değişken zz = ', 0, '.x;'], [x]
    v = u.r.choice(a)
    k = u.r.randrange(3)
    if k == 0:
        return 'olmayan alan', [f'değişken zz = {v.ad}.yokalan;'], []
    if k == 1:
        return 'olmayan metot', [f'{v.ad}.yokmetot();'], []
    f, t = u.r.choice(v.t[1].alan)
    t = ik(t, {x: y for (x, _), y in zip(v.t[1].tps, v.t[2])})
    t2 = baska(u, t)
    if opak(t2):
        raise Olmaz
    return 'alan okuma tipi', [f'değişken zz: {ty(t2)} = {v.ad}.{f};'], []


LITERALLI = re.compile(r'(?<!\w)\d|"')


def b_esles(u):
    r = u.r
    t = u.eslesen_tip()
    n = u.kosulda(kesin(u, t, 2))
    s = r.randrange(5)
    if s < 3:
        kol = [d for d, _, _ in u.kollar(t, 2)]
        if t in TAM or t == 'metin':
            raise Olmaz      # tamsayı/metinde tümü yakalayan kol istenmez (DT-TIP-007 yalnız üç aile)
        else:
            a = [i for i, d in enumerate(kol) if not LITERALLI.search(d)]
            if not a or len(kol) < 2 or any(d == '_' or re.fullmatch(r'\w+', d) and d not in ('hiç', 'doğru', 'yanlış') for d in kol):
                raise Olmaz
            i = r.choice(a)
            e = 'kol eksik'+(' (iç)' if '(' in kol[i] and re.search(r'\(.*[(:]|hiç\)|doğru|yanlış', kol[i]) else '')
            del kol[i]
        return e, ['eşleş ', 0, ' { '+' '.join(d+' => { }' for d in kol)+' }'], [n]
    if s == 3:
        t2 = r.choice([('seçimlik', 'tam32'), ('sonuç', 'tam32', 'metin'), 'mantıksal'])
        if t2[0] == t[0] or t2 == t:
            raise Olmaz
        d = {'seçimlik': 'değer(zz) => { } hiç => { }', 'sonuç': 'tamam(zz) => { } hata(zy) => { }'}.get(t2[0], 'doğru => { } yanlış => { }')
        return 'desen tipi', ['eşleş ', 0, ' { '+d+' }'], [n]
    if 'desen yükü sayısı' in u.kacin:
        raise Olmaz
    if t[0] == 'seçimlik':
        return 'desen yükü sayısı', ['eşleş ', 0, ' { değer(zz, zy) => { } hiç => { } }'], [n]
    if t[0] == 'B' and t[1].tur == 'çeşit':
        a, y = r.choice(t[1].var)
        return 'desen yükü sayısı', ['eşleş ', 0, f' {{ {t[1].im}::{a}({", ".join(f"z{i}" for i in range(len(y)+1))}) => {{ }} _ => {{ }} }}'], [n]
    raise Olmaz


def b_degismez(u):
    a = [b for b in u.bil if b.tur == 'sabit' and u.gorur(b.dosya)]
    ref = u.gorunen(lambda v: v.ref == 'r' and v.t is not None and v.t[0] == 'B' and v.t[1].tur == 'yapı')
    if ref and (not a or u.sans(.7)):
        v = u.r.choice(ref)
        f, t = u.r.choice(v.t[1].alan)
        t = ik(t, {x: y for (x, _), y in zip(v.t[1].tps, v.t[2])})
        return '& üzerinden yazma', [f'{v.ad}.{f} = ', 0, ';'], [kesin(u, t)]
    if a:
        b = u.r.choice(a)
        return 'sabite atama', [f'{b.im} = ', 0, ';'], [kesin(u, b.v.t)]
    raise Olmaz


def b_degisken_ref(u):
    """`&T` parametresini `&değişken T` bekleyene geçir; çakışan değişken başvurular."""
    for b in cagrilar(u):
        if b.tps:
            continue
        m = [i for i, p in enumerate(b.par) if p.ref == 'm']
        if not m:
            continue
        i = u.r.choice(m)
        a = u.gorunen(lambda x: x.t == b.par[i].t and x.ref == 'r')
        try:
            k, p = u.argumanlar(b.par, {}, 1, True)
        except Olmaz:
            continue
        t = b.par[i].t
        if a:
            k[i] = N(t, [u.r.choice(a).ad], [], None)
            return '& → &değişken', [b.im+'(', *p, ');'], k
        if u.sans(.5):
            k[i] = kesin(u, t)
            return 'değer → &değişken', [b.im+'(', *p, ');'], k
        k[i] = N(t, ['&'+k[i].p[0].split(' ')[-1].lstrip('&')], [], None)
        return '&x → &değişken', [b.im+'(', *p, ');'], k
    raise Olmaz


def b_lineer(u):
    if u.kisitli:
        raise Olmaz
    t = u.r.choice(SKALER)
    bas = f'değişken zb: tekkez<{t}> = tekkez_olustur('
    n, c = kesin(u, t), kesin(u, 'mantıksal')
    e, s = u.r.choice([x for x in [
        ('lineer sızıntı', ''),
        ('lineer çift tüketim', 'değişken zv = kullan(zb); değişken zw = kullan(zb);'),
        ('lineer imha sonrası', 'imha(zb); değişken zv = kullan(zb);'),
        ('lineer tek dalda', 'eğer @ { imha(zb); }'),
        ('lineer döngüde', 'iken @ { imha(zb); }'),
        ('lineer kopya', 'değişken zc = zb; imha(zb); imha(zc);'),
        ('lineer kapanışta', 'değişken zf = || kullan(zb);'),
        ('lineer eşleş kolunda', 'eşleş değer(1) { değer(_) => { imha(zb); } hiç => { } }'),
        ('lineer koşullu + sonra', 'eğer @ { imha(zb); } imha(zb);'),
        ('lineer aritmetik', 'değişken zc = zb == zb; imha(zb);'),
        ('lineer sonsuz döngüde', 'imha(zb); iken doğru { değişken zc: tekkez<tam8> = tekkez_olustur(1); }'),
    ] if x[0] not in u.kacin])
    a, *z = s.split('@')
    return e, [bas, 0, '); '+a, *([1, z[0]] if z else [])], [n, c]


def b_gizli(u):
    if u.kisitli:
        raise Olmaz
    t = u.r.choice(['tam32', 'dtam8', 'dtam32', 'dtam64'])
    bas = f'değişken zs: sabitsüre<{t}> = sabitsüre_olustur('
    e, s = u.r.choice([
        ('gizli dallanma', 'eğer zs > 3 { }'), ('gizli döngü', 'iken zs > 3 { }'), ('gizli bölme', f'değişken zv = zs / zs;'),
        ('gizli açık atama', f'değişken zv: {t} = zs;'), ('gizli yazdırma', 'yazdir_tam64(zs olarak tam64);'),
        ('gizli indeks', 'değişken za = [1, 2, 3]; değişken zv = za[zs];'), ('gizli eşleş', 'eşleş zs { 1 => { } _ => { } }'),
        ('gizli argüman', f'değişken zv: {t} = {u.kimlik.im}::<{t}>(zs);'), ('gizli kaydırma', 'değişken zv = 1 << zs;')])
    return e, [bas, 0, '); '+s], [kesin(u, t)]


def b_gorev(u):
    if u.kisitli or u.bag.lam or u.gorevde or u.bag.tps:
        raise Olmaz
    bas, son = 'değişken za: Dizi<tam32> = [1, 2]; ', ' hata(_) => { } }'
    e, s = u.r.choice([
        ('görev sürerken dizi yazma', 'eşleş görev_başlat(|| dizi_boyut(za)) { tamam(zg) => { dizi_ekle(za, 3); değişken zv = görev_birleştir(zg); }'),
        ('görev sürerken dizi atama', 'eşleş görev_başlat(|| dizi_boyut(za)) { tamam(zg) => { za[0] = 3; değişken zv = görev_birleştir(zg); }'),
        ('görev birleştirilmedi', 'eşleş görev_başlat(|| 1 + 1) { tamam(zg) => { }'),
        ('görev iki kez', 'eşleş görev_başlat(|| 1 + 1) { tamam(zg) => { değişken zv = görev_birleştir(zg); değişken zw = görev_birleştir(zg); }'),
        ('görev diziyi yazıyor', 'eşleş görev_başlat(|| { dizi_ekle(za, 1); ver 1; }) { tamam(zg) => { yazdir_tam(dizi_boyut(za)); değişken zv = görev_birleştir(zg); }'),
        ('görev sonucu tipi', 'eşleş görev_başlat(|| 1 + 1) { tamam(zg) => { değişken zv: metin = görev_birleştir(zg); }'),
    ])
    return e, ['{ '+bas+s+son+' }'], []


def b_kanal(u):
    if u.kisitli or u.gorevde or u.bag.lam:
        raise Olmaz
    t = u.r.choice(['tam32', 'metin', 'dtam8'])
    k = u.r.randrange(2 if 'kanal yönü' in u.kacin else 3)
    if k == 0:
        return 'kanal öge tipi', [f'{{ değişken zk: kanal<{t}> = kanal_oluştur(2); kanal_gönder(zk, ', 0, '); }'], [yanlis(u, t)]
    if k == 1:
        return 'kanal alma tipi', [f'{{ değişken zk: kanal<{t}> = kanal_oluştur(2); değişken zv: mantıksal = kanal_al(zk); }}'], []
    return 'kanal yönü', [f'{{ değişken zk: kanal<{t}> = kanal_oluştur(2); değişken zv = kanal_al(gönderen(zk)); }}'], []


def b_kuresel(u):
    a = [b for b in u.bil if b.tur == 'küresel']
    if not a:
        raise Olmaz
    b = u.r.choice(a)
    if b.dosya != u.dosya:
        if not u.gorur(b.dosya) or 'gizli küresel' in u.kacin:
            raise Olmaz
        return 'başka modülün gizli küreseli', [f'güvensiz {{ değişken zz = {b.im}; }}'], []
    if u.sans(.5):
        return 'güvensizsiz küresel yazma', [f'{b.im} = ', 0, ';'], [kesin(u, b.t)]
    return 'güvensizsiz küresel okuma', [f'değişken zz = {b.im};'], []


def b_kapanis(u):
    r = u.r
    k = r.randrange(6)
    a, b = r.sample(['tam32', 'metin', 'mantıksal', 'dtam8', 'kesirli64', 'tam64'], 2)
    if k == 0:
        return 'kapanış dönüş tipi', [f'değişken zf: işlev() -> {a} = || ', 0, ';'], [kesin(u, b)]
    if k == 1:
        return 'kapanış parametre tipi', [f'değişken zf: işlev({a}) -> tam32 = |zx: {b}| 1;'], []
    if k == 2:
        return 'kapanış parametre sayısı', [f'değişken zf: işlev({a}) -> tam32 = |zx: {a}, zy: {b}| 1;'], []
    if k == 3:
        return 'kapanış çağrı tipi', [f'değişken zf = |zx: {a}| zx; değişken zv = zf(', 0, ');'], [kesin(u, b)]
    if k == 4:
        return 'kapanış çağrı sayısı', [f'değişken zf = |zx: {a}| zx; değişken zv = zf(', 0, ', ', 1, ');'], [kesin(u, a), kesin(u, b)]
    return 'işlev olmayanı çağırma', ['değişken zi = ', 0, '; zi();'], [kesin(u, a)]


def b_bildirim(u):
    """Dosya düzeyinde bozuk bir bildirim (deyim yeri boş blok kalır)."""
    r = u.r
    b = Bildirim(u, 'işlev_ham', f'Bz{len(u.bil)}')
    i = b.im
    n = [
        ('dönüş yolu eksik', f'işlev {i}(x: tam32) -> tam32 {{ eğer x > 1 {{ ver 1; }} }}'),
        ('dönüş yolu eksik (eşleş)', f'işlev {i}(x: seçimlik<tam32>) -> tam32 {{ eşleş x {{ değer(y) => {{ ver y; }} hiç => {{ }} }} }}'),
        ('dönüş yolu eksik (iken)', f'işlev {i}(x: tam32) -> tam32 {{ iken x > 1 {{ ver 1; }} }}'),
        ('yinelenen alan', f'yapı {i} {{ a: tam8; a: tam16; }}'),
        ('yinelenen varyant', f'çeşit {i} {{ A, B(tam8), A }}'),
        ('sonsuz tip', f'yapı {i} {{ a: seçimlik<{i}>; }}'),
        ('sonsuz tip (doğrudan)', f'yapı {i} {{ a: tam8; b: {i}; }}'),
        ('sonsuz çeşit', f'çeşit {i} {{ A, B({i}) }}'),
        ('yinelenen parametre', f'işlev {i}(x: tam32, x: metin) {{ }}'),
        ('eksik özellik yöntemi', f'özellik {i} {{ işlev a(kendin) -> tam8; işlev b(kendin); }}\nyapı {i}Y {{ v: tam8; }}\nuygula {i} için {i}Y {{ işlev a(kendin) -> tam8 {{ ver 1; }} }}'),
        ('özellik imzası uyuşmaz', f'özellik {i} {{ işlev a(kendin) -> tam8; }}\nyapı {i}Y {{ v: tam8; }}\nuygula {i} için {i}Y {{ işlev a(kendin) -> tam16 {{ ver 1; }} }}'),
        ('özellik parametresi uyuşmaz', f'özellik {i} {{ işlev a(kendin, x: tam8); }}\nyapı {i}Y {{ v: tam8; }}\nuygula {i} için {i}Y {{ işlev a(kendin, x: metin) {{ }} }}'),
        ('fazla özellik yöntemi', f'özellik {i} {{ işlev a(kendin); }}\nyapı {i}Y {{ v: tam8; }}\nuygula {i} için {i}Y {{ işlev a(kendin) {{ }} işlev c(kendin) {{ }} }}'),
        ('kısıt sağlanmaz', f'özellik {i} {{ işlev a(kendin); }}\nyapı {i}Y {{ v: tam8; }}\nişlev {i}f<T: {i}>(x: T) {{ x.a(); }}\nişlev {i}g(y: {i}Y) {{ {i}f(y); }}'),
        ('kısıtsız çağrı', f'özellik {i} {{ işlev a(kendin); }}\nişlev {i}f<T: {i}>(x: T) {{ x.a(); }}\nişlev {i}g<U>(y: U) {{ {i}f(y); }}'),
        ('sabit başlangıç tipi', f'sabit {i}: tam32 = "a";'),
        ('sabit taşma', f'sabit {i}: tam8 = 200;'),
        ('literal taşma', f'işlev {i}() {{ değişken x: dtam8 = 256; }}'),
        ('generic yapıda tanımsız T', f'yapı {i}<T> {{ a: T; b: U; }}'),
        ('T dönüşü somut', f'işlev {i}<T>(x: T) -> T {{ ver 1; }}'),
        ('T dönüşü öbür T', f'işlev {i}<T, U>(x: T, y: U) -> T {{ ver y; }}'),
        ('metot dönüş yolu eksik', f'yapı {i} {{ v: tam8; }}\nuygula {i} {{ işlev a(kendin) -> tam8 {{ eğer kendin.v > 1 {{ ver 1; }} }} }}'),
        ('yerelin başvurusu dönüyor', f'işlev {i}() -> &tam32 {{ değişken x: tam32 = 1; ver &x; }}'),
        ('yerel yakalayan kapanış dönüyor', f'işlev {i}(d: Dizi<tam32>) -> işlev() -> tam32 {{ değişken y: Dizi<tam32> = [1]; ver || dizi_boyut(y); }}'),
        ('başvuru yakalayan kapanış', f'işlev {i}(x: &değişken Dizi<tam32>) -> işlev() -> tam32 {{ ver || dizi_boyut(x); }}'),
    ]
    e, s = r.choice([x for x in n if x[0] not in u.kacin])
    b.metin = N(None, [s], [], None)
    return 'bildirim: '+e, ['{ /* '+s.split('\n')[-1].replace('*/', '')+' */ }'], []


KATALOG = [(b_bagla, 4), (b_ata, 4), (b_ekle, 3), (b_indeks, 2), (b_cagri, 5), (b_generic, 2), (b_opak, 3), (b_metot, 5), (b_ver, 5), (b_yapi, 4),
           (b_varyant, 4), (b_kosul, 1), (b_islec, 4), (b_ad, 3), (b_alan, 3), (b_esles, 6), (b_degismez, 3), (b_degisken_ref, 3), (b_lineer, 3),
           (b_gizli, 2), (b_gorev, 2), (b_kanal, 1), (b_kuresel, 3), (b_kapanis, 3), (b_bildirim, 3)]


def ihlal(u):
    for _ in range(12):
        f = u.r.choices([x for x, _ in KATALOG], [w for _, w in KATALOG])[0]
        try:
            return f(u)
        except Olmaz:
            continue
    raise Olmaz

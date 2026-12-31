"""Her küçük programda doğru değerin çıkışı 42. Genişlik için 2**33 + 7 kullanılır."""

G = 'yapı G<T> { v: T; }'
GS = 'yapı G<T> { v: T; s: tam32; }'
KIM = 'işlev kim<T>(x: T) -> T { ver x; }'
CAG = 'işlev cag<T>(f: işlev() -> T, y: T) -> T { ver f(); }'
D = 'değişken d64: Dizi<tam64> = [0];'
KU = 'yapı Ku<T> { v: T; }'
SON = 'sonuç<Dizi<tam64>, Ku<tam32>>'
LI = 'yapı Li<T> { d: Dizi<Dizi<T>>; a: T; }'
CV = G + """
özellik Cv<T> { işlev c(&kendin) -> T; }
uygula Cv<tam64> için G<tam64> { işlev c(&kendin) -> tam64 { ver kendin.v; } }
yapı R { x: &G<tam64>; }
"""
AL = 'işlev g(p: &G<tam64>) -> tam64 { ver p.v; }'
CK = 'çeşit Ck<T> { V(Dizi<T>), B } işlev iki<T>(a: Ck<T>, b: Ck<T>) -> Ck<T> { ver a; }'
C64 = 'değişken c64: Ck<tam64> = Ck::B;'
CIFT = 'yapı Cift<A,B> { a: A; b: B; } işlev p1<A,B>(x: Cift<A,B>, y: B) -> A { ver x.a; }'
BLOK = 'değişken b: tam64 = 8589934599; değişken f = || { eğer yanlış { ver '
Y = 'yapı Y { b: tam32; }'
# Parametrenin tüketimi, desenin yerel adıyla karıştırılmamalı.
YE = 'işlev ye<T>(b: tekkez<T>) -> T { ver kullan(b); }'


def dene(ust, govde, kosul='doğru'):
    return f'{ust}\nişlev main() -> tam32 {{\n    {govde}\n    eğer {kosul} {{ ver 42; }} ver 1;\n}}\n'


ORNEK = {
    '398': dene(G + ' işlev krg<T>(x: &G<T>) -> &G<T> { ver x; }',
                'değişken r: &G<Dizi<tam64>> = krg(&G { v: [-42, 8589934599] });', 'r.v[0] == -42 ve r.v[1] == 8589934599'),
    '398c': dene(CV, 'değişken a = R { x: &G { v: 42 } }.x.c();', 'a == 42'),
    '400': dene(KIM, 'değişken m: tam64 = (|| { ver kim((|| { ver kim(bir()); })()); })();', 'm == 1'),
    '411': dene(G, 'değişken m = (|p: &G<tam64>| p.v)(&G { v: -42 });', 'm == -42'),
    '411f': dene(G + AL, 'değişken fs = [g]; değişken m = fs[0](&G { v: -42 });', 'm == -42'),
    '411k': dene(G + AL + 'yapı K { f: işlev(&G<tam64>) -> tam64; }', 'değişken k = K { f: g }; değişken m = k.f(&G { v: -42 });', 'm == -42'),
    '411h': dene(G + AL, 'değişken h = g; değişken m = h(&G { v: -42 });', 'm == -42'),
    '412': dene(GS, 'değişken m: G<tam64> = (|| G { v: bir(), s: 9 })();', 'm.v == 1 ve m.s == 9'),
    '412d': dene('', 'değişken d: Dizi<tam64> = (|| [bir()])();', 'd[0] == 1'),
    '412s': dene('', 'değişken d: seçimlik<tam64> = (|| değer(bir()))(); eşleş d { değer(x) => { ver (x olarak tam32) + 41; } hiç => { ver 1; } }', 'yanlış'),
    '412r': dene(GS + KIM, 'değişken d: Dizi<&G<tam64>> = [(|| kim(&G { v: bir(), s: 9 }))()];', 'd[0].v == 1 ve d[0].s == 9'),
    '415': dene(Y + YE + 'genel sabit F: işlev() -> tam64 = || { eşleş (Y { b: 42 }) { Y { b } => { ver b olarak tam64; } } };', '', 'F() == 42'),
    '417': dene(LI + 'işlev kc<T>(f: işlev() -> T) -> T { ver f(); }', 'değişken e: Li<tam64> = kc(|| Li { d: [[]], a: 8589934599 });', 'e.a == 8589934599 ve dizi_boyut(e.d[0]) == 0'),
    '418': dene(KU + f' işlev al(x: {SON}) -> tam64 {{ eşleş x {{ tamam(d) => {{ ver d[1]; }} hata(_) => {{ ver 0; }} }} }}', 'değişken a = al(tamam([1, 8589934599]));', 'a == 8589934599'),
    '419': dene(CK, C64 + ' değişken x = iki(Ck::V([1, 8589934599]), c64); eşleş x { Ck::V(d) => { eğer d[1] == 8589934599 { ver 42; } } Ck::B => {} }', 'yanlış'),
    '419b': dene(CK, C64 + ' değişken x = iki(Ck::V([]), c64); eşleş x { Ck::V(d) => { ver 42 + dizi_boyut(d); } Ck::B => {} }', 'yanlış'),
    '419k': dene('yapı K2<T> { a: T; b: T; }', 'değişken od64: seçimlik<Dizi<tam64>> = hiç; değişken x = K2 { a: değer([1, 8589934599]), b: od64 }; eşleş x.a { değer(d) => { eğer d[1] == 8589934599 { ver 42; } } hiç => {} }', 'yanlış'),
    '420': dene('', 'değişken r: &Dizi<tam64> = &[1, 8589934599];', '(*r)[1] == 8589934599'),
    '420a': dene('yapı A { r: &Dizi<tam64>; }', 'değişken a = A { r: &[1, 8589934599] };', '(*a.r)[1] == 8589934599'),
    '420i': dene('işlev iki<T>(a: Dizi<T>, b: Dizi<T>) -> T { ver b[0]; }', 'değişken a = iki([1], [2147483648]);', 'a == 2147483648'),
    '421': dene(CAG, D + ' değişken x = cag(|| [1, 8589934599], d64);', 'x[1] == 8589934599'),
    '421b': dene(CAG, D + ' değişken x = cag(|| [], d64);', 'dizi_boyut(x) == 0'),
    '422': dene(CIFT, 'değişken os: seçimlik<metin> = hiç; değişken x = p1(Cift { a: 1, b: hiç }, os);', 'x == 1'),
    '422b': dene(CIFT, D + ' değişken x = p1(Cift { a: 1, b: [] }, d64);', 'x == 1'),
    '423': dene('', 'değişken x = [tamam(1), hata("e"), hata("f")]; eşleş x[2] { tamam(_) => {} hata(s) => { eğer metin_esit(s, "f") { ver 42; } } }', 'yanlış'),
    '423b': dene('', 'değişken x = [[], [1], [2]];', 'dizi_boyut(x[0]) == 0 ve x[2][0] == 2'),
    '427': dene('çeşit C<T> { A(T), B }', 'eşleş C::B { C::A(v) => {} C::B => {} }'),
    '427p': dene('', 'değişken x = eşleş 1 { _ => { ver 42; } };'),
    '520': dene('', 'değişken x = *(&bir());', 'x == 1'),
    '523': dene('', BLOK + 'tamam(42); } ver hata(99); }; eşleş f() { tamam(_) => {} hata(x) => { eğer x == 99 { ver 42; } } }', 'yanlış'),
    '523b': dene('', BLOK + '[]; } ver [b]; };', 'f()[0] == 8589934599'),
    '523c': dene('', BLOK + '1; } ver b; };', 'f() == 8589934599'),
    '524': dene('', 'değişken f: işlev() -> tam32 = || { iken doğru {} } ;'),
    # İçteki değer ilk kolda yalnız bir kez tüketilir.
    '524l': dene('işlev al(x: seçimlik<sonuç<tekkez<tam32>, tam32>>) -> tam32 { eşleş x { değer(tamam(t)) => { ver kullan(t); } _ => { ver 0; } } }', '', 'al(değer(tamam(tekkez_olustur(42)))) == 42'),
}

KC = 'işlev kc<T>(f: işlev() -> T) -> T { ver f(); }'
ORNEK['417d'] = dene('yapı Li<T> { d: T; a: tam64; }' + KC,
                     'değişken e: Li<Dizi<Dizi<tam64>>> = kc(|| Li { d: [[]], a: 8589934599 });',
                     'e.a == 8589934599 ve dizi_boyut(e.d[0]) == 0')
ORNEK['417a'] = dene('yapı Li<T,U> { d: T; a: U; }' + KC,
                     'değişken e: Li<Dizi<Dizi<tam64>>, tam64> = kc(|| Li { d: [[]], a: 1 });',
                     'e.a == 1 ve dizi_boyut(e.d[0]) == 0')
ORNEK['424'] = dene('işlev sec<A>(f: işlev() -> Dizi<dtam8>, a: A) -> A { ver a; } '
                    'işlev al(d: Dizi<dtam8>) -> işlev() -> tam64 { ver sec(|| d, || (42 olarak tam64)); }',
                    'değişken d: Dizi<dtam8> = [];', 'al(d)() == 42')
ORNEK['427a'] = dene('çeşit C<T> { A(T), B }', 'eşleş C::B { C::A(42) => {} C::B => {} }')
ORNEK['427v'] = dene('çeşit C<T> { A(T), B }', 'değişken x: C<tam32> = C::B; eşleş x { C::A(42) => {} _ => {} }')

for ad, govde in {
    '418v': 'ver tamam([1, 8589934599]);',
    '418a': f'değişken x: {SON} = hata(Ku {{ v: 1 }}); x = tamam([1, 8589934599]); ver x;',
    '418k': f'değişken f: işlev() -> {SON} = || tamam([1, 8589934599]); ver f();',
    '418d': f'değişken d: Dizi<{SON}> = [tamam([1, 8589934599])]; ver d[0];',
    '418y': 'değişken y = S { x: tamam([1, 8589934599]) }; ver y.x;',
}.items():
    ORNEK[ad] = dene(KU + f'yapı S {{ x: {SON}; }} işlev al() -> {SON} {{ {govde} }}',
                      'eşleş al() { tamam(d) => { eğer d[1] == 8589934599 { ver 42; } } hata(_) => {} }', 'yanlış')
ORNEK['427t'] = dene('çeşit C<T> { A(T), B }', 'eşleş C::B { C::A("a") => {} _ => {} }')
ORNEK['420t'] = ORNEK['420i'].replace('iki([', 'iki::<tam64>([')
for ad, tip in [('523', 'sonuç<tam32, tam32>'), ('523b', 'Dizi<tam64>'), ('523c', 'tam64')]:
    ORNEK[ad + 't'] = ORNEK[ad].replace('f = ||', f'f: işlev() -> {tip} = ||')

# Her olumsuz örnekte yalnız tek bir geçerlilik koşulu değişir.
RED = {
    '398': ORNEK['398'].replace('-42,', '"x",'),
    '411': ORNEK['411'].replace('v: -42', 'v: "x"'),
    '411f': ORNEK['411f'].replace('v: -42', 'v: "x"'),
    '411k': ORNEK['411k'].replace('v: -42', 'v: "x"'),
    '412': ORNEK['412'].replace('s: 9', 's: "x"'),
    '412d': ORNEK['412d'].replace('[bir()]', '["a"]'),
    '412s': ORNEK['412s'].replace('değer(bir())', 'değer("a")'),
    # Gerçek doğrusal kaynaktan dönüşüm her durumda yasak kalır.
    '415': dene('', 'değişken b: tekkez<tam32> = tekkez_olustur(42); değişken y = b olarak tam64; imha(b);'),
    '417d': ORNEK['417d'].replace('[[]]', '[["x"]]'),
    '418': ORNEK['418'].replace('[1,', '["a",'),
    '419': ORNEK['419'].replace('V([1,', 'V(["a",'),
    '419b': ORNEK['419b'].replace('V([])', 'V(["a"])'),
    '419k': ORNEK['419k'].replace('değer([1,', 'değer(["a",'),
    '420': ORNEK['420'].replace('&[1,', '&["a",'),
    '421': ORNEK['421'].replace('|| [1,', '|| ["a",'),
    '421b': ORNEK['421b'].replace('|| []', '|| ["a"]'),
    '422': ORNEK['422'].replace('b: hiç', 'b: değer(1)'),
    '422b': ORNEK['422b'].replace('b: []', 'b: ["a"]'),
    '423': dene('', 'değişken x = [tamam(1), tamam(2)];'),
    '423b': dene('', 'değişken x = [[], []];'),
    '423h': dene('', 'değişken x = [tamam(1), hata("e"), hata(3)];'),
    '520': dene('', 'değişken x = *(&bir(1));'),
    '524': ORNEK['524'].replace('iken doğru', 'iken yanlış'),
    '524v': ORNEK['524'].replace('iken doğru {}', 'ver;'),
}
RED['520m'] = dene('', 'değişken x: metin = *(&bir());')
ORNEK['520s'] = dene('', 'değişken x = *(&sıfır());', 'x == 0')
ORNEK['412p'] = dene(GS, 'değişken m: G<tam64> = (|s: tam32| G { v: bir(), s: s })(9);', 'm.v == 1 ve m.s == 9')
ORNEK['411v'] = dene(G + AL, 'değişken fs = [g]; değişken v: tam64 = -8589934599; değişken m = fs[0](&G { v: v });', 'm == -8589934599')
ORNEK['422v'] = ORNEK['422'].replace('a: 1', 'a: 8589934599').replace('x == 1', 'x == 8589934599')
ORNEK['423v'] = dene('', 'değişken x = [tamam(8589934599), hata("e"), hata("f")]; eşleş x[0] { tamam(y) => { eğer y == 8589934599 { ver 42; } } hata(_) => {} }', 'yanlış')
ORNEK['415v'] = ORNEK['415'].replace('ye<T>(b:', 'ye<T>(q:').replace('kullan(b)', 'kullan(q)')

ORNEK['420n'] = ORNEK['420i'].replace('iki([1], [2147483648])', 'iki([-1], [-2147483649])').replace('a == 2147483648', 'a == -2147483649')
ORNEK['420r'] = ORNEK['420i'].replace('ver b[0]', 'ver a[0]').replace('iki([1], [2147483648])', 'iki([2147483648], [1])')
RED['420i'] = ORNEK['420i'].replace('iki([', 'iki::<tam32>([').replace('a == 2147483648', 'a == 0')
RED['420n'] = ORNEK['420i'].replace('iki([1]', 'iki(["a"]').replace('a == 2147483648', 'doğru')
ORNEK['523v'] = dene('', 'değişken f = |k: mantıksal| { eğer k { ver tamam(8589934599); } ver hata(-8589934599); }; eşleş f(doğru) { tamam(v) => { eğer v != 8589934599 { ver 1; } } hata(_) => { ver 2; } } eşleş f(yanlış) { tamam(_) => {} hata(h) => { eğer h == -8589934599 { ver 42; } } }', 'yanlış')
ORNEK['523r'] = dene('', 'değişken f = |k: mantıksal| { eğer k { ver hata("e"); } ver tamam(8589934599); }; eşleş f(yanlış) { tamam(v) => { eğer v == 8589934599 { ver 42; } } hata(_) => {} }', 'yanlış')
ORNEK['523d'] = dene('', 'değişken f = |k: mantıksal, y: tam64| { eğer k { ver []; } ver [y]; };', 'dizi_boyut(f(doğru, 7)) == 0 ve f(yanlış, 8589934599)[0] == 8589934599')
RED['523'] = dene('', 'değişken f = || { eğer yanlış { ver tamam(42); } ver tamam(99); };')
RED['523b'] = dene('', 'değişken f = || { eğer yanlış { ver []; } ver []; };')
RED['523c'] = dene('', 'değişken f = || { eğer yanlış { ver []; } ver 1; };')
RED['523n'] = dene('', 'değişken f = || { değişken g = || { ver [1]; }; ver []; };')
RED['523u'] = dene('', 'değişken f = || { eğer yanlış { ver []; } ver [hiç]; };')
RED['523h'] = dene('', 'değişken f = || { eğer yanlış { ver tamam(42); } eğer doğru { ver hata(7); } ver hata("e"); };')
ORNEK['423r'] = dene('', 'değişken x = [hata("e"), tamam(8589934599)]; eşleş x[1] { tamam(y) => { eğer y == 8589934599 { ver 42; } } hata(_) => {} }', 'yanlış')
ORNEK['423h'] = dene('', 'değişken x = [tamam(1), hata(8589934599)]; eşleş x[1] { tamam(_) => {} hata(y) => { eğer y == 8589934599 { ver 42; } } }', 'yanlış')
ORNEK['423t'] = dene('', 'değişken x = [hata("x"), tamam(5)]; eşleş x[1] { tamam(y) => { ver y + 37; } hata(_) => {} }', 'yanlış')

ORNEK['420c'] = ORNEK['420i'].replace('ver b[0]', 'ver b[1]').replace('[2147483648]', '[1, 2147483648]')
ORNEK['420g'] = ORNEK['420i'].replace('iki([1],', 'iki([1, 2147483648],')
ORNEK['418p'] = dene('işlev al<T>(a: &Dizi<T>, b: Dizi<T>) -> T { ver (*a)[0] + b[0]; }',
                     'değişken x: tam64 = 8589934599; değişken r: tam64 = al(&[1], [x]);', 'r == 8589934600')
ORNEK['423i'] = ORNEK['423b'].replace('[[], [1], [2]]', '[[], [], [8589934600]]').replace('== 2', '== 8589934600')
ORNEK['523y'] = ORNEK['523v'].replace('ver tamam(8589934599)', 'değişken y: tam64 = 8589934599; ver tamam(y)').replace('ver hata(-8589934599)', 'değişken y: tam64 = -8589934599; ver hata(y)')
# p05'te alıcının üretimi hâlâ dar. Geçerse bu program yanlış değer okur.
ORNEK['420m'] = dene('uygula<T> Dizi<T> { işlev ikinci(&kendin) -> T { ver (*kendin)[1]; } }',
                     'değişken r: tam64 = [42, 8589934599].ikinci();', 'r == 8589934599')

ORNEK['400o'] = ORNEK['400'].replace('m: tam64 =', 'm =')
ORNEK['420t2'] = ORNEK['420m'].replace('değişken r: tam64 = [42, 8589934599].ikinci();',
                                       'değişken d: Dizi<tam64> = [42, 8589934599]; değişken r: tam64 = d.ikinci();')
ORNEK['424a'] = ORNEK['424'].replace('sec(|| d, || (42 olarak tam64))', '|| (42 olarak tam64)')
ORNEK['427z'] = ORNEK['427v'].replace('A(42)', 'A("a")')
# İki ayrı eşleşmede doğrusal yük yalnız tamam kolunda tüketilir.
ORNEK['524a'] = ORNEK['524l'].replace('değer(tamam(t)) => { ver kullan(t); } _ => { ver 0; }',
                                      'değer(s) => { eşleş s { tamam(t) => { ver kullan(t); } hata(_) => { ver 0; } } } hiç => { ver 0; }')

#!/usr/bin/env python3
"""Garanti envanteri (H3): dilin ilan ettiği her garanti, değeri taşıyan her yoldan ihlal edilir; hepsi REDDEDİLMELİDİR.

Üç bölüm ve ihlal/gecerli programlarının sargılı biçimleri (modül, metot, generic, kapanış, döngü, desen ... içinde):
  ihlal   bir garanti (L lineer, G ömür, B göze adresi, C sabit süre, Y yetki, U güvensiz, S değişmezlik, N null/başlangıç,
          D paylaşım) x taşıyıcı (yerel, alan, dizi, seçimlik, çeşit, generic, kapanış, çağrı ...)
  modul   aynı yanlış program üç biçimde: tek dosya, seçili içe aktarma, nitelikli çağrı; üçü de aynı kodu vermeli
  gecerli reddedilmemesi gereken yakın komşular; `gz_` işlevlerinin IR'ında koşullu dal da aranır ("her şeyi reddet" bozuğu geçmesin)

Beklenen tanı kodları test/garanti/beklenen.tsv içindedir. ACIK satırı bilinen bir açıktır (LOOP.md); kapanınca kapı
kırmızı olur ve satır güncellenir. Kullanım: garanti.py --derleyici build/codegen [--yenile] [--ayrinti]
"""
import argparse, concurrent.futures, os, pathlib, re, subprocess, sys, tempfile

KOK = pathlib.Path(__file__).resolve().parents[2]
TABLO = KOK / 'test/garanti/beklenen.tsv'

ON='''yapı K<T> { v: T; }
yapı R { p: &tam32; }
yapı DD { d: Dizi<tam32>; }
yapı tekkez LY { b: tekkez<tam32>; }
çeşit Sec<T> { Var(T), Yok }
işlev kimlik<T>(x: T) -> T { ver x; }
işlev kutula<T>(x: T) -> K<T> { ver K { v: x }; }
işlev uygula1<T>(f: işlev(T) -> T, x: T) -> T { ver f(x); }
işlev yb() -> tekkez<tam32> { ver tekkez_olustur(5); }
işlev ye(b: tekkez<tam32>) -> tam32 { ver kullan(b); }
işlev sakla(p: &tam32) -> &tam32 { ver p; }
'''
P={}
def m(ad,govde,ust=''): P[ad]=ON+ust+'işlev main() -> tam32 {\n'+govde+'\n    ver 0;\n}\n'
def u(ad,ust): P[ad]=ON+ust+'\nişlev main() -> tam32 { ver 0; }\n'
B='değişken b: tekkez<tam32> = tekkez_olustur(5);\n'
# --- lineer
m('L iki generic', B+'değişken x = kimlik(b); değişken y = kimlik(b); imha(x); imha(y);')
m('L generic sizinti', B+'değişken x = kimlik(b);')
m('L generic kutu', B+'değişken x = kutula(b);')
m('L kutu literal', B+'değişken x: K<tekkez<tam32>> = K { v: b };')
m('L secimlik sizinti', B+'değişken x: seçimlik<tekkez<tam32>> = değer(b);')
m('L secimlik iki', B+'değişken x: seçimlik<tekkez<tam32>> = değer(b); imha(b); eşleş x { değer(z) => { imha(z); } hiç => { } }')
m('L secimlik _', B+'değişken x: seçimlik<tekkez<tam32>> = değer(b); eşleş x { _ => { } }')
m('L secimlik desen birak', B+'değişken x: seçimlik<tekkez<tam32>> = değer(b); eşleş x { değer(z) => { } hiç => { } }')
m('L cesit', B+'değişken x: Sec<tekkez<tam32>> = Sec::Var(b);')
m('L cesit _', B+'değişken x: Sec<tekkez<tam32>> = Sec::Var(b); eşleş x { Sec::Var(_) => { } Sec::Yok => { } }')
m('L dizi', B+'değişken d: Dizi<tekkez<tam32>> = []; dizi_ekle(d, b);')
m('L dizi literal', B+'değişken d = [b];')
m('L dizi dizi', 'değişken d: Dizi<Dizi<tekkez<tam32>>> = [];')
m('L dizi secimlik', B+'değişken d: Dizi<seçimlik<tekkez<tam32>>> = [değer(b)];')
m('L kapanis yakala', B+'değişken f = || ye(b); f(); f();')
m('L kapanis+dis', B+'değişken f = || ye(b); f(); imha(b);')
m('L kapanis hic cagrilmaz', B+'değişken f = || ye(b);')
m('L kapanis param', 'değişken f = |b: tekkez<tam32>| 1; f(tekkez_olustur(5));')
m('L iken', B+'değişken i = 0; iken i < 2 { imha(b); i = i + 1; }')
m('L icin', B+'için i: [1, 2] { imha(b); }')
m('L erken ver', B+'değişken k = 1; eğer k == 1 { ver 3; } imha(b);')
m('L tek dal', B+'değişken k = 1; eğer k == 1 { imha(b); }')
m('L eslesme dal', B+'değişken k = 1; eşleş k { 1 => { imha(b); } _ => { } }')
m('L ustune yaz', 'değişken b = tekkez_olustur(5); b = tekkez_olustur(6); imha(b);')
m('L golge', B+'eğer doğru { değişken b: tekkez<tam32> = tekkez_olustur(6); } imha(b);')
m('L deyim', 'yb();')
m('L kisa devre', B+'değişken k = 1; eğer (k == 2) ve (ye(b) == 5) { }')
m('L kisa devre veya', B+'değişken k = 1; eğer (k == 1) veya (ye(b) == 5) { } ')
m('L yapi iki', 'değişken y = LY { b: tekkez_olustur(1) }; imha(y.b); imha(y.b);')
m('L yapi sizinti', 'değişken y = LY { b: tekkez_olustur(1) };')
m('L yapi kopya', 'değişken y = LY { b: tekkez_olustur(1) }; değişken z = y; imha(z.b); imha(y.b);')
m('L ref', B+'değişken r = &b; imha(b);')
m('L uygula1 iki', B+'değişken x = uygula1(|t: tekkez<tam32>| t, b); imha(x); imha(b);')
m('L turbofish iki', B+'değişken x = kimlik::<tekkez<tam32>>(b); imha(x); imha(b);')
u('L generic govde birak','işlev at<T>(x: T) -> tam32 { ver 1; }\nişlev h() -> tam32 { değişken b: tekkez<tam32> = tekkez_olustur(5); ver at(b); }')
u('L generic govde cift','işlev cift<T>(x: T) -> Dizi<T> { ver [x, x]; }\nişlev h() { değişken b: tekkez<tam32> = tekkez_olustur(5); değişken d = cift(b); }')
u('L generic kopya','yapı tekkez Ik<T> { a: T; b: T; }\nişlev cift<T>(x: T) -> Ik<T> { ver Ik { a: x, b: x }; }\nişlev h() { değişken b: tekkez<tam32> = tekkez_olustur(5); değişken d = cift(b); imha(d.a); imha(d.b); }')
u('L sonuc iki','işlev h() -> sonuç<tekkez<tam32>, metin> { değişken b: tekkez<tam32> = tekkez_olustur(5); imha(b); ver tamam(b); }')
u('L param birak','işlev h(b: tekkez<tam32>) { }')
u('L param secimlik birak','işlev h(b: seçimlik<tekkez<tam32>>) { }')
u('L param sonuc birak','işlev h(b: sonuç<tekkez<tam32>, metin>) { }')
u('L metot','uygula K<tam32> { işlev at(&kendin, b: tekkez<tam32>) { } }')
# --- kacis
N='değişken n = 3; '
u('G dogrudan','işlev h() -> &tam32 { '+N+'ver &n; }')
u('G yerelle','işlev h() -> &tam32 { '+N+'değişken p = &n; ver p; }')
u('G cagri','işlev h() -> &tam32 { '+N+'ver sakla(&n); }')
u('G generic','işlev h() -> &tam32 { '+N+'ver kimlik(&n); }')
u('G yapi','işlev h() -> R { '+N+'ver R { p: &n }; }')
u('G yapi yerel','işlev h() -> R { '+N+'değişken r = R { p: &n }; ver r; }')
u('G yapi alan','işlev h() -> &tam32 { '+N+'değişken r = R { p: &n }; ver r.p; }')
u('G kutu','işlev h() -> K<&tam32> { '+N+'ver K { v: &n }; }')
u('G kutula','işlev h() -> K<&tam32> { '+N+'ver kutula(&n); }')
u('G secimlik','işlev h() -> seçimlik<&tam32> { '+N+'ver değer(&n); }')
u('G sonuc','işlev h() -> sonuç<&tam32, metin> { '+N+'ver tamam(&n); }')
u('G cesit','işlev h() -> Sec<&tam32> { '+N+'ver Sec::Var(&n); }')
u('G dizi','işlev h() -> Dizi<&tam32> { '+N+'ver [&n]; }')
u('G dizi ekle','işlev h(d: Dizi<&tam32>) { '+N+'dizi_ekle(d, &n); }')
u('G dizi yaz','işlev h(d: Dizi<&tam32>) { '+N+'dizi_yaz(d, 0, &n); }')
u('G dizi goze','işlev h(d: Dizi<&tam32>) { '+N+'d[0] = &n; }')
u('G param alan','işlev h(r: &değişken R) { '+N+'r.p = &n; }')
u('G param yapi','işlev h(r: &değişken R) { '+N+'*r = R { p: &n }; }')
u('G param dizi yapi','işlev h(d: Dizi<R>) { '+N+'dizi_ekle(d, R { p: &n }); }')
u('G kapanis','işlev h() -> işlev() -> &tam32 { '+N+'ver || &n; }')
u('G kapanis yakala','işlev h() -> işlev() -> tam32 { '+N+'değişken p = &n; ver || *p; }')
u('G kapanis yakala alan','yapı F { f: işlev() -> tam32; }\nişlev h() -> F { '+N+'değişken p = &n; ver F { f: || *p }; }')
u('G kapanis yapi yakala','işlev h() -> işlev() -> tam32 { '+N+'değişken r = R { p: &n }; ver || *r.p; }')
u('G param adresi','işlev h(n: tam32) -> &tam32 { ver &n; }')
u('G eger dali','işlev h(k: &tam32) -> &tam32 { '+N+'değişken p = k; eğer *k == 1 { p = &n; } ver p; }')
u('G eslesme','işlev h() -> &tam32 { '+N+'değişken x: seçimlik<&tam32> = değer(&n); eşleş x { değer(p) => { ver p; } hiç => { ver &n; } } }')
u('G alan adresi','işlev h() -> &tam32 { değişken k: K<tam32> = K { v: 3 }; ver &k.v; }')
u('G dongu degiskeni','işlev h(d: Dizi<tam32>) -> &tam32 { için x: d { ver &x; } '+N+'ver &n; }')
m('G ic blok', 'değişken m = 1; değişken p = &m; eğer doğru { değişken n = 3; p = &n; } yazdir_tam(*p);')
m('G ic blok yapi', 'değişken m = 1; değişken r = R { p: &m }; eğer doğru { değişken n = 3; r = R { p: &n }; } yazdir_tam(*r.p);')
m('G ic blok dizi', 'değişken d: Dizi<&tam32> = []; eğer doğru { değişken n = 3; dizi_ekle(d, &n); } yazdir_tam(*d[0]);')
m('G ic blok kapanis', 'değişken m = 1; değişken p = &m; eğer doğru { değişken n = 3; p = kimlik(&n); } yazdir_tam(*p);')
# --- goze adresi: `&d[i]` bloğun yuvasındaki kopyayı gösterir, blokla birlikte ölür (D-1110)
u('B goze ver','işlev h(d: Dizi<tam32>) -> &tam32 { ver &d[0]; }')
u('B goze yerelle','işlev h(d: Dizi<tam32>) -> &tam32 { değişken p = &d[0]; ver p; }')
u('B goze alan','işlev h(d: Dizi<K<tam32>>) -> &tam32 { ver &d[0].v; }')
u('B goze basvurudan','işlev h(d: &Dizi<tam32>) -> &tam32 { ver &d[0]; }')
u('B goze yapidan','işlev h(y: &DD) -> &tam32 { ver &y.d[0]; }')
u('B goze generic','işlev h<T>(d: Dizi<T>) -> &T { ver &d[0]; }')
u('B goze metot','uygula K<tam32> { işlev adr(&kendin) -> &tam32 { ver &kendin.v; } }\nişlev h(d: Dizi<K<tam32>>) -> &tam32 { ver d[0].adr(); }')
u('B goze sakla','işlev h(o: Dizi<&tam32>, d: Dizi<tam32>) { dizi_ekle(o, &d[0]); }')
u('B goze param alan','işlev h(r: &değişken R, d: Dizi<tam32>) { r.p = &d[0]; }')
u('B goze icindeki basvuru','işlev h(d: Dizi<R>) -> &&tam32 { ver &d[0].p; }')
u('B cagri alani','işlev h(k: &K<tam32>) -> &tam32 { ver &kimlik(k).v; }')
m('B goze dongu', 'değişken d: Dizi<tam32> = [7, 8]; değişken p = &d[1]; değişken i = 0; iken i < 1 { p = &d[i]; i = i + 1; } yazdir_tam(*p);')
m('B goze degisken', 'değişken d: Dizi<tam32> = [1]; değişken p = &değişken d[0];')
# --- sabit suresi
G='değişken s: sabitsüre<tam32> = sabitsüre_olustur(1); değişken d: Dizi<tam32> = [1, 2, 3]; '
m('C eger alan', G+'değişken k: K<sabitsüre<tam32>> = K { v: s }; eğer k.v == 1 { ver 2; }')
m('C eger dizi', G+'değişken k = [s]; eğer k[0] == 1 { ver 2; }')
m('C eger generic', G+'eğer kimlik(s) == 1 { ver 2; }')
m('C eger kapanis', G+'değişken f = || s; eğer f() == 1 { ver 2; }')
m('C eger secimlik', G+'değişken x: seçimlik<sabitsüre<tam32>> = değer(s); eşleş x { değer(z) => { eğer z == 1 { ver 2; } } hiç => { } }')
m('C eger cesit', G+'değişken x: Sec<sabitsüre<tam32>> = Sec::Var(s); eşleş x { Sec::Var(z) => { eğer z == 1 { ver 2; } } Sec::Yok => { } }')
m('C iken', G+'iken s < 3 { ver 2; }')
m('C ve cagri', G+'değişken k = (s == 1) ve (kimlik(2) == 2);')
m('C veya indis', G+'değişken k = (s == 1) veya (d[0] == 2);')
C='işlev f(s: sabitsüre<tam32>, d: Dizi<tam32>) -> tam32 { '
u('C generic es','işlev es<T>(a: T) -> tam32 { eğer a == a { ver 1; } ver 0; }\n'+C+'ver es(s); }')
u('C generic indis','işlev es<T>(a: T, d: Dizi<tam32>) -> tam32 { ver d[a]; }\n'+C+'ver es(s, d); }')
u('C generic bolme','işlev es<T>(a: T) -> T { ver a / a; }\n'+C+'değişken x = es(s); ver 0; }')
u('C generic dolayli','işlev es<T>(a: T) -> tam32 { eğer a == a { ver 1; } ver 0; }\nişlev ara<U>(a: U) -> tam32 { ver es([a][0]); }\n'+C+'ver ara(s); }')
u('C generic turbofish','işlev es<T>(a: T) -> tam32 { eğer a == a { ver 1; } ver 0; }\n'+C+'ver es::<sabitsüre<tam32>>(s); }')
u('C generic metot','uygula<T> K<T> { işlev ayni(&kendin) -> mantıksal { ver kendin.v == kendin.v; } }\nişlev f(k: &K<sabitsüre<tam32>>) -> mantıksal { ver k.ayni(); }')
u('C generic cesit','işlev es<T>(q: Sec<T>) -> mantıksal { eşleş q { Sec::Var(a) => { ver a == a; } _ => { ver doğru; } } }\nişlev f(s: sabitsüre<tam32>) -> mantıksal { ver es(Sec::Var(s)); }')
u('T yerlesik','işlev es<T>(a: T) -> tam32 { ver metin_uzunluk(a); }')
u('T kosul','işlev es<T>(a: T) { eğer a { } }')
u('T alan yaz','işlev es<T>(k: &değişken K<T>) { k.v = 5; }')
m('C esles', G+'eşleş s { 1 => { ver 2; } _ => { } }')
m('C esles literal yuk', G+'değişken x: seçimlik<sabitsüre<tam32>> = değer(s); eşleş x { değer(1) => { ver 2; } _ => { } }')
m('C indis', G+'yazdir_tam(d[s]);')
m('C indis alan', G+'değişken k: K<sabitsüre<tam32>> = K { v: s }; yazdir_tam(d[k.v]);')
m('C indis dizi_al', G+'yazdir_tam(dizi_al(d, s));')
m('C indis yaz', G+'d[s] = 1;')
m('C indis olarak', G+'yazdir_tam(d[s olarak tam32]);')
m('C bolme', G+'değişken x = 7 / s;')
m('C mod alan', G+'değişken k: K<sabitsüre<tam32>> = K { v: s }; değişken x = k.v % 2;')
m('C kaydirma', G+'değişken x = 1 << s;')
m('C yazdir', G+'yazdir_tam(s);')
m('C atama', G+'değişken x: tam32 = s;')
m('C atama2', G+'değişken x = 1; x = s;')
m('C toplam', G+'değişken x: tam32 = s + 1;')
m('C neg', G+'değişken x: tam32 = -s;')
m('C degil', G+'değişken x: mantıksal = değil (s == 1);')
m('C genisletme', G+'değişken x: tam64 = s olarak tam64;')
m('C dizi tip', G+'değişken x: Dizi<tam32> = [s];')
m('C kutu tip', G+'değişken x: K<tam32> = K { v: s };')
m('C kapanis donus', G+'değişken f: işlev() -> tam32 = || s;')
m('C uygula1', G+'yazdir_tam(uygula1(|x: tam32| x, s));')
m('C ref', G+'değişken p: &tam32 = &s; yazdir_tam(*p);')
m('C bilesik atama', G+'değişken x = 1; x = x + s;  yazdir_tam(x);')
m('C sekil icin', G+'için x: [s] { eğer x == 1 { ver 2; } }')
m('C metin', G+'yazdir(metin_kes("abc", 0, s));')
# --- yetki
Y='değişken y: yetki<Bellek> = yetki_olustur(3, 3); '
m('Y iki', Y+'geri_al(y); geri_al(y);')
m('Y sonra', Y+'geri_al(y); değişken p: *tam32 = bölge_al(y, 1);')
m('Y generic iki', Y+'değişken z = kimlik(y); geri_al(z); geri_al(y);')
m('Y kutu', Y+'değişken z: K<yetki<Bellek>> = K { v: y };')
m('Y secimlik', Y+'değişken z: seçimlik<yetki<Bellek>> = değer(y);')
m('Y dal', Y+'değişken k = 1; eğer k == 1 { geri_al(y); }')
m('Y kapanis', Y+'değişken f = || geri_al(y); f(); f();')
m('Y tur', 'değişken y: yetki<Soket> = yetki_olustur(2, 3); değişken p: *tam32 = bölge_al(y, 1); geri_al(y);')
m('Y tur karisik', 'değişken y: yetki<Soket> = yetki_olustur(3, 3); geri_al(y);')
m('Y dizi', Y+'değişken d = [y];')
# --- guvensiz
u('U deref kapanis','işlev h(p: *tam32) -> tam32 { değişken f = || *p; ver f(); }')
u('U indis','işlev h(p: *tam32) -> tam32 { ver p[0]; }')
u('U indis yaz','işlev h(p: *tam32) { p[0] = 1; }')
u('U yaz','işlev h(p: *tam32) { *p = 1; }')
u('U alan','işlev h(p: *DD) -> tam32 { ver p.d[0]; }')
u('U generic','işlev h<T>(p: *T) -> T { ver *p; }')
u('U donusum','işlev h() -> *tam32 { ver 5 olarak *tam32; }')
u('U ref ham','işlev h(p: &tam32) -> *tam32 { ver p olarak *tam32; }')
u('U ham ref','işlev h(p: *tam32) -> &tam32 { ver p olarak &tam32; }')
u('U ham ref ortuk','işlev h(p: *tam32) -> &tam32 { ver p; }')
u('U ref ham ortuk','işlev h(p: &tam32) -> *tam32 { ver p; }')
u('U alan adresi','işlev h(p: *DD) -> &Dizi<tam32> { ver &p.d; }')
u('U indis adresi','işlev h(p: *tam32) -> &tam32 { ver &p[0]; }')
u('U kapanis guvensizde','işlev h(p: *tam32) -> tam32 { değişken t = 0; güvensiz { t = 1; } ver *p; }')
m('U kuresel kapanis','değişken f = || say; yazdir_tam(f());','küresel değişken say: tam32 = 1;\n')
m('U kuresel adres','değişken p = &say;','küresel değişken say: tam32 = 1;\n')
# --- degismezlik
m('S ust sabit','X = 2;','sabit X: tam32 = 1;\n')
m('S ust sabit ref','değişken p = &değişken X; güvensiz { *p = 2; }','sabit X: tam32 = 1;\n')
m('S ust sabit dizi','D[0] = 2;','sabit D: Dizi<tam32> = [1];\n')
m('S ust sabit dizi ekle','dizi_ekle(D, 2);','sabit D: Dizi<tam32> = [1];\n')
u('S ref yaz','işlev h(p: &tam32) { güvensiz { *p = 2; } }')
u('S ref alan yaz','işlev h(p: &K<tam32>) { p.v = 2; }')
u('S ref yukselt','işlev h(p: &tam32) { değişken q: &değişken tam32 = p; *q = 2; }')
u('S ref yukselt cagri','işlev z(p: &değişken tam32) { *p = 2; }\nişlev h(p: &tam32) { z(p); }')
u('S ref yukselt &degisken *','işlev h(p: &tam32) { değişken q = &değişken *p; güvensiz { *q = 2; } }')
u('S ref dizi','işlev h(d: &Dizi<tam32>) { dizi_ekle(d, 1); }')
u('S ref dizi yaz','işlev h(d: &Dizi<tam32>) { d[0] = 1; }')
u('S kendin yaz','uygula K<tam32> { işlev at(&kendin) { kendin.v = 2; } }')
u('S ref generic','işlev h(p: &tam32) { değişken q: &değişken tam32 = kimlik(p); *q = 2; }')
u('S ref kutu','işlev h(p: &tam32) { değişken q: K<&değişken tam32> = K { v: p }; *q.v = 2; }')
u('S ref dizi oge','işlev h(p: &tam32) { değişken q: Dizi<&değişken tam32> = [p]; *q[0] = 2; }')
# --- null yok / baslangic
m('N basliksiz','değişken x: tam32; yazdir_tam(x);')
m('N eksik alan','değişken x: DD = DD { };')
m('N secimlik dogrudan','değişken x: seçimlik<tam32> = değer(1); yazdir_tam(x);')
m('N secimlik alan','değişken x: seçimlik<K<tam32>> = değer(K { v: 1 }); yazdir_tam(x.v);')
m('N sonuc dogrudan','değişken x: sonuç<tam32, metin> = tamam(1); yazdir_tam(x + 1);')
m('N hic ref','değişken x: &tam32 = hiç;')
m('N bos ref','değişken x: &tam32 = boş;')
m('N sifir ref','değişken x: &tam32 = 0;')
m('N esles eksik','değişken x: seçimlik<tam32> = değer(1); eşleş x { değer(z) => { } }')
# --- drf
m('D dizi sonra', 'değişken d: Dizi<tam32> = [1]; eşleş görev_başlat(|| dizi_al(d, 0)) { tamam(g) => { dizi_ekle(d, 2); görev_birleştir(g); } hata(e) => { } }')
m('D dizi kapanis degisken', 'değişken d: Dizi<tam32> = [1]; değişken f = || dizi_al(d, 0); eşleş görev_başlat(f) { tamam(g) => { dizi_ekle(d, 2); görev_birleştir(g); } hata(e) => { } }')
m('D yapi sonra', 'değişken d = DD { d: [1] }; eşleş görev_başlat(|| dizi_al(d.d, 0)) { tamam(g) => { dizi_ekle(d.d, 2); görev_birleştir(g); } hata(e) => { } }')
m('D takma ad', 'değişken d: Dizi<tam32> = [1]; değişken e = d; eşleş görev_başlat(|| dizi_al(d, 0)) { tamam(g) => { dizi_ekle(e, 2); görev_birleştir(g); } hata(x) => { } }')
m('D iki gorev', 'değişken d: Dizi<tam32> = [1]; eşleş görev_başlat(|| dizi_al(d, 0)) { tamam(g) => { eşleş görev_başlat(|| dizi_al(d, 0)) { tamam(h) => { görev_birleştir(h); } hata(x) => { } } görev_birleştir(g); } hata(x) => { } }')
m('D ref', 'değişken n = 1; değişken p = &değişken n; eşleş görev_başlat(|| *p) { tamam(g) => { n = 2; görev_birleştir(g); } hata(x) => { } }')
m('D ref yapi', 'değişken n = 1; değişken p = R { p: &n }; eşleş görev_başlat(|| *p.p) { tamam(g) => { n = 2; görev_birleştir(g); } hata(x) => { } }')
m('D ref dizi', 'değişken n = 1; değişken p: Dizi<&tam32> = [&n]; eşleş görev_başlat(|| *p[0]) { tamam(g) => { n = 2; görev_birleştir(g); } hata(x) => { } }')
m('D ref kapanis', 'değişken n = 1; değişken p = &n; değişken f = || *p; eşleş görev_başlat(|| f()) { tamam(g) => { n = 2; görev_birleştir(g); } hata(x) => { } }')
m('D kanal sonra', 'değişken k: kanal<Dizi<tam32>> = kanal_oluştur(1); değişken d: Dizi<tam32> = [1]; kanal_gönder(k, d); dizi_ekle(d, 2);')
m('D kanal takma ad', 'değişken k: kanal<Dizi<tam32>> = kanal_oluştur(1); değişken d: Dizi<tam32> = [1]; değişken e = d; kanal_gönder(k, d); dizi_ekle(e, 2);')
m('D kanal yapi', 'değişken k: kanal<DD> = kanal_oluştur(1); değişken d: Dizi<tam32> = [1]; kanal_gönder(k, DD { d: d }); dizi_ekle(d, 2);')
m('D kanal ref', 'değişken n = 1; değişken k: kanal<&tam32> = kanal_oluştur(1); kanal_gönder(k, &n);')
m('D gorev iki birlestir', 'eşleş görev_başlat(|| 1) { tamam(g) => { görev_birleştir(g); görev_birleştir(g); } hata(x) => { } }')
m('D gorev sizinti', 'eşleş görev_başlat(|| 1) { tamam(g) => { } hata(x) => { } }')
m('D kuresel', 'eşleş görev_başlat(|| say) { tamam(g) => { görev_birleştir(g); } hata(x) => { } }','küresel değişken say: tam32 = 1;\n')

# --- modül sınırı: bildirimler kütüphaneden gelir
LIB='''genel yapı K<T> { genel v: T; }
genel yapı R { genel p: &tam32; }
genel yapı S { genel a: tam32; }
genel yapı Q { genel a: metin; }
genel yapı W { genel d: Dizi<S>; genel k: K<tam64>; }
genel işlev ks() -> K<tam64> { ver K { v: 1 }; }
genel işlev ds() -> Dizi<S> { ver []; }
genel işlev dds() -> Dizi<Dizi<S>> { ver []; }
genel işlev os() -> seçimlik<S> { ver hiç; }
genel işlev sk() -> sabitsüre<tam32> { ver sabitsüre_olustur(1); }
genel işlev al(x: Dizi<S>) -> tam32 { ver 0; }
genel işlev alk(x: K<tam64>) -> tam32 { ver 0; }
genel işlev alo(x: seçimlik<S>) -> tam32 { ver 0; }
genel işlev alf(x: işlev(S) -> tam32) -> tam32 { ver 0; }
genel işlev w() -> W { ver W { d: [], k: K { v: 1 } }; }
genel işlev sak(p: &tam32) -> &tam32 { ver p; }
genel işlev kim<T>(x: T) -> T { ver x; }
genel işlev koy(r: &değişken R, p: &tam32) { r.p = p; }
genel çeşit Ck { Kap(işlev() -> tam32), Kyok }
genel çeşit Cr { Adr(&tam32), Ayok }
genel çeşit Cd { Diz(Dizi<tam32>), Dyok }
genel çeşit Ci { Ic(Cr), Iyok }
genel yapı Cy { genel c: Cr; }
genel işlev sar(f: işlev() -> tam32) -> Ck { ver Ck::Kap(f); }
genel işlev sart(f: işlev() -> tam32) -> sonuç<işlev() -> tam32, metin> { ver tamam(f); }
genel işlev cbak(c: Cr) -> tam32 { eşleş c { Cr::Adr(g) => { ver *g; } _ => { ver 0; } } }
genel işlev cboy(c: Cd) -> tam32 { eşleş c { Cd::Diz(d) => { ver dizi_boyut(d) olarak tam32; } _ => { ver 0; } } }
uygula S { işlev oku(&kendin) -> tam32 { ver kendin.a; } işlev adr(&kendin) -> &tam32 { ver &kendin.a; } işlev ata(&değişken kendin, n: tam32) { kendin.a = n; } }
uygula R { işlev tut(&değişken kendin, p: &tam32) { kendin.p = p; } }
'''
B='değişken q: Dizi<Q> = []; değişken s = S { a: 1 }; değişken kq: K<Q> = K { v: Q { a: "" } }; değişken oq: seçimlik<Q> = hiç; '
T=['değişken x: K<metin> = ks();','değişken x: Dizi<Q> = ds();','değişken x: Dizi<Dizi<Q>> = dds();','değişken x: seçimlik<Q> = os();','değişken x: tam32 = sk();',
'al(q);','alk(kq);','alo(oq);','alf(|x: Q| 1);','değişken x = ks(); x = kq;','değişken x = ds(); dizi_ekle(x, Q { a: "" });','değişken x = ds(); x = q;','değişken y = w(); y.d = q;','değişken y = w(); y.k = kq;',
'değişken y = W { d: q, k: ks() };','değişken y = W { d: ds(), k: kq };','değişken y = [ks(), kq];','değişken y = [ds(), q];','değişken y = w(); değişken z: Dizi<Q> = y.d;','eşleş os() { değer(z) => { değişken e: Q = z; } hiç => { } }','için z: ds() { değişken e: Q = z; }',
'eğer sk() == 1 { ver 2; }','alk(K { v: "a" });','al([Q { a: "" }]);','değişken x: metin = ks().v;','değişken x: K<Q> = kim(ks());','değişken x: tam32 = kim(sk());']
U=['işlev h() -> R { değişken n = 1; değişken r = R { p: &n }; ver r; }','işlev h() -> &tam32 { değişken n = 1; ver sak(&n); }','işlev h(r: &değişken R) { değişken n = 1; r.p = &n; }','işlev h(d: Dizi<R>) { değişken n = 1; dizi_ekle(d, R { p: &n }); }','işlev h() -> K<Q> { ver ks(); }','işlev h() -> Dizi<Q> { ver ds(); }','işlev h() -> R { değişken n = 1; ver kim(R { p: &n }); }','işlev h(r: &değişken R) { değişken n = 1; koy(r, &n); }','işlev h(r: &değişken R) { değişken n = 1; r.tut(&n); }','işlev h(x: S) -> tam32 { ver x.oku(1); }','işlev h(x: &S) { x.ata(2); }','işlev h() -> &tam32 { değişken x = S { a: 1 }; ver x.adr(); }']
# [D-1053] çeşidin yükü modül sınırını geçince de başvuru, kapanış ve kap taşır (G005/G006, L002/DRF008).
Y='işlev() -> tam32'
U+=['işlev h(n: tam32) -> %s { değişken p = &n; eşleş sar(|| *p) { Ck::Kap(g) => { ver g; } _ => { ver || 0; } } }' % Y,
'işlev h(n: tam32) -> %s { değişken p = &n; değişken x = Ck::Kap(|| *p); eşleş x { Ck::Kap(g) => { ver g; } _ => { ver || 0; } } }' % Y,
'işlev h(n: tam32) -> %s { değişken p = &n; eşleş sart(|| *p) { tamam(g) => { ver g; } hata(e) => { ver || 0; } } }' % Y,
'işlev h() -> Cr { değişken n = 1; ver Cr::Adr(&n); }','işlev h(z: &tam32) -> &tam32 { değişken n = 1; eşleş Cr::Adr(&n) { Cr::Adr(g) => { ver g; } _ => { ver z; } } }',
'işlev h() -> Ci { değişken n = 1; ver Ci::Ic(Cr::Adr(&n)); }','işlev h() -> Cy { değişken n = 1; ver Cy { c: Cr::Adr(&n) }; }',
'işlev h() -> tam32 { değişken x = Cr::Ayok; { değişken n = 1; x = Cr::Adr(&n); } ver cbak(x); }',
'işlev h() { değişken n = 1; değişken c = Cr::Adr(&n); eşleş görev_başlat(|| cbak(c)) { tamam(g) => { görev_birleştir(g); } hata(x) => { } } }',
'işlev h() { değişken d: Dizi<tam32> = [1]; değişken c = Cd::Diz(d); eşleş görev_başlat(|| cboy(c)) { tamam(g) => { dizi_ekle(d, 2); görev_birleştir(g); } hata(x) => { } } }']
K='kullan lib::{ K, R, S, Q, W, Ck, Cr, Cd, Ci, Cy, ks, ds, dds, os, sk, al, alk, alo, alf, w, sak, kim, koy, sar, sart, cbak, cboy };\n'
ISLEVLER=r'\b(ks|ds|dds|os|sk|al|alk|alo|alf|w|sak|kim|koy|sar|sart|cbak|cboy)\('

# --- geçerli komşular
D={}
def g(ad,s): D[ad]=ON+s
g('omur parametreden', 'işlev h(p: &tam32) -> &tam32 { değişken q = p; ver sakla(q); }\nişlev main() -> tam32 { değişken n = 1; değişken p = h(&n); ver *p; }')
g('omur ayni blok', 'işlev main() -> tam32 { değişken n = 1; değişken d: Dizi<&tam32> = []; dizi_ekle(d, &n); değişken r = R { p: &n }; ver *d[0] + *r.p; }')
g('omur icten disa', 'işlev main() -> tam32 { değişken n = 1; eğer doğru { değişken p = &n; değişken r = R { p: kimlik(p) }; yazdir_tam(*r.p); } ver 0; }')
g('omur deger doner', 'işlev al<T>(k: &K<T>) -> T { ver k.v; }\nişlev h() -> tam32 { değişken k: K<tam32> = K { v: 3 }; ver al(&k); }\nişlev main() -> tam32 { ver h(); }')
g('omur dizi doner', 'işlev h(p: &tam32) -> Dizi<tam32> { değişken d: Dizi<tam32> = []; dizi_ekle(d, *p); ver d; }\nişlev main() -> tam32 { değişken n = 1; ver dizi_al(h(&n), 0); }')
g('omur hata yuku', 'işlev f(p: &tam32) -> sonuç<&tam32, metin> { ver tamam(p); }\nişlev h() -> sonuç<tam32, metin> { değişken n = 1; eşleş f(&n) { tamam(x) => { ver tamam(*x); } hata(e) => { ver hata(e); } } }\nişlev main() -> tam32 { ver 0; }')
g('omur param alani', 'işlev h(r: &değişken R, p: &tam32) { r.p = p; }\nişlev main() -> tam32 { değişken n = 1; değişken m = 2; değişken r = R { p: &n }; r.p = &m; ver *r.p; }')
g('omur kapanis deger', 'işlev h(n: tam32) -> işlev() -> tam32 { ver || n + 1; }\nişlev main() -> tam32 { değişken f = h(1); ver f(); }')
g('goze adresi', 'işlev f(p: &tam32) -> tam32 { ver *p; }\nişlev h(d: Dizi<tam32>) -> tam32 { değişken p = &d[0]; dizi_ekle(d, 5); ver f(&d[1]) + f(p); }\nişlev ac(p: &tam32) -> &tam32 { ver &*p; }\nişlev main() -> tam32 { değişken n = 1; ver h([1, 2]) + *ac(&n); }')
g('gozedeki basvuru', 'işlev h(d: Dizi<&tam32>) -> &tam32 { ver d[0]; }\nişlev h2(d: Dizi<&tam32>) -> &tam32 { ver &*d[0]; }\nuygula K<tam32> { işlev adr(&kendin) -> &tam32 { ver &kendin.v; } }\nişlev h3(d: Dizi<&K<tam32>>) -> &tam32 { ver d[0].adr(); }\nişlev main() -> tam32 { değişken n = 1; değişken k = K { v: 2 }; ver *h([&n]) + *h2([&n]) + *h3([&k]); }')
g('sabit kopyasi', 'sabit SB: Dizi<tam32> = [1];\nişlev main() -> tam32 { değişken d = SB; d[0] = 2; ver dizi_al(SB, 0); }')
g('gizli atama', 'işlev main() -> tam32 { değişken s: sabitsüre<tam32> = sabitsüre_olustur(1); değişken t = s; t = s; değişken n = 1; n = ifşa(t); ver n; }')
# Gizli `ve`/`veya` dallanmaz; IR'da `gz_` ile başlayan işlevlerde koşullu dal olamaz.
g('gizli ve dallanmasiz', '''işlev gz_ve(s: sabitsüre<tam32>, t: sabitsüre<tam32>) -> sabitsüre<mantıksal> { ver (s == 1) ve (t == 2); }
işlev gz_veya(s: sabitsüre<tam32>, n: tam32) -> sabitsüre<mantıksal> { ver (s == 1) veya (n == 2) veya (s == 3); }
işlev gz_karma(s: sabitsüre<tam32>, k: K<tam32>) -> sabitsüre<mantıksal> { ver değil ((s == 1) ve ((k.v < 2) veya (s > 5))); }
işlev main() -> tam32 { değişken s: sabitsüre<tam32> = sabitsüre_olustur(1); değişken k = kutula(1); eğer ifşa(gz_ve(s, s)) veya ifşa(gz_veya(s, 1)) veya ifşa(gz_karma(s, k)) { ver 1; } ver 0; }''')
g('gizli generic gecis', '''işlev say<T>(d: Dizi<T>) -> tam32 { değişken i = 0; iken i < dizi_boyut(d) { i = i + 1; } ver i; }
işlev bul<A, D>(a: Dizi<A>, d: Dizi<D>, x: A, y: D) -> D { eğer a[0] == x { ver d[0]; } ver y; }
işlev es<T>(a: T) -> mantıksal { ver a == a; }
uygula<T> K<T> { işlev al(&kendin) -> T { ver kendin.v; } işlev ayni(&kendin) -> mantıksal { ver kendin.v == kendin.v; } }
işlev main() -> tam32 { değişken s: sabitsüre<tam32> = sabitsüre_olustur(1); değişken k: K<sabitsüre<tam32>> = K { v: kimlik(s) }; değişken m: K<tam32> = K { v: 1 };
 eğer es(5) ve m.ayni() { ver say([s, s]) + ifşa(bul([1], [s], 1, s)) + ifşa(k.al()); } değişken u = uygula1(|q: sabitsüre<tam32>| q + 1, s); ver ifşa(u); }''')
D['modul kapanis yuku']='kullan lib;\n'+K+'''işlev h(n: tam32) -> işlev() -> tam32 { eşleş sar(|| n + 1) { Ck::Kap(g) => { ver g; } Ck::Kyok => { ver || 0; } } }
işlev h2(x: Ck, y: işlev() -> tam32) -> işlev() -> tam32 { eşleş x { Ck::Kap(g) => { ver g; } _ => { ver y; } } }
işlev h3(p: &tam32) -> Cr { ver Cr::Adr(p); }
işlev main() -> tam32 { değişken n = 2; değişken f = h(n); değişken g = h2(lib::sar(|| 5), f); ver f() + g() + cbak(h3(&n)) - 10; }
'''
D['modul gecerli']='kullan lib;\n'+K+'''işlev main() -> tam32 {
    değişken a: K<tam64> = ks(); değişken b: K<tam64> = lib::ks(); a = lib::ks(); b = a;
    değişken c: Dizi<S> = lib::ds(); dizi_ekle(c, S { a: 1 }); değişken x = ds(); x = c; değişken e: Dizi<Dizi<S>> = dds(); dizi_ekle(e, x);
    değişken o: seçimlik<S> = os(); eşleş lib::os() { değer(z) => { o = değer(z); } hiç => { } }
    değişken s: sabitsüre<tam32> = lib::sk(); değişken n: tam64 = ks().v + lib::ks().v; değişken y = w(); y.d = c; y.k = lib::kim(b);
    değişken m = 1; değişken p = lib::sak(&m); değişken t = S { a: 1 }; t.ata(3); m = m + t.oku();
    değişken cr = Cr::Adr(&m); eşleş cr { Cr::Adr(g) => { m = m + *g; } _ => { } } m = m + cbak(cr) + lib::cbak(cr);
    eşleş sar(|| 4) { Ck::Kap(g) => { m = m + g(); } _ => { } } eşleş lib::sart(|| m) { tamam(g) => { m = g(); } hata(e) => { } }
    değişken cd = Cd::Diz([1, 2]); eşleş görev_başlat(|| cboy(cd)) { tamam(g) => { m = m + görev_birleştir(g); } hata(e) => { } } m = m + cboy(cd);
    ver al(c) + lib::alk(K { v: 1 }) + alo(o) + lib::alf(|q: S| q.a) + kim(ifşa(s)) + *p;
}
'''

# --- sargılar: ihlal hangi bağlamın içinde olursa olsun ret aynı kodla sürer, geçerli program geçerli kalır.
AC = 'işlev main() -> tam32 {'
def bol(s):
    i=s.rindex(AC); return s[:i], s[i+len(AC):s.rindex('}')]
def modul(s):
    u,b=bol(s); return 'modül dis {\n'+u+'genel işlev sar_ic() -> tam32 {'+b+'}\n}\n'+AC+' ver dis::sar_ic(); }\n'
def metot(s):
    u,b=bol(s); return u+'yapı Sar { sar_n: tam32; }\nuygula Sar { işlev govde(&kendin) -> tam32 {'+b+'} }\n'+AC+' değişken sr = Sar { sar_n: 1 }; ver sr.govde(); }\n'
def gen(s):
    u,b=bol(s); return u+'işlev govde<Q>(sar_q: Q) -> tam32 {'+b+'}\n'+AC+' ver govde(1); }\n'
def genmetot(s):
    u,b=bol(s); return u+'yapı Sar<Q> { sar_n: Q; }\nuygula<Q> Sar<Q> { işlev govde(&kendin) -> tam32 {'+b+'} }\n'+AC+' değişken sr = Sar { sar_n: 1 }; ver sr.govde(); }\n'
def dongu(s):
    u,b=bol(s); return u+AC+' iken doğru {'+b+'} ver 0; }\n'
def dal(s):
    u,b=bol(s); return u+AC+' değişken sar_k = 1; eğer sar_k == 1 {'+b+'} değilse { ver 1; } }\n'
def esles(s):
    u,b=bol(s); return u+AC+' değişken sar_k: seçimlik<tam32> = değer(1); eşleş sar_k { değer(sar_z) => {'+b+'} hiç => { ver 1; } } }\n'
def cesit(s):
    u,b=bol(s); return u+'çeşit SarC { Bir(tam32), Iki }\n'+AC+' eşleş SarC::Bir(1) { SarC::Bir(sar_z) => {'+b+'} SarC::Iki => { ver 1; } } }\n'
def kapanis(s):
    u,b=bol(s); return u+AC+' değişken sar_f = |sar_q: tam32| {'+b+'}; ver sar_f(1); }\n'
def kapali(s):
    u,b=bol(s); return u+'işlev sar_u(f: işlev() -> tam32) -> tam32 { ver f(); }\n'+AC+' ver sar_u(|| {'+b+'}); }\n'
def icin(s):
    u,b=bol(s); return u+AC+' için sar_i: [1, 2] {'+b+'} ver 0; }\n'
SAR = [modul,metot,gen,genmetot,dongu,dal,esles,cesit,kapanis,kapali,icin]

def sargili(pr, tam):
    """(asıl ad, sargı) -> metin. Varsayılan: programa ad sırasından gelen iki sargı; tam=True: hepsi ve ikişerli birleşimleri."""
    r = {}
    for i, (ad, s) in enumerate(pr.items()):
        if ad.startswith('modul') or 'kullan lib' in s: continue
        if tam:
            for f in SAR:
                r[ad, f.__name__] = f(s)
                for h in SAR:
                    if h is not f: r[ad, f.__name__ + '+' + h.__name__] = h(f(s).replace('govde', 'govde2').replace('Sar', 'Sbr').replace('sar_', 'sbr_').replace('dis', 'dys'))
        else:
            for k in (i % len(SAR), (i // len(SAR) + i + 5) % len(SAR)): r[ad, SAR[k].__name__] = SAR[k](s)
    return r

def programlar():
    """ad -> (dosya adı, metin); modül satırlarının adı biçimle biter."""
    r = {'ihlal\t' + a: s for a, s in P.items()}
    for i, (x, ust) in enumerate([(x, 0) for x in T] + [(x, 1) for x in U]):
        nit = re.sub(r'\b(Ck|Cr|Cd|Ci)::', r'lib::\1::', re.sub(ISLEVLER, r'lib::\1(', x))   # yapıcı ve desen yolu
        for bicim, bas, govde in (('tek', LIB, x), ('secili', K, x), ('nitelikli', 'kullan lib;\n' + K, nit)):
            r['modul\t%02d %s' % (i, bicim)] = (bas + (govde if ust else '') + '\nişlev main() -> tam32 {\n' + B
                                              + ('' if ust else govde) + '\nver 0;\n}\n')
    r.update({'gecerli\t' + a: s for a, s in D.items()})
    return r

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--derleyici', required=True)
    ap.add_argument('--yenile', action='store_true')
    ap.add_argument('--ayrinti', action='store_true')
    ap.add_argument('--sargi-tam', action='store_true', help='her program bütün sargılarda ve ikişerli birleşimlerinde')
    ap.add_argument('--is', dest='isci', type=int, default=os.cpu_count() or 4)
    a = ap.parse_args()
    der = str(pathlib.Path(a.derleyici).resolve())
    pr = programlar()
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        (td / 'lib.kem').write_text(LIB, encoding='utf-8', newline='')
        def kos(ik):
            i, (ad, s) = ik
            f = td / ('p%d.kem' % i)
            f.write_text(s, encoding='utf-8', newline='')
            r = subprocess.run([der, '--checkdump', f.name], capture_output=True, cwd=td, timeout=120)
            o = r.stdout.decode('utf-8', 'replace').split('\n')
            if r.returncode not in (0, 1): return ad, 'COKTU:%d' % r.returncode
            kod = sorted({x.split('\t')[0].strip() for x in o if x.strip()})
            return ad, ','.join(kod) or 'BOS'
        with concurrent.futures.ThreadPoolExecutor(a.isci) as h:
            olcum = dict(h.map(kos, enumerate(pr.items())))
            sarg = sargili(pr, a.sargi_tam)
            sarili = dict(h.map(kos, enumerate(sarg.items(), len(pr))))
        f = td / 'dal.kem'
        f.write_text(D['gizli ve dallanmasiz'], encoding='utf-8', newline='')
        ir = subprocess.run([der, '--llvm', f.name], capture_output=True, cwd=td, timeout=120).stdout.decode('utf-8', 'replace')
        gz = re.findall(r'(?ms)^define [^\n]*@(gz_\w+)\((.*?)^}', ir)
        dalli = [n for n, b in gz if 'br i1' in b]
    if a.yenile:
        with open(TABLO, 'w', encoding='utf-8', newline='\n') as f:
            f.write('# bölüm<TAB>ad<TAB>tanı kodları; ACIK = bilinen açık (tools/derleme/garanti.py --yenile)\n')
            for ad in pr:
                k = olcum[ad]
                f.write(ad + '\t' + ('ACIK' if k == 'OK' and not ad.startswith('gecerli') else k) + '\n')
    bek = {}
    for s in TABLO.read_text(encoding='utf-8').split('\n'):
        if s and not s.startswith('#'):
            x = s.split('\t'); bek[x[0] + '\t' + x[1]] = x[2]
    kotu = 0
    for ad in sorted(set(bek) | set(pr)):
        b, o = bek.get(ad, 'TABLODA YOK'), olcum.get(ad, 'PROGRAM YOK')
        if ad.startswith('gecerli') and b != 'OK': b = 'OK (tablo yanlis: %s)' % b
        if a.ayrinti: print(ad.replace('\t', ' / '), '|', o)
        if o == b or (b == 'ACIK' and o == 'OK'): continue
        kotu += 1
        print('HATA', ad.replace('\t', ' / '), ': beklenen', b, 'olculen', o)
    acik = [x for x in bek if bek[x] == 'ACIK']
    # Modül biçimleri birbirinden ayrışamaz (konum değişir, kod değişmez).
    for i in range(len(T) + len(U)):
        u = {olcum['modul\t%02d %s' % (i, b)] for b in ('tek', 'secili', 'nitelikli')}
        if len(u) != 1: kotu += 1; print('HATA modul %02d bicimleri ayrisiyor: %s' % (i, sorted(u)))
    for (ad, f), o in sarili.items():
        if o != olcum[ad]: kotu += 1; print('HATA', ad.replace('\t', ' / '), '[%s]' % f, ': sarilinca', o, 'asli', olcum[ad])
    if len(gz) != 3 or dalli: kotu += 1; print('HATA gizli ve/veya IR: %d islev, dallanan %s' % (len(gz), dalli))
    print('GARANTI %s: %d program (%d ihlal, %d modul, %d gecerli), %d sargili, %d bilinen acik, %d hata' % (
        'HATA' if kotu else 'OK', len(pr), len(P), 3 * (len(T) + len(U)), len(D), len(sarili), len(acik), kotu))
    return 1 if kotu else 0

if __name__ == '__main__':
    sys.exit(main())

"""Derleyicinin sabit sınırlarının iki yanı (D-1329, D-1338…D-1341): zincir, dallanma ve derinlik ailelerini üretir.

Her örnek için beklenen tanı kodu (ilk satır) ailenin tanımından gelir; kabul edilenler derlenip koşar, çıkış 42 olmalıdır.
Süre sınırı üstel büyümeyi yakalar: düzeltmeden önce `dal14` 20 GB, `iki28` 60 saniyede bitmiyordu."""
import resource
import subprocess
import sys
import tempfile
from pathlib import Path

KOD, OBJ, CC = sys.argv[1], sys.argv[2], sys.argv[3].split()
SURE = 60


def zincir(n, son, kat=1):
    g = ''.join(f'gerçekzamanlı işlev a{i}() -> tam32 {{ ver {" + ".join([f"a{i+1}()"]*kat)}; }}\n' for i in range(n))
    return {'ana': g+f'gerçekzamanlı işlev a{n}() -> tam32 {{ ver {son}; }}\nişlev main() -> tam32 {{ ver {'a0() - a0() + 42' if kat == 1 else '42'}; }}\n'}   # iki kat çağrı koşarken de üsteldir


def sabitler(n):
    g = ''.join(f'sabit S{i}: tam32 = S{i+1};\n' for i in range(n))+f'sabit S{n}: tam32 = 42;\n'
    return {'ana': g+'gerçekzamanlı işlev f() -> tam32 { ver S0; }\nişlev main() -> tam32 { ver f(); }\n'}


def yayim(n, yildiz, dal=False):
    ad = '*' if yildiz else '{f}'
    d = {f'm{n}': 'genel işlev f() -> tam32 { ver 42; }\n', 'ana': f'kullan m0::{ad};\nişlev main() -> tam32 {{ ver f(); }}\n'}
    for i in range(n):
        d[f'm{i}'] = f'genel kullan m{i+1}::{ad};\n' if not dal else f'genel kullan b{i}::*;\ngenel kullan c{i}::*;\n'
        if dal:
            d[f'b{i}'] = d[f'c{i}'] = f'genel kullan m{i+1}::*;\n'
    return d


def nitelikli(n):
    d = yayim(n, False)
    d['ana'] = 'kullan m0;\nişlev main() -> tam32 { ver m0::f(); }\n'
    return d


def cevrim():
    return {'m0': 'genel kullan m1::*;\n', 'm1': 'genel kullan m0::*;\n', 'ana': 'kullan m0::*;\nişlev main() -> tam32 { ver f(); }\n'}


def blok(n):
    return {'ana': 'işlev main() -> tam32 {\n'+'{ '*n+'}'*n+'\n    ver 42;\n}\n'}


def tip(n):
    return {'ana': f'işlev f(d: {"Dizi<"*n}tam32{">"*n}) -> tam32 {{ ver 42; }}\nişlev main() -> tam32 {{ ver f([]); }}\n'}


MAIN = 'işlev main() -> tam32 '


def gorev(n, kat):   # görev gövdesinin çağırdığı işlevler dallanır (`rho_ihlal_tara`; 16 kattan derini zaten kanıtsızdır)
    g = ''.join(f'işlev f{i}() -> tam32 {{ ver {" + ".join([f"f{i+1}()"]*kat)}; }}\n' for i in range(n))+f'işlev f{n}() -> tam32 {{ ver 0; }}\n'
    return {'ana': g+'işlev g(a: tam32) -> tam32 { eğer a == 1 { ver f0(); } ver 42; }\n'+MAIN +
            '{ değişken r: tam32 = 0; eşleş görev_başlat(|| g(0)) { tamam(g) => { r = görev_birleştir(g); } hata(e) => { r = 1; } } ver r; }\n'}


def kacis(n):   # dizi parametresi saklanmıyor (`ea_param_tutmuyor`)
    g = ''.join(f'işlev f{i}(x: Dizi<tam32>) -> tam32 {{ ver f{i+1}(x) + f{i+1}(x) + f{i+1}(x); }}\n' for i in range(n))
    return {'ana': g+f'işlev f{n}(x: Dizi<tam32>) -> tam32 {{ ver x[0]; }}\n{MAIN}{{ değişken x: Dizi<tam32> = [42]; eğer x[0] == 1 {{ ver f0(x); }} ver x[0]; }}\n'}


def kacissak(n):   # zincirin sonu diziyi saklar: bellek bunu "saklamıyor" sanmamalı
    g = ''.join(f'işlev f{i}(k: &değişken K, x: Dizi<tam32>) -> tam32 {{ eğer dizi_boyut(k.d) > 5 {{ ver f{i+1}(k, x); }} ver f{i+1}(k, x); }}\n' for i in range(n))
    return {'ana': 'yapı K { d: Dizi<Dizi<tam32>>; }\n'+g+f'işlev f{n}(k: &değişken K, x: Dizi<tam32>) -> tam32 {{ dizi_ekle(k.d, x); ver 0; }}\n' +
            'işlev h(k: &değişken K) -> tam32 { değişken x: Dizi<tam32> = [40, 2]; ver f0(k, x); }\n' +
            'işlev bas(n: tam32) -> tam32 { değişken s: Dizi<tam32> = [n, n, n]; s[1] = 5; ver s[0] + s[2]; }\n'+MAIN +
            '{ değişken k = K { d: [] }; h(&değişken k); h(&değişken k); değişken b = bas(7); ver k.d[0][0] + k.d[1][1]; }\n'}


def ucgen(n, w):   # her katta `w` kardeş takma ad (`kanal_takma_hapsedilmis`)
    m = 'değişken k0: kanal<tam32> = kanal_oluştur(2);\n'
    for i in range(n):
        ic = f'değişken k{i}: kanal<tam32> = kanal_oluştur(2); ' if i else ''
        m += f'eğer doğru {{ {ic}değişken k{i+1}: gönderen<tam32> = gönderen(k{i}); }}\n'*w
    return {'ana': MAIN+'{ '+m+' ver 42; }\n'}


def saf(n):   # dizi döndüren saf zincir (`ds_islev`)
    g = ''.join(f'işlev f{i}(a: tam32) -> Dizi<tam32> {{ eğer a == 77 {{ değişken q = f{i+1}(a); değişken r = f{i+1}(a); }} ver f{i+1}(a + 1); }}\n' for i in range(n))
    return {'ana': g+f'işlev f{n}(a: tam32) -> Dizi<tam32> {{ değişken d: Dizi<tam32> = [a]; ver d; }}\n{MAIN}{{ değişken d = f0(100); ver d[0] - {58+n}; }}\n'}


def bolge_cevrim():   # `g` yanıtı, taranması süren `f`ye bağlı; `f` diziyi küresel işaretçiye saklar (`bk_islev_temiz`)
    return {'ana': """küresel değişken X: *tam32 = boş;
işlev f(n: tam32) -> tam32 {
    eğer n > 0 { ver g(n - 1); }
    değişken s: Dizi<tam32> = [40, 2];
    güvensiz { X = s olarak *tam32; }
    ver 0;
}
işlev g(n: tam32) -> tam32 { ver f(n); }
işlev bas(n: tam32) -> tam64 { değişken s: Dizi<tam64> = [1, 2, 3]; s[1] = n olarak tam64; ver s[1] + s[2]; }
işlev main() -> tam32 {
    değişken q = f(1);
    değişken t = bas(7);
    değişken r: tam32 = 0;
    güvensiz { eğer X[4] == 4 { r = 42; } }
    ver r + q;
}
"""}


def iki_sabit(n):
    return {'ana': 'sabit S0: tam64 = 21;\n'+''.join(f'sabit S{i}: tam64 = S{i-1} + S{i-1} - S0;\n' for i in range(1, n))+f'{MAIN}{{ ver (S{n-1} + S0) olarak tam32; }}\n'}


def kosullu_sabit():   # `ve` sağında hesaplanan sabit, dal atlanınca kullanılamaz
    return {'ana': """sabit A: tam32 = 20 + 1;
sabit B: mantıksal = (A > 100) ve (A + 1 > 3);
sabit C: tam32 = A + A;
sabit D: mantıksal = ((3 > 4) ve (C > 5)) veya (C == 42);
işlev main() -> tam32 { eğer B { ver 1; } eğer D { ver C; } ver 2; }
"""}


def iki_tip(n):   # her tip parametresi aynı argümanı sorar (`tip_eksik_mi`)
    return {'ana': 'yapı Cift<A, B> { a: A; b: B; }\nişlev d<A, B>(c: Cift<A, B>) -> Cift<B, A> { ver Cift { a: c.b, b: c.a }; }\n' +
            f'{MAIN}{{ değişken c = {"d("*n}Cift {{ a: 40, b: 2 }}{")"*n}; ver c.a + c.b; }}\n'}


def genel(n):
    return {'ana': f'işlev f<T>(a: T) -> T {{ ver a; }}\n{MAIN}{{ ver {"f("*n}42{")"*n}; }}\n'}


def ic_kapanis(n):   # `alici_tn` önbelleği kapanışı da tanır
    s = '42'
    for _ in range(n):
        s = f'id((|x: tam32| {s})(1))'
    return {'ana': f'işlev id<T>(a: T) -> T {{ ver a; }}\n{MAIN}{{ değişken q = {s}; ver q; }}\n'}


def kaydir(n):   # `deger_tn` ikili ve tekli düğümü iki yoldan sorar
    return {'ana': f'{MAIN}{{ değişken z: tam32 = 0; değişken q = {"(*&"*n}z{" << 1)"*n}; ver q + 42; }}\n'}


def ic_birim(on, son, n):   # literalin tipi her katta birkaç kipte sorulur (`tam_tur`, `deger_tn_kip`; bellek yoksa kat başına üç katına çıkar)
    return {'ana': f'yapı C<T> {{ a: T; b: tam32; }}\n{MAIN}{{ değişken r = {on*n}bir(){son*n}; ver 42; }}\n'}


def ifade(on, ic, son, n, tip='tam32'):
    return {'ana': f'işlev f(a: tam32) -> tam32 {{ ver a; }}\n{MAIN}{{ değişken a: {tip} = {"doğru" if tip != "tam32" else 42}; değişken s: {tip} = {on*n}{ic}{son*n}; ver 42; }}\n'}


def eger_zinciri(n):
    return {'ana': f'{MAIN}{{ değişken a: tam32 = {n-1}; '+' değilse '.join(f'eğer a == {i} {{ ver {42 if i == n-1 else 1}; }}' for i in range(n))+' ver 2; }\n'}


def desen(n):
    return {'ana': f'{MAIN}{{ değişken d = {"değer("*n}42{")"*n}; eşleş d {{ {"değer("*n}x{")"*n} => {{ ver x; }} _ => {{ ver 1; }} }} }}\n'}


def modul(n):
    return {'ana': ''.join(f'modül m{i} {{ ' for i in range(n))+'genel işlev f() -> tam32 { ver 42; }'+' }'*n+f'\n{MAIN}{{ ver {"::".join(f"m{i}" for i in range(n))}::f(); }}\n'}


def lineer_alan(n):   # yapının ilk 31 alanı izlenir; sonrası reddedilir
    a = range(n)
    return {'ana': 'yapı tekkez Y { '+' '.join(f'a{i}: tekkez<tam32>;' for i in a)+f' }}\n{MAIN}{{ değişken y = Y {{ '+', '.join(f'a{i}: tekkez_olustur({i})' for i in a) +
            ' }; değişken s: tam32 = 0; '+' '.join(f's = s + kullan(y.a{i});' for i in a)+f' imha(y); ver s - {sum(a)-42}; }}\n'}


AILE = {
    'lineer31': (lineer_alan(31), 'OK'), 'lineer32': (lineer_alan(32), 'LR002'),
    'gorev14': (gorev(14, 6), 'OK'), 'gorev40': (gorev(40, 6), 'OK'), 'kacis30': (kacis(30), 'OK'), 'kacis60': (kacis(60), 'OK'), 'kacissak20': (kacissak(20), 'OK'), 'kacissak40': (kacissak(40), 'OK'),
    'ucgen7': (ucgen(7, 8), 'OK'), 'ucgen9': (ucgen(9, 8), 'OK'), 'saf22': (saf(22), 'OK'), 'saf50': (saf(50), 'OK'), 'bolge_cevrim': (bolge_cevrim(), 'OK'),
    'iki_sabit40': (iki_sabit(40), 'OK'), 'kosullu_sabit': (kosullu_sabit(), 'OK'), 'iki_tip60': (iki_tip(60), 'OK'), 'genel450': (genel(450), 'OK'), 'ic_kapanis40': (ic_kapanis(40), 'OK'), 'kaydir40': (kaydir(40), 'OK'),
    'ic_dizi40': (ic_birim('[', ']', 40), 'OK'), 'ic_yapi40': (ic_birim('C { a: ', ', b: 1 }', 40), 'OK'),
    'topla990': (ifade('a + ', 'a', '', 990), 'OK'), 'topla1001': (ifade('a + ', 'a', '', 1001), 'P073'), 'topla50000': (ifade('a + ', 'a', '', 50000), 'P073'),
    'paren990': (ifade('(', 'a', ')', 990), 'OK'), 'paren20000': (ifade('(', 'a', ')', 20000), 'P073'), 'cagri500': (ifade('f(', 'a', ')', 500), 'OK'), 'cagri20000': (ifade('f(', 'a', ')', 20000), 'P073'),
    'degil990': (ifade('değil ', 'a', '', 990, 'mantıksal'), 'OK'), 'degil40000': (ifade('değil ', 'a', '', 40000, 'mantıksal'), 'P073'),
    'eger900': (eger_zinciri(900), 'OK'), 'eger20000': (eger_zinciri(20000), 'P073'),
    'desen100': (desen(100), 'OK'), 'desen200': (desen(200), 'P072'), 'modul120': (modul(120), 'OK'), 'modul20000': (modul(20000), 'P072'),
    'zincir33': (zincir(33, 1), 'OK'), 'zincir200': (zincir(200, 1), 'OK'), 'zincir400': (zincir(400, 1), 'RT005'),
    'cevrim33': (zincir(33, 'a0()'), 'RT003'), 'cevrim34': (zincir(34, 'a0()'), 'RT003'), 'cevrim200': (zincir(200, 'a0()'), 'RT003'),
    'ic_cevrim': (zincir(60, 'a30()', 2), 'RT003'), 'iki28': (zincir(28, 0, 2), 'OK'), 'iki200': (zincir(200, 0, 2), 'OK'),
    'sabit33': (sabitler(33), 'OK'), 'sabit200': (sabitler(200), 'OK'), 'sabit300': (sabitler(300), 'RT005'),
    'yayim8': (yayim(8, False), 'OK'), 'yayim9': (yayim(9, False), 'OK'), 'yayim40': (yayim(40, False), 'OK'),
    'nitel9': (nitelikli(9), 'OK'), 'nitel40': (nitelikli(40), 'OK'),
    'yildiz16': (yayim(16, True), 'OK'), 'yildiz17': (yayim(17, True), 'OK'), 'yildiz40': (yayim(40, True), 'OK'),
    'dal14': (yayim(14, True, True), 'OK'), 'yildiz_cevrim': (cevrim(), 'T002'),
    'blok126': (blok(126), 'OK'), 'blok128': (blok(128), 'P072'), 'blok20000': (blok(20000), 'P072'),
    'tip100': (tip(100), 'OK'), 'tip128': (tip(128), 'P072'), 'tip20000': (tip(20000), 'P072'),
}


def kos(*k):
    def sinirla():
        resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
        resource.setrlimit(resource.RLIMIT_STACK, (8 << 20, 8 << 20))
    return subprocess.run(k, capture_output=True, timeout=SURE, preexec_fn=sinirla if sys.platform == 'linux' else None)


def bir(d, ad, dosyalar, bek):
    for m, s in dosyalar.items():
        (d/f'{m}.kem').write_text(s, encoding='utf-8', newline='')
    ana = str(d/'ana.kem')
    try:
        r = kos(KOD, '--checkdump', ana)
    except subprocess.TimeoutExpired:
        return f'{ad}: denetim {SURE} saniyede bitmedi'
    kodlar = {x.split()[0].decode() for x in r.stdout.splitlines() if x.strip()}
    if r.returncode < 0 or bek not in kodlar or (bek == 'OK') != (kodlar == {'OK'}):
        return f'{ad}: beklenen {bek}, gelen {sorted(kodlar)} çıkış {r.returncode}'
    try:
        u = kos(KOD, '--llvm', ana)
    except subprocess.TimeoutExpired:
        return f'{ad}: üretim {SURE} saniyede bitmedi'
    if (u.returncode == 0) != (bek == 'OK'):
        return f'{ad}: üretim çıkışı {u.returncode}, denetim {bek}'
    if bek == 'OK':
        (d/'a.ll').write_bytes(u.stdout)
        c = subprocess.run([*CC, '-w', '-x', 'ir', str(d/'a.ll'), '-x', 'none', OBJ, '-lm', '-lpthread', '-o', str(d/'a.out')], capture_output=True)
        if c.returncode:
            return f'{ad}: bağlanmadı: {c.stderr.decode(errors="replace")[:200]}'
        k = kos(str(d/'a.out')).returncode
        if k != 42:
            return f'{ad}: çıkış {k}, beklenen 42'
    return ''


def main():
    hata = []
    with tempfile.TemporaryDirectory() as t:
        for ad, (dosyalar, bek) in AILE.items():
            d = Path(t)/ad
            d.mkdir()
            if s := bir(d, ad, dosyalar, bek):
                hata.append(s)
    for s in hata:
        print('  ✗', s)
    print(f'sinir: {len(AILE)-len(hata)}/{len(AILE)}')
    return 1 if hata or len(AILE) < 55 else 0


if __name__ == '__main__':
    sys.exit(main())

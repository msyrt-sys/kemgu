"""[D-1296] İç içe biçimlerin denetim ve üretim süresi derinlikle üstel büyümemeli.

Her biçim `DERINLIK` düzey iç içe yazılır; `--check` ve `--llvm` ayrı ayrı `SINIR` CPU saniyesinin altında bitmeli, beklenen
tanıyı vermeli. Onarımdan önce `f(f(..f(1)))` 20 düzeyde 0,6 sn, 32 düzeyde bitmiyordu.

    python3 test/olcum/ic_ice.py <dizin> [derleyici]
"""
import resource
import subprocess
import sys
from pathlib import Path

DERINLIK = 40
SINIR = 5.0
BAS = '''işlev f(x: tam32) -> tam32 { ver x; }
işlev f2(x: tam32, y: tam32) -> tam32 { ver x + y; }
işlev g<T>(x: T) -> T { ver x; }
işlev g2<T>(x: T, y: T) -> T { ver x; }
işlev fs(x: seçimlik<tam32>) -> seçimlik<tam32> { ver x; }
işlev h0(k: işlev() -> tam32) -> tam32 { ver k(); }
işlev gh<T>(k: işlev() -> T) -> T { ver k(); }
yapı Y { a: tam32; }
yapı K<T> { v: T; }
yapı K2<A, B> { a: A; b: B; }
yapı M { a: tam32; }
yapı Z { d: Dizi<Z>; n: tam32; }
işlev fy(y: Y) -> tam32 { ver y.a; }
uygula M {
    işlev m(&kendin, x: tam32) -> tam32 { ver x; }
    işlev z(&kendin) -> M { ver M { a: 1 }; }
    işlev gm<T>(&kendin, x: T) -> T { ver x; }
}
uygula<T> K<T> { işlev kk(&kendin) -> K<T> { ver K { v: kendin.v }; } }
çeşit C { U(tam32), B }
çeşit CG<T> { U(T), B }
işlev fc(c: C) -> tam32 { ver 1; }
modül md { genel işlev f(x: tam32) -> tam32 { ver x; } }
'''


def ic(once, sonra, orta='1'):
    return once * DERINLIK + orta + sonra * DERINLIK


# ad: (gövde, beklenen tanı kodları)
BICIM = {
    'cagri': ('a = ' + ic('f(', ')') + ';', ''),
    'cagri_sag': ('a = ' + ic('f2(1, ', ')') + ';', ''),
    'cagri_ifade': ('a = ' + ic('f(1 + ', ' * 2)') + ';', ''),
    'modul': ('a = ' + ic('md::f(', ')') + ';', ''),
    'generic': ('a = ' + ic('g(', ')') + ';', ''),
    'generic_iki': ('a = ' + ic('g2(1, ', ')') + ';', ''),
    'turbofish': ('a = ' + ic('g::<tam32>(', ')') + ';', ''),
    'metot': ('m = M { a: 1 }; değişken a = ' + ic('m.m(', ')') + ';', ''),
    'metot_generic': ('m = M { a: 1 }; değişken a = ' + ic('m.gm(', ')') + ';', ''),
    'metot_zincir': ('m = M { a: 1 }; değişken a = m' + '.z()' * DERINLIK + ';', ''),
    'metot_zincir_generic': ('m = K { v: 1 }; değişken a = m' + '.kk()' * DERINLIK + ';', ''),
    'metot_karma': ('m = M { a: 1 }; değişken a = ' + ic('g(m.gm(', '))') + ';', ''),
    'deger': ('a = ' + ic('değer(', ')') + ';', ''),
    'deger_generic': ('a = ' + ic('g(değer(', '))') + ';', ''),
    'deger_bagli': ('a: ' + ic('seçimlik<', '>', 'tam32') + ' = ' + ic('değer(', ')') + ';', ''),
    'secimlik': ('a = ' + ic('fs(', ')', 'değer(1)') + ';', ''),
    'tamam': ('a: ' + ic('sonuç<', ', metin>', 'tam32') + ' = ' + ic('tamam(', ')') + ';', ''),
    'yapi': ('a = ' + ic('fy(Y { a: ', ' })') + ';', ''),
    'yapi_generic': ('a = ' + ic('K { v: ', ' }') + ';', ''),
    'yapi_generic_bagli': ('a: ' + ic('K<', '>', 'tam32') + ' = ' + ic('K { v: ', ' }') + ';', ''),
    'yapi_generic_cagri': ('a = ' + ic('g(K { v: ', ' })') + ';', ''),
    'yapi_iki': ('a = ' + ic('K2 { a: 1, b: ', ' }') + ';', ''),
    'cesit': ('a = ' + ic('fc(C::U(', '))') + ';', ''),
    'cesit_generic': ('a = ' + ic('g(CG::U(', '))') + ';', ''),
    'dizi': ('a = ' + ic('g([', '])[0]') + ';', ''),
    'alan_dizi': ('z = Z { d: [], n: 1 }; değişken a = z' + '.d[0]' * DERINLIK + '.n;', ''),
    'kapanis': ('a = ' + ic('h0(|| ', ')') + ';', ''),
    'kapanis_generic': ('a = ' + ic('gh(|| ', ')') + ';', ''),
    'kapanis_blok': ('a = ' + ic('h0(|| { değişken q = ', '; ver q; })') + ';', ''),
    'esles': ('a = 1; ' + ic('eşleş değer(1) { değer(x) => { a = f(x); ', ' } hiç => { } }', ''), ''),
    'eger': ('a = 1; ' + ic('eğer a == f(1) { ', ' }', 'a = 2;'), ''),
    'hata_ic': ('a = ' + ic('f(', ')', 'yok()') + ';', 'T002'),
    'hata_her': ('a = ' + ic('f2(', ', "a")') + ';', 'T001'),
    'hata_kapanis': ('a = ' + ic('h0(|| ', ')', 'yok()') + ';', 'T002'),
}


def kos(komut):
    once = resource.getrusage(resource.RUSAGE_CHILDREN)
    try:
        r = subprocess.run(komut, capture_output=True, timeout=SINIR * 12)
    except subprocess.TimeoutExpired:
        return None, SINIR * 12
    son = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r, son.ru_utime + son.ru_stime - once.ru_utime - once.ru_stime


def main():
    dizin = Path(sys.argv[1])
    derleyici = sys.argv[2] if len(sys.argv) > 2 else 'build/codegen'
    dizin.mkdir(parents=True, exist_ok=True)
    hatalar, en = [], (0.0, '')
    for ad, (govde, kod) in BICIM.items():
        yol = dizin / f'ic_{ad}.kem'
        yol.write_text(BAS + 'işlev main() -> tam32 { değişken ' + govde + ' ver 0; }\n', encoding='utf-8')
        for kip in ('--checkdump', '--llvm'):
            r, sure = kos([derleyici, kip, str(yol)])
            en = max(en, (sure, f'{ad} {kip}'))
            if sure > SINIR:
                hatalar.append(f'{ad} {kip}: {sure:.1f} sn > {SINIR:g}')
                continue
            if kip == '--llvm':
                uygun = (r.returncode == 0) == (kod == '')
            else:
                cikan = {s.split('\t')[0] for s in r.stdout.decode('utf-8').splitlines()}
                uygun = r.returncode == 0 and cikan == {kod or 'OK'}
            if not uygun:
                hatalar.append(f'{ad} {kip}: beklenmeyen sonuç (rc {r.returncode})')
    if hatalar:
        raise SystemExit('🔴 İÇ İÇE BİÇİM\n' + '\n'.join(hatalar))
    print(f'✓ iç içe {len(BICIM)} biçim, derinlik {DERINLIK}: en uzunu {en[0]:.2f} sn ({en[1]})')


if __name__ == '__main__':
    main()

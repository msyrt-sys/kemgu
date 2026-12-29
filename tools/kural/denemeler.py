"""İzsiz kalan dallar için üç ayrı biçim. Denemeler yalnız build altında yazılır."""
from pathlib import Path
from yuzey import Deney

# Satır numarası yerine sabit nokta kimliği. Her aile üç farklı kaynak üretir.
def bicimler():
    yield (1601475966,), ['r', 'r#', 'r##ad']
    # Kaynağı okunmayan modül yalnız `--arayuz-dizini` ile doğar; bu üç çağrının kaynağı elde. Kuralı `calistir_arayuz` (`ana_d1280_adas`) sınar.
    yield (1081054956,), [
        'modül m { genel işlev uy(f: işlev(Dizi<tam32>) -> tam32, d: Dizi<tam32>) -> tam32 { ver f(d); } }\n'
        'işlev main() -> tam32 { değişken d = [1]; değişken r = m::' + c + '; dizi_ekle(d, 2); ver r; }\n'
        for c in ('uy(|x| x[0], d)', 'uy(|x| { ver dizi_boyut(x); }, d)', 'uy(|x| { dizi_ekle(x, 3); ver 0; }, d)')]
    yield (381481224, 1482635828), ['işlev', 'işlev f(', 'işlev f() { ver 1 }']
    yield (1759238052,), ['işlev f() {}\0', '// \0', 'işlev f() -> metin { ver "\0"; }']   # D-1063: NUL; bu biçimler noktaya ulaşır
    yield (888915558,), ['işlev f(x: S) {}', 'işlev f(x: S<>) {}', 'işlev f() { f::<>(); }']
    for no, sonlar in [(2053744356, ['05', '12', '18']), (621238814, ['01', '05', '12'])]:
        kaynaklar = []
        for son in sonlar:
            yol, = Path('test/check_korpus').glob(f'tc80_{son}_*.kem')
            s = yol.read_text(encoding='utf-8')
            kaynaklar.append(s if no == 2053744356 else s.split('}')[0])
        yield (no,), kaynaklar
    yield (86102129,), [
        'yapı S { n: tam32; } uygula S { işlev m<T>(kendin, a: T, b: T) {} } '
        f'işlev f(s: S, a: {t}, b: {u}) {{ s.m(a, b); }}'
        for t, u in [('Dizi<tam32>', 'Dizi<metin>'), ('seçimlik<tam32>', 'seçimlik<metin>'),
                     ('işlev() -> tam32', 'işlev() -> metin')]]
    for n, s in [(244295270, 'işlev f(x: &X) { değişken y: &değişken X = x; }'),
                 (824075424, 'işlev f(x: &X) -> &değişken X { ver x; }'),
                 (1484636565, 'işlev f(x: &X) -> &değişken X { ver x; }')]:
        yield (n,), ['yapı S { a: tam32; } ' + s.replace('X', t)
                     for t in ('tam32', 'S', 'Dizi<tam32>')]
    yield (823599072,), [
        f'işlev f() {{ değişken a: vektör<tam32, 4> = vektor_doldur({v}); }}'
        for v in ['doğru', '1.5', '1 olarak tam64']]
    yield (796586243,), [f'işlev f<T>() -> T {{ ver {v}; }}' for v in ['1', 'doğru', '"a"']]
    yield (155220666,), ['işlev g() -> tam32 { ver 1; } işlev f() { görev_başlat(' + a + '); }'
                         for a in ('g', 'f', 'yazdir_tam')]
    yield (2110236466,), [f'işlev f() {{ değişken g: görev<{t}> = görev_başlat(|| 1); }}'
                          for t in ('kesirli32', 'kesirli64', 'tam32')]
    yield (1942337954,), [f'işlev f() {{ değişken d: Dizi<tam32> = [1, {v}]; }}'
                          for v in ('f', '|| 1', 'yazdir_tam')]
    yield (1983465622,), [f'işlev f(x: Dizi<{t}>) {{ x[0](); }}'
                          for t in ('tam32', 'metin', 'mantıksal')]
    yield (1948956894,), [f'işlev f(x: {t}) {{ x(); }}'
                          for t in ('işlev() -> tam32', 'seçimlik<tam32>', 'Dizi<tam32>')]
    yield (869347828,), ['işlev g(a: tam32) {} işlev f() { değişken x = 0; ' + v + ' }'
                         for v in ('x = 1;', 'g(|| { x = 1; });', 'değişken k = || { x = 2; };')]
    yield (1958842541,), [
        '\n'.join(f'gerçekzamanlı işlev f{j}() {{ f{(j+1)%n}(); }}' for j in range(n))
        for n in (2, 3, 4)]
    # 35926 ve 30924, türü bilinen sabit çağrılarını 35927 öncesinde reddeder.
    yield (420073060,), [f'işlev f() {{ {v}(); }}' for v in ('1', 'doğru', '"a"', '1.0', 'boş', '[1]', "'a'")]
    # tc227: aynı dosyadaki T054 ve diğer T007 kayıtlarından yalnız alan erişimini ayır.
    kaynak, = Path("test/check_korpus").glob("tc227_02_*.kem")
    satirlar = kaynak.read_text(encoding="utf-8").splitlines()
    yapi, = (s for s in satirlar if s.startswith("yapı K "))
    alan, = (s for s in satirlar if s.startswith("işlev o("))
    yield (704202687,), [yapi + "\n" + alan, yapi + "\n" + alan.partition("{")[0] + "{ ver 1; }"]
    yield (122412169,), [
        '\n'.join(f'gerçekzamanlı işlev f{j}() {{ f{j+1}(); }}' for j in range(n))
        + f'\ngerçekzamanlı işlev f{n}() {{}}' for n in (32, 33, 34)]


def denemeler(td):
    for numaralar, kaynaklar in bicimler():
        for n in numaralar:
            for i, kaynak in enumerate(kaynaklar):
                yol = td / f'd{n}_{i}.kem'
                yol.write_text(kaynak + '\n', encoding='utf-8')
                yield n, Deney(f'deneme/{n}/{i}', yol)
    # Yüklü modül ile gövdeye sonradan giren aynı adlı modül farklı yollardır.
    alt = td / 'alt'
    alt.mkdir()
    (td / 'ikiz.kem').write_text('genel işlev f() -> tam32 { ver 1; }', encoding='utf-8')
    (alt / 'ikiz.kem').write_text('genel işlev f() -> tam32 { ver 2; }', encoding='utf-8')
    (alt / 'ara.kem').write_text('kullan ikiz;', encoding='utf-8')
    for n, bicim in [(1980975645, ['ikiz::yok;', 'ikiz::yok();', 'değişken x = ikiz::yok;']),
                     (1280831390, ['kullan alt::ara; kullan ikiz;', 'kullan ikiz; kullan alt::ara;',
                                   'kullan alt::ara; kullan ikiz olarak b;'])]:
        for i, s in enumerate(bicim):
            yol = td / f'd{n}_{i}.kem'
            if n == 1980975645:
                s = 'kullan ikiz; işlev g() { ' + s + ' }'
            yol.write_text(s + '\n', encoding='utf-8')
            yield n, Deney(f'deneme/{n}/{i}', yol)

"""İzsiz kalan dallar için üç ayrı biçim. Denemeler yalnız build altında yazılır."""
from pathlib import Path
from yuzey import Deney

# Gerekçeyi ölçümden çıkaramayız. Kimlik değiştiğinde burada yeniden incele.
GEREKCE = {
    1601475966: '(1197, 1472, 1568) ham_basi_mi açılış tırnağını arıyor. Üç eksik başlangıç da ham_emit çağrılmadan ayrıştı.',
    381481224: '(2314, 2345) bekle tanımlı ama çağrısı yok. Bozuk imzalar ve eksik noktalı virgül, kodlu bekle_k yoluna gitti.',
    888915558: '(2543, 2969 → 2410, 2416) parse_generic_args iki yerde de açılış işaretine bakıldıktan sonra çağrılıyor. Boş tür listesinde aynı kodu üreten sonraki dal çalıştı.',
    2053744356: '(3826, 3849, 3887, 3898) Şablon, çıktı ve girdi ayrıştırıcıları metin olmayan belirteci asm_kisit_al öncesinde reddetti.',
    244295270: '(26864 → 26961–26962) Üç bağlamada da T001 daha önce kaydedildi. yon_ters_ekle aynı konum ve kodu görünce ikinci kaydı atlıyor.',
    823599072: '(26890–26893) Üç vektör doldurma uyuşmazlığında T001 başka noktadan geldi. Bu dal hem bilinmeyen ifade tipi hem bilinen uyumsuz öğe istiyor.',
    824075424: '(27086–27096) Bilinmeyen dönüş tipi yolu ve yön uyuşmazlığı birlikte gerekli. Üç başvuru dönüşünde de T020 başka noktadan geldi.',
    796586243: '(27093–27099) Opak dönüşe skaler verilince tam tür karşılaştırması T020 kaydetti. Sonraki dugumde_hata_var aynı tanıyı önlüyor.',
    1484636565: '(27124, 27128 → 26961–26962) Üç dönüşte de T020 zaten var. yon_ters_ekle aynı kodu aynı konuma ikinci kez eklemiyor.',
    155220666: '(29262, 29266–29267) İşlev değerleri için tam imza ve bilinmeyen tip dönüşleri ad denetiminden önce. Üç adla da bu son muafiyet görülmedi.',
    1942337954: '(30665–30680, 30775–30776) Bağlamlı dizide beklenen öğe türü biliniyorsa ilk döngüden dönülüyor. Üç ikinci öğe de daha önce T013 aldı.',
    1983465622: '(35810–35817, 35926 → 30924) t006_kontrol yalnız yol veya tanımlayıcı hedefe çağrılıyor. İndisli çağrılar islev_degeri_cagrisi tarafından reddedildi.',
    1948956894: '(30979–30983) Yerel işlev, seçimlik ve dizi çağrılarında önceki işlev muafiyeti veya bilinen bileşik tür yolu çalıştı. Başka türler için erişim kanıtlanmadı.',
    1958842541: '(42292–42310, 42341–42342) İç çağrı çevriminde rt_sessiz açıkken RT003 bilgisi rt_dongu ile üst çağrıya aktarılıyor. İki, üç ve dört işlevli çevrimde asıl kayıt dışarıda.',
    1482635828: '(2138–2140, 44251) Yedek P000 için pozitif hata sayacı ve boş ph_kod birlikte gerekli. ph_ekle ilk hatayı kaydeder, yinelenen konumu ancak bir kayıt varsa atlar. Üç bozuk girişte de kodlu tanı var.',
    1081054956: '(34516) dg_ky içinde kaynağı okunmayan modülün adı aranır (D-1280). Tarama --arayuz-dizini kullanmaz, kaynak hep eldedir. calistir_arayuz ana_d1280_adas ile sınar.',
    420073060: '1(), doğru(), metin, kesirli, boş, dizi ve karakter çağrılarında 35926 önce islev_degeri_cagrisi çağırır. 30924’te bilinen işlev dışı tip T006 ile döner, 35927’deki literal_dugum_mu çalışmaz.',
}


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
